"""Exercise the prefectural descriptive investigation using local fixtures."""

import gzip
import json
from collections import defaultdict
from datetime import date
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

import pytest
from scripts.research import profile_jma_prefecture_indicators as investigation
from scripts.research.acquire_jma_observations import json_bytes
from scripts.research.associate_jma_historical_observations import REFERENCE_FILENAME
from scripts.research.associate_jma_historical_observations import (
    REPORT_FILENAME as ASSOCIATION_REPORT,
)
from scripts.research.jma_observation_rules import FIELD_NAMES
from scripts.research.jma_prefecture_indicator_rules import summarize_field
from scripts.research.normalize_jma_historical_observations import (
    DATA_FILENAME as ASSOCIATED_DATA,
)


def test_summary_accumulators() -> None:
    totals: dict[str, int | float] = defaultdict(int)
    investigation.accumulate_summary(totals, summarize_field([], 2), 2)
    investigation.accumulate_summary(totals, summarize_field([10, 20], 2), 2)
    assert totals["days"] == 2
    assert totals["empty_days"] == 1
    assert totals["full_days"] == 1
    assert totals["eligible_station_days"] == 2
    assert totals["max_leave_one_out_delta"] == 5

    differences: dict[str, int | float] = defaultdict(int)
    investigation.update_difference(differences, None, 2)
    investigation.update_difference(differences, 5, 2)
    assert differences["undefined_pairs"] == 1
    assert differences["defined_pairs"] == 1
    assert differences["maximum_absolute_difference"] == 3


def test_local_investigation(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    day = date(2008, 4, 1)
    root = tmp_path
    association = root / "association"
    association.mkdir()
    output = root / "prefecture-indicators"
    plan = {"fixture": True}
    plan_raw = json_bytes(plan)
    (root / "acquisition-plan.json").write_bytes(plan_raw)
    station = SimpleNamespace(source_id="001", prefecture_code="01")
    batch = SimpleNamespace(stations=(station,))

    monkeypatch.setattr(investigation, "ROOT", root)
    monkeypatch.setattr(investigation, "ASSOCIATION_ROOT", association)
    monkeypatch.setattr(investigation, "OUTPUT", output)
    monkeypatch.setattr(investigation, "EXPECTED_STATIONS", 1)
    monkeypatch.setattr(investigation, "EXPECTED_PREFECTURES", 1)
    monkeypatch.setattr(investigation, "EXPECTED_DATES", 1)
    monkeypatch.setattr(investigation, "build_acquisition_plan", lambda _: ((batch,), plan))
    monkeypatch.setattr(investigation, "expected_dates", lambda *_: (day,))
    monkeypatch.setattr(investigation, "fdma_collection_dates", lambda _: frozenset({day}))

    reference = {
        "scope": "HISTORICAL_STATION_REFERENCE_ASSOCIATION",
        "period_interpretation": "CANDIDATE_INCLUSIVE",
        "jma_reference_sha256": "jma",
        "fdma_reference_sha256": "fdma",
        "records": [
            {
                "station_version_id": "v1",
                "station_id": "s1",
                "source_station_id": "001",
                "prefecture_code": "01",
                "valid_from": "2008-01-01",
                "valid_to_exclusive": None,
                "latitude": 35.0,
                "longitude": 139.0,
            }
        ],
    }
    reference_raw = json_bytes(reference)
    (association / REFERENCE_FILENAME).write_bytes(reference_raw)
    record = {
        "source_station_id": "001",
        "station_id": "s1",
        "station_version_id": "v1",
        "prefecture_code": "01",
        "period_start": "2008-04-01",
        "period_end_exclusive": "2008-04-02",
        "quality_flags": {field: {"source_quality_code": "8"} for field in FIELD_NAMES},
        "primary_quality_eligible": True,
        "sensitivity_quality_eligible": True,
        **dict(zip(FIELD_NAMES, (20.0, 25.0, 15.0, 70.0), strict=True)),
    }
    data_raw = (json.dumps(record) + "\n").encode("utf-8")
    compressed = gzip.compress(data_raw, mtime=0)
    input_path = association / ASSOCIATED_DATA
    input_path.write_bytes(compressed)
    report = {
        "scope": "HISTORICAL_STATION_DAY_ASSOCIATION",
        "period_interpretation": "CANDIDATE_INCLUSIVE",
        "acquisition_plan_sha256": sha256(plan_raw).hexdigest(),
        "jma_reference_sha256": "jma",
        "fdma_reference_sha256": "fdma",
        "data_file": ASSOCIATED_DATA,
        "reference_file": REFERENCE_FILENAME,
        "data_sha256": sha256(compressed).hexdigest(),
        "reference_file_sha256": sha256(reference_raw).hexdigest(),
        "uncompressed_sha256": sha256(data_raw).hexdigest(),
        "station_version_counts": {"v1": 1},
        "counts": {"station_days": 1, "primary_station_days": 1, "sensitivity_station_days": 1},
    }
    (association / ASSOCIATION_REPORT).write_bytes(json_bytes(report))

    investigation.main()
    profile_path = output / investigation.REPORT_FILENAME
    before = profile_path.read_bytes()
    profile = json.loads(before)
    assert profile["counts"]["prefecture_days"] == 1
    assert profile["counts"]["fdma_collection_prefecture_days"] == 1
    assert profile["spatial"]["01"]["max_diameter_km"] == 0
    with gzip.open(output / investigation.DATA_FILENAME, "rt", encoding="utf-8") as file:
        observed = json.loads(file.readline())
        assert observed["policies"]["primary"]["joint_count"] == 1
        assert observed["policies"]["primary"]["joint"][FIELD_NAMES[0]]["mean"] == 20
        assert not file.readline()

    investigation.main()
    assert profile_path.read_bytes() == before

    input_path.write_bytes(b"corrupted")
    with pytest.raises(ValueError, match="provenance"):
        investigation.main()
    assert profile_path.read_bytes() == before
