"""Normalize verified JMA pilot station reference configurations."""

import json
from datetime import date, timedelta
from pathlib import Path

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

ROOT = Path("data/raw/jma/observations/daily/pilot")

RESOLUTION_REPORT = ROOT / "pilot-station-resolution-report.json"
REPORT = ROOT / "pilot-reference-normalization-report.json"

EXPECTED_STATION_DAYS = 309
EXPECTED_STATIONS = 4
EXPECTED_VERSIONS = 8


def decode_coordinate(
    value: str,
    *,
    is_latitude: bool,
) -> float:
    """Convert a supported degree-minute representation."""
    expected_length = 6 if is_latitude else 7
    maximum_degrees = 90 if is_latitude else 180

    if len(value) != expected_length or not value.isascii() or not value.isdigit():
        raise ValueError(f"Invalid coordinate representation: {value!r}")

    degrees = int(value[:-4])
    hundredths_of_minutes = int(value[-4:])

    if hundredths_of_minutes >= 6000:
        raise ValueError(f"Invalid coordinate minutes: {value!r}")

    if degrees > maximum_degrees:
        raise ValueError(f"Coordinate exceeds geographical bounds: {value!r}")

    if degrees == maximum_degrees and hundredths_of_minutes != 0:
        raise ValueError(f"Coordinate exceeds geographical bounds: {value!r}")

    return degrees + hundredths_of_minutes / 6000


def normalize_period(
    start: date,
    end: date | None,
) -> tuple[date, date | None]:
    """Apply the candidate inclusive source-period interpretation."""
    if end is None:
        return start, None

    if end < start:
        raise ValueError("Reversed station validity period.")

    return start, end + timedelta(days=1)


def normalize_version(
    version: SurfaceStationVersion,
    reference_sha256: str,
) -> dict[str, object]:
    """Represent one verified pilot station configuration."""
    valid_from, valid_to_exclusive = normalize_period(
        version.start,
        version.end,
    )

    return {
        "station_id": station_identifier(version),
        "station_version_id": version_identifier(
            version,
            reference_sha256,
        ),
        "station_network": "JMA:SURFACE",
        "source_station_id": version.station_id,
        "station_name": version.name_ja,
        "latitude": decode_coordinate(
            version.latitude,
            is_latitude=True,
        ),
        "longitude": decode_coordinate(
            version.longitude,
            is_latitude=False,
        ),
        "elevation_m": None,
        "source_region_label": version.administrative_region,
        "prefecture_code": None,
        "valid_from": valid_from.isoformat(),
        "valid_to_exclusive": (
            valid_to_exclusive.isoformat() if valid_to_exclusive is not None else None
        ),
        "available_at": None,
        "source_metadata": {
            "reference_sha256": reference_sha256,
            "source_line": version.source_line,
            "latitude_raw": version.latitude,
            "longitude_raw": version.longitude,
            "elevation_raw": version.elevation,
            "source_valid_from": version.start.isoformat(),
            "source_valid_to": (version.end.isoformat() if version.end is not None else None),
            "instrument_code": version.instrument_code,
            "instrument_generation": version.instrument_generation,
        },
    }


def main() -> None:
    """Normalize the configurations resolved for the pilot observations."""
    resolution = json.loads(RESOLUTION_REPORT.read_text(encoding="utf-8"))

    if resolution["reference_sha256"] != SOURCE_SHA256:
        raise ValueError("Unexpected resolution reference fingerprint.")

    if resolution["period_interpretation"] != "CANDIDATE_INCLUSIVE":
        raise ValueError("Unexpected source period interpretation.")

    versions = load_versions()

    normalized: dict[str, dict[str, object]] = {}
    observation_keys: set[tuple[str, date]] = set()
    station_ids: set[str] = set()

    assignments = resolution["assignments"]

    for assignment in assignments:
        observation_date = date.fromisoformat(assignment["observation_date"])

        version = resolve_station_version(
            versions,
            assignment["csv_region"],
            assignment["csv_station_name"],
            observation_date,
        )

        station_id = station_identifier(version)

        station_version_id = version_identifier(
            version,
            SOURCE_SHA256,
        )

        if station_id != assignment["station_id"]:
            raise ValueError("Station identity differs from resolution report.")

        if station_version_id != assignment["station_version_id"]:
            raise ValueError("Station version differs from resolution report.")

        key = station_id, observation_date

        if key in observation_keys:
            raise ValueError(f"Duplicate station observation key: {key!r}")

        observation_keys.add(key)
        station_ids.add(station_id)

        if station_version_id not in normalized:
            normalized[station_version_id] = normalize_version(
                version,
                SOURCE_SHA256,
            )

    if len(observation_keys) != EXPECTED_STATION_DAYS:
        raise ValueError("Unexpected pilot station-day count.")

    if len(station_ids) != EXPECTED_STATIONS:
        raise ValueError("Unexpected pilot station count.")

    if len(normalized) != EXPECTED_VERSIONS:
        raise ValueError("Unexpected pilot station version count.")

    records = [normalized[identifier] for identifier in sorted(normalized)]

    report = {
        "reference_sha256": SOURCE_SHA256,
        "scope": "PILOT_REFERENCE_NORMALIZATION",
        "period_interpretation": "CANDIDATE_INCLUSIVE",
        "elevation_interpretation": "UNRESOLVED",
        "station_days": len(observation_keys),
        "distinct_stations": len(station_ids),
        "distinct_station_versions": len(records),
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

    print("=== JMA PILOT REFERENCE NORMALIZATION ===")
    print(f"Station-days: {len(observation_keys)}")
    print(f"Distinct stations: {len(station_ids)}")
    print(f"Distinct station versions: {len(records)}")

    print("\nSTATION | LATITUDE | LONGITUDE | RAW ELEVATION")

    for record in records:
        metadata = record["source_metadata"]

        if not isinstance(metadata, dict):
            raise TypeError("Invalid source metadata.")

        print(
            f"{record['station_id']} | "
            f"{record['latitude']} | "
            f"{record['longitude']} | "
            f"{metadata['elevation_raw']}"
        )

    print(f"\nReport: {REPORT}")


if __name__ == "__main__":
    main()
