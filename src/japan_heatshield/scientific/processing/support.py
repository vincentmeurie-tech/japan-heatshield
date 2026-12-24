"""Intersect reported outcomes and joint meteorological support without imputing values."""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Literal

from japan_heatshield.domain.observations import ObservationKey, SourceReference, Target, Weather


@dataclass(frozen=True, slots=True)
class SupportRow:
    """Retain both source records, including missing totals and absent keys."""

    key: ObservationKey
    target: Target | None
    weather: Weather | None

    @property
    def target_status(self) -> Literal["OBSERVED", "MISSING"]:
        return (
            "OBSERVED" if self.target is not None and self.target.count is not None else "MISSING"
        )


@dataclass(frozen=True, slots=True)
class PolicyReport:
    weather_supported: int
    joint_target_weather: int
    target_weather_excluded: int
    transports_excluded_by_weather: int
    zero_targets_excluded_by_weather: int


@dataclass(frozen=True, slots=True)
class SupportReport:
    expected: int
    reported_targets: int
    reported_transports: int
    primary: PolicyReport
    sensitivity: PolicyReport

    @property
    def missing_or_inadmissible_targets(self) -> int:
        return self.expected - self.reported_targets


@dataclass(frozen=True, slots=True)
class SupportPanel:
    """An intermediate on the supplied calendar, not a DC-009 analytical dataset."""

    rows: tuple[SupportRow, ...]
    report: SupportReport

    def lookup(self, key: ObservationKey) -> SupportRow | None:
        """An absent key is outside this panel, not evidence of non-collection nationally."""
        return next((row for row in self.rows if row.key == key), None)


def _index[T: (Target, Weather)](
    expected: frozenset[ObservationKey], records: Sequence[T], label: str
) -> dict[ObservationKey, T]:
    indexed: dict[ObservationKey, T] = {}
    versions: set[str] = set()
    resources: dict[str, SourceReference] = {}
    for record in records:
        if record.key not in expected:
            raise ValueError(
                f"{label.capitalize()} key outside supplied collection domain: {record.key}"
            )
        if record.key in indexed:
            raise ValueError(f"Duplicate {label} key: {record.key}")
        versions.add(record.source.version_id)
        if len(versions) > 1:
            raise ValueError(f"Mixed {label} dataset versions.")
        previous = resources.setdefault(record.source.resource_id, record.source)
        if previous != record.source:
            raise ValueError(
                f"Conflicting {label} resource references: {record.source.resource_id}"
            )
        indexed[record.key] = record
    return indexed


def _report(targets: dict[ObservationKey, int], supported: set[ObservationKey]) -> PolicyReport:
    joint = targets.keys() & supported
    excluded = targets.keys() - joint
    return PolicyReport(
        weather_supported=len(supported),
        joint_target_weather=len(joint),
        target_weather_excluded=len(excluded),
        transports_excluded_by_weather=sum(targets[key] for key in excluded),
        zero_targets_excluded_by_weather=sum(targets[key] == 0 for key in excluded),
    )


def build_support(
    expected: frozenset[ObservationKey], targets: Sequence[Target], weather: Sequence[Weather]
) -> SupportPanel:
    """Validate keys before a one-to-one left alignment on the declared collection domain."""
    if not expected:
        raise ValueError("The supplied collection domain must not be empty.")
    target_index = _index(expected, targets, "target")
    weather_index = _index(expected, weather, "weather")
    counts = {key: record.count for key, record in target_index.items() if record.count is not None}
    primary = {key for key, record in weather_index.items() if record.primary_joint_count > 0}
    sensitivity = {
        key for key, record in weather_index.items() if record.sensitivity_joint_count > 0
    }
    return SupportPanel(
        rows=tuple(
            SupportRow(key, target_index.get(key), weather_index.get(key))
            for key in sorted(expected)
        ),
        report=SupportReport(
            expected=len(expected),
            reported_targets=len(counts),
            reported_transports=sum(counts.values()),
            primary=_report(counts, primary),
            sensitivity=_report(counts, sensitivity),
        ),
    )
