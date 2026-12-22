"""Assess measurement quality across the normalized JMA pilots."""

import json
from collections import Counter

from scripts.research.inspect_jma_observations import ROOT
from scripts.research.jma_quality_rules import (
    QualityAssessment,
    assess_measurement,
    assess_station_day,
)
from scripts.research.normalize_jma_pilot_observations import (
    FIELD_NAMES,
)
from scripts.research.normalize_jma_pilot_observations import (
    REPORT as OBSERVATION_REPORT,
)
from scripts.research.normalize_jma_pilot_reference import (
    EXPECTED_STATION_DAYS,
)
from scripts.research.profile_jma_surface_history import SOURCE_SHA256

REPORT = ROOT / "pilot-quality-assessment-report.json"


def assess_record(
    record: dict[str, object],
) -> dict[str, QualityAssessment]:
    """Assess each required meteorological field independently."""
    flags = record["quality_flags"]

    if not isinstance(flags, dict):
        raise ValueError("Invalid observation quality metadata.")

    if set(flags) != set(FIELD_NAMES):
        raise ValueError("Unexpected quality metadata fields.")

    assessments: dict[str, QualityAssessment] = {}

    for field in FIELD_NAMES:
        if field not in record:
            raise ValueError(f"Missing observation field: {field}.")

        metadata = flags[field]

        if not isinstance(metadata, dict):
            raise ValueError(f"Invalid quality metadata for {field}.")

        assessments[field] = assess_measurement(
            record[field],
            metadata["source_quality_code"],
        )

    return assessments


def main() -> None:
    """Assess quality eligibility within the inspected pilot scope."""
    source = json.loads(OBSERVATION_REPORT.read_text(encoding="utf-8"))

    if source["scope"] != "PILOT_OBSERVATION_NORMALIZATION":
        raise ValueError("Unexpected observation report scope.")

    if source["reference_sha256"] != SOURCE_SHA256:
        raise ValueError("Unexpected station reference fingerprint.")

    quality_counts: Counter[str] = Counter()

    observed_keys: set[tuple[str, str, str]] = set()

    observation_assessments: list[dict[str, object]] = []
    findings: list[dict[str, object]] = []

    primary_measurements = 0
    sensitivity_measurements = 0

    primary_station_days = 0
    sensitivity_station_days = 0

    for record in source["records"]:
        key = (
            record["station_id"],
            record["period_start"],
            record["period_end_exclusive"],
        )

        if key in observed_keys:
            raise ValueError(f"Duplicate observation key: {key!r}")

        observed_keys.add(key)

        assessments = assess_record(record)

        for field, assessment in assessments.items():
            quality_counts[assessment.status.value] += 1

            primary_measurements += int(assessment.primary_eligible)

            sensitivity_measurements += int(assessment.sensitivity_eligible)

            if not assessment.primary_eligible:
                findings.append(
                    {
                        "station_id": record["station_id"],
                        "station_version_id": record["station_version_id"],
                        "period_start": record["period_start"],
                        "field": field,
                        "source_value": record[field],
                        "source_quality": record["quality_flags"][field],
                        "status": assessment.status.value,
                        "primary_eligible": assessment.primary_eligible,
                        "sensitivity_eligible": assessment.sensitivity_eligible,
                        "source_metadata": record["source_metadata"],
                    }
                )

        primary, sensitivity = assess_station_day(tuple(assessments.values()))

        primary_station_days += int(primary)
        sensitivity_station_days += int(sensitivity)

        observation_assessments.append(
            {
                "station_id": record["station_id"],
                "station_version_id": record["station_version_id"],
                "period_start": record["period_start"],
                "period_end_exclusive": record["period_end_exclusive"],
                "primary_quality_eligible": primary,
                "sensitivity_quality_eligible": sensitivity,
                "field_statuses": {
                    field: assessment.status.value for field, assessment in assessments.items()
                },
            }
        )

    if len(observed_keys) != EXPECTED_STATION_DAYS:
        raise ValueError("Unexpected pilot observation count.")

    if quality_counts != Counter({"NORMAL": 1234, "QUASI_NORMAL": 2}):
        raise ValueError("Unexpected pilot quality distribution.")

    if primary_station_days != 308:
        raise ValueError("Unexpected primary sample count.")

    if sensitivity_station_days != 309:
        raise ValueError("Unexpected sensitivity sample count.")

    if primary_station_days > sensitivity_station_days:
        raise ValueError("Invalid quality eligibility relationship.")

    report = {
        "scope": "PILOT_QUALITY_ASSESSMENT",
        "policy_status": "PROPOSED",
        "reference_sha256": SOURCE_SHA256,
        "station_days": len(observed_keys),
        "measurement_slots": sum(quality_counts.values()),
        "quality_distribution": dict(sorted(quality_counts.items())),
        "primary_eligible_measurements": primary_measurements,
        "sensitivity_eligible_measurements": sensitivity_measurements,
        "primary_eligible_station_days": primary_station_days,
        "sensitivity_eligible_station_days": sensitivity_station_days,
        "findings": findings,
        "assessments": observation_assessments,
    }

    REPORT.write_text(
        json.dumps(
            report,
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    print("=== JMA PILOT QUALITY ASSESSMENT ===")
    print(f"Station-days: {len(observed_keys)}")
    print(f"Measurement slots: {sum(quality_counts.values())}")
    print(f"Quality distribution: {dict(sorted(quality_counts.items()))}")

    print("\nPOLICY | MEASUREMENTS | STATION-DAYS")

    print(f"PRIMARY | {primary_measurements} | {primary_station_days}")

    print(f"SENSITIVITY | {sensitivity_measurements} | {sensitivity_station_days}")

    print(f"\nQuality findings: {len(findings)}")
    print(f"Report: {REPORT}")


if __name__ == "__main__":
    main()
