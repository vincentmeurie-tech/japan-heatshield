"""Read verified, explicitly synthetic source fixtures, without source discovery."""

import hashlib
import json
from dataclasses import dataclass
from datetime import date, datetime
from math import isfinite
from pathlib import Path
from typing import NoReturn

from japan_heatshield.domain.observations import ObservationKey, SourceReference, Target, Weather
from japan_heatshield.domain.source_values import is_valid_count
from japan_heatshield.domain.weather_vectors import JointVector, WeatherDetails
from japan_heatshield.scientific.processing.support import SupportPanel, build_support


@dataclass(frozen=True, slots=True)
class FixtureResource:
    path: Path
    source: SourceReference


@dataclass(frozen=True, slots=True)
class FixtureSupport:
    """Retain selected fixture identities even when a source has no records."""

    calendar_source: SourceReference
    target_source: SourceReference
    weather_source: SourceReference
    panel: SupportPanel
    weather_details: tuple[WeatherDetails, ...]


def _verified_bytes(resource: FixtureResource) -> bytes:
    raw = resource.path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != resource.source.sha256:
        raise ValueError(f"SHA-256 mismatch: {resource.source.resource_id}")
    return raw


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON member: {key}")
        result[key] = value
    return result


def _nonfinite(token: str) -> NoReturn:
    raise ValueError(f"Non-standard JSON number: {token}")


def _mapping(value: object, fields: set[str]) -> dict[str, object]:
    if not isinstance(value, dict) or set(value) != fields:
        raise ValueError(f"Expected exact fields: {sorted(fields)}")
    return {key: value[key] for key in fields}


def _records(raw: bytes, kind: str) -> list[object]:
    decoded: object = json.loads(
        raw.decode("utf-8"), object_pairs_hook=_unique_object, parse_constant=_nonfinite
    )
    document = _mapping(decoded, {"schema", "records"})
    if document["schema"] != f"heatshield.fixture.{kind}.v1":
        raise ValueError(f"Unexpected {kind} fixture schema.")
    rows = document["records"]
    if not isinstance(rows, list):
        raise ValueError("Fixture records must be an array.")
    return list(rows)


_KEY = {"prefecture_code", "period_start"}


def _key(row: dict[str, object]) -> ObservationKey:
    code, day = row["prefecture_code"], row["period_start"]
    if not isinstance(code, str) or not isinstance(day, str):
        raise ValueError("Fixture key requires canonical strings.")
    parsed = date.fromisoformat(day)
    if parsed.isoformat() != day:
        raise ValueError("Fixture date must use YYYY-MM-DD.")
    return ObservationKey(code, parsed)


def _count(value: object) -> int:
    if not is_valid_count(value):
        raise ValueError("Expected a non-negative integer.")
    return value


def _number(value: object) -> float | None:
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("Expected a finite number or null.")
    try:
        converted = float(value)
    except OverflowError as error:
        raise ValueError("Number is outside floating-point range.") from error
    if not isfinite(converted):
        raise ValueError("Expected a finite number or null.")
    return converted


def _vector(value: object) -> JointVector:
    row = _mapping(
        value,
        {
            "joint_count",
            "temperature_min_c",
            "temperature_mean_c",
            "temperature_max_c",
            "relative_humidity_pct",
        },
    )
    return JointVector(
        _count(row["joint_count"]),
        _number(row["temperature_min_c"]),
        _number(row["temperature_mean_c"]),
        _number(row["temperature_max_c"]),
        _number(row["relative_humidity_pct"]),
    )


def _weather(value: object, source: SourceReference, index: int) -> WeatherDetails:
    row = _mapping(
        value,
        _KEY
        | {
            "expected_stations",
            "aggregation",
            "units",
            "primary_quality_codes",
            "sensitivity_quality_codes",
            "primary",
            "sensitivity",
            "available_at",
            "availability_evidence",
        },
    )
    if (
        row["aggregation"] != "joint_station_arithmetic_mean"
        or row["units"] != {"temperature": "degC", "relative_humidity": "percent"}
        or row["primary_quality_codes"] != ["8"]
        or row["sensitivity_quality_codes"] != ["5", "8"]
    ):
        raise ValueError("Unsupported fixture aggregation, units or quality policy.")
    primary, sensitivity = _vector(row["primary"]), _vector(row["sensitivity"])
    stamp, evidence = row["available_at"], row["availability_evidence"]
    if stamp is not None and not isinstance(stamp, str):
        raise ValueError("Availability must be a timestamp string or null.")
    if evidence is not None and not isinstance(evidence, str):
        raise ValueError("Availability evidence must be a string or null.")
    return WeatherDetails(
        Weather(
            _key(row),
            _count(row["expected_stations"]),
            primary.joint_count,
            sensitivity.joint_count,
            source,
            f"/records/{index}",
        ),
        primary,
        sensitivity,
        datetime.fromisoformat(stamp) if stamp is not None else None,
        evidence,
    )


def load_support(
    calendar: FixtureResource, targets: FixtureResource, weather: FixtureResource
) -> FixtureSupport:
    """Fingerprint exactly the bytes interpreted, validate, then align on the calendar."""
    if (
        len({calendar.source.resource_id, targets.source.resource_id, weather.source.resource_id})
        != 3
    ):
        raise ValueError("Fixture resource identifiers must be distinct.")
    calendar_bytes, target_bytes, weather_bytes = (
        _verified_bytes(calendar),
        _verified_bytes(targets),
        _verified_bytes(weather),
    )
    keys = [_key(_mapping(row, _KEY)) for row in _records(calendar_bytes, "calendar")]
    expected = frozenset(keys)
    if len(keys) != len(expected):
        raise ValueError("Duplicate calendar key.")
    target_records = []
    for index, value in enumerate(_records(target_bytes, "targets")):
        row = _mapping(value, _KEY | {"count"})
        target_records.append(
            Target.from_source(_key(row), row["count"], targets.source, f"/records/{index}")
        )
    details = [
        _weather(row, weather.source, index)
        for index, row in enumerate(_records(weather_bytes, "weather"))
    ]
    panel = build_support(expected, target_records, [detail.support for detail in details])
    return FixtureSupport(
        calendar.source,
        targets.source,
        weather.source,
        panel,
        tuple(sorted(details, key=lambda detail: detail.support.key)),
    )
