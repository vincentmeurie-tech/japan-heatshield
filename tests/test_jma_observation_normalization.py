"""Test normalization of inspected JMA daily observations."""

import csv
from dataclasses import replace
from datetime import date
from hashlib import sha256
from io import StringIO
from pathlib import Path

import pytest
from scripts.research import inspect_jma_observations
from scripts.research.inspect_jma_observations import (
    ELEMENTS,
    STATIONS,
    DailyMeasurement,
    DailyStationObservation,
    inspect,
    inspect_with_observations,
)
from scripts.research.normalize_jma_pilot_observations import (
    normalize_observation,
)
from scripts.research.profile_jma_surface_history import (
    SurfaceStationVersion,
)


@pytest.fixture
def station_version() -> SurfaceStationVersion:
    """Construct a synthetic historical station configuration."""
    return SurfaceStationVersion(
        source_line=1,
        station_id="772",
        district_code="5",
        amedas_region_code="62",
        station_category="1",
        name_ja=STATIONS[0][1],
        name_en="OSAKA",
        administrative_region="大阪府",
        latitude="344090",
        longitude="1353110",
        elevation="230",
        observation_frequency="1",
        instrument_code="3",
        instrument_generation="1",
        special_station_code="",
        start=date(2024, 1, 1),
        end=date(2024, 12, 31),
    )


@pytest.fixture
def observation() -> DailyStationObservation:
    """Construct a synthetic inspected station-day."""
    values = (28.0, 34.0, 24.0, 70.0)

    return DailyStationObservation(
        observation_date=date(2024, 7, 1),
        region=STATIONS[0][0],
        station_name=STATIONS[0][1],
        source_row=8,
        measurements=tuple(
            DailyMeasurement(
                element=element,
                raw_value=str(values[index]),
                value=values[index],
                quality="8",
                homogeneity="1",
                source_column=2 + 3 * index,
            )
            for index, element in enumerate(ELEMENTS)
        ),
    )


def normalize_fixture(
    observation: DailyStationObservation,
    version: SurfaceStationVersion,
) -> dict[str, object]:
    """Normalize a synthetic observation with synthetic provenance."""
    return normalize_observation(
        observation,
        version,
        "synthetic.csv",
        "a" * 64,
        "2026-12-21T06:00:00",
        "b" * 64,
    )


def write_resource(
    root: Path,
    triplets: list[tuple[str, str, str]],
) -> str:
    """Write a synthetic source-compatible CP932 CSV resource."""
    directory = root / "synthetic"
    directory.mkdir()

    region, name = STATIONS[0]

    rows: list[list[str]] = [
        ["ダウンロードした時刻：2026/12/21 06:00:00"],
        [],
        [""] + [region] * 12,
        [""] + [name] * 12,
        ["年月日"] + [element for element in ELEMENTS for _ in range(3)],
        [""] * 13,
        [""] + ["", "品質情報", "均質番号"] * 4,
        ["2024/7/1"] + [value for triplet in triplets for value in triplet],
    ]

    buffer = StringIO(newline="")
    csv.writer(buffer).writerows(rows)

    raw = buffer.getvalue().encode("cp932")

    (directory / "data.csv").write_bytes(raw)

    return sha256(raw).hexdigest()


def test_reader_preserves_observations(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        inspect_jma_observations,
        "ROOT",
        tmp_path,
    )

    fingerprint = write_resource(
        tmp_path,
        [
            ("28.0", "8", "1"),
            ("34.0", "8", "1"),
            ("24.0", "5", "2"),
            ("70", "8", "1"),
        ],
    )

    arguments = (
        "synthetic",
        date(2024, 7, 1),
        date(2024, 7, 1),
        (STATIONS[0],),
        fingerprint,
    )

    report, observations = inspect_with_observations(*arguments)

    assert report == inspect(*arguments)
    assert len(observations) == 1

    observation = observations[0]

    assert observation.source_row == 8
    assert len(observation.measurements) == 4

    measurement = observation.measurements[2]

    assert measurement.value == 24.0
    assert measurement.raw_value == "24.0"
    assert measurement.quality == "5"
    assert measurement.homogeneity == "2"
    assert measurement.source_column == 8


