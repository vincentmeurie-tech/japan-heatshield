"""Pure historical station association and continuity comparison rules."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from typing import TypedDict

from scripts.research.jma_geographical_rules import MappingStatus, classify_region
from scripts.research.jma_observation_rules import FIELD_NAMES
from scripts.research.map_jma_pilot_prefectures import canonical_prefecture_code
from scripts.research.profile_jma_surface_discontinuities import (
    ELEMENTS,
    KNOWN_CONTINUITY_CODES,
    SurfaceDiscontinuity,
)
from scripts.research.profile_jma_surface_history import SurfaceStationVersion

CONTINUITY_ELEMENT_BY_FIELD = {
    "temperature_mean_c": "5",
    "temperature_max_c": "6",
    "temperature_min_c": "7",
    "relative_humidity_pct": "20",
}


@dataclass(frozen=True, slots=True)
class StationDayState:
    """Retain the information required to compare successive observations."""

    source_station_id: str
    observation_date: date
    version_id: str
    homogeneity: tuple[str, ...]


class Transition(TypedDict):
    """Describe observed differences without assigning their causes."""

    source_station_id: str
    previous_date: str
    current_date: str
    separation_days: int
    relation: str
    previous_version_id: str
    current_version_id: str
    version_changed: bool
    homogeneity_changes: dict[str, dict[str, str]]
    unevaluated_fields: list[str]


def resolve_version(
    versions: Sequence[SurfaceStationVersion],
    source_station_id: str,
    observed_date: date,
) -> SurfaceStationVersion:
    """Require one applicable version under the candidate inclusive interpretation."""
    candidates = [
        version
        for version in versions
        if version.station_id == source_station_id and version.active_on(observed_date)
    ]

    if len(candidates) != 1:
        raise ValueError(
            f"{source_station_id}, {observed_date}: "
            f"expected one historical version, found {len(candidates)}."
        )

    return candidates[0]


def resolve_prefecture(
    version: SurfaceStationVersion,
    prefectures_by_name: Mapping[str, int],
    planned_code: str,
) -> str:
    """Validate historical geography against the acquisition plan."""
    status, code = classify_region(
        version.administrative_region,
        prefectures_by_name,
    )

    if status != MappingStatus.MAPPED or code is None:
        raise ValueError(
            f"{version.station_id}, reference line {version.source_line}: {status.value}."
        )

    canonical = canonical_prefecture_code(code)

    if canonical != planned_code:
        raise ValueError(
            f"{version.station_id}, reference line {version.source_line}: "
            f"historical prefecture {canonical} differs from planned {planned_code}."
        )

    return canonical


def attach_reference(
    record: Mapping[str, object],
    reference: Mapping[str, object],
) -> dict[str, object]:
    """Add the resolved identity without overwriting existing observation fields."""
    if record["source_station_id"] != reference["source_station_id"]:
        raise ValueError("Observation and reference station identities differ.")

    if record["planned_prefecture_code"] != reference["prefecture_code"]:
        raise ValueError("Observation and reference prefecture identities differ.")

    additions = {
        field: reference[field] for field in ("station_id", "station_version_id", "prefecture_code")
    }

    if any(not isinstance(value, str) or not value for value in additions.values()):
        raise ValueError("Invalid resolved reference identifiers.")

    if any(field in record for field in additions):
        raise ValueError("Observation already contains a resolved reference.")

    return {**record, **additions}


def compare_station_days(
    previous: StationDayState,
    current: StationDayState,
) -> Transition:
    """Compare element identifiers within one verified station resource."""
    if previous.source_station_id != current.source_station_id:
        raise ValueError("Cannot compare different station identities.")

    separation = (current.observation_date - previous.observation_date).days

    if separation <= 0:
        raise ValueError("Station observations are not strictly ordered.")

    changes: dict[str, dict[str, str]] = {}
    unevaluated: list[str] = []

    for field, before, after in zip(
        FIELD_NAMES,
        previous.homogeneity,
        current.homogeneity,
        strict=True,
    ):
        if not before or not after:
            unevaluated.append(field)
        elif before != after:
            changes[field] = {"from": before, "to": after}

    return {
        "source_station_id": current.source_station_id,
        "previous_date": previous.observation_date.isoformat(),
        "current_date": current.observation_date.isoformat(),
        "separation_days": separation,
        "relation": "ADJACENT" if separation == 1 else "ACQUISITION_GAP",
        "previous_version_id": previous.version_id,
        "current_version_id": current.version_id,
        "version_changed": previous.version_id != current.version_id,
        "homogeneity_changes": changes,
        "unevaluated_fields": unevaluated,
    }


def documented_element_codes(event: SurfaceDiscontinuity) -> dict[str, str]:
    """Retain the four relevant source codes without assigning new meanings."""
    by_element = dict(zip(ELEMENTS, event.element_codes, strict=True))

    result = {field: by_element[element] for field, element in CONTINUITY_ELEMENT_BY_FIELD.items()}

    if any(code not in KNOWN_CONTINUITY_CODES for code in result.values()):
        raise ValueError(f"Unknown continuity code at source line {event.source_line}.")

    return result


def events_in_window(
    events: Sequence[SurfaceDiscontinuity],
    previous_date: date,
    current_date: date,
) -> tuple[SurfaceDiscontinuity, ...]:
    """Find documented dates in (previous_date, current_date]."""
    if previous_date >= current_date:
        raise ValueError("Invalid event comparison window.")

    return tuple(event for event in events if previous_date < event.event_date <= current_date)
