"""Pure quality rules for the JMA historical observation investigation."""

from dataclasses import dataclass
from enum import StrEnum
from math import isfinite


class QualityStatus(StrEnum):
    """Interpret historical JMA CSV quality categories."""

    NORMAL = "NORMAL"
    QUASI_NORMAL = "QUASI_NORMAL"
    INSUFFICIENT = "INSUFFICIENT"
    SUSPECT = "SUSPECT"
    MISSING = "MISSING"
    NOT_APPLICABLE = "NOT_APPLICABLE"


QUALITY_CODES = {
    "8": QualityStatus.NORMAL,
    "5": QualityStatus.QUASI_NORMAL,
    "4": QualityStatus.INSUFFICIENT,
    "2": QualityStatus.SUSPECT,
    "1": QualityStatus.MISSING,
    "0": QualityStatus.NOT_APPLICABLE,
}

NUMERIC_STATUSES = frozenset(
    {
        QualityStatus.NORMAL,
        QualityStatus.QUASI_NORMAL,
        QualityStatus.INSUFFICIENT,
    }
)


@dataclass(frozen=True, slots=True)
class QualityAssessment:
    """Distinguish source quality from analytical quality eligibility."""

    status: QualityStatus
    primary_eligible: bool
    sensitivity_eligible: bool


def assess_measurement(
    value: object,
    quality_code: object,
) -> QualityAssessment:
    """Assess one measurement under the proposed quality policy."""
    if not isinstance(quality_code, str):
        raise ValueError(f"Invalid source quality code: {quality_code!r}")

    status = QUALITY_CODES.get(quality_code)

    if status is None:
        raise ValueError(f"Unknown source quality code: {quality_code!r}")

    if status in NUMERIC_STATUSES:
        if isinstance(value, bool) or not isinstance(value, int | float) or not isfinite(value):
            raise ValueError("A numeric quality category requires a finite measurement.")

    elif value is not None:
        raise ValueError("A non-numeric quality category requires an absent measurement.")

    return QualityAssessment(
        status=status,
        primary_eligible=status == QualityStatus.NORMAL,
        sensitivity_eligible=status
        in {
            QualityStatus.NORMAL,
            QualityStatus.QUASI_NORMAL,
        },
    )


def assess_station_day(
    assessments: tuple[QualityAssessment, ...],
) -> tuple[bool, bool]:
    """Assess completeness of a required measurement vector."""
    if not assessments:
        raise ValueError("An observation must define required measurements.")

    primary_eligible = all(assessment.primary_eligible for assessment in assessments)

    sensitivity_eligible = all(assessment.sensitivity_eligible for assessment in assessments)

    return primary_eligible, sensitivity_eligible
