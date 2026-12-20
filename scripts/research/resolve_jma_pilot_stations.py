"""Resolve historical station configurations for verified JMA pilot exports."""

import json
from collections import Counter
from datetime import date, timedelta
from unicodedata import normalize

from scripts.research.inspect_jma_observations import (
    PILOTS,
    ROOT,
    inspect,
)
from scripts.research.profile_jma_surface_history import (
    SOURCE_SHA256,
    SurfaceStationVersion,
    load_versions,
)

REPORT = ROOT / "pilot-station-resolution-report.json"

# Correspondences established for the inspected pilot resources.
STATION_CORRESPONDENCES: dict[
    tuple[str, str],
    tuple[str, tuple[str, ...]],
] = {
    ("大阪", "大阪"): ("772", ("大阪府",)),
    ("東京", "東京"): ("662", ("東京都",)),
    ("沖縄", "那覇"): ("936", ("沖縄県",)),
    ("石狩", "札幌"): (
        "412",
        ("石狩支庁", "石狩振興"),
    ),
}


def candidate_name(value: str) -> str:
    """Normalize names for candidate identity investigation."""
    return "".join(normalize("NFKC", value).split())


def resolve_station_version(
    versions: list[SurfaceStationVersion],
    region: str,
    name: str,
    observation_date: date,
) -> SurfaceStationVersion:
    """Resolve one pilot observation to an established station version."""
    correspondence = STATION_CORRESPONDENCES.get((region, name))

    if correspondence is None:
        raise ValueError(f"Unauthorized station correspondence: {region!r}, {name!r}.")

    expected_id, allowed_regions = correspondence

    candidate_ids = {
        version.station_id
        for version in versions
        if candidate_name(version.name_ja) == candidate_name(name)
    }

    if candidate_ids != {expected_id}:
        raise ValueError(
            f"Unexpected station identity candidates for {name!r}: {sorted(candidate_ids)}."
        )

    active = [
        version
        for version in versions
        if version.station_id == expected_id and version.active_on(observation_date)
    ]

    if len(active) != 1:
        raise ValueError(
            f"Expected one historical station version for "
            f"{name!r} on {observation_date}; found {len(active)}."
        )

    version = active[0]

    if version.name_ja != name:
        raise ValueError(f"Unexpected historical station name: {version.name_ja!r}.")

    if version.administrative_region not in allowed_regions:
        raise ValueError(
            f"Unexpected historical regional label: {version.administrative_region!r}."
        )

    return version


def station_identifier(version: SurfaceStationVersion) -> str:
    """Construct a network-scoped station identifier."""
    return f"JMA:SURFACE:{version.station_id}"


def version_identifier(
    version: SurfaceStationVersion,
    reference_sha256: str,
) -> str:
    """Identify a station version within a specific reference resource."""
    return f"{station_identifier(version)}:{reference_sha256}:{version.source_line}"


def main() -> None:
    """Execute the historical station resolution for the three pilots."""
    versions = load_versions()

    assignments: list[dict[str, object]] = []
    station_counts: Counter[str] = Counter()
    version_counts: Counter[str] = Counter()

    for directory, start, end, stations, expected_hash in PILOTS:
        # Validate the original resource before using its established scope.
        inspection = inspect(
            directory,
            start,
            end,
            stations,
            expected_hash,
        )

        if inspection["physical_violations"] != 0:
            raise ValueError(f"Physical validation failed for pilot {directory}.")

        days = (end - start).days + 1

        for offset in range(days):
            observation_date = start + timedelta(days=offset)

            for region, name in stations:
                version = resolve_station_version(
                    versions,
                    region,
                    name,
                    observation_date,
                )

                station_id = station_identifier(version)

                station_version_id = version_identifier(
                    version,
                    SOURCE_SHA256,
                )

                station_counts[station_id] += 1
                version_counts[station_version_id] += 1

                assignments.append(
                    {
                        "observation_resource": (ROOT / directory / "data.csv").as_posix(),
                        "observation_resource_sha256": expected_hash,
                        "observation_date": observation_date.isoformat(),
                        "csv_region": region,
                        "csv_station_name": name,
                        "station_id": station_id,
                        "station_version_id": station_version_id,
                        "source_station_id": version.station_id,
                        "reference_sha256": SOURCE_SHA256,
                        "reference_source_line": version.source_line,
                        "reference_station_name": version.name_ja,
                        "reference_region": version.administrative_region,
                        "source_valid_from": version.start.isoformat(),
                        "source_valid_to": (
                            version.end.isoformat() if version.end is not None else None
                        ),
                        "latitude_raw": version.latitude,
                        "longitude_raw": version.longitude,
                        "elevation_raw": version.elevation,
                    }
                )

    report = {
        "reference_resource": "smaster.index.zip",
        "reference_sha256": SOURCE_SHA256,
        "period_interpretation": "CANDIDATE_INCLUSIVE",
        "identity_scope": "PILOT_REFERENCE_RESOURCES",
        "resolved_station_days": len(assignments),
        "distinct_stations": len(station_counts),
        "distinct_station_versions": len(version_counts),
        "station_counts": dict(sorted(station_counts.items())),
        "version_counts": dict(sorted(version_counts.items())),
        "assignments": assignments,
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

    print("=== JMA PILOT STATION RESOLUTION ===")
    print(f"Resolved station-days: {len(assignments)}")
    print(f"Distinct stations: {len(station_counts)}")
    print(f"Distinct station versions: {len(version_counts)}")

    print("\nSTATION | OBSERVATIONS")

    for station_id, count in sorted(station_counts.items()):
        print(f"{station_id} | {count}")

    print("\nSTATION VERSION | OBSERVATIONS")

    for station_version_id, count in sorted(version_counts.items()):
        print(f"{station_version_id} | {count}")

    print(f"\nReport: {REPORT}")


if __name__ == "__main__":
    main()
