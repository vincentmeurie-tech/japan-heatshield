"""Descriptive joint-station vectors for the retrospective fixture boundary."""

from dataclasses import dataclass
from datetime import datetime, time, timedelta, timezone
from math import isfinite

from japan_heatshield.domain.observations import Weather
from japan_heatshield.domain.source_values import is_valid_count


@dataclass(frozen=True, slots=True)
class JointVector:
    """Means over the same eligible stations, in degrees Celsius and percent."""

    joint_count: int
    temperature_min_c: float | None
    temperature_mean_c: float | None
    temperature_max_c: float | None
    relative_humidity_pct: float | None

    def __post_init__(self) -> None:
        low, mean, high, humidity = (
            self.temperature_min_c,
            self.temperature_mean_c,
            self.temperature_max_c,
            self.relative_humidity_pct,
        )
        if not is_valid_count(self.joint_count):
            raise ValueError("Invalid joint vector count.")
        if self.joint_count == 0:
            if any(value is not None for value in (low, mean, high, humidity)):
                raise ValueError("An empty station sample must have four null means.")
            return
        if low is None or mean is None or high is None or humidity is None:
            raise ValueError("A supported joint vector requires four means.")
        if any(
            type(value) not in (int, float) or not isfinite(value)
            for value in (low, mean, high, humidity)
        ):
            raise ValueError("Joint means must be finite numbers.")
        if not low <= mean <= high or not 0 <= humidity <= 100:
            raise ValueError("Inconsistent temperature or relative humidity.")


@dataclass(frozen=True, slots=True)
class WeatherDetails:
    """Preserve policy-specific vectors and declared availability, not exposure."""

    support: Weather
    primary: JointVector
    sensitivity: JointVector
    available_at: datetime | None
    availability_evidence: str | None

    def __post_init__(self) -> None:
        if (
            self.primary.joint_count != self.support.primary_joint_count
            or self.sensitivity.joint_count != self.support.sensitivity_joint_count
        ):
            raise ValueError("Joint vectors disagree with support counts.")
        if (
            self.primary.joint_count == self.sensitivity.joint_count
            and self.primary != self.sensitivity
        ):
            raise ValueError("Equal nested sample sizes require identical joint means.")
        if (self.available_at is None) != (self.availability_evidence is None):
            raise ValueError("Availability timestamp and evidence must be paired.")
        if self.available_at is not None:
            if (
                self.available_at.utcoffset() is None
                or self.availability_evidence is None
                or not self.availability_evidence.strip()
            ):
                raise ValueError("Availability requires an offset and non-empty evidence.")
            end = datetime.combine(
                self.support.key.period_end_exclusive,
                time.min,
                tzinfo=timezone(timedelta(hours=9)),
            )
            if self.available_at < end:
                raise ValueError("A completed daily summary cannot be available before day end.")
