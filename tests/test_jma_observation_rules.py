"""Verify pure historical JMA observation normalisation rules."""

from datetime import date

import pytest
from scripts.research.jma_acquisition_rules import (
    Batch,
    BatchInspection,
    Station,
)
from scripts.research.jma_observation_rules import (
    iter_station_days,
    normalize_station_day,
    parse_station_day,
)

STATION = Station("646", "47646", "08")
OBSERVATION_DATE = date(2008, 7, 1)

NORMAL_ROW = (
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
)


def test_normal_station_day() -> None:
    day = parse_station_day(
        STATION,
        "茨城",
        "つくば（館野）",
        OBSERVATION_DATE,
        8,
        NORMAL_ROW,
        1,
    )

    assert day.primary_eligible
    assert day.sensitivity_eligible

    assert tuple(measurement.value for measurement in day.observation.measurements) == (
        25.0,
        30.0,
        20.0,
        70.0,
    )


@pytest.mark.parametrize(
    ("raw", "quality", "primary", "sensitivity"),
    [
        ("30", "8", True, True),
        ("30", "5", False, True),
        ("30", "4", False, False),
        ("", "2", False, False),
        ("", "1", False, False),
        ("", "0", False, False),
    ],
)
def test_station_day_quality_policy(
    raw: str,
    quality: str,
    primary: bool,
    sensitivity: bool,
) -> None:
    row = list(NORMAL_ROW)

    row[4] = raw
    row[5] = quality

    day = parse_station_day(
        STATION,
        "茨城",
        "館野",
        OBSERVATION_DATE,
        8,
        row,
        1,
    )

    assert day.primary_eligible is primary
    assert day.sensitivity_eligible is sensitivity


@pytest.mark.parametrize(
    ("column", "value"),
    [
        (1, "nan"),
        (1, "inf"),
        (1, "invalid"),
        (1, "31"),
        (2, "1"),
        (3, "0"),
        (4, "19"),
        (10, "101"),
        (10, "-1"),
        (11, "3"),
        (12, "-1"),
    ],
)
def test_invalid_station_day(
    column: int,
    value: str,
) -> None:
    row = list(NORMAL_ROW)
    row[column] = value

    with pytest.raises(ValueError):
        parse_station_day(
            STATION,
            "茨城",
            "館野",
            OBSERVATION_DATE,
            8,
            row,
            1,
        )


def test_response_station_order() -> None:
    tokyo = Station("662", "47662", "13")
    batch = Batch(1, (STATION, tokyo))

    columns = NORMAL_ROW[1:]

    inspection = BatchInspection(
        report={},
        dates=(OBSERVATION_DATE,),
        rows=(
            (
                NORMAL_ROW[0],
                *columns,
                *columns,
            ),
        ),
        station_headers=(
            {
                "source_station_id": "662",
                "csv_station_name": "東京",
                "csv_region": "東京",
            },
            {
                "source_station_id": "646",
                "csv_station_name": "つくば（館野）",
                "csv_region": "茨城",
            },
        ),
    )

    days = list(iter_station_days(batch, inspection))

    assert [day.station.source_id for day in days] == ["662", "646"]

    assert days[0].observation.measurements[0].source_column == 2
    assert days[1].observation.measurements[0].source_column == 14


def test_normalization_preserves_missingness_and_lineage() -> None:
    row = list(NORMAL_ROW)

    row[10] = ""
    row[11] = "1"
    row[12] = ""

    day = parse_station_day(
        STATION,
        "茨城",
        "つくば（館野）",
        OBSERVATION_DATE,
        8,
        row,
        1,
    )

    record = normalize_station_day(
        day,
        "batch-0008/data.csv",
        "a" * 64,
        "2026-12-21T20:03:37",
    )

    assert record["source_station_id"] == "646"
    assert record["planned_prefecture_code"] == "08"

    assert record["period_start"] == "2008-07-01"
    assert record["period_end_exclusive"] == "2008-07-02"

    assert record["relative_humidity_pct"] is None
    assert record["available_at"] is None

    assert not record["primary_quality_eligible"]
    assert not record["sensitivity_quality_eligible"]

    assert "station_version_id" not in record
    assert "prefecture_code" not in record

    quality_flags = record["quality_flags"]
    assert isinstance(quality_flags, dict)

    humidity = quality_flags["relative_humidity_pct"]

    assert humidity["source_value"] == ""
    assert humidity["source_quality_code"] == "1"
    assert humidity["source_homogeneity_number"] == ""
    assert humidity["source_column"] == 11

    metadata = record["source_metadata"]
    assert isinstance(metadata, dict)

    assert metadata["source_row"] == 8
    assert metadata["source_station_name"] == "つくば（館野）"
    assert metadata["observation_resource"] == "batch-0008/data.csv"
    assert metadata["observation_sha256"] == "a" * 64
