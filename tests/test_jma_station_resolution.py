"""Tests for historical JMA pilot station resolution."""

from dataclasses import replace
from datetime import date

import pytest
from scripts.research.profile_jma_surface_history import (
    SurfaceStationVersion,
)
from scripts.research.resolve_jma_pilot_stations import (
    candidate_name,
    resolve_station_version,
    station_identifier,
    version_identifier,
)


def make_version() -> SurfaceStationVersion:
    """Construct a synthetic historical station configuration."""
    return SurfaceStationVersion(
        source_line=1,
        station_id="662",
        district_code="3",
        amedas_region_code="44",
        station_category="1",
        name_ja="東京",
        name_en="TOKYO",
        administrative_region="東京都",
        latitude="354140",
        longitude="1394560",
        elevation="61",
        observation_frequency="1",
        instrument_code="3",
        instrument_generation="1",
        special_station_code="0",
        start=date(2014, 1, 1),
        end=date(2014, 12, 1),
    )


def make_successive_versions() -> list[SurfaceStationVersion]:
    """Construct two adjacent station configurations."""
    previous = make_version()

    current = replace(
        previous,
        source_line=2,
        start=date(2014, 12, 2),
        end=None,
        latitude="354150",
        longitude="1394500",
        elevation="252",
    )

    return [previous, current]


def test_candidate_name_normalization() -> None:
    assert candidate_name(" 東　京 ") == "東京"
    assert candidate_name("ＴＯＫＹＯ") == "TOKYO"


@pytest.mark.parametrize(
    ("observation_date", "expected_line"),
    [
        (date(2014, 1, 1), 1),
        (date(2014, 12, 1), 1),
        (date(2014, 12, 2), 2),
        (date(2024, 7, 1), 2),
    ],
)
def test_successive_version_resolution(
    observation_date: date,
    expected_line: int,
) -> None:
    versions = make_successive_versions()

    result = resolve_station_version(
        versions,
        "東京",
        "東京",
        observation_date,
    )

    assert result.station_id == "662"
    assert result.source_line == expected_line


def test_resolution_independent_of_record_order() -> None:
    versions = list(reversed(make_successive_versions()))

    result = resolve_station_version(
        versions,
        "東京",
        "東京",
        date(2014, 12, 1),
    )

    assert result.source_line == 1


def test_missing_historical_version() -> None:
    with pytest.raises(ValueError, match="found 0"):
        resolve_station_version(
            make_successive_versions(),
            "東京",
            "東京",
            date(2013, 12, 31),
        )


def test_interrupted_historical_period() -> None:
    previous, current = make_successive_versions()

    previous = replace(
        previous,
        end=date(2014, 11, 30),
    )

    with pytest.raises(ValueError, match="found 0"):
        resolve_station_version(
            [previous, current],
            "東京",
            "東京",
            date(2014, 12, 1),
        )


def test_overlapping_historical_periods() -> None:
    previous, current = make_successive_versions()

    previous = replace(
        previous,
        end=date(2014, 12, 2),
    )

    with pytest.raises(ValueError, match="found 2"):
        resolve_station_version(
            [previous, current],
            "東京",
            "東京",
            date(2014, 12, 2),
        )


def test_overlap_cannot_be_hidden_by_regional_filter() -> None:
    previous, current = make_successive_versions()

    previous = replace(
        previous,
        end=date(2014, 12, 2),
        administrative_region="unexpected",
    )

    with pytest.raises(ValueError, match="found 2"):
        resolve_station_version(
            [previous, current],
            "東京",
            "東京",
            date(2014, 12, 2),
        )


def test_unauthorized_station_correspondence() -> None:
    with pytest.raises(
        ValueError,
        match="Unauthorized station correspondence",
    ):
        resolve_station_version(
            make_successive_versions(),
            "大阪",
            "東京",
            date(2014, 12, 2),
        )


def test_missing_identity_candidate() -> None:
    with pytest.raises(
        ValueError,
        match="Unexpected station identity candidates",
    ):
        resolve_station_version(
            [],
            "東京",
            "東京",
            date(2014, 12, 2),
        )


def test_station_name_collision() -> None:
    original = make_version()

    conflicting = replace(
        original,
        source_line=3,
        station_id="999",
        name_ja=" 東　京 ",
    )

    with pytest.raises(
        ValueError,
        match="Unexpected station identity candidates",
    ):
        resolve_station_version(
            [original, conflicting],
            "東京",
            "東京",
            date(2014, 7, 1),
        )


def test_unexpected_historical_station_name() -> None:
    previous, current = make_successive_versions()

    current = replace(
        current,
        name_ja="different",
    )

    with pytest.raises(
        ValueError,
        match="Unexpected historical station name",
    ):
        resolve_station_version(
            [previous, current],
            "東京",
            "東京",
            date(2014, 12, 2),
        )


def test_unexpected_historical_region() -> None:
    version = replace(
        make_version(),
        administrative_region="unknown",
    )

    with pytest.raises(
        ValueError,
        match="Unexpected historical regional label",
    ):
        resolve_station_version(
            [version],
            "東京",
            "東京",
            date(2014, 7, 1),
        )


@pytest.mark.parametrize(
    "historical_region",
    ["石狩支庁", "石狩振興"],
)
def test_authorized_sapporo_regional_labels(
    historical_region: str,
) -> None:
    version = replace(
        make_version(),
        station_id="412",
        name_ja="札幌",
        name_en="SAPPORO",
        administrative_region=historical_region,
    )

    result = resolve_station_version(
        [version],
        "石狩",
        "札幌",
        date(2014, 7, 1),
    )

    assert result.station_id == "412"
    assert result.administrative_region == historical_region


def test_station_identity_preserved_across_versions() -> None:
    previous, current = make_successive_versions()

    assert station_identifier(previous) == "JMA:SURFACE:662"
    assert station_identifier(previous) == station_identifier(current)


def test_station_version_identifiers_are_distinct() -> None:
    previous, current = make_successive_versions()
    fingerprint = "a" * 64

    assert version_identifier(previous, fingerprint) != version_identifier(current, fingerprint)


def test_version_identifier_is_deterministic() -> None:
    version = make_version()
    fingerprint = "a" * 64

    expected = f"JMA:SURFACE:662:{fingerprint}:1"

    assert version_identifier(version, fingerprint) == expected
    assert version_identifier(version, fingerprint) == expected


def test_version_identity_depends_on_reference_resource() -> None:
    version = make_version()

    assert version_identifier(version, "a" * 64) != version_identifier(version, "b" * 64)
