"""Experimental population weighting and explicit meteorological support."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from math import asin, cos, fsum, isfinite, radians, sin, sqrt
from typing import TypedDict

from scripts.research.estat_mesh_rules import decode_mesh_bounds
from scripts.research.jma_prefecture_indicator_rules import EARTH_RADIUS_KM

DISPLACEMENTS_KM = (0.0, 0.1, 0.5, 1.0)
MESH_RADIUS_BOUND_KM = EARTH_RADIUS_KM * radians((15 + 22.5) / 3600)


@dataclass(frozen=True, slots=True)
class StationLocation:
    """One historical station configuration."""

    version_id: str
    latitude: float
    longitude: float


class Assignment(TypedDict):
    """Population weights and spatial sensitivity diagnostics."""

    weights: dict[str, int]
    total_population: int
    weighted_mean_distance_km: float
    maximum_distance_km: float
    population_without_guaranteed_nearest_assignment: dict[str, int]


class DailySupport(TypedDict):
    """Keep conditional estimates distinct from full population estimates."""

    represented_population: int
    total_population: int
    coverage: float
    unweighted: tuple[float, ...] | None
    weighted_available: tuple[float, ...] | None
    weighted_full_population: tuple[float, ...] | None


def _distance_km(lat_a: float, lon_a: float, lat_b: float, lon_b: float) -> float:
    a, b = radians(lat_a), radians(lat_b)
    h = sin((b - a) / 2) ** 2 + cos(a) * cos(b) * sin(radians(lon_b - lon_a) / 2) ** 2
    return 2 * EARTH_RADIUS_KM * asin(sqrt(min(1.0, max(0.0, h))))


def assign_population(
    populations: Mapping[str, int], stations: Sequence[StationLocation]
) -> Assignment:
    """Assign disclosed mesh totals to nearest historical station locations."""
    if not stations or len({station.version_id for station in stations}) != len(stations):
        raise ValueError("Expected a non-empty network with unique station versions.")
    if any(
        not station.version_id
        or not -90 <= station.latitude <= 90
        or not -180 <= station.longitude <= 180
        for station in stations
    ):
        raise ValueError("Invalid station location.")
    if any(type(value) is not int or value < 0 for value in populations.values()):
        raise ValueError("Invalid mesh population.")
    total = sum(populations.values())
    if total <= 0:
        raise ValueError("Expected positive population support.")

    weights = dict.fromkeys(sorted(station.version_id for station in stations), 0)
    ambiguous = dict.fromkeys(map(str, DISPLACEMENTS_KM), 0)
    weighted_distances = []
    maximum = 0.0
    for code, population in sorted(populations.items()):
        south, west, north, east = decode_mesh_bounds(code)
        latitude, longitude = (south + north) / 7200, (west + east) / 7200
        distances = sorted(
            (
                _distance_km(latitude, longitude, station.latitude, station.longitude),
                station.version_id,
            )
            for station in stations
        )
        distance, nearest = distances[0]
        weights[nearest] += population
        weighted_distances.append(population * distance)
        maximum = max(maximum, distance)

        if len(distances) > 1:
            gap = distances[1][0] - distance
            for displacement in DISPLACEMENTS_KM:
                if gap <= 2 * (MESH_RADIUS_BOUND_KM + displacement):
                    ambiguous[str(displacement)] += population

    return {
        "weights": weights,
        "total_population": total,
        "weighted_mean_distance_km": fsum(weighted_distances) / total,
        "maximum_distance_km": maximum,
        "population_without_guaranteed_nearest_assignment": ambiguous,
    }


def summarize_population_support(
    weights: Mapping[str, int], eligible: Mapping[str, tuple[float, ...]]
) -> DailySupport:
    """Summarize a fixed assignment without reallocating missing support."""
    if any(type(weight) is not int or weight < 0 for weight in weights.values()):
        raise ValueError("Invalid population weights.")
    total = sum(weights.values())
    if total <= 0 or not eligible.keys() <= weights.keys():
        raise ValueError("Invalid population or unrecognised station support.")
    widths = {len(vector) for vector in eligible.values()}
    if (
        len(widths) > 1
        or 0 in widths
        or any(not isfinite(value) for vector in eligible.values() for value in vector)
    ):
        raise ValueError("Invalid eligible measurement vector.")

    ids = sorted(eligible)
    represented = sum(weights[code] for code in ids)
    width = next(iter(widths), 0)
    unweighted = (
        tuple(fsum(eligible[code][i] for code in ids) / len(ids) for i in range(width))
        if ids
        else None
    )
    weighted = (
        tuple(
            fsum(weights[code] * eligible[code][i] for code in ids) / represented
            for i in range(width)
        )
        if represented
        else None
    )
    return {
        "represented_population": represented,
        "total_population": total,
        "coverage": represented / total,
        "unweighted": unweighted,
        "weighted_available": weighted,
        "weighted_full_population": weighted if represented == total else None,
    }
