"""Profile historical JMA surface observatory configurations."""

import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

ROOT = Path("data/raw/jma/reference")
SOURCE = ROOT / "smaster.index.zip"
REPORT = ROOT / "surface-history-profile.json"

SOURCE_SHA256 = "e17b77400317828b36b457bc3b205c193aed214536b4929a3e9cbed67ea513c3"

MEMBER_NAME = "smaster.index"
RECORD_LENGTH = 146
OPEN_END = "99999999"

# Byte offsets derived from the institutional format specification.
FIELD_LAYOUT = {
    "station_id": (0, 3),
    "district_code": (4, 5),
    "observation_frequency": (5, 6),
    "instrument_code": (9, 10),
    "amedas_region_code": (12, 14),
    "station_category": (14, 15),
    "name_kana": (16, 24),
    "name_en": (24, 36),
    "latitude": (36, 42),
    "longitude": (42, 49),
    "start": (64, 72),
    "end": (72, 80),
    "name_ja": (80, 92),
    "office_name": (92, 110),
    "administrative_region": (110, 118),
    "elevation": (118, 123),
    "special_station_code": (135, 136),
    "instrument_generation": (138, 139),
}


@dataclass(frozen=True, slots=True)
class SurfaceStationVersion:
    """Represent a historical surface observatory configuration."""

    source_line: int
    station_id: str
    district_code: str
    amedas_region_code: str
    station_category: str
    name_ja: str
    name_en: str
    administrative_region: str
    latitude: str
    longitude: str
    elevation: str
    observation_frequency: str
    instrument_code: str
    instrument_generation: str
    special_station_code: str
    start: date
    end: date | None

    def active_on(self, observation_date: date) -> bool:
        """Test the candidate inclusive source period."""
        return self.start <= observation_date and (self.end is None or observation_date <= self.end)


def decode_fields(record: bytes) -> dict[str, str]:
    """Decode fields after slicing their original byte ranges."""
    if len(record) != RECORD_LENGTH:
        raise ValueError("Unexpected surface record length.")

    return {
        name: record[start:end]
        .decode(
            "shift_jis",
            errors="strict",
        )
        .strip()
        for name, (start, end) in FIELD_LAYOUT.items()
    }


def parse_date(value: str) -> date:
    """Interpret a documented eight-digit date."""
    if len(value) != 8 or not value.isascii():
        raise ValueError(f"Invalid date representation: {value!r}")

    if not value.isdigit():
        raise ValueError(f"Invalid date representation: {value!r}")

    return date(
        int(value[:4]),
        int(value[4:6]),
        int(value[6:8]),
    )


def parse_record(
    record: bytes,
    source_line: int,
) -> SurfaceStationVersion:
    """Interpret one historical surface station record."""
    values = decode_fields(record)

    station_id = values["station_id"]

    if len(station_id) != 3 or not station_id.isascii() or not station_id.isdigit():
        raise ValueError(f"Invalid station identifier at line {source_line}.")

    start = parse_date(values["start"])

    end = None if values["end"] == OPEN_END else parse_date(values["end"])

    if end is not None and end < start:
        raise ValueError(f"Reversed observation period at line {source_line}.")

    return SurfaceStationVersion(
        source_line=source_line,
        station_id=station_id,
        district_code=values["district_code"],
        amedas_region_code=values["amedas_region_code"],
        station_category=values["station_category"],
        name_ja=values["name_ja"],
        name_en=values["name_en"],
        administrative_region=values["administrative_region"],
        latitude=values["latitude"],
        longitude=values["longitude"],
        elevation=values["elevation"],
        observation_frequency=values["observation_frequency"],
        instrument_code=values["instrument_code"],
        instrument_generation=values["instrument_generation"],
        special_station_code=values["special_station_code"],
        start=start,
        end=end,
    )


def load_versions() -> list[SurfaceStationVersion]:
    """Verify the archive and read its historical configurations."""
    raw_archive = SOURCE.read_bytes()

    if sha256(raw_archive).hexdigest() != SOURCE_SHA256:
        raise ValueError("Unexpected surface archive fingerprint.")

    with ZipFile(SOURCE) as archive:
        if archive.testzip() is not None:
            raise ValueError("Corrupt surface archive.")

        members = [member for member in archive.infolist() if not member.is_dir()]

        if len(members) != 1:
            raise ValueError("Unexpected archive member count.")

        member = members[0]

        if Path(member.filename).name != MEMBER_NAME:
            raise ValueError("Unexpected surface archive member.")

        raw = archive.read(member)

    return [
        parse_record(record, source_line)
        for source_line, record in enumerate(
            raw.splitlines(),
            start=1,
        )
    ]


def group_versions(
    versions: list[SurfaceStationVersion],
) -> dict[str, list[SurfaceStationVersion]]:
    """Group and order configurations by source identifier."""
    grouped: dict[str, list[SurfaceStationVersion]] = defaultdict(list)

    for version in versions:
        grouped[version.station_id].append(version)

    for station_versions in grouped.values():
        station_versions.sort(key=lambda version: version.start)

    return dict(grouped)


