"""Interpret published prefectural populations without manufacturing precision."""

from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True, slots=True)
class PopulationCounts:
    """Counts in the published unit of one thousand persons.

    Age groups partition the population except for 75+, a subset of 65+.
    A derived age group can aggregate several independently rounded counts.
    """

    total: int
    age_0_14: int
    age_15_64: int
    age_65_plus: int
    age_75_plus: int | None
    age_partition_terms: int

    @property
    def age_residual(self) -> int:
        """Return the reported total minus the sum of disjoint age groups."""
        return self.total - self.age_0_14 - self.age_15_64 - self.age_65_plus

    @property
    def rounding_compatible(self) -> bool:
        """Test the maximum error under independent nearest-thousand rounding."""
        return 2 * abs(self.age_residual) <= self.age_partition_terms + 1


def population_count(value: object) -> int:
    """Read an integral, non-negative source number, not an imputed value."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"Invalid population count: {value!r}")
    if isinstance(value, float) and (not isfinite(value) or not value.is_integer()):
        raise ValueError(f"Invalid population count: {value!r}")
    if value < 0:
        raise ValueError(f"Invalid population count: {value!r}")
    return int(value)


def direct_counts(
    total: object, young: object, adult: object, senior: object, older: object = None
) -> PopulationCounts:
    """Preserve separately published totals and broad age groups."""
    result = PopulationCounts(
        population_count(total),
        population_count(young),
        population_count(adult),
        population_count(senior),
        None if older is None else population_count(older),
        3,
    )
    if result.age_75_plus is not None and result.age_75_plus > result.age_65_plus:
        raise ValueError("The published 75+ count exceeds the 65+ count.")
    return result


def five_year_counts(
    total: object, ages: tuple[object, ...], *, terminal_age: int = 85
) -> PopulationCounts:
    """Aggregate 0-4 through an explicitly identified 80+ or 85+ terminal band."""
    if terminal_age not in (80, 85) or len(ages) != terminal_age // 5 + 1:
        raise ValueError(f"Expected {terminal_age // 5 + 1} five-year age counts.")
    counts = tuple(population_count(value) for value in ages)
    return PopulationCounts(
        population_count(total),
        sum(counts[:3]),
        sum(counts[3:13]),
        sum(counts[13:]),
        sum(counts[15:]),
        len(counts),
    )
