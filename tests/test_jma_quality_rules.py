"""Test JMA measurement quality and analytical eligibility rules."""

import pytest
from scripts.research.jma_quality_rules import (
    QualityStatus,
    assess_measurement,
    assess_station_day,
)


@pytest.mark.parametrize(
    ("code", "value", "status", "primary", "sensitivity"),
    [
        ("8", 30.0, QualityStatus.NORMAL, True, True),
        ("5", 30.0, QualityStatus.QUASI_NORMAL, False, True),
        ("4", 30.0, QualityStatus.INSUFFICIENT, False, False),
        ("2", None, QualityStatus.SUSPECT, False, False),
        ("1", None, QualityStatus.MISSING, False, False),
        ("0", None, QualityStatus.NOT_APPLICABLE, False, False),
    ],
)
def test_quality_interpretation(
    code: str,
    value: float | None,
    status: QualityStatus,
    primary: bool,
    sensitivity: bool,
) -> None:
    result = assess_measurement(value, code)

    assert result.status == status
    assert result.primary_eligible == primary
    assert result.sensitivity_eligible == sensitivity


@pytest.mark.parametrize(
    ("code", "value"),
    [
        ("8", None),
        ("5", None),
        ("4", None),
        ("2", 30.0),
        ("1", 0.0),
        ("0", 0.0),
        ("3", None),
        ("8", float("nan")),
        ("8", True),
    ],
)
def test_invalid_quality_value_combination(
    code: str,
    value: object,
) -> None:
    with pytest.raises(ValueError):
        assess_measurement(value, code)


@pytest.mark.parametrize(
    ("code", "value", "expected"),
    [
        ("8", 30.0, (True, True)),
        ("5", 30.0, (False, True)),
        ("4", 30.0, (False, False)),
        ("1", None, (False, False)),
    ],
)
def test_station_day_eligibility(
    code: str,
    value: float | None,
    expected: tuple[bool, bool],
) -> None:
    normal = assess_measurement(30.0, "8")

    assessments = (
        normal,
        normal,
        assess_measurement(value, code),
        normal,
    )

    assert assess_station_day(assessments) == expected


def test_empty_measurement_vector() -> None:
    with pytest.raises(ValueError):
        assess_station_day(())


def test_observed_zero_remains_eligible() -> None:
    result = assess_measurement(0.0, "8")

    assert result.status == QualityStatus.NORMAL
    assert result.primary_eligible
    assert result.sensitivity_eligible
