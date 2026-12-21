"""Verify offline historical association and resource publication."""

import gzip
import json
from collections import Counter
from dataclasses import replace
from datetime import date
from hashlib import sha256
from pathlib import Path

import pytest
from scripts.research import associate_jma_historical_observations as association
from scripts.research.acquire_jma_observations import json_bytes
from scripts.research.jma_acquisition_rules import Batch, Station
from scripts.research.jma_observation_rules import FIELD_NAMES
from scripts.research.normalize_jma_historical_observations import DATA_FILENAME
from scripts.research.normalize_jma_historical_observations import (
    REPORT_FILENAME as NORMALIZATION_REPORT_FILENAME,
)
from scripts.research.profile_jma_surface_discontinuities import ELEMENTS, SurfaceDiscontinuity
from scripts.research.profile_jma_surface_history import SurfaceStationVersion


def test_offline_association_and_reproduction(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    normalized = tmp_path / "normalization"
    normalized.mkdir()
    output = tmp_path / "association"

    station = Station("412", "47412", "01")
    batch = Batch(1, (station,))
    dates = (date(2008, 9, 29), date(2008, 9, 30), date(2009, 4, 1))
    plan = {"scope": "SYNTHETIC_ACQUISITION"}
    plan_raw = json_bytes(plan)
    (tmp_path / "acquisition-plan.json").write_bytes(plan_raw)

    version = SurfaceStationVersion(
        source_line=1,
        station_id="412",
        district_code="",
        amedas_region_code="",
        station_category="",
        name_ja="札幌",
        name_en="SAPPORO",
        administrative_region="石狩支庁",
        latitude="430300",
        longitude="1412000",
        elevation="",
        observation_frequency="",
        instrument_code="",
        instrument_generation="",
        special_station_code="",
        start=date(2008, 1, 1),
        end=date(2008, 10, 31),
    )
    following = replace(version, source_line=2, start=date(2008, 11, 1), end=None)

    records = []
    for index, (day, end) in enumerate(
        zip(dates, ("2008-09-30", "2008-10-01", "2009-04-02"), strict=True)
    ):
        values = dict(zip(FIELD_NAMES, (25.0, 30.0, 20.0, 70.0), strict=True))
        records.append(
            {
                "source_station_id": "412",
                "station_network": "JMA:SURFACE",
                "planned_prefecture_code": "01",
                "period_start": day.isoformat(),
                "period_end_exclusive": end,
                "available_at": None,
                "primary_quality_eligible": True,
                "sensitivity_quality_eligible": True,
                **values,
                "quality_flags": {
                    field: {
                        "source_quality_code": "8",
                        "source_homogeneity_number": (
                            "2" if index == 2 and field == "temperature_max_c" else "1"
                        ),
                    }
                    for field in FIELD_NAMES
                },
                "source_metadata": {
                    "observation_resource": "batch-0001/data.csv",
                    "observation_sha256": "a" * 64,
                },
            }
        )

    content = b"".join(
        (json.dumps(record, ensure_ascii=False) + "\n").encode("utf-8") for record in records
    )
    compressed = gzip.compress(content, mtime=0)
    (normalized / DATA_FILENAME).write_bytes(compressed)

    expected_counts = {
        "batches": 1,
        "dates": 3,
        "measurement_slots": 12,
        "missing_homogeneity_fields": 0,
        "missing_values": 0,
        "primary_station_days": 3,
        "sensitivity_station_days": 3,
        "station_days": 3,
        "stations": 1,
    }
    (normalized / NORMALIZATION_REPORT_FILENAME).write_bytes(
        json_bytes(
            {
                "scope": "HISTORICAL_OBSERVATION_NORMALIZATION",
                "station_version_resolution": "PENDING",
                "data_file": DATA_FILENAME,
                "acquisition_plan_sha256": sha256(plan_raw).hexdigest(),
                "data_sha256": sha256(compressed).hexdigest(),
                "uncompressed_sha256": sha256(content).hexdigest(),
                "counts": expected_counts,
                "quality_by_field": {field: {"8": 3} for field in FIELD_NAMES},
                "resources": [
                    {"resource": "batch-0001/data.csv", "sha256": "a" * 64, "station_days": 3}
                ],
            }
        )
    )

    event = SurfaceDiscontinuity(
        source_line=9,
        station_id="47412",
        event_date=date(2008, 11, 1),
        event_code="01",
        element_codes=tuple("2" if key == "6" else "0" for key in ELEMENTS),
        description="Synthetic event",
    )

    monkeypatch.setattr(association, "ROOT", tmp_path)
    monkeypatch.setattr(association, "NORMALIZED_ROOT", normalized)
    monkeypatch.setattr(association, "OUTPUT", output)
    monkeypatch.setattr(association, "build_acquisition_plan", lambda _: ((batch,), plan))
    monkeypatch.setattr(association, "expected_dates", lambda *_: dates)
    monkeypatch.setattr(association, "load_prefecture_names", lambda _: {"北海道": 1})
    monkeypatch.setattr(association, "load_versions", lambda: [version, following])
    monkeypatch.setattr(association, "load_events", lambda: [event])

    def validate_fixture(
        quality: dict[str, Counter[str]],
        counts: Counter[str],
    ) -> None:
        assert all(distribution == Counter({"8": 3}) for distribution in quality.values())
        assert counts == Counter(expected_counts)

    monkeypatch.setattr(association, "validate_baseline", validate_fixture)

    association.main()

    report = json.loads((output / association.REPORT_FILENAME).read_bytes())
    assert report["distinct_station_versions"] == 2
    assert report["comparison_counts"] == {"ADJACENT": 1, "ACQUISITION_GAP": 1}
    assert report["documented_event_counts"]["acquisition_gap"] == 1

    finding = report["transition_findings"][0]
    assert finding["relation"] == "ACQUISITION_GAP"
    assert finding["nonzero_event_lines_by_changed_field"] == {"temperature_max_c": [9]}

    with gzip.open(output / DATA_FILENAME, "rt", encoding="utf-8") as stream:
        associated = [json.loads(line) for line in stream]

    for original, enriched in zip(records, associated, strict=True):
        assert all(enriched[key] == value for key, value in original.items())
        assert enriched["station_id"] == "JMA:SURFACE:412"
        assert enriched["prefecture_code"] == "01"

    assert associated[0]["station_version_id"] != associated[-1]["station_version_id"]

    original_output = (output / DATA_FILENAME).read_bytes()
    association.main()
    assert (output / DATA_FILENAME).read_bytes() == original_output

    (normalized / DATA_FILENAME).write_bytes(b"altered input")

    with pytest.raises(ValueError, match="Normalisation resource or provenance mismatch"):
        association.main()

    assert (output / DATA_FILENAME).read_bytes() == original_output