def test_reversed_temperature_bounds_without_mean(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        inspect_jma_observations,
        "ROOT",
        tmp_path,
    )

    fingerprint = write_resource(
        tmp_path,
        [
            ("", "0", "1"),
            ("20.0", "8", "1"),
            ("25.0", "8", "1"),
            ("70", "8", "1"),
        ],
    )

    report, _ = inspect_with_observations(
        "synthetic",
        date(2024, 7, 1),
        date(2024, 7, 1),
        (STATIONS[0],),
        fingerprint,
    )

    assert report["physical_violations"] == 1
    assert report["missing_values"] == 1


def test_normalized_values(
    observation: DailyStationObservation,
    station_version: SurfaceStationVersion,
) -> None:
    record = normalize_fixture(
        observation,
        station_version,
    )

    assert record["temperature_mean_c"] == 28.0
    assert record["temperature_max_c"] == 34.0
    assert record["temperature_min_c"] == 24.0
    assert record["relative_humidity_pct"] == 70.0


def test_normalized_period(
    observation: DailyStationObservation,
    station_version: SurfaceStationVersion,
) -> None:
    record = normalize_fixture(
        observation,
        station_version,
    )

    assert record["period_start"] == "2024-07-01"
    assert record["period_end_exclusive"] == "2024-07-02"


def test_station_identity(
    observation: DailyStationObservation,
    station_version: SurfaceStationVersion,
) -> None:
    record = normalize_fixture(
        observation,
        station_version,
    )

    assert record["station_id"] == "JMA:SURFACE:772"

    expected_version = f"JMA:SURFACE:772:{'b' * 64}:1"

    assert record["station_version_id"] == expected_version


def test_quality_and_homogeneity_preservation(
    observation: DailyStationObservation,
    station_version: SurfaceStationVersion,
) -> None:
    modified = replace(
        observation.measurements[2],
        quality="5",
        homogeneity="2",
    )

    observation = replace(
        observation,
        measurements=(observation.measurements[:2] + (modified,) + observation.measurements[3:]),
    )

    record = normalize_fixture(
        observation,
        station_version,
    )

    flags = record["quality_flags"]

    assert isinstance(flags, dict)

    minimum = flags["temperature_min_c"]

    assert minimum["source_quality_code"] == "5"
    assert minimum["source_homogeneity_number"] == "2"
    assert minimum["source_value"] == "24.0"
    assert minimum["source_column"] == 8


def test_missing_value_remains_null(
    observation: DailyStationObservation,
    station_version: SurfaceStationVersion,
) -> None:
    missing = replace(
        observation.measurements[3],
        value=None,
        raw_value="",
        quality="0",
    )

    observation = replace(
        observation,
        measurements=observation.measurements[:3] + (missing,),
    )

    record = normalize_fixture(
        observation,
        station_version,
    )

    assert record["relative_humidity_pct"] is None


def test_download_does_not_establish_availability(
    observation: DailyStationObservation,
    station_version: SurfaceStationVersion,
) -> None:
    record = normalize_fixture(
        observation,
        station_version,
    )

    assert record["available_at"] is None

    metadata = record["source_metadata"]

    assert isinstance(metadata, dict)
    assert metadata["source_download_timestamp"] == "2026-12-21T06:00:00"


def test_inapplicable_station_version(
    observation: DailyStationObservation,
    station_version: SurfaceStationVersion,
) -> None:
    version = replace(
        station_version,
        end=date(2024, 6, 30),
    )

    with pytest.raises(ValueError, match="not applicable"):
        normalize_fixture(observation, version)


def test_wrong_station_name(
    observation: DailyStationObservation,
    station_version: SurfaceStationVersion,
) -> None:
    version = replace(
        station_version,
        name_ja="unknown",
    )

    with pytest.raises(ValueError, match="Station name"):
        normalize_fixture(observation, version)


def test_invalid_element_structure(
    observation: DailyStationObservation,
    station_version: SurfaceStationVersion,
) -> None:
    observation = replace(
        observation,
        measurements=tuple(reversed(observation.measurements)),
    )

    with pytest.raises(ValueError, match="element structure"):
        normalize_fixture(observation, station_version)
