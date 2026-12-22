"""Verify temporal and geographical reference coverage invariants."""

from datetime import date

import pytest
from scripts.research.profile_jma_prefecture_coverage import (
    STUDY_END,
    STUDY_START,
    fdma_collection_dates,
    profile_coverage,
    study_dates,
    summarize_coverage,
)
from scripts.research.profile_jma_surface_history import SurfaceStationVersion

DAY_1 = date(2024, 7, 1)
DAY_2 = date(2024, 7, 2)
DAY_3 = date(2024, 7, 3)

PREFECTURES = {
    "北海道": 1,
    "東京都": 13,
}

COLLECTION = frozenset({DAY_1, DAY_3})


def make_version(
    source_line: int,
    station_id: str,
    region: str,
    start: date,
    end: date | None,
) -> SurfaceStationVersion:
    """Construct a synthetic historical station configuration."""

    return SurfaceStationVersion(
        source_line=source_line,
        station_id=station_id,
        district_code="1",
        amedas_region_code="11",
        station_category="1",
        name_ja="Synthetic station",
        name_en="Synthetic station",
        administrative_region=region,
        latitude="430360",
        longitude="1411970",
        elevation="172",
        observation_frequency="1",
        instrument_code="3",
        instrument_generation="1",
        special_station_code="",
        start=start,
        end=end,
    )


def test_contiguous_calendar() -> None:
    assert study_dates(DAY_1, DAY_3) == (
        DAY_1,
        DAY_2,
        DAY_3,
    )


def test_single_day_calendar() -> None:
    assert study_dates(DAY_1, DAY_1) == (DAY_1,)


def test_reversed_calendar() -> None:
    with pytest.raises(ValueError):
        study_dates(DAY_3, DAY_1)


def test_historical_fdma_calendar() -> None:
    dates = study_dates(STUDY_START, STUDY_END)
    collection = fdma_collection_dates(dates)

    assert len(dates) == 6926
    assert len(collection) == 2599
    assert len(collection) * 47 == 122153


def test_empty_coverage_summary() -> None:
    with pytest.raises(ValueError):
        summarize_coverage([], {})


def test_uncovered_period() -> None:
    result = summarize_coverage([0, 0, 0], {})

    assert result["covered_days"] == 0
    assert result["uncovered_days"] == 3
    assert result["coverage_fraction"] == 0
    assert result["stable_station_ids"] == []


def test_inconsistent_station_day_totals() -> None:
    with pytest.raises(ValueError):
        summarize_coverage([1, 1, 1], {"412": 2})


def test_invalid_station_day_multiplicity() -> None:
    with pytest.raises(ValueError):
        summarize_coverage([2, 1, 1], {"412": 4})


def test_negative_daily_station_count() -> None:
    with pytest.raises(ValueError):
        summarize_coverage([-1, 1], {})


def test_historical_coverage_and_stability() -> None:
    versions = [
        make_version(1, "412", "石狩振興", DAY_1, DAY_1),
        make_version(2, "412", "石狩振興", DAY_2, None),
        make_version(3, "413", "空知総合", DAY_1, DAY_1),
        make_version(4, "413", "空知総合", DAY_3, DAY_3),
        make_version(5, "662", "東京都", DAY_2, DAY_2),
        make_version(6, "532", "南極", DAY_1, DAY_3),
        make_version(7, "999", "", DAY_2, DAY_2),
    ]

    result = profile_coverage(
        versions,
        PREFECTURES,
        DAY_1,
        DAY_3,
        COLLECTION,
    )

    hokkaido = result["prefectures"]["01"]

    assert hokkaido["calendar"]["minimum_stations"] == 1
    assert hokkaido["calendar"]["maximum_stations"] == 2
    assert hokkaido["calendar"]["coverage_fraction"] == 1
    assert hokkaido["calendar"]["station_days"] == 5
    assert hokkaido["calendar"]["stable_station_ids"] == ["412"]

    assert hokkaido["fdma_collection"]["station_days"] == 4
    assert hokkaido["fdma_collection"]["stable_station_ids"] == [
        "412",
        "413",
    ]

    tokyo = result["prefectures"]["13"]

    assert tokyo["calendar"]["covered_days"] == 1
    assert tokyo["fdma_collection"]["covered_days"] == 0

    assert [day["outside_domain"] for day in result["daily"]] == [1, 1, 1]

    assert [day["unresolved"] for day in result["daily"]] == [0, 1, 0]

    assert [day["active_identifiers"] for day in result["daily"]] == [
        3,
        4,
        3,
    ]


