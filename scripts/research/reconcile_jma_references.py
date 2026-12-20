"""Reconcile identifiers across JMA reference resources."""

import csv
import io
import json
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

from scripts.research.profile_jma_amedas_history import (
    StationVersion,
)
from scripts.research.profile_jma_amedas_history import (
    load_versions as load_amedas_versions,
)
from scripts.research.profile_jma_surface_discontinuities import (
    SurfaceDiscontinuity,
    load_events,
)
from scripts.research.profile_jma_surface_history import (
    SurfaceStationVersion,
)
from scripts.research.profile_jma_surface_history import (
    load_versions as load_surface_versions,
)

ROOT = Path("data/raw/jma/reference")
SOURCE = ROOT / "ame_master.zip"
REPORT = ROOT / "network-reconciliation-report.json"

SOURCE_SHA256 = "4423eeb174199ad0a4324312f0cf42b2ef240c23f61339bca7d396a3e77c5727"

MEMBER_NAME = "ame_master_20261217.csv"

MEMBER_SHA256 = "0ef71a2763ee91134e99cdb0f8f952f41a47ad6a67d7aad89e7fc45e72b789d1"

REFERENCE_DATE = date(2026, 12, 17)
EXPECTED_CURRENT_RECORDS = 1316


def load_current_stations() -> list[dict[str, str]]:
    """Read the verified current station reference."""
    raw_archive = SOURCE.read_bytes()

    if sha256(raw_archive).hexdigest() != SOURCE_SHA256:
        raise ValueError("Unexpected current reference fingerprint.")

    with ZipFile(io.BytesIO(raw_archive)) as archive:
        if archive.testzip() is not None:
            raise ValueError("Corrupt current station archive.")

        members = [member for member in archive.infolist() if not member.is_dir()]

        if len(members) != 1:
            raise ValueError("Unexpected archive member count.")

        if members[0].filename != MEMBER_NAME:
            raise ValueError("Unexpected current reference member.")

        raw = archive.read(members[0])

    if sha256(raw).hexdigest() != MEMBER_SHA256:
        raise ValueError("Unexpected current reference member fingerprint.")

    text = raw.decode("cp932", errors="strict")

    reader = csv.reader(
        io.StringIO(text, newline=""),
        strict=True,
    )

    header = next(reader)

    if len(header) != 17:
        raise ValueError("Unexpected current reference header width.")

    expected_fields = {
        0: "都府県振興局",
        1: "観測所番号",
        2: "種類",
        3: "観測所名",
        15: "備考1",
        16: "備考2",
    }

    for index, expected in expected_fields.items():
        if header[index] != expected:
            raise ValueError(f"Unexpected header field at position {index + 1}.")

    stations: list[dict[str, str]] = []

    for line_number, row in enumerate(reader, start=2):
        if len(row) != 17:
            raise ValueError(f"Unexpected field count at line {line_number}.")

        values = [value.strip() for value in row]
        station_id = values[1]

        if len(station_id) != 5 or not station_id.isascii() or not station_id.isdigit():
            raise ValueError(f"Invalid station identifier at line {line_number}.")

        stations.append(
            {
                "source_line": str(line_number),
                "station_id": station_id,
                "region": values[0],
                "category": values[2],
                "name_ja": values[3],
                "name_kana": values[4],
                "location": values[6],
                "latitude_degrees": values[7],
                "latitude_minutes": values[8],
                "longitude_degrees": values[9],
                "longitude_minutes": values[10],
                "elevation": values[11],
                "observation_start": values[14],
                "remark_1": values[15],
                "remark_2": values[16],
            }
        )

    if len(stations) != EXPECTED_CURRENT_RECORDS:
        raise ValueError("Unexpected current station record count.")

    return stations


def reconcile_surface_identifiers(
    versions: list[SurfaceStationVersion],
    events: list[SurfaceDiscontinuity],
) -> dict[str, object]:
    """Evaluate the candidate international identifier correspondence."""
    surface_ids = {version.station_id for version in versions}

    international_ids = {event.station_id for event in events}

    suffix_groups: dict[str, set[str]] = defaultdict(set)

    for station_id in international_ids:
        suffix_groups[station_id[-3:]].add(station_id)

    suffix_ids = set(suffix_groups)

    collisions = {
        suffix: sorted(identifiers)
        for suffix, identifiers in sorted(suffix_groups.items())
        if len(identifiers) > 1
    }

    mapping = {
        station_id: next(iter(suffix_groups[station_id]))
        for station_id in sorted(surface_ids & suffix_ids)
        if len(suffix_groups[station_id]) == 1
    }

    unmatched_surface = sorted(surface_ids - suffix_ids)
    unmatched_suffixes = sorted(suffix_ids - surface_ids)

    return {
        "surface_identifier_count": len(surface_ids),
        "international_identifier_count": len(international_ids),
        "distinct_suffix_count": len(suffix_ids),
        "candidate_mapping_count": len(mapping),
        "suffix_collisions": collisions,
        "unmatched_surface_identifiers": unmatched_surface,
        "unmatched_international_identifiers": sorted(
            station_id for suffix in unmatched_suffixes for station_id in suffix_groups[suffix]
        ),
        "candidate_bijection": (
            not collisions and not unmatched_surface and not unmatched_suffixes
        ),
        "international_prefix_distribution": dict(
            sorted(Counter(station_id[:2] for station_id in international_ids).items())
        ),
        "mapping": mapping,
    }


