"""Verify vintage-specific population semantics without institutional files."""

import csv
from hashlib import sha256
from io import BytesIO, StringIO
from zipfile import ZipFile, ZipInfo

import pytest
from scripts.research.estat_population_rules import (
    parse_population_record,
    validate_closed_population_groups,
)
from scripts.research.profile_estat_population import PopulationProfile, profile_population_archive

LEGACY_TABLES = ((2005, "T000148"), (2010, "T000608"))


def archive(header: tuple[str, ...], rows: tuple[tuple[str, ...], ...], member: str) -> bytes:
    """Construct a source-shaped archive with two header rows."""
    labels = tuple(
        "" if field in {"KEY_CODE", "HTKSYORI", "HTKSAKI", "GASSAN"} else field for field in header
    )
    stream = StringIO(newline="")
    csv.writer(stream, lineterminator="\r\n").writerows((header, labels, *rows))
    compressed = BytesIO()
    with ZipFile(compressed, "w") as zipped:
        zipped.writestr(ZipInfo(member), stream.getvalue().encode("cp932"))
    return compressed.getvalue()


def legacy_header(table: str) -> tuple[str, ...]:
    return ("KEY_CODE", *(f"{table}{i:03d}" for i in range(1, 5)))


def profile(raw: bytes, year: int, *, scope_code: str = "5339") -> PopulationProfile:
    return profile_population_archive(
        raw,
        expected_sha256=sha256(raw).hexdigest(),
        reference_year=year,
        scope="primary_mesh",
        scope_code=scope_code,
    )


@pytest.mark.parametrize(("year", "table"), LEGACY_TABLES)
def test_legacy_population_has_no_age_or_confidentiality_fields(year: int, table: str) -> None:
    header = legacy_header(table)
    row = ("53390000", "10", "4", "6", "3")
    result = parse_population_record(dict(zip(header, row, strict=True)), reference_year=year)
    assert result.population_total == 10
    assert result.population_male == 4
    assert result.population_female == 6
    assert result.status is None
    assert result.population_0_14 is None
    assert result.population_15_64 is None
    assert result.population_65_plus is None
    assert result.population_75_plus is None
    assert result.aggregation_destination is None
    assert result.aggregated_source_meshes == ()


@pytest.mark.parametrize(("year", "table"), LEGACY_TABLES)
def test_legacy_archive_keeps_unavailable_statistics_null(year: int, table: str) -> None:
    raw = archive(
        legacy_header(table),
        (("53390000", "10", "4", "6", "3"), ("53390001", "0", "0", "0", "0")),
        f"tbl{table}S5339.txt",
    )
    result = profile(raw, year)
    assert result["reference_year"] == year
    assert result["table_id"] == table
    assert result["column_count"] == 5
    assert result["row_count"] == 2
    assert result["population_total"] == 10
    assert result["zero_population_mesh_count"] == 1
    assert result["age_totals"] is None
    assert result["record_count_by_status"] is None
    assert result["population_by_status"] is None
    assert result["suppressed_age_row_count"] is None
    assert result["group_population_total"] is None


@pytest.mark.parametrize(
    ("rows", "reason"),
    [
        ((("53390000", "10", "4", "7", "3"),), "Population by sex does not reconcile"),
        ((("53390000", "*", "4", "6", "3"),), "Invalid population count"),
        ((("53390000", "10", "4", "6", "3"),) * 2, "Duplicate population mesh code"),
        ((("53400000", "10", "4", "6", "3"),), "outside primary mesh 5339"),
        ((("53390000", "10", "4", "6"),), "Invalid population row width"),
        ((), "No population observations"),
    ],
)
def test_legacy_archive_enforces_shared_invariants(
    rows: tuple[tuple[str, ...], ...], reason: str
) -> None:
    raw = archive(legacy_header("T000148"), rows, "tblT000148S5339.txt")
    with pytest.raises(ValueError, match=reason):
        profile(raw, 2005)


def test_wrong_vintage_rejected() -> None:
    raw = archive(
        legacy_header("T000148"), (("53390000", "1", "1", "0", "1"),), "tblT000148S5339.txt"
    )
    with pytest.raises(ValueError, match="Unexpected population archive members"):
        profile(raw, 2010)


def test_legacy_prefectural_scope_not_established() -> None:
    raw = archive(
        legacy_header("T000148"), (("53390000", "1", "1", "0", "1"),), "tblT000148S13.txt"
    )
    with pytest.raises(ValueError, match="Prefectural dissemination is not established"):
        profile_population_archive(
            raw,
            expected_sha256=sha256(raw).hexdigest(),
            reference_year=2005,
            scope="prefecture",
            scope_code="13",
        )


def test_unsupported_vintage_rejected() -> None:
    with pytest.raises(ValueError, match="Unsupported population reference year"):
        profile(b"", 2025)


def test_group_validation_requires_disclosed_status() -> None:
    row = dict(zip(legacy_header("T000148"), ("53390000", "1", "1", "0", "1"), strict=True))
    record = parse_population_record(row, reference_year=2005)
    with pytest.raises(ValueError, match="Confidentiality status is not disclosed"):
        validate_closed_population_groups([record])


def test_2015_age_fields_and_group_support() -> None:
    header = ("KEY_CODE", "HTKSYORI", "HTKSAKI", "GASSAN") + tuple(
        f"T000846{i:03d}" for i in range(1, 42)
    )
    recipient = dict.fromkeys(header, "0")
    recipient.update(
        {
            "KEY_CODE": "53390000",
            "HTKSYORI": "1",
            "HTKSAKI": "",
            "GASSAN": "53390001",
            "T000846001": "5",
            "T000846002": "2",
            "T000846003": "3",
            "T000846004": "1",
            "T000846010": "2",
            "T000846016": "7",
            "T000846019": "2",
            "T000846022": "99",
        }
    )
    suppressed = recipient | {
        "KEY_CODE": "53390001",
        "HTKSYORI": "2",
        "HTKSAKI": "53390000",
        "GASSAN": "",
        **dict.fromkeys(("T000846004", "T000846010", "T000846016", "T000846019"), "*"),
    }
    raw = archive(
        header, (tuple(recipient.values()), tuple(suppressed.values())), "tblT000846S5339.txt"
    )
    result = profile(raw, 2015)
    assert result["population_total"] == 10
    assert result["group_population_total"] == 10
    assert result["record_count_by_status"] == {"0": 0, "1": 1, "2": 1}
    assert result["age_totals"] == {
        "population_0_14": 1,
        "population_15_64": 2,
        "population_65_plus": 7,
        "population_75_plus": 2,
    }
