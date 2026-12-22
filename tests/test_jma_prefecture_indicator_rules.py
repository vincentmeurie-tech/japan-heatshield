"""Verify the descriptive estimators and their domains."""

from math import pi

import pytest
from scripts.research.jma_observation_rules import FIELD_NAMES
from scripts.research.jma_prefecture_indicator_rules import (
    EARTH_RADIUS_KM,
    StationVector,
    network_diameter_km,
    summarize_field,
    summarize_network,
)


def test_empty_and_singleton() -> None:
    empty = summarize_field([], 2)
    assert empty["coverage"] == 0
    assert empty["mean"] is None
    single = summarize_field([0.0], 2)
    assert single["mean"] == 0
    assert single["spread"] == 0
    assert single["coverage"] == 0.5
    assert single["max_leave_one_out_delta"] is None


def test_exact_leave_one_out() -> None:
    values = (10.0, 13.0, 28.0)
    result = summarize_field(values, 3)
    assert result["mean"] == 17
    assert result["spread"] == 18
    assert result["max_leave_one_out_delta"] == 5.5


@pytest.mark.parametrize("values,expected", [([1.0], 0), ([1.0, 2.0], 1), ([float("nan")], 1)])
def test_invalid_field(values: list[float], expected: int) -> None:
    with pytest.raises(ValueError):
        summarize_field(values, expected)


def test_individual_and_joint_support() -> None:
    a = StationVector("a", "a1", (20.0, 25.0, 15.0, 70.0), ("8",) * 4)
    b = StationVector("b", "b1", (30.0, 35.0, 25.0, None), ("8", "5", "8", "1"))
    result = summarize_network([a, b], frozenset({"a", "b"}))
    mean, maximum, _, humidity = FIELD_NAMES
    assert result["primary"]["fieldwise"][mean]["mean"] == 25
    assert result["primary"]["fieldwise"][maximum]["mean"] == 25
    assert result["sensitivity"]["fieldwise"][maximum]["mean"] == 30
    assert result["sensitivity"]["fieldwise"][humidity]["coverage"] == 0.5
    for policy in result.values():
        assert policy["joint_count"] == 1
        assert policy["joint"][mean]["mean"] == 20


def test_quasi_normal_complete_vector() -> None:
    record = StationVector("a", "a1", (20.0, 25.0, 15.0, 70.0), ("5",) * 4)
    result = summarize_network([record], frozenset({"a"}))
    assert result["primary"]["joint_count"] == 0
    assert result["sensitivity"]["joint_count"] == 1


def test_duplicate_and_missing_station_rejected() -> None:
    record = StationVector("a", "a1", (20.0, 25.0, 15.0, 70.0), ("8",) * 4)
    with pytest.raises(ValueError, match="domain"):
        summarize_network([record, record], frozenset({"a", "b"}))
    with pytest.raises(ValueError, match="domain"):
        summarize_network([record], frozenset({"a", "b"}))


def test_invalid_vector_rejected() -> None:
    record = StationVector("a", "a1", (20.0,), ("8",))
    with pytest.raises(ValueError, match="width"):
        summarize_network([record], frozenset({"a"}))


def test_spherical_diameter() -> None:
    assert network_diameter_km([(0, 0)]) == 0
    assert network_diameter_km([(0, 0), (0, 90)]) == pytest.approx(EARTH_RADIUS_KM * pi / 2)
    assert network_diameter_km([(0, 179), (0, -179)]) == pytest.approx(EARTH_RADIUS_KM * pi / 90)


@pytest.mark.parametrize("coordinates", [[], [(91.0, 0.0)], [(0.0, float("nan"))]])
def test_invalid_coordinates(coordinates: list[tuple[float, float]]) -> None:
    with pytest.raises(ValueError):
        network_diameter_km(coordinates)