def profile_identity(
    grouped: dict[str, list[SurfaceStationVersion]],
) -> dict[str, object]:
    """Characterize candidate identities and configuration counts."""
    duplicate_keys: list[dict[str, object]] = []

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

    return {
        "distinct_station_ids": len(grouped),
        "versions_per_station_distribution": dict(
            sorted(Counter(len(versions) for versions in grouped.values()).items())
        ),
        "duplicate_candidate_keys": duplicate_keys,
    }


def profile_transitions(
    grouped: dict[str, list[SurfaceStationVersion]],
) -> dict[str, object]:
    """Characterize temporal and metadata changes."""
    adjacent = 0
    coordinate_changes = 0
    elevation_changes = 0
    region_changes = 0
    instrument_changes = 0

    gaps: list[dict[str, object]] = []
    overlaps: list[dict[str, object]] = []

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

            if previous.administrative_region != current.administrative_region:
                region_changes += 1

            if (
                previous.instrument_code,
                previous.instrument_generation,
            ) != (
                current.instrument_code,
                current.instrument_generation,
            ):
                instrument_changes += 1

    return {
        "adjacent_transitions": adjacent,
        "gap_count": len(gaps),
        "overlap_count": len(overlaps),
        "coordinate_change_count": coordinate_changes,
        "elevation_change_count": elevation_changes,
        "administrative_region_change_count": region_changes,
        "instrument_change_count": instrument_changes,
        "gaps": gaps,
        "overlaps": overlaps,
    }


def profile_codes(
    versions: list[SurfaceStationVersion],
) -> dict[str, object]:
    """Characterize source codes without assigning new semantics."""
    return {
        "district_codes": dict(Counter(version.district_code for version in versions)),
        "amedas_region_codes": dict(Counter(version.amedas_region_code for version in versions)),
        "station_categories": dict(Counter(version.station_category for version in versions)),
        "observation_frequency_codes": dict(
            Counter(version.observation_frequency for version in versions)
        ),
        "instrument_codes": dict(Counter(version.instrument_code for version in versions)),
        "instrument_generations": dict(
            Counter(version.instrument_generation for version in versions)
        ),
        "special_station_codes": dict(
            Counter(version.special_station_code for version in versions)
        ),
        "administrative_regions": dict(
            Counter(version.administrative_region for version in versions)
        ),
    }


def profile_snapshot(
    versions: list[SurfaceStationVersion],
    observation_date: date,
) -> dict[str, object]:
    """Characterize the historical observatory network."""
    active = [version for version in versions if version.active_on(observation_date)]

    station_counts = Counter(version.station_id for version in active)

    regions: dict[str, set[str]] = defaultdict(set)

    for version in active:
        regions[version.administrative_region].add(version.station_id)

    return {
        "date": observation_date.isoformat(),
        "active_versions": len(active),
        "distinct_active_station_ids": len(station_counts),
        "ambiguous_station_ids": sorted(
            station_id for station_id, count in station_counts.items() if count > 1
        ),
        "regional_station_counts": {
            region: len(station_ids) for region, station_ids in sorted(regions.items())
        },
        "active_station_ids": sorted(station_counts),
    }


def main() -> None:
    """Execute the historical surface observatory investigation."""
    versions = load_versions()
    grouped = group_versions(versions)

    identity = profile_identity(grouped)
    transitions = profile_transitions(grouped)
    codes = profile_codes(versions)

    snapshot_dates = [date(year, 7, 1) for year in range(2008, 2027)]

    snapshot_dates.append(date(2026, 12, 17))

    snapshots = [
        profile_snapshot(versions, observation_date) for observation_date in snapshot_dates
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

    print("=== SURFACE OBSERVATORY HISTORICAL PROFILE ===")
    print(f"Station versions: {len(versions)}")
    print(f"Distinct station identifiers: {len(grouped)}")
    print(f"Adjacent transitions: {transitions['adjacent_transitions']}")
    print(f"Interrupted transitions: {transitions['gap_count']}")
    print(f"Overlapping transitions: {transitions['overlap_count']}")
    print(f"Coordinate changes: {transitions['coordinate_change_count']}")
    print(f"Elevation changes: {transitions['elevation_change_count']}")
    print(f"Instrument changes: {transitions['instrument_change_count']}")

    print("\nDATE | ACTIVE IDENTIFIERS | REGIONAL LABELS")

    for snapshot in snapshots:
        regional_counts = snapshot["regional_station_counts"]

        if not isinstance(regional_counts, dict):
            raise TypeError("Invalid regional station counts.")

        print(
            f"{snapshot['date']} | "
            f"{snapshot['distinct_active_station_ids']} | "
            f"{len(regional_counts)}"
        )

    print(f"\nReport: {REPORT}")


if __name__ == "__main__":
    main()
