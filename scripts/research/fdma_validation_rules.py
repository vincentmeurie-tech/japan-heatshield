"""Pure validation rules for the FDMA historical investigation."""

from calendar import monthrange
from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import date, datetime, time
from enum import StrEnum
from typing import TypeGuard
from unicodedata import normalize

type ObservationKey = tuple[int, date]


class CheckStatus(StrEnum):
    """Outcomes defined by the validation report contract."""

    PASS = "PASS"
    FAIL = "FAIL"
    NOT_EVALUATED = "NOT_EVALUATED"


class CheckReason(StrEnum):
    """Explain why a category check passed, failed or was not evaluated."""

    RECONCILED = "RECONCILED"
    NOT_APPLICABLE = "NOT_APPLICABLE"
    INVALID_CATEGORY_COUNT = "INVALID_CATEGORY_COUNT"
    INVALID_TOTAL = "INVALID_TOTAL"
    MISSING_CATEGORY_COUNT = "MISSING_CATEGORY_COUNT"
    EXCEEDS_TOTAL = "EXCEEDS_TOTAL"
    NON_EXHAUSTIVE_CLASSIFICATION = "NON_EXHAUSTIVE_CLASSIFICATION"
    SUM_MISMATCH = "SUM_MISMATCH"


@dataclass(frozen=True, slots=True)
class CheckResult:
    """Outcome and reason of a supplementary classification check."""

    status: CheckStatus
    reason: CheckReason


@dataclass(frozen=True, slots=True)
class CoverageResult:
    """Coverage and multiplicity of structurally valid observation keys."""

    expected_count: int
    observed_row_count: int
    observed_unique_count: int
    missing_keys: frozenset[ObservationKey]
    unexpected_keys: frozenset[ObservationKey]
    duplicate_keys: frozenset[ObservationKey]
    duplicate_excess_rows: int
    unambiguous_expected_keys: frozenset[ObservationKey]

    @property
    def coverage(self) -> float:
        """Return the fraction of expected keys present at least once."""
        return (self.expected_count - len(self.missing_keys)) / self.expected_count

    @property
    def is_complete(self) -> bool:
        """Check exact domain coverage and uniqueness, not count validity."""
        return not (self.missing_keys or self.unexpected_keys or self.duplicate_keys)


def is_valid_count(value: object) -> TypeGuard[int]:
    """Accept only non-negative integers, excluding booleans."""
    return type(value) is int and value >= 0


def normalize_prefecture_code(value: object) -> int:
    """Normalize documented identifier representations without coercing floats."""
    if type(value) is int:
        code = value
    elif isinstance(value, str):
        text = normalize("NFKC", value).strip()
        if not text.isascii() or not text.isdecimal():
            raise ValueError(f"Invalid prefecture code: {value!r}")
        code = int(text)
    else:
        raise ValueError(f"Invalid prefecture code: {value!r}")

    if not 1 <= code <= 47:
        raise ValueError(f"Prefecture code outside reference domain: {code}")

    return code


def normalize_observation_date(value: object) -> date:
    """Accept dates and naive midnight datetimes from the source."""
    if isinstance(value, datetime):
        if value.tzinfo is not None or value.time() != time.min:
            raise ValueError(f"Invalid observation datetime: {value!r}")
        return value.date()
    if type(value) is date:
        return value
    raise ValueError(f"Invalid observation date: {value!r}")


def expected_monthly_keys(
    year: int, month: int, prefecture_codes: Iterable[int]
) -> frozenset[ObservationKey]:
    """Construct the expected geographical and temporal domain."""
    codes = tuple(prefecture_codes)
    if not codes or any(type(code) is not int or not 1 <= code <= 47 for code in codes):
        raise ValueError("Invalid geographical reference domain.")
    if len(codes) != len(set(codes)):
        raise ValueError("Duplicate geographical reference identifiers.")

    days = monthrange(year, month)[1]
    return frozenset((code, date(year, month, day)) for code in codes for day in range(1, days + 1))


def assess_coverage(
    expected: frozenset[ObservationKey], observed: Iterable[ObservationKey]
) -> CoverageResult:
    """Compare normalized keys without filling gaps or removing duplicates."""
    if not expected:
        raise ValueError("Expected observation domain must not be empty.")

    frequencies = Counter(observed)
    observed_keys = frozenset(frequencies)
    duplicates = frozenset(key for key, count in frequencies.items() if count > 1)

    return CoverageResult(
        expected_count=len(expected),
        observed_row_count=sum(frequencies.values()),
        observed_unique_count=len(observed_keys),
        missing_keys=expected - observed_keys,
        unexpected_keys=observed_keys - expected,
        duplicate_keys=duplicates,
        duplicate_excess_rows=sum(count - 1 for count in frequencies.values()),
        unambiguous_expected_keys=(expected & observed_keys) - duplicates,
    )


def evaluate_classification(
    total: object, values: Sequence[object] | None, *, exhaustive: bool = True
) -> CheckResult:
    """Assess a disjoint category breakdown independently of target validity."""
    if values is None:
        return CheckResult(CheckStatus.NOT_EVALUATED, CheckReason.NOT_APPLICABLE)
    if not values:
        raise ValueError("A supplied classification must define at least one category.")

    known_sum = 0
    has_missing = False
    for value in values:
        if value is None:
            has_missing = True
        elif is_valid_count(value):
            known_sum += value
        else:
            return CheckResult(CheckStatus.FAIL, CheckReason.INVALID_CATEGORY_COUNT)

    if not is_valid_count(total):
        return CheckResult(CheckStatus.NOT_EVALUATED, CheckReason.INVALID_TOTAL)
    if known_sum > total:
        return CheckResult(CheckStatus.FAIL, CheckReason.EXCEEDS_TOTAL)
    if has_missing:
        return CheckResult(CheckStatus.NOT_EVALUATED, CheckReason.MISSING_CATEGORY_COUNT)
    if not exhaustive:
        return CheckResult(CheckStatus.NOT_EVALUATED, CheckReason.NON_EXHAUSTIVE_CLASSIFICATION)
    if known_sum != total:
        return CheckResult(CheckStatus.FAIL, CheckReason.SUM_MISMATCH)
    return CheckResult(CheckStatus.PASS, CheckReason.RECONCILED)
