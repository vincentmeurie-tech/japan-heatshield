"""Test FDMA validation rules without institutional source resources."""

from datetime import UTC, date, datetime

import pytest
from scripts.research.fdma_validation_rules import (
    CheckReason,
    CheckResult,
    CheckStatus,
    assess_coverage,
    evaluate_classification,
    expected_monthly_keys,
    is_valid_count,
    normalize_observation_date,
    normalize_prefecture_code,
)


@pytest.mark.parametrize("value", [0, 1, 100_510])
def test_valid_counts(value: object) -> None:
    assert is_valid_count(value)


@pytest.mark.parametrize("value", [-1, 1.0, True, False, None, "1"])
def test_invalid_counts(value: object) -> None:
    assert not is_valid_count(value)


@pytest.mark.parametrize("value", [42, "42", "４２", " 42 "])
def test_prefecture_normalization(value: object) -> None:
    assert normalize_prefecture_code(value) == 42


@pytest.mark.parametrize("value", [0, 48, True, 42.0, None, "4.2", "-1", ""])
def test_invalid_prefecture_codes(value: object) -> None:
    with pytest.raises(ValueError):
        normalize_prefecture_code(value)


@pytest.mark.parametrize("value", [date(2024, 5, 1), datetime(2024, 5, 1)])
def test_date_normalization(value: object) -> None:
    assert normalize_observation_date(value) == date(2024, 5, 1)


@pytest.mark.parametrize(
    "value", [datetime(2024, 5, 1, 1), datetime(2024, 5, 1, tzinfo=UTC), "2024-05-01", None]
)
def test_invalid_observation_dates(value: object) -> None:
    with pytest.raises(ValueError):
        normalize_observation_date(value)


@pytest.mark.parametrize(
    ("year", "month", "count"), [(2024, 5, 1457), (2024, 6, 1410), (2024, 2, 1363), (2025, 2, 1316)]
)
def test_expected_monthly_domain(year: int, month: int, count: int) -> None:
    assert len(expected_monthly_keys(year, month, range(1, 48))) == count


@pytest.mark.parametrize("codes", [[], [1, 1], [0], [48], [True]])
def test_invalid_reference_domain(codes: list[int]) -> None:
    with pytest.raises(ValueError):
        expected_monthly_keys(2024, 5, codes)


def test_complete_coverage() -> None:
    expected = expected_monthly_keys(2024, 5, range(1, 48))
    result = assess_coverage(expected, expected)
    assert result.coverage == 1.0
    assert result.is_complete
    assert result.unambiguous_expected_keys == expected


def test_equal_row_count_does_not_establish_coverage() -> None:
    first = (1, date(2024, 5, 1))
    second = (2, date(2024, 5, 1))
    expected = frozenset({first, second})
    result = assess_coverage(expected, [first, first])
    assert result.expected_count == result.observed_row_count == 2
    assert result.observed_unique_count == 1
    assert result.missing_keys == frozenset({second})
    assert result.duplicate_keys == frozenset({first})
    assert result.duplicate_excess_rows == 1
    assert result.coverage == 0.5
    assert not result.unambiguous_expected_keys
    assert not result.is_complete


def test_unexpected_and_repeated_keys() -> None:
    expected_key = (1, date(2024, 5, 1))
    unexpected_key = (1, date(2024, 6, 1))
    result = assess_coverage(
        frozenset({expected_key}), [expected_key, unexpected_key, unexpected_key]
    )
    assert result.coverage == 1.0
    assert result.unexpected_keys == frozenset({unexpected_key})
    assert result.duplicate_keys == frozenset({unexpected_key})
    assert result.duplicate_excess_rows == 1
    assert result.unambiguous_expected_keys == frozenset({expected_key})
    assert not result.is_complete


def test_empty_observations_are_not_zero_counts() -> None:
    expected = expected_monthly_keys(2024, 5, [1])
    result = assess_coverage(expected, [])
    assert result.missing_keys == expected
    assert result.coverage == 0.0
    assert not result.is_complete


def test_empty_expected_domain_is_rejected() -> None:
    with pytest.raises(ValueError):
        assess_coverage(frozenset(), [])


@pytest.mark.parametrize(
    ("total", "values", "exhaustive", "status", "reason"),
    [
        (17, [0, 0, 3, 5, 9, 0], True, CheckStatus.PASS, CheckReason.RECONCILED),
        (0, [0, 0], True, CheckStatus.PASS, CheckReason.RECONCILED),
        (
            17,
            [0, 0, 3, 5, 9, None],
            True,
            CheckStatus.NOT_EVALUATED,
            CheckReason.MISSING_CATEGORY_COUNT,
        ),
        (17, [0, 0, 3, 5, 8, 0], True, CheckStatus.FAIL, CheckReason.SUM_MISMATCH),
        (17, [0, 0, 3, 5, 9, -1], True, CheckStatus.FAIL, CheckReason.INVALID_CATEGORY_COUNT),
        (17, [18, None], True, CheckStatus.FAIL, CheckReason.EXCEEDS_TOTAL),
        (17, None, True, CheckStatus.NOT_EVALUATED, CheckReason.NOT_APPLICABLE),
        (None, [0, 0], True, CheckStatus.NOT_EVALUATED, CheckReason.INVALID_TOTAL),
        (17, [17], False, CheckStatus.NOT_EVALUATED, CheckReason.NON_EXHAUSTIVE_CLASSIFICATION),
        (None, [True, None], True, CheckStatus.FAIL, CheckReason.INVALID_CATEGORY_COUNT),
    ],
)
def test_classification_outcomes(
    total: object,
    values: list[object] | None,
    exhaustive: bool,
    status: CheckStatus,
    reason: CheckReason,
) -> None:
    assert evaluate_classification(total, values, exhaustive=exhaustive) == CheckResult(
        status, reason
    )


def test_empty_supplied_classification_is_rejected() -> None:
    with pytest.raises(ValueError):
        evaluate_classification(0, [])