def reconcile_current_network(
    versions: list[StationVersion],
    current: list[dict[str, str]],
) -> dict[str, object]:
    """Compare current and historical station identifier sets."""
    active_versions = [version for version in versions if version.active_on(REFERENCE_DATE)]

    historical_counts = Counter(version.station_id for version in active_versions)

    current_counts = Counter(station["station_id"] for station in current)

    historical_ids = set(historical_counts)
    current_ids = set(current_counts)

    common = historical_ids & current_ids
    historical_only = historical_ids - current_ids
    current_only = current_ids - historical_ids

    current_by_id: dict[str, list[dict[str, str]]] = defaultdict(list)

    for station in current:
        current_by_id[station["station_id"]].append(station)

    unmatched_historical = [
        {
            "station_id": version.station_id,
            "name_ja": version.name_ja,
            "name_en": version.name_en,
            "latitude": version.latitude,
            "longitude": version.longitude,
            "start": version.start.isoformat(),
            "old_station_id": version.old_station_id,
        }
        for version in active_versions
        if version.station_id in historical_only
    ]

    name_disagreements: list[dict[str, str]] = []

    for version in active_versions:
        if version.station_id not in common:
            continue

        candidates = current_by_id[version.station_id]

        if len(candidates) != 1 or historical_counts[version.station_id] != 1:
            continue

        station = candidates[0]

        if version.name_ja != station["name_ja"]:
            name_disagreements.append(
                {
                    "station_id": version.station_id,
                    "historical_name": version.name_ja,
                    "current_name": station["name_ja"],
                }
            )

    return {
        "reference_date": REFERENCE_DATE.isoformat(),
        "historical_active_versions": len(active_versions),
        "historical_active_identifiers": len(historical_ids),
        "current_records": len(current),
        "current_identifiers": len(current_ids),
        "common_identifiers": len(common),
        "historical_only_count": len(historical_only),
        "current_only_count": len(current_only),
        "jaccard_similarity": (len(common) / len(historical_ids | current_ids)),
        "ambiguous_historical_identifiers": sorted(
            station_id for station_id, count in historical_counts.items() if count > 1
        ),
        "duplicate_current_identifiers": sorted(
            station_id for station_id, count in current_counts.items() if count > 1
        ),
        "historical_only": unmatched_historical,
        "current_only": [station for station in current if station["station_id"] in current_only],
        "common_identifier_name_disagreements": name_disagreements,
        "current_category_distribution": dict(
            sorted(Counter(station["category"] for station in current).items())
        ),
        "current_only_category_distribution": dict(
            sorted(
                Counter(
                    station["category"]
                    for station in current
                    if station["station_id"] in current_only
                ).items()
            )
        ),
    }


def main() -> None:
    """Execute reference identifier reconciliation."""
    amedas_versions = load_amedas_versions()
    surface_versions = load_surface_versions()
    events = load_events()
    current_stations = load_current_stations()

    surface = reconcile_surface_identifiers(
        surface_versions,
        events,
    )

    current = reconcile_current_network(
        amedas_versions,
        current_stations,
    )

    report = {
        "current_reference": MEMBER_NAME,
        "current_reference_sha256": MEMBER_SHA256,
        "surface_identifier_reconciliation": surface,
        "current_network_reconciliation": current,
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

    print("=== JMA NETWORK RECONCILIATION ===")

    print("\nSURFACE IDENTIFIERS")

    for key in (
        "surface_identifier_count",
        "international_identifier_count",
        "distinct_suffix_count",
        "candidate_mapping_count",
        "candidate_bijection",
        "international_prefix_distribution",
        "suffix_collisions",
        "unmatched_surface_identifiers",
        "unmatched_international_identifiers",
    ):
        print(f"{key}: {surface[key]}")

    print("\nCURRENT NETWORK")

    for key in (
        "historical_active_identifiers",
        "current_records",
        "current_identifiers",
        "common_identifiers",
        "historical_only_count",
        "current_only_count",
        "jaccard_similarity",
        "current_category_distribution",
        "current_only_category_distribution",
    ):
        print(f"{key}: {current[key]}")

    print(f"\nReport: {REPORT}")


if __name__ == "__main__":
    main()
