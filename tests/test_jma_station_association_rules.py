"""Verify historical station association and continuity comparison rules."""

from dataclasses import replace
from datetime import date

import pytest
from scripts.research.jma_observation_rules import FIELD_NAMES
from scripts.research.jma_station_association_rules import (
    StationDayState,
    attach_reference,
    compare_station_days,
    documented_element_codes,
    events_in_window,
    resolve_prefecture,
    resolve_version,
)
from scripts.research.profile_jma_surface_discontinuities import ELEMENTS, SurfaceDiscontinuity
from scripts.research.profile_jma_surface_history import SurfaceStationVersion

VERSION = SurfaceStationVersion(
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
    end=date(2008, 7, 1),
)


def test_inclusive_version_boundary() -> None:
    following = replace(VERSION, source_line=2, start=date(2008, 7, 2), end=None)

    assert resolve_version([VERSION, following], "412", date(2008, 7, 1)) == VERSION
    assert resolve_version([VERSION, following], "412", date(2008, 7, 2)) == following


def test_missing_version_is_rejected() -> None:
    with pytest.raises(ValueError, match="found 0"):
        resolve_version([VERSION], "412", date(2008, 7, 2))


def test_overlapping_versions_are_rejected() -> None:
    following = replace(VERSION, source_line=2, start=date(2008, 7, 1), end=None)

    with pytest.raises(ValueError, match="found 2"):
        resolve_version([VERSION, following], "412", date(2008, 7, 1))


def test_other_station_is_not_a_candidate() -> None:
    with pytest.raises(ValueError, match="found 0"):
        resolve_version([VERSION], "662", date(2008, 7, 1))


def test_hokkaido_correspondence() -> None:
    assert resolve_prefecture(VERSION, {"北海道": 1}, "01") == "01"


@pytest.mark.parametrize("region", ["南極", "不明"])
def test_unresolved_or_outside_geography(region: str) -> None:
    with pytest.raises(ValueError):
        resolve_prefecture(replace(VERSION, administrative_region=region), {"北海道": 1}, "01")


def test_geographical_contradiction() -> None:
    with pytest.raises(ValueError, match="differs from planned"):
        resolve_prefecture(VERSION, {"北海道": 1}, "13")


def test_attachment_preserves_observation() -> None:
    record = {
        "source_station_id": "412",
        "planned_prefecture_code": "01",
        "temperature_mean_c": 0.0,
        "available_at": None,
        "quality_flags": {"temperature_mean_c": {"source_quality_code": "8"}},
    }
    reference = {
        "source_station_id": "412",
        "station_id": "JMA:SURFACE:412",
        "station_version_id": "version-1",
        "prefecture_code": "01",
    }

    result = attach_reference(record, reference)

    assert all(result[field] == value for field, value in record.items())
    assert result["station_version_id"] == "version-1"
    assert result["prefecture_code"] == "01"
    assert "station_id" not in record

    with pytest.raises(ValueError, match="already contains"):
        attach_reference(result, reference)


@pytest.mark.parametrize(
    ("day", "relation", "separation"),
    [
        (date(2008, 10, 1), "ADJACENT", 1),
        (date(2009, 4, 1), "ACQUISITION_GAP", 183),
    ],
)
def test_transition_types(day: date, relation: str, separation: int) -> None:
    before = StationDayState("412", date(2008, 9, 30), "v1", ("1", "2", "3", "4"))
    after = StationDayState("412", day, "v2", ("1", "3", "3", "4"))

    result = compare_station_days(before, after)

    assert result["relation"] == relation
    assert result["separation_days"] == separation
    assert result["version_changed"]
    assert result["homogeneity_changes"] == {"temperature_max_c": {"from": "2", "to": "3"}}


def test_missing_homogeneity_is_not_a_change() -> None:
    before = StationDayState("412", date(2008, 7, 1), "v1", ("1", "", "2", "2"))
    after = StationDayState("412", date(2008, 7, 2), "v1", ("1", "2", "2", ""))

    result = compare_station_days(before, after)

    assert not result["version_changed"]
    assert result["homogeneity_changes"] == {}
    assert result["unevaluated_fields"] == ["temperature_max_c", "relative_humidity_pct"]


def test_version_and_homogeneity_are_independent() -> None:
    before = StationDayState("412", date(2008, 7, 1), "v1", ("1", "1", "1", "1"))
    after = StationDayState("412", date(2008, 7, 2), "v2", before.homogeneity)

    assert compare_station_days(before, after)["version_changed"]
    assert not compare_station_days(before, after)["homogeneity_changes"]

    unchanged_version = replace(after, version_id="v1", homogeneity=("2", "1", "1", "1"))
    result = compare_station_days(before, unchanged_version)
    assert not result["version_changed"]
    assert result["homogeneity_changes"] == {"temperature_mean_c": {"from": "1", "to": "2"}}


def test_repeated_or_cross_station_comparison_rejected() -> None:
    before = StationDayState("412", date(2008, 7, 1), "v1", ("1",) * len(FIELD_NAMES))

    with pytest.raises(ValueError, match="strictly ordered"):
        compare_station_days(before, before)

    with pytest.raises(ValueError, match="different station"):
        compare_station_days(before, replace(before, source_station_id="662"))


def test_documented_event_window_and_element_mapping() -> None:
    element_codes = tuple("2" if element == "6" else "0" for element in ELEMENTS)

    before = SurfaceDiscontinuity(1, "47412", date(2008, 9, 30), "01", element_codes, "before")
    within = replace(before, source_line=2, event_date=date(2008, 11, 1))
    boundary = replace(before, source_line=3, event_date=date(2009, 4, 1))
    after = replace(before, source_line=4, event_date=date(2009, 4, 2))

    assert events_in_window(
        [before, within, boundary, after],
        date(2008, 9, 30),
        date(2009, 4, 1),
    ) == (within, boundary)

    assert documented_element_codes(within) == {
        "temperature_mean_c": "0",
        "temperature_max_c": "2",
        "temperature_min_c": "0",
        "relative_humidity_pct": "0",
    }


def test_unknown_selected_continuity_code() -> None:
    event = SurfaceDiscontinuity(
        10,
        "47412",
        date(2008, 7, 1),
        "01",
        tuple("X" if element == "6" else "0" for element in ELEMENTS),
        "Unknown code",
    )

    with pytest.raises(ValueError, match="Unknown continuity code"):
        documented_element_codes(event)