def test_overlapping_versions_are_rejected() -> None:
    versions = [
        make_version(1, "412", "石狩振興", DAY_1, DAY_2),
        make_version(2, "412", "石狩振興", DAY_2, DAY_3),
    ]

    with pytest.raises(ValueError, match="Ambiguous"):
        profile_coverage(
            versions,
            PREFECTURES,
            DAY_1,
            DAY_3,
            COLLECTION,
        )


def test_interrupted_station_history() -> None:
    versions = [
        make_version(1, "412", "石狩振興", DAY_1, DAY_1),
        make_version(2, "412", "石狩振興", DAY_3, DAY_3),
    ]

    result = profile_coverage(
        versions,
        PREFECTURES,
        DAY_1,
        DAY_3,
        COLLECTION,
    )

    hokkaido = result["prefectures"]["01"]["calendar"]

    assert hokkaido["covered_days"] == 2
    assert hokkaido["uncovered_days"] == 1
    assert hokkaido["stable_station_ids"] == []


def test_study_period_clipping() -> None:
    versions = [
        make_version(
            1,
            "412",
            "石狩振興",
            date(2020, 1, 1),
            None,
        ),
    ]

    result = profile_coverage(
        versions,
        PREFECTURES,
        DAY_1,
        DAY_3,
        COLLECTION,
    )

    assignment = result["assignments"][0]

    assert assignment["first_study_date"] == DAY_1.isoformat()
    assert assignment["last_study_date"] == DAY_3.isoformat()

    assert result["prefectures"]["01"]["calendar"]["station_days"] == 3


def test_geographical_membership_is_version_specific() -> None:
    versions = [
        make_version(1, "412", "石狩振興", DAY_1, DAY_1),
        make_version(2, "412", "東京都", DAY_2, DAY_3),
    ]

    result = profile_coverage(
        versions,
        PREFECTURES,
        DAY_1,
        DAY_3,
        COLLECTION,
    )

    assert result["prefectures"]["01"]["calendar"]["stable_station_ids"] == []
    assert result["prefectures"]["13"]["calendar"]["stable_station_ids"] == []


def test_record_order_does_not_change_coverage() -> None:
    versions = [
        make_version(1, "412", "石狩振興", DAY_1, DAY_1),
        make_version(2, "412", "石狩振興", DAY_2, DAY_3),
        make_version(3, "662", "東京都", DAY_1, None),
    ]

    original = profile_coverage(
        versions,
        PREFECTURES,
        DAY_1,
        DAY_3,
        COLLECTION,
    )

    reversed_order = profile_coverage(
        list(reversed(versions)),
        PREFECTURES,
        DAY_1,
        DAY_3,
        COLLECTION,
    )

    assert original == reversed_order


@pytest.mark.parametrize(
    "collection",
    [
        frozenset(),
        frozenset({date(2023, 7, 1)}),
    ],
)
def test_invalid_collection_calendar(
    collection: frozenset[date],
) -> None:
    with pytest.raises(ValueError):
        profile_coverage(
            [],
            PREFECTURES,
            DAY_1,
            DAY_3,
            collection,
        )


def test_version_identity_depends_on_reference_resource() -> None:
    versions = [
        make_version(1, "412", "石狩振興", DAY_1, None),
    ]

    fingerprint = "a" * 64

    result = profile_coverage(
        versions,
        PREFECTURES,
        DAY_1,
        DAY_3,
        COLLECTION,
        reference_sha256=fingerprint,
    )

    assert result["assignments"][0]["station_version_id"] == (f"JMA:SURFACE:412:{fingerprint}:1")
