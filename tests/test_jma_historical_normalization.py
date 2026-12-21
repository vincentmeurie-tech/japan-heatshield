"""Verify national JMA baseline rules and offline publication."""

import gzip
import json
from collections import Counter
from datetime import date
from pathlib import Path

import pytest
from scripts.research import (
    normalize_jma_historical_observations as normalization,
)
from scripts.research.acquire_jma_observations import json_bytes
from scripts.research.jma_acquisition_rules import (
    Batch,
    BatchInspection,
    Station,
)

EXPECTED_COUNTS = {
    "batches": 26,
    "stations": 155,
    "dates": 3477,
    "station_days": 538935,
    "measurement_slots": 2155740,
    "missing_values": 973,
    "missing_homogeneity_fields": 0,
    "primary_station_days": 534181,
    "sensitivity_station_days": 537204,
}


def test_national_quality_baseline() -> None:
    quality = {
        field: Counter(distribution)
        for field, distribution in normalization.EXPECTED_QUALITY.items()
    }

    normalization.validate_baseline(
        quality,
        Counter(EXPECTED_COUNTS),
    )

    assert all(sum(distribution.values()) == 538935 for distribution in quality.values())

    assert sum(sum(distribution.values()) for distribution in quality.values()) == 2155740


def test_baseline_rejects_changed_coverage() -> None:
    quality = {
        field: Counter(distribution)
        for field, distribution in normalization.EXPECTED_QUALITY.items()
    }

    counts = Counter(EXPECTED_COUNTS)
    counts["station_days"] -= 1

    with pytest.raises(ValueError, match="National baseline mismatch"):
        normalization.validate_baseline(quality, counts)


def test_baseline_rejects_changed_quality() -> None:
    quality = {
        field: Counter(distribution)
        for field, distribution in normalization.EXPECTED_QUALITY.items()
    }

    quality["temperature_mean_c"]["8"] -= 1
    quality["temperature_mean_c"]["5"] += 1

    with pytest.raises(
        ValueError,
        match="Unexpected national measurement quality distribution",
    ):
        normalization.validate_baseline(
            quality,
            Counter(EXPECTED_COUNTS),
        )


def test_offline_publication_and_reproduction(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    output = tmp_path / "normalization"

    station = Station("662", "47662", "13")
    batch = Batch(1, (station,))
    plan = {"scope": "SYNTHETIC_ACQUISITION"}

    inspection = BatchInspection(
        report={
            "source_download_timestamp": "2026-12-21T20:00:00",
            "station_days": 1,
        },
        dates=(date(2008, 7, 1),),
        rows=(
            (
                "2008/7/1",
                "25",
                "8",
                "1",
                "30",
                "8",
                "1",
                "20",
                "8",
                "1",
                "70",
                "8",
                "1",
            ),
        ),
        station_headers=(
            {
                "source_station_id": "662",
                "csv_station_name": "東京",
                "csv_region": "東京",
            },
        ),
    )

    (tmp_path / "acquisition-plan.json").write_bytes(json_bytes(plan))

    monkeypatch.setattr(normalization, "ROOT", tmp_path)
    monkeypatch.setattr(normalization, "OUTPUT", output)

    monkeypatch.setattr(
        normalization,
        "build_acquisition_plan",
        lambda _: ((batch,), plan),
    )

    monkeypatch.setattr(
        normalization,
        "load_station_name_index",
        lambda: {},
    )

    monkeypatch.setattr(
        normalization,
        "verify_existing_batch",
        lambda *_: ("a" * 64, inspection),
    )

    def validate_fixture(
        quality: dict[str, Counter[str]],
        counts: Counter[str],
    ) -> None:
        assert all(distribution == Counter({"8": 1}) for distribution in quality.values())

        assert counts["station_days"] == 1
        assert counts["measurement_slots"] == 4
        assert counts["primary_station_days"] == 1

    monkeypatch.setattr(
        normalization,
        "validate_baseline",
        validate_fixture,
    )

    normalization.main()

    data_path = output / normalization.DATA_FILENAME

    original = data_path.read_bytes()

    normalization.main()

    assert data_path.read_bytes() == original

    with gzip.open(
        data_path,
        "rt",
        encoding="utf-8",
    ) as stream:
        record = json.loads(stream.readline())

    assert record["source_station_id"] == "662"
    assert record["temperature_mean_c"] == 25.0

    data_path.write_bytes(b"altered resource")

    with pytest.raises(
        ValueError,
        match="Existing normalisation differs",
    ):
        normalization.main()
