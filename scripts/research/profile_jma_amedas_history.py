"""Profile historical AMeDAS station configurations."""

import csv
import io
import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from hashlib import sha256
from pathlib import Path

ROOT = Path("data/raw/jma/reference")
SOURCE = ROOT / "amdmaster.index4"
REPORT = ROOT / "amedas-history-profile.json"

SOURCE_SHA256 = "f6d6c8e9e61464835baf0de9a8e2e01f7cdc7a20b552b37b378414cf3b6386b9"

EXPECTED_RECORD_COUNT = 8755
EXPECTED_FIELD_COUNT = 33
EXPECTED_BYTE_LENGTH = 263

OPEN_END = "9999-99-99"

CAPABILITY_FIELDS = {
    "precipitation": 16,
    "wind": 17,
    "temperature": 18,
    "sunshine": 19,
    "snow_depth": 20,
    "humidity": 22,
}

CONTINUITY_FIELDS = {
    "precipitation": 26,
    "wind": 27,
    "temperature": 28,
    "sunshine": 29,
    "snow_depth": 30,
    "humidity": 32,
}


@dataclass(frozen=True, slots=True)
class StationVersion:
    """Represent an inspected historical station configuration."""

    source_line: int
    station_id: str
    name_ja: str
    name_en: str
    latitude: str
    longitude: str
    elevation: str
    start: date
    end: date | None
    old_station_id: str
    capabilities: tuple[str, ...]
    continuity: tuple[str, ...]

    def active_on(self, observation_date: date) -> bool:
        """Test the candidate inclusive source period."""
        return self.start <= observation_date and (self.end is None or observation_date <= self.end)


def parse_record(
    row: list[str],
    source_line: int,
) -> StationVersion:
    """Interpret selected fields using documented positions."""
    if len(row) != EXPECTED_FIELD_COUNT:
        raise ValueError(f"Unexpected field count at line {source_line}.")

    values = [value.strip() for value in row]

    station_id = values[0]

    if len(station_id) != 5 or not station_id.isascii():
        raise ValueError(f"Invalid station identifier at line {source_line}.")

    if not station_id.isdigit():
        raise ValueError(f"Non-numeric station identifier at line {source_line}.")

    start = date.fromisoformat(values[23])

    end = None if values[24] == OPEN_END else date.fromisoformat(values[24])

    if end is not None and end < start:
        raise ValueError(f"Reversed observation period at line {source_line}.")

    return StationVersion(
        source_line=source_line,
        station_id=station_id,
        name_ja=values[1],
        name_en=values[3],
        latitude=values[7],
        longitude=values[8],
        elevation=values[9],
        start=start,
        end=end,
        old_station_id=values[25],
        capabilities=tuple(values[index] for index in CAPABILITY_FIELDS.values()),
        continuity=tuple(values[index] for index in CONTINUITY_FIELDS.values()),
    )


def load_versions() -> list[StationVersion]:
    """Verify and read the documented historical resource."""
    raw = SOURCE.read_bytes()

    if sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError("Unexpected AMeDAS resource fingerprint.")

    lines = raw.splitlines()

    if len(lines) != EXPECTED_RECORD_COUNT + 2:
        raise ValueError("Unexpected physical line count.")

    for line_number, line in enumerate(lines[2:], start=3):
        if len(line) != EXPECTED_BYTE_LENGTH:
            raise ValueError(f"Unexpected record length at line {line_number}.")

    text = raw.decode("cp932", errors="strict")

    if text != raw.decode("shift_jis", errors="strict"):
        raise ValueError("Unexpected decoding disagreement.")

    reader = csv.reader(
        io.StringIO(text, newline=""),
        strict=True,
    )

    header = next(reader)
    units = next(reader)

    if len(header) != EXPECTED_FIELD_COUNT or len(units) != EXPECTED_FIELD_COUNT:
        raise ValueError("Unexpected header structure.")

    if header[0] != "Station Number":
        raise ValueError("Unexpected first header field.")

    if header[23:26] != [
        "Start Date",
        "End Date",
        "Old Station Number",
    ]:
        raise ValueError("Unexpected temporal field positions.")

    versions = [parse_record(row, source_line) for source_line, row in enumerate(reader, start=3)]

    if len(versions) != EXPECTED_RECORD_COUNT:
        raise ValueError("Unexpected station version count.")

    return versions


