"""Verify explicit geodetic identity and paired population comparisons."""

import json
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import pytest
from scripts.research import estat_population_rules as rules
from scripts.research import profile_estat_population as profiling
from scripts.research import run_estat_population_profile as investigation


def population_row(table: str, code: str = "53390000") -> dict[str, str]:
    row = {f"{table}{index:03d}": "0" for index in range(1, 51)}
    row.update(
        {
            "KEY_CODE": code,
            "HTKSYORI": "0",
            "HTKSAKI": "",
            "GASSAN": "",
            f"{table}001": "10",
            f"{table}002": "4",
            f"{table}003": "6",
            f"{table}004": "1",
            f"{table}010": "5",
            f"{table}019": "4",
            f"{table}022": "2",
        }
    )
    return row


def test_datums_identify_distinct_tables() -> None:
    assert rules.population_schema(2020).table_id == "T001100"
    schema = rules.population_schema(2020, datum=rules.GeodeticDatum.JGD2011)
    assert schema.table_id == "T001140"
    assert schema.datum == rules.GeodeticDatum.JGD2011


@pytest.mark.parametrize("year", [2005, 2010, 2015])
def test_unestablished_datum_is_rejected(year: int) -> None:
    with pytest.raises(ValueError, match="Unsupported population datum"):
        rules.population_schema(year, datum=rules.GeodeticDatum.JGD2011)


def test_same_code_different_datum() -> None:
    original = rules.parse_population_record(population_row("T001100"))
    revised = rules.parse_population_record(
        population_row("T001140"), datum=rules.GeodeticDatum.JGD2011
    )

    assert original.datum == rules.GeodeticDatum.JGD2000
    assert revised.datum == rules.GeodeticDatum.JGD2011
    assert original.mesh_code == revised.mesh_code
    assert original.population_total == revised.population_total == 10
    assert revised.population_65_plus == 4
    assert revised.population_75_plus == 2
    assert original != revised


def test_mixed_datum_confidentiality_scope_rejected() -> None:
    original = rules.parse_population_record(population_row("T001100"))
    revised = rules.parse_population_record(
        population_row("T001140", "53390001"), datum=rules.GeodeticDatum.JGD2011
    )

    with pytest.raises(ValueError, match="Mixed population datums"):
        rules.validate_closed_population_groups([original, revised])


def archive_bytes(table: str) -> bytes:
    row = population_row(table)
    header = ("KEY_CODE", "HTKSYORI", "HTKSAKI", "GASSAN") + tuple(
        f"{table}{i:03d}" for i in range(1, 51)
    )
    labels = ("", "", "", "") + tuple(header[4:])
    content = "\n".join(
        ",".join(line) for line in (header, labels, tuple(row[field] for field in header))
    )
    stream = BytesIO()
    with ZipFile(stream, "w") as archive:
        archive.writestr(f"tbl{table}S5339.txt", content)
    return stream.getvalue()


def test_jgd2011_archive() -> None:
    raw = archive_bytes("T001140")
    profile, populations = profiling.inspect_population_archive(
        raw,
        expected_sha256=sha256(raw).hexdigest(),
        scope="primary_mesh",
        scope_code="5339",
        datum=rules.GeodeticDatum.JGD2011,
    )

    assert profile["table_id"] == "T001140"
    assert profile["population_total"] == profile["group_population_total"] == 10
    assert profile["age_totals"] == {
        "population_0_14": 1,
        "population_15_64": 5,
        "population_65_plus": 4,
        "population_75_plus": 2,
    }
    assert populations == {"53390000": 10}

    with pytest.raises(ValueError, match="Unexpected population archive members"):
        profiling.profile_population_archive(
            raw,
            expected_sha256=sha256(raw).hexdigest(),
            scope="primary_mesh",
            scope_code="5339",
        )


def test_datum_comparison_measures_redistribution() -> None:
    before = {"53390000": 10, "53390001": 5, "53390002": 1}
    after = {"53390000": 7, "53390001": 8, "53390003": 1}
    change = profiling.compare_datum_population_support(before, after)

    assert change["delta"] == 0
    assert change["common"] == 2
    assert change["added"] == change["lost"] == 1
    assert change["changed_common_meshes"] == 2
    assert change["absolute_population_difference_common"] == 6
    assert change["maximum_absolute_difference"] == 3


def test_no_shared_codes_has_no_maximum() -> None:
    change = profiling.compare_datum_population_support({"53390000": 2}, {"53390001": 2})

    assert change["changed_common_meshes"] == 0
    assert change["absolute_population_difference_common"] == 0
    assert change["maximum_absolute_difference"] is None


def test_datum_report_is_separate_and_reproducible(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    resources = []
    for table, datum in (
        ("T001100", rules.GeodeticDatum.JGD2000),
        ("T001140", rules.GeodeticDatum.JGD2011),
    ):
        raw = archive_bytes(table)
        relative = Path(f"{table}.zip")
        (tmp_path / relative).write_bytes(raw)
        source = investigation.SourceResource(relative, sha256(raw).hexdigest())
        resources.append(
            investigation.PopulationResource(source, "primary_mesh", "5339", datum=datum)
        )

    monkeypatch.setattr(investigation, "DATUM_RESOURCE_PAIRS", ((resources[0], resources[1]),))
    monkeypatch.setattr(investigation, "DATUM_REFERENCE_RESOURCES", ())
    output = investigation.run_datum_profile(tmp_path)
    report = json.loads(output.read_bytes())
    pair = report["comparisons"][0]

    assert pair["before"]["datum"] == "JGD2000"
    assert pair["after"]["datum"] == "JGD2011"
    assert pair["before"]["profile"]["table_id"] == "T001100"
    assert pair["after"]["profile"]["table_id"] == "T001140"
    assert pair["change"]["delta"] == 0
    assert report["historical_availability_established"] is False
    assert not (tmp_path / investigation.OUTPUT).exists()
    assert not (tmp_path / investigation.HISTORICAL_OUTPUT).exists()
    stamp = output.stat().st_mtime_ns
    assert investigation.run_datum_profile(tmp_path) == output
    assert output.stat().st_mtime_ns == stamp

    output.write_bytes(b"conflict")
    with pytest.raises(ValueError, match="Existing population profile differs"):
        investigation.run_datum_profile(tmp_path)
    assert output.read_bytes() == b"conflict"


def test_datum_comparison_rejects_unmatched_scope(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    before = investigation.PopulationResource(
        investigation.SourceResource(Path("old.zip"), "0" * 64), "primary_mesh", "5339"
    )
    after = investigation.PopulationResource(
        investigation.SourceResource(Path("new.zip"), "0" * 64),
        "prefecture",
        "13",
        datum=rules.GeodeticDatum.JGD2011,
    )
    monkeypatch.setattr(investigation, "DATUM_RESOURCE_PAIRS", ((before, after),))
    monkeypatch.setattr(investigation, "DATUM_REFERENCE_RESOURCES", ())

    with pytest.raises(ValueError, match="Matched population datum comparison"):
        investigation.run_datum_profile(tmp_path)
