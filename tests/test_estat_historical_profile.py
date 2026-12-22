"""Verify the comparison and publication of historical population support."""

import json
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

import pytest
from scripts.research import profile_estat_population as profiling
from scripts.research import run_estat_population_profile as investigation


def test_support_comparison() -> None:
    before = {"53390000": 10, "53390001": 3, "53390002": 0}
    after = {"53390000": 12, "53390002": 0, "53390003": 5}

    assert profiling.compare_population_support(before, after) == {
        "common": 2,
        "added": 1,
        "lost": 1,
        "population_added": 5,
        "population_lost": 3,
        "change_common": 2,
        "delta": 4,
        "common_unchanged": 1,
    }
    assert before == {"53390000": 10, "53390001": 3, "53390002": 0}
    assert after == {"53390000": 12, "53390002": 0, "53390003": 5}


def test_disjoint_support() -> None:
    result = profiling.compare_population_support({"53390000": 3}, {"53390001": 7})

    assert result["common"] == result["change_common"] == result["common_unchanged"] == 0
    assert result["delta"] == 4


@pytest.fixture
def historical_resources(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> tuple[investigation.PopulationResource, ...]:
    resources = []
    for year, table, population in ((2005, "T000148", 10), (2010, "T000608", 12)):
        path = tmp_path / f"{year}.zip"
        header = "KEY_CODE," + ",".join(f"{table}{i:03d}" for i in range(1, 5))
        body = (
            f"{header}\n,Total,Male,Female,Households\n53390000,{population},4,{population - 4},3\n"
        )
        with ZipFile(path, "w") as archive:
            archive.writestr(f"tbl{table}S5339.txt", body.encode("ascii"))

        source = investigation.SourceResource(
            Path(path.name), sha256(path.read_bytes()).hexdigest()
        )
        resources.append(investigation.PopulationResource(source, "primary_mesh", "5339", year))

    result = tuple(resources)
    monkeypatch.setattr(investigation, "HISTORICAL_RESOURCES", result, raising=False)
    monkeypatch.setattr(investigation, "HISTORICAL_REFERENCE_RESOURCES", (), raising=False)
    return result


def test_historical_publication(
    tmp_path: Path, historical_resources: tuple[investigation.PopulationResource, ...]
) -> None:
    output = investigation.run_historical_profile(tmp_path)
    raw = output.read_bytes()
    timestamp = output.stat().st_mtime_ns
    report = json.loads(raw)

    assert report["historical_availability_established"] is False
    assert report["common_mesh_count"] == report["union_mesh_count"] == 1
    assert report["comparisons"] == [
        {
            "start": 2005,
            "end": 2010,
            "common": 1,
            "added": 0,
            "lost": 0,
            "population_added": 0,
            "population_lost": 0,
            "change_common": 2,
            "delta": 2,
            "common_unchanged": 0,
        }
    ]
    assert [item["profile"]["reference_year"] for item in report["population_resources"]] == [
        2005,
        2010,
    ]
    assert all(item["source"]["available_at"] is None for item in report["population_resources"])
    assert investigation.run_historical_profile(tmp_path) == output
    assert output.read_bytes() == raw
    assert output.stat().st_mtime_ns == timestamp
    assert not (tmp_path / investigation.OUTPUT).exists()

    output.write_bytes(b"conflict")
    with pytest.raises(ValueError, match="Existing population profile differs"):
        investigation.run_historical_profile(tmp_path)
    assert output.read_bytes() == b"conflict"


def test_historical_rejects_changed_source(
    tmp_path: Path, historical_resources: tuple[investigation.PopulationResource, ...]
) -> None:
    (tmp_path / historical_resources[0].source.relative_path).write_bytes(b"changed")
    with pytest.raises(ValueError, match="Source SHA-256 mismatch"):
        investigation.run_historical_profile(tmp_path)
    assert not (tmp_path / investigation.HISTORICAL_OUTPUT).exists()


def test_historical_rejects_duplicate_years(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    historical_resources: tuple[investigation.PopulationResource, ...],
) -> None:
    monkeypatch.setattr(investigation, "HISTORICAL_RESOURCES", (historical_resources[0],) * 2)
    with pytest.raises(ValueError, match="distinct increasing reference years"):
        investigation.run_historical_profile(tmp_path)
