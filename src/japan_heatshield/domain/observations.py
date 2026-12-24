"""Daily identity and evidence references for the retrospective support intermediate."""

from dataclasses import dataclass
from datetime import date, timedelta
from re import fullmatch
from typing import Self

from japan_heatshield.domain.source_values import (
    is_valid_count,
    normalize_observation_date,
    normalize_prefecture_code,
)


@dataclass(frozen=True, order=True, slots=True)
class ObservationKey:
    """One Japanese prefecture and one JST calendar day, within a selected version."""

    prefecture_code: str
    period_start: date

    def __post_init__(self) -> None:
        if (
            not fullmatch(r"[0-9]{2}", self.prefecture_code)
            or not 1 <= int(self.prefecture_code) <= 47
        ):
            raise ValueError(f"Invalid canonical prefecture code: {self.prefecture_code!r}")
        if type(self.period_start) is not date or self.period_start == date.max:
            raise ValueError(
                "A daily observation requires a date with a representable exclusive end."
            )

    @classmethod
    def from_source(cls, code: object, day: object) -> Self:
        """Use the audited geographical and calendar scalar interpretations."""
        return cls(f"{normalize_prefecture_code(code):02d}", normalize_observation_date(day))

    @property
    def period_end_exclusive(self) -> date:
        return self.period_start + timedelta(days=1)


@dataclass(frozen=True, slots=True)
class SourceReference:
    """Identify a resource and its selected version; byte verification belongs to an adapter."""

    resource_id: str
    version_id: str
    sha256: str

    def __post_init__(self) -> None:
        if not self.resource_id.strip() or not self.version_id.strip():
            raise ValueError("Source resource and version identifiers are required.")
        if not fullmatch(r"[0-9a-f]{64}", self.sha256):
            raise ValueError("Source SHA-256 must contain 64 lowercase hexadecimal digits.")


@dataclass(frozen=True, slots=True)
class Target:
    """Reported count or explicitly absent total; no reconstruction is performed here."""

    key: ObservationKey
    count: int | None
    source: SourceReference
    source_record_reference: str

    def __post_init__(self) -> None:
        if self.count is not None and not is_valid_count(self.count):
            raise ValueError("Reported transport count must be a non-negative integer or null.")
        if not self.source_record_reference.strip():
            raise ValueError("Target source record reference is required.")

    @classmethod
    def from_source(
        cls, key: ObservationKey, count: object, source: SourceReference, reference: str
    ) -> Self:
        if count is not None and not is_valid_count(count):
            raise ValueError("Reported transport count must be a non-negative integer or null.")
        return cls(key, count, source, reference)


@dataclass(frozen=True, slots=True)
class Weather:
    """Joint station support counts, not station observations or exposure measurements."""

    key: ObservationKey
    expected_stations: int
    primary_joint_count: int
    sensitivity_joint_count: int
    source: SourceReference
    source_record_reference: str

    def __post_init__(self) -> None:
        counts = (self.expected_stations, self.primary_joint_count, self.sensitivity_joint_count)
        if (
            not all(is_valid_count(count) for count in counts)
            or self.expected_stations == 0
            or not self.primary_joint_count
            <= self.sensitivity_joint_count
            <= self.expected_stations
        ):
            raise ValueError("Inconsistent joint station support counts.")
        if not self.source_record_reference.strip():
            raise ValueError("Weather source record reference is required.")
