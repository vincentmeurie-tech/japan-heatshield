"""Tests for deterministic JMA acquisition rules."""

import json
from datetime import date
from urllib.parse import parse_qs

import pytest
from scripts.research.jma_acquisition_rules import (
    Batch,
    Station,
    expected_dates,
    plan_batches,
    request_body,
    resolve_csv_station_name,
    select_stations,
)


def test_historical_calendar() -> None:
    dates = expected_dates(2008, 2026)

    assert len(dates) == 3477
    assert len(set(dates)) == len(dates)
    assert dates == tuple(sorted(dates))
    assert dates[0] == date(2008, 4, 1)
    assert dates[-1] == date(2026, 9, 30)

    assert all(4 <= observed.month <= 9 for observed in dates)


@pytest.mark.parametrize("year", [2008, 2009, 2024, 2026])
def test_annual_calendar(year: int) -> None:
    assert len(expected_dates(year, year)) == 183


@pytest.mark.parametrize(
    ("first_year", "last_year"),
    [(2007, 2026), (2008, 2027), (2026, 2008)],
)
def test_invalid_calendar(
    first_year: int,
    last_year: int,
) -> None:
    with pytest.raises(ValueError):
        expected_dates(first_year, last_year)


def test_station_selection() -> None:
    stations = select_stations(
        {"01": ["412"], "13": ["662"]},
        {"412": "47412", "662": "47662"},
    )

    assert tuple(station.source_id for station in stations) == ("662", "412")
    assert tuple(station.http_id for station in stations) == ("s47662", "s47412")


def test_station_selection_independent_of_prefecture_order() -> None:
    mapping = {
        "412": "47412",
        "662": "47662",
        "772": "47772",
    }

    first = select_stations(
        {"01": ["412"], "13": ["662"], "27": ["772"]},
        mapping,
    )

    second = select_stations(
        {"27": ["772"], "13": ["662"], "01": ["412"]},
        mapping,
    )

    assert first == second


def test_duplicate_station_assignment() -> None:
    with pytest.raises(ValueError, match="Duplicate station"):
        select_stations(
            {"01": ["412"], "13": ["412"]},
            {"412": "47412"},
        )


@pytest.mark.parametrize("international_id", ["", "47661", "662", "s47662"])
def test_invalid_international_identifier(international_id: str) -> None:
    with pytest.raises(ValueError, match="Unresolved international"):
        select_stations(
            {"13": ["662"]},
            {"662": international_id},
        )


def test_missing_international_identifier() -> None:
    with pytest.raises(ValueError, match="Unresolved international"):
        select_stations({"13": ["662"]}, {})


@pytest.mark.parametrize("code", ["00", "1", "48", "JP"])
def test_invalid_prefecture(code: str) -> None:
    with pytest.raises(ValueError, match="Invalid prefecture"):
        select_stations(
            {code: ["412"]},
            {"412": "47412"},
        )


def test_national_batch_partition() -> None:
    stations = tuple(
        Station(f"{number:03d}", f"47{number:03d}", "01") for number in range(100, 255)
    )

    batches = plan_batches(stations)

    assert len(batches) == 26
    assert all(len(batch.stations) == 6 for batch in batches[:-1])
    assert len(batches[-1].stations) == 5

    reconstructed = tuple(station for batch in batches for station in batch.stations)

    assert reconstructed == stations

    counts = [
        len(batch.stations) * len(expected_dates(batch.first_year, batch.last_year))
        for batch in batches
    ]

    assert sum(counts) == 538935
    assert 4 * sum(counts) == 2155740


@pytest.mark.parametrize("batch_size", [0, -1, 7])
def test_invalid_batch_size(batch_size: int) -> None:
    stations = (Station("662", "47662", "13"),)

    with pytest.raises(ValueError, match="Unsupported batch size"):
        plan_batches(stations, batch_size)


def test_request_parameters() -> None:
    batch = Batch(
        number=1,
        stations=(
            Station("662", "47662", "13"),
            Station("412", "47412", "01"),
        ),
    )

    parameters = parse_qs(request_body(batch).decode("ascii"))

    assert json.loads(parameters["stationNumList"][0]) == [
        "s47662",
        "s47412",
    ]

    assert json.loads(parameters["elementNumList"][0]) == [
        ["201", ""],
        ["202", ""],
        ["203", ""],
        ["605", ""],
    ]

    assert json.loads(parameters["ymdList"][0]) == [
        "2008",
        "2026",
        "4",
        "9",
        "1",
        "30",
    ]

    assert parameters["aggrgPeriod"] == ["1"]
    assert parameters["interAnnualType"] == ["2"]
    assert parameters["rmkFlag"] == ["1"]
    assert parameters["disconnectFlag"] == ["1"]
    assert parameters["csvFlag"] == ["1"]
    assert parameters["fukenFlag"] == ["1"]


def test_request_is_deterministic() -> None:
    batch = Batch(1, (Station("662", "47662", "13"),))

    assert request_body(batch) == request_body(batch)


@pytest.mark.parametrize(
    "name",
    ["つくば（館野）", "つくば(館野)"],
)
def test_documented_tateno_alias(name: str) -> None:
    assert (
        resolve_csv_station_name(
            name,
            {"館野": frozenset({"646"})},
        )
        == "646"
    )


def test_alias_requires_reference_identity() -> None:
    with pytest.raises(ValueError, match="Unverified station alias"):
        resolve_csv_station_name(
            "つくば（館野）",
            {"館野": frozenset({"662"})},
        )


def test_alias_requires_reference_evidence() -> None:
    with pytest.raises(ValueError, match="Unverified station alias"):
        resolve_csv_station_name(
            "つくば（館野）",
            {},
        )


def test_conflicting_alias_is_rejected() -> None:
    with pytest.raises(ValueError, match="Conflicting station alias"):
        resolve_csv_station_name(
            "つくば（館野）",
            {
                "館野": frozenset({"646"}),
                "つくば(館野)": frozenset({"662"}),
            },
        )


def test_undocumented_parenthetical_alias_is_rejected() -> None:
    with pytest.raises(ValueError, match="Unresolved or ambiguous"):
        resolve_csv_station_name(
            "別地点（館野）",
            {"館野": frozenset({"646"})},
        )


@pytest.mark.parametrize(
    "name",
    ["奥日光（日光）", "奥日光(日光)"],
)
def test_documented_nikko_alias(name: str) -> None:
    assert (
        resolve_csv_station_name(
            name,
            {"日光": frozenset({"690"})},
        )
        == "690"
    )


def test_nikko_alias_cannot_override_reference_identity() -> None:
    with pytest.raises(ValueError, match="Unverified station alias"):
        resolve_csv_station_name(
            "奥日光（日光）",
            {"日光": frozenset({"662"})},
        )


@pytest.mark.parametrize(
    "name",
    ["南大東（南大東島）", "南大東(南大東島)"],
)
def test_documented_minamidaito_alias(name: str) -> None:
    assert (
        resolve_csv_station_name(
            name,
            {"南大東島": frozenset({"945"})},
        )
        == "945"
    )


def test_minamidaito_alias_cannot_override_reference_identity() -> None:
    with pytest.raises(ValueError, match="Unverified station alias"):
        resolve_csv_station_name(
            "南大東（南大東島）",
            {"南大東島": frozenset({"936"})},
        )
