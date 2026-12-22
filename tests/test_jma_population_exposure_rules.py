"""Verify assignment conservation and availability-aware exposure summaries."""

import pytest
from scripts.research.jma_population_exposure_rules import (
    StationLocation,
    assign_population,
    summarize_population_support,
)


def test_population_conservation_and_order() -> None:
    population = {"53390000": 10, "53390009": 20}
    stations = (
        StationLocation("a", 127215 / 3600, 500422.5 / 3600),
        StationLocation("b", 127215 / 3600, 500827.5 / 3600),
    )
    result = assign_population(population, stations)
    assert result["weights"] == {"a": 10, "b": 20}
    assert result["total_population"] == 30
    assert result["maximum_distance_km"] == pytest.approx(0)
    assert result == assign_population(population, tuple(reversed(stations)))


def test_tie_is_deterministic_but_not_guaranteed() -> None:
    stations = (
        StationLocation("b", 35, 139),
        StationLocation("a", 35, 139),
    )
    result = assign_population({"53390000": 10}, stations)
    assert result["weights"] == {"a": 10, "b": 0}
    assert set(result["population_without_guaranteed_nearest_assignment"].values()) == {10}


@pytest.mark.parametrize("population", [{}, {"53390000": 0}, {"53390000": -1}])
def test_invalid_population(population: dict[str, int]) -> None:
    with pytest.raises(ValueError):
        assign_population(population, [StationLocation("a", 35, 139)])


@pytest.mark.parametrize(
    "stations",
    [
        [],
        [StationLocation("a", 91, 139)],
        [StationLocation("a", float("nan"), 139)],
        [StationLocation("a", 35, 139), StationLocation("a", 36, 140)],
    ],
)
def test_invalid_network(stations: list[StationLocation]) -> None:
    with pytest.raises(ValueError):
        assign_population({"53390000": 10}, stations)


def test_full_support() -> None:
    result = summarize_population_support({"a": 9, "b": 1}, {"a": (30.0,), "b": (20.0,)})
    assert result["weighted_full_population"] == (29.0,)
    assert result["weighted_available"] == (29.0,)
    assert result["unweighted"] == (25.0,)
    assert result["coverage"] == 1


def test_partial_support_is_not_a_full_population_estimate() -> None:
    result = summarize_population_support({"a": 999, "b": 1}, {"b": (20.0,)})
    assert result["weighted_available"] == (20.0,)
    assert result["weighted_full_population"] is None
    assert result["represented_population"] == 1
    assert result["coverage"] == 0.001


def test_zero_support_and_zero_weight_station() -> None:
    result = summarize_population_support({"a": 10, "b": 0}, {"b": (20.0,)})
    assert result["weighted_available"] is None
    assert result["weighted_full_population"] is None
    assert result["unweighted"] == (20.0,)
    assert result["coverage"] == 0
    assert summarize_population_support({"a": 10}, {})["unweighted"] is None


def test_zero_weight_station_does_not_reduce_population_coverage() -> None:
    result = summarize_population_support({"a": 10, "b": 0}, {"a": (30.0,)})
    assert result["weighted_full_population"] == (30.0,)
    assert result["coverage"] == 1


@pytest.mark.parametrize(
    "eligible",
    [
        {"unknown": (20.0,)},
        {"a": (20.0,), "b": (30.0, 40.0)},
        {"a": (float("inf"),)},
    ],
)
def test_invalid_daily_support(eligible: dict[str, tuple[float, ...]]) -> None:
    with pytest.raises(ValueError):
        summarize_population_support({"a": 9, "b": 1}, eligible)


def test_unassigned_population_is_not_redistributed() -> None:
    result = summarize_population_support({"a": 90, "b": 10}, {"b": (22.0, 40.0)})
    assert result["total_population"] == 100
    assert result["represented_population"] == 10
    assert result["weighted_available"] == (22.0, 40.0)
    assert result["weighted_full_population"] is None