def group_versions(
    versions: list[StationVersion],
) -> dict[str, list[StationVersion]]:
    """Group and order configurations by source identifier."""
    grouped: dict[str, list[StationVersion]] = defaultdict(list)

    for version in versions:
        grouped[version.station_id].append(version)

    for station_versions in grouped.values():
        station_versions.sort(key=lambda version: version.start)

    return dict(grouped)


def profile_identity(
    grouped: dict[str, list[StationVersion]],
) -> dict[str, object]:
    """Characterize candidate keys and identifier relationships."""
    duplicate_keys: list[dict[str, object]] = []
    predecessor_links: list[dict[str, object]] = []

    for station_id, versions in grouped.items():
        starts = Counter(version.start for version in versions)

        for start, count in sorted(starts.items()):
            if count > 1:
                duplicate_keys.append(
                    {
                        "station_id": station_id,
                        "start": start.isoformat(),
                        "occurrences": count,
                    }
                )

        for version in versions:
            if version.old_station_id != station_id:
                predecessor_links.append(
                    {
                        "station_id": station_id,
                        "old_station_id": version.old_station_id,
                        "start": version.start.isoformat(),
                        "source_line": version.source_line,
                        "predecessor_present": (version.old_station_id in grouped),
                    }
                )

    return {
        "distinct_station_ids": len(grouped),
        "versions_per_station_distribution": dict(
            sorted(Counter(len(versions) for versions in grouped.values()).items())
        ),
        "duplicate_candidate_keys": duplicate_keys,
        "different_predecessor_ids": predecessor_links,
    }


def profile_transitions(
    grouped: dict[str, list[StationVersion]],
) -> dict[str, object]:
    """Characterize consecutive configuration periods."""
    adjacent = 0
    gaps: list[dict[str, object]] = []
    overlaps: list[dict[str, object]] = []

    coordinate_changes = 0
    elevation_changes = 0
    capability_changes = 0

    for station_id, versions in grouped.items():
        for previous, current in zip(
            versions,
            versions[1:],
            strict=False,
        ):
            transition: dict[str, object] = {
                "station_id": station_id,
                "previous_start": previous.start.isoformat(),
                "previous_end": (previous.end.isoformat() if previous.end is not None else None),
                "current_start": current.start.isoformat(),
                "previous_line": previous.source_line,
                "current_line": current.source_line,
            }

            if previous.end is None:
                transition["reason"] = "OPEN_PERIOD_PRECEDES_VERSION"
                overlaps.append(transition)

            else:
                separation = (current.start - previous.end).days - 1

                transition["separation_days"] = separation

                if separation == 0:
                    adjacent += 1
                elif separation > 0:
                    gaps.append(transition)
                else:
                    overlaps.append(transition)

            if (
                previous.latitude,
                previous.longitude,
            ) != (
                current.latitude,
                current.longitude,
            ):
                coordinate_changes += 1

            if previous.elevation != current.elevation:
                elevation_changes += 1

            if previous.capabilities != current.capabilities:
                capability_changes += 1

    return {
        "adjacent_transitions": adjacent,
        "gap_count": len(gaps),
        "overlap_count": len(overlaps),
        "coordinate_change_count": coordinate_changes,
        "elevation_change_count": elevation_changes,
        "capability_change_count": capability_changes,
        "gaps": gaps,
        "overlaps": overlaps,
    }


