"""Pure descriptive estimators for the selected JMA station network."""

from collections.abc import Sequence
from dataclasses import dataclass
from itertools import combinations
from math import asin, cos, fsum, isfinite, radians, sin, sqrt
from typing import TypedDict

from scripts.research.jma_observation_rules import FIELD_NAMES
from scripts.research.jma_quality_rules import assess_measurement

EARTH_RADIUS_KM = 6371.0
POLICIES = ("primary", "sensitivity")


@dataclass(frozen=True, slots=True)
class StationVector:
    """One station-day and its four source quality codes."""

    station_id: str
    version_id: str
    values: tuple[float | None, ...]
    codes: tuple[str, ...]


class FieldSummary(TypedDict):
    """Describe an eligible station sample without imputing absent values."""

    count: int
    coverage: float
    mean: float | None
    minimum: float | None
    maximum: float | None
    spread: float | None
    max_leave_one_out_delta: float | None


class PolicySummary(TypedDict):
    """Keep element-specific and common-vector stations distinguishable."""

    joint_count: int
    joint_coverage: float
    fieldwise: dict[str, FieldSummary]
    joint: dict[str, FieldSummary]


def summarize_field(values: Sequence[float], expected: int) -> FieldSummary:
    """Compute descriptive statistics and the exact worst deletion effect."""
    count = len(values)
    if not 0 <= count <= expected or expected <= 0:
        raise ValueError("Invalid eligible or expected station count.")

    if any(not isfinite(value) for value in values):
        raise ValueError("Non-finite measurement.")

    if count == 0:
        return {
            "count": 0,
            "coverage": 0.0,
            "mean": None,
            "minimum": None,
            "maximum": None,
            "spread": None,
            "max_leave_one_out_delta": None,
        }

    mean = fsum(values) / count
    minimum, maximum = min(values), max(values)

    return {
        "count": count,
        "coverage": count / expected,
        "mean": mean,
        "minimum": minimum,
        "maximum": maximum,
        "spread": maximum - minimum,
        "max_leave_one_out_delta": (
            max(mean - minimum, maximum - mean) / (count - 1) if count > 1 else None
        ),
    }


def summarize_network(
    observations: Sequence[StationVector], expected_ids: frozenset[str]
) -> dict[str, PolicySummary]:
    """Evaluate the same fixed network under both established quality policies."""
    identities = [observation.station_id for observation in observations]
    if not expected_ids or len(identities) != len(expected_ids) or set(identities) != expected_ids:
        raise ValueError("Incomplete or duplicated prefectural station-day domain.")

    width = len(FIELD_NAMES)
    fieldwise: dict[str, list[list[float]]] = {
        policy: [[] for _ in FIELD_NAMES] for policy in POLICIES
    }
    joint: dict[str, list[list[float]]] = {policy: [[] for _ in FIELD_NAMES] for policy in POLICIES}

    for observation in observations:
        if len(observation.values) != width or len(observation.codes) != width:
            raise ValueError("Invalid meteorological vector width.")

        assessments = tuple(
            assess_measurement(value, code)
            for value, code in zip(observation.values, observation.codes, strict=True)
        )
        eligibility = {
            "primary": tuple(a.primary_eligible for a in assessments),
            "sensitivity": tuple(a.sensitivity_eligible for a in assessments),
        }

        for policy, flags in eligibility.items():
            complete = all(flags)
            for index, (value, eligible) in enumerate(zip(observation.values, flags, strict=True)):
                if eligible:
                    if value is None:
                        raise ValueError("Eligible measurement has no value.")
                    fieldwise[policy][index].append(value)
                    if complete:
                        joint[policy][index].append(value)

    return {
        policy: {
            "joint_count": len(joint[policy][0]),
            "joint_coverage": len(joint[policy][0]) / len(expected_ids),
            "fieldwise": {
                field: summarize_field(values, len(expected_ids))
                for field, values in zip(FIELD_NAMES, fieldwise[policy], strict=True)
            },
            "joint": {
                field: summarize_field(values, len(expected_ids))
                for field, values in zip(FIELD_NAMES, joint[policy], strict=True)
            },
        }
        for policy in POLICIES
    }


def network_diameter_km(coordinates: Sequence[tuple[float, float]]) -> float:
    """Maximum spherical distance between contemporaneous station locations."""
    if not coordinates:
        raise ValueError("Cannot characterize an empty network.")
    if any(not (-90 <= lat <= 90 and -180 <= lon <= 180) for lat, lon in coordinates):
        raise ValueError("Invalid geographical coordinates.")

    diameter = 0.0
    for (lat_a, lon_a), (lat_b, lon_b) in combinations(coordinates, 2):
        a, b = radians(lat_a), radians(lat_b)
        h = sin((b - a) / 2) ** 2 + cos(a) * cos(b) * sin(radians(lon_b - lon_a) / 2) ** 2
        distance = 2 * EARTH_RADIUS_KM * asin(sqrt(min(1.0, max(0.0, h))))
        diameter = max(diameter, distance)

    return diameter
