"""Normalize inspected JMA daily pilot observations."""

import json
from collections import Counter
from datetime import timedelta

from scripts.research.inspect_jma_observations import (
    ELEMENTS,
    PILOTS,
    ROOT,
    DailyStationObservation,
    inspect_with_observations,
)
from scripts.research.normalize_jma_pilot_reference import (
    EXPECTED_STATION_DAYS,
    EXPECTED_STATIONS,
    EXPECTED_VERSIONS,
    normalize_version,
)
from scripts.research.normalize_jma_pilot_reference import (
    REPORT as REFERENCE_REPORT,
)
from scripts.research.profile_jma_surface_history import (
    SOURCE_SHA256,
    SurfaceStationVersion,
    load_versions,
)
from scripts.research.resolve_jma_pilot_stations import (
    resolve_station_version,
    station_identifier,
    version_identifier,
)

REPORT = ROOT / "pilot-observation-normalization-report.json"

FIELD_NAMES = (
    "temperature_mean_c",
    "temperature_max_c",
    "temperature_min_c",
    "relative_humidity_pct",
)


def normalize_observation(
    observation: DailyStationObservation,
    version: SurfaceStationVersion,
    source_resource: str,
    source_sha256: str,
    source_download_timestamp: str,
    reference_sha256: str,
) -> dict[str, object]:
    """Normalize one inspected station-day observation."""
    if not version.active_on(observation.observation_date):
        raise ValueError("Station version is not applicable.")

    if version.name_ja != observation.station_name:
        raise ValueError("Station name differs from historical version.")

    elements = tuple(measurement.element for measurement in observation.measurements)

    if elements != ELEMENTS:
        raise ValueError("Unexpected observation element structure.")

    values: dict[str, float | None] = {}
    quality_flags: dict[str, dict[str, object]] = {}

    for field, measurement in zip(
        FIELD_NAMES,
        observation.measurements,
        strict=True,
    ):
        values[field] = measurement.value

        quality_flags[field] = {
            "source_quality_code": measurement.quality,
            "source_homogeneity_number": measurement.homogeneity,
            "source_element": measurement.element,
            "source_value": measurement.raw_value,
            "source_column": measurement.source_column,
        }

    period_end = observation.observation_date + timedelta(days=1)

    return {
        "station_id": station_identifier(version),
        "station_version_id": version_identifier(
            version,
            reference_sha256,
        ),
        "period_start": observation.observation_date.isoformat(),
        "period_end_exclusive": period_end.isoformat(),
        **values,
        "quality_flags": quality_flags,
        "available_at": None,
        "source_metadata": {
            "observation_resource": source_resource,
            "observation_sha256": source_sha256,
            "source_download_timestamp": source_download_timestamp,
            "source_row": observation.source_row,
            "source_region": observation.region,
            "source_station_name": observation.station_name,
            "reference_sha256": reference_sha256,
            "reference_source_line": version.source_line,
        },
    }


def main() -> None:
    """Normalize the three verified pilot resources."""
    reference = json.loads(REFERENCE_REPORT.read_text(encoding="utf-8"))

    if reference["reference_sha256"] != SOURCE_SHA256:
        raise ValueError("Unexpected reference fingerprint.")

    if reference["period_interpretation"] != "CANDIDATE_INCLUSIVE":
        raise ValueError("Unexpected reference period interpretation.")

    reference_records = reference["records"]

    reference_by_id = {record["station_version_id"]: record for record in reference_records}

    if len(reference_records) != EXPECTED_VERSIONS:
        raise ValueError("Unexpected reference record count.")

    if len(reference_by_id) != len(reference_records):
        raise ValueError("Duplicate station version identifiers.")

    versions = load_versions()

    records: list[dict[str, object]] = []
    observation_keys: set[tuple[str, str, str]] = set()
    station_ids: set[str] = set()
    station_version_ids: set[str] = set()

    quality: Counter[str] = Counter()

    missing_values = 0

    for directory, start, end, stations, expected_hash in PILOTS:
        inspection, observations = inspect_with_observations(
            directory,
            start,
            end,
            stations,
            expected_hash,
        )

        if inspection["physical_violations"] != 0:
            raise ValueError(f"Physical validation failed for {directory}.")

        if len(observations) != inspection["station_days"]:
            raise ValueError("Unexpected inspected observation count.")

        source_resource = inspection["resource"]
        downloaded = inspection["source_download_timestamp"]

        if not isinstance(source_resource, str):
            raise TypeError("Invalid source resource reference.")

        if not isinstance(downloaded, str):
            raise TypeError("Invalid source download timestamp.")

        for observation in observations:
            version = resolve_station_version(
                versions,
                observation.region,
                observation.station_name,
                observation.observation_date,
            )

            station_id = station_identifier(version)

            station_version_id = version_identifier(
                version,
                SOURCE_SHA256,
            )

            expected_reference = reference_by_id.get(station_version_id)

            if expected_reference is None:
                raise ValueError("Missing normalized station version.")

            if expected_reference != normalize_version(
                version,
                SOURCE_SHA256,
            ):
                raise ValueError("Normalized station reference mismatch.")

            period_start = observation.observation_date.isoformat()

            period_end = (observation.observation_date + timedelta(days=1)).isoformat()

            key = station_id, period_start, period_end

            if key in observation_keys:
                raise ValueError(f"Duplicate observation key: {key!r}")

            observation_keys.add(key)
            station_ids.add(station_id)
            station_version_ids.add(station_version_id)

            for measurement in observation.measurements:
                quality[measurement.quality] += 1
                missing_values += int(measurement.value is None)

            records.append(
                normalize_observation(
                    observation,
                    version,
                    source_resource,
                    expected_hash,
                    downloaded,
                    SOURCE_SHA256,
                )
            )

    if len(records) != EXPECTED_STATION_DAYS:
        raise ValueError("Unexpected normalized observation count.")

    if len(station_ids) != EXPECTED_STATIONS:
        raise ValueError("Unexpected station count.")

    if station_version_ids != set(reference_by_id):
        raise ValueError("Unexpected station version coverage.")

    if sum(quality.values()) != len(records) * len(FIELD_NAMES):
        raise ValueError("Unexpected measurement count.")

    if quality != Counter({"8": 1234, "5": 2}):
        raise ValueError("Unexpected pilot quality distribution.")

    if missing_values != 0:
        raise ValueError("Unexpected pilot missing values.")

    report = {
        "scope": "PILOT_OBSERVATION_NORMALIZATION",
        "reference_sha256": SOURCE_SHA256,
        "period_interpretation": "CANDIDATE_INCLUSIVE",
        "station_days": len(records),
        "distinct_stations": len(station_ids),
        "distinct_station_versions": len(station_version_ids),
        "measurement_slots": sum(quality.values()),
        "quality": dict(sorted(quality.items())),
        "missing_values": missing_values,
        "records": records,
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

    print("=== JMA PILOT OBSERVATION NORMALIZATION ===")
    print(f"Station-days: {len(records)}")
    print(f"Distinct stations: {len(station_ids)}")
    print(f"Distinct station versions: {len(station_version_ids)}")
    print(f"Measurement slots: {sum(quality.values())}")
    print(f"Quality distribution: {dict(sorted(quality.items()))}")
    print(f"Missing values: {missing_values}")
    print(f"\nReport: {REPORT}")


if __name__ == "__main__":
    main()