def profile_codes(
    versions: list[StationVersion],
) -> dict[str, object]:
    """Preserve the empirical distribution of source codes."""
    capabilities = {
        variable: dict(sorted(Counter(version.capabilities[index] for version in versions).items()))
        for index, variable in enumerate(CAPABILITY_FIELDS)
    }

    continuity = {
        variable: dict(sorted(Counter(version.continuity[index] for version in versions).items()))
        for index, variable in enumerate(CONTINUITY_FIELDS)
    }

    return {
        "capability_codes": capabilities,
        "continuity_codes": continuity,
    }


def profile_snapshot(
    versions: list[StationVersion],
    observation_date: date,
) -> dict[str, object]:
    """Characterize declared capabilities at one historical date."""
    active = [version for version in versions if version.active_on(observation_date)]

    station_counts = Counter(version.station_id for version in active)

    ambiguous = sorted(station_id for station_id, count in station_counts.items() if count > 1)

    capabilities: dict[str, int] = {}

    for index, variable in enumerate(CAPABILITY_FIELDS):
        eligible_codes = {"1", "2"} if variable == "sunshine" else {"1"}

        capabilities[variable] = len(
            {
                version.station_id
                for version in active
                if version.capabilities[index] in eligible_codes
            }
        )

    joint_temperature_humidity = {
        version.station_id
        for version in active
        if version.capabilities[2] == "1" and version.capabilities[5] == "1"
    }

    return {
        "date": observation_date.isoformat(),
        "active_versions": len(active),
        "distinct_active_station_ids": len(station_counts),
        "ambiguous_station_ids": ambiguous,
        "declared_capabilities": capabilities,
        "temperature_and_humidity": len(joint_temperature_humidity),
    }


def main() -> None:
    """Execute the historical station configuration investigation."""
    versions = load_versions()
    grouped = group_versions(versions)

    identity = profile_identity(grouped)
    transitions = profile_transitions(grouped)
    codes = profile_codes(versions)

    snapshot_dates = [date(year, 7, 1) for year in range(2008, 2027)]

    snapshot_dates.extend(
        [
            date(2021, 3, 3),
            date(2021, 3, 4),
            date(2026, 12, 17),
        ]
    )

    snapshots = [
        profile_snapshot(versions, observation_date)
        for observation_date in sorted(set(snapshot_dates))
    ]

    report = {
        "source": SOURCE.name,
        "source_sha256": SOURCE_SHA256,
        "version_count": len(versions),
        "period_interpretation": "CANDIDATE_INCLUSIVE",
        "identity": identity,
        "transitions": transitions,
        "codes": codes,
        "snapshots": snapshots,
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

    print("=== AMEDAS HISTORICAL PROFILE ===")
    print(f"Station versions: {len(versions)}")
    print(f"Distinct station identifiers: {len(grouped)}")
    print(f"Adjacent transitions: {transitions['adjacent_transitions']}")
    print(f"Interrupted transitions: {transitions['gap_count']}")
    print(f"Overlapping transitions: {transitions['overlap_count']}")
    print(f"Coordinate changes: {transitions['coordinate_change_count']}")
    print(f"Elevation changes: {transitions['elevation_change_count']}")
    print(f"Capability changes: {transitions['capability_change_count']}")

    print("\nDATE | ACTIVE | TEMPERATURE | HUMIDITY | BOTH")

    for observation_date in sorted(set(snapshot_dates)):
        active = [version for version in versions if version.active_on(observation_date)]

        active_ids = {version.station_id for version in active}

        temperature = {version.station_id for version in active if version.capabilities[2] == "1"}

        humidity = {version.station_id for version in active if version.capabilities[5] == "1"}

        both = {
            version.station_id
            for version in active
            if version.capabilities[2] == "1" and version.capabilities[5] == "1"
        }

        print(
            f"{observation_date} | "
            f"{len(active_ids)} | "
            f"{len(temperature)} | "
            f"{len(humidity)} | "
            f"{len(both)}"
        )

    print(f"\nReport: {REPORT}")


if __name__ == "__main__":
    main()
