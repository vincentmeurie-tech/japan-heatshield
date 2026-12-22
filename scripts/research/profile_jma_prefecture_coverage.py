"""Profile historical prefectural coverage of JMA surface references."""

import json
from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence
from datetime import date, timedelta
from pathlib import Path
from statistics import mean
from typing import TypedDict

from scripts.research.fdma_validation_rules import normalize_prefecture_code
from scripts.research.inspect_fdma import (
    REFERENCE,
    REFERENCE_HASH,
    collection_months,
    load_reference,
    open_workbook,
    sha256,
)
from scripts.research.inspect_fdma import ROOT as FDMA_ROOT
from scripts.research.jma_geographical_rules import (
    MappingStatus,
    classify_region,
)
from scripts.research.map_jma_pilot_prefectures import (
    canonical_prefecture_code,
)
from scripts.research.profile_jma_surface_history import (
    ROOT,
    SOURCE_SHA256,
    SurfaceStationVersion,
    group_versions,
    load_versions,
)
from scripts.research.resolve_jma_pilot_stations import (
    version_identifier,
)

REPORT = ROOT / "prefecture-coverage-profile.json"

STUDY_START = date(2008, 1, 1)
STUDY_END = date(2026, 12, 17)


class CoverageSummary(TypedDict):
    """Describe reference coverage over an explicitly defined calendar."""

    days: int
    covered_days: int
    uncovered_days: int
    coverage_fraction: float
    minimum_stations: int
    maximum_stations: int
    mean_stations: float
    station_days: int
    distinct_stations: int
    stable_station_ids: list[str]


class DailyCoverage(TypedDict):
    """Preserve daily reference counts and geographical exclusions."""

    date: str
    prefecture_counts: dict[str, int]
    mapped_stations: int
    outside_domain: int
    unresolved: int
    active_identifiers: int


class PrefectureProfile(TypedDict):
    """Compare full-calendar and FDMA collection-period coverage."""

    name_ja: str
    calendar: CoverageSummary
    fdma_collection: CoverageSummary


class CoverageProfile(TypedDict):
    """Represent the calculated coverage without persistence concerns."""

    calendar_days: int
    fdma_collection_days: int
    daily: list[DailyCoverage]
    prefectures: dict[str, PrefectureProfile]
    assignments: list[dict[str, object]]


def load_prefecture_names(path: Path) -> dict[str, int]:
    """Read geographical names from the verified FDMA reference."""

    if sha256(path) != REFERENCE_HASH:
        raise ValueError("Unexpected FDMA reference fingerprint.")

    codes = load_reference(path)
    names: dict[str, int] = {}

    workbook = open_workbook(path, data_only=True)

    try:
        rows = workbook["都道府県コード"].iter_rows(values_only=True)
        next(rows)

        for row in rows:
            if not any(value is not None for value in row):
                continue

            code = normalize_prefecture_code(row[0])
            name = row[1]

            if not isinstance(name, str) or not name:
                raise ValueError(f"Invalid prefecture name: {name!r}.")

            if name in names:
                raise ValueError(f"Duplicate prefecture name: {name!r}.")

            names[name] = code

    finally:
        workbook.close()

    if len(names) != len(codes) or set(names.values()) != codes:
        raise ValueError("Invalid geographical reference correspondence.")

    if names.get("北海道") != 1:
        raise ValueError("Unexpected Hokkaido prefecture correspondence.")

    return names


def study_dates(start: date, end: date) -> tuple[date, ...]:
    """Construct an inclusive, contiguous calendar."""

    if end < start:
        raise ValueError("Reversed study period.")

    return tuple(start + timedelta(days=offset) for offset in range((end - start).days + 1))


def fdma_collection_dates(
    dates: Sequence[date],
) -> frozenset[date]:
    """Restrict the established calendar to FDMA collection months."""

    months = {year: frozenset(collection_months(year)) for year in {day.year for day in dates}}

    return frozenset(day for day in dates if day.month in months[day.year])


def summarize_coverage(
    daily_counts: Sequence[int],
    station_days: Mapping[str, int],
) -> CoverageSummary:
    """Summarize reference coverage over a non-empty calendar."""

    if not daily_counts:
        raise ValueError("Coverage requires a non-empty calendar.")

    days = len(daily_counts)
    covered_days = sum(count > 0 for count in daily_counts)

    if any(count < 0 for count in daily_counts):
        raise ValueError("Negative station count.")

    if any(not 1 <= count <= days for count in station_days.values()):
        raise ValueError("Invalid station-day multiplicity.")

    total_station_days = sum(daily_counts)

    if total_station_days != sum(station_days.values()):
        raise ValueError("Inconsistent station-day totals.")

    return {
        "days": days,
        "covered_days": covered_days,
        "uncovered_days": days - covered_days,
        "coverage_fraction": covered_days / days,
        "minimum_stations": min(daily_counts),
        "maximum_stations": max(daily_counts),
        "mean_stations": mean(daily_counts),
        "station_days": total_station_days,
        "distinct_stations": len(station_days),
        "stable_station_ids": sorted(
            station_id for station_id, count in station_days.items() if count == days
        ),
    }


def profile_coverage(
    versions: list[SurfaceStationVersion],
    prefectures_by_name: Mapping[str, int],
    start: date,
    end: date,
    collection_dates: frozenset[date],
    *,
    reference_sha256: str = SOURCE_SHA256,
) -> CoverageProfile:
    """Calculate daily reference coverage without modifying source data."""

    dates = study_dates(start, end)
    calendar = frozenset(dates)

    if not collection_dates or not collection_dates <= calendar:
        raise ValueError("Invalid FDMA collection calendar.")

    if not prefectures_by_name:
        raise ValueError("Empty geographical reference.")

    if len(set(prefectures_by_name.values())) != len(prefectures_by_name):
        raise ValueError("Duplicate prefecture reference identifiers.")

    collection_indices = frozenset(
        index for index, day in enumerate(dates) if day in collection_dates
    )

    mapped_counts: list[Counter[int]] = [Counter() for _ in dates]

    excluded_counts: list[Counter[MappingStatus]] = [Counter() for _ in dates]

    calendar_station_days: dict[int, Counter[str]] = defaultdict(Counter)
    collection_station_days: dict[int, Counter[str]] = defaultdict(Counter)

    assignments: list[dict[str, object]] = []

    for station_id, station_versions in sorted(group_versions(versions).items()):
        previous_end: date | None = None

        for version in station_versions:
            first = max(start, version.start)
            last = min(end, version.end or end)

            if first > last:
                continue

            if previous_end is not None and first <= previous_end:
                raise ValueError(f"Ambiguous historical station coverage: {station_id!r}.")

            previous_end = last

            status, code = classify_region(
                version.administrative_region,
                prefectures_by_name,
            )

            indices = range(
                (first - start).days,
                (last - start).days + 1,
            )

            assignments.append(
                {
                    "source_station_id": station_id,
                    "station_version_id": version_identifier(
                        version,
                        reference_sha256,
                    ),
                    "reference_source_line": version.source_line,
                    "source_region_label": version.administrative_region,
                    "mapping_status": status.value,
                    "prefecture_code": (
                        canonical_prefecture_code(code) if code is not None else None
                    ),
                    "first_study_date": first.isoformat(),
                    "last_study_date": last.isoformat(),
                }
            )

            if code is None:
                for index in indices:
                    excluded_counts[index][status] += 1

                continue

            calendar_station_days[code][station_id] += len(indices)

            collection_count = 0

            for index in indices:
                mapped_counts[index][code] += 1

                if index in collection_indices:
                    collection_count += 1

            if collection_count:
                collection_station_days[code][station_id] += collection_count

    prefectures: dict[str, PrefectureProfile] = {}

    for name, code in sorted(
        prefectures_by_name.items(),
        key=lambda item: item[1],
    ):
        canonical_code = canonical_prefecture_code(code)

        counts = [daily[code] for daily in mapped_counts]

        prefectures[canonical_code] = {
            "name_ja": name,
            "calendar": summarize_coverage(
                counts,
                calendar_station_days[code],
            ),
            "fdma_collection": summarize_coverage(
                [count for index, count in enumerate(counts) if index in collection_indices],
                collection_station_days[code],
            ),
        }

    daily: list[DailyCoverage] = []

    for day, mapped, excluded in zip(
        dates,
        mapped_counts,
        excluded_counts,
        strict=True,
    ):
        mapped_stations = sum(mapped.values())
        outside_domain = excluded[MappingStatus.OUTSIDE_DOMAIN]
        unresolved = excluded[MappingStatus.UNRESOLVED]

        daily.append(
            {
                "date": day.isoformat(),
                "prefecture_counts": {code: mapped[int(code)] for code in prefectures},
                "mapped_stations": mapped_stations,
                "outside_domain": outside_domain,
                "unresolved": unresolved,
                "active_identifiers": (mapped_stations + outside_domain + unresolved),
            }
        )

    return {
        "calendar_days": len(dates),
        "fdma_collection_days": len(collection_dates),
        "daily": daily,
        "prefectures": prefectures,
        "assignments": assignments,
    }


def main() -> None:
    """Read verified references and persist the research coverage report."""

    prefectures = load_prefecture_names(FDMA_ROOT / REFERENCE)
    versions = load_versions()

    dates = study_dates(STUDY_START, STUDY_END)
    collection = fdma_collection_dates(dates)

    if len(collection) != 2599:
        raise ValueError("Unexpected historical FDMA collection calendar.")

    profile = profile_coverage(
        versions,
        prefectures,
        STUDY_START,
        STUDY_END,
        collection,
        reference_sha256=SOURCE_SHA256,
    )

    report = {
        "scope": "HISTORICAL_SURFACE_REFERENCE_COVERAGE",
        "jma_reference_sha256": SOURCE_SHA256,
        "fdma_reference_sha256": REFERENCE_HASH,
        "period_interpretation": "CANDIDATE_INCLUSIVE",
        "study_start": STUDY_START.isoformat(),
        "study_end": STUDY_END.isoformat(),
        "coverage_kind": "REFERENCE_ONLY",
        **profile,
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

    print("=== JMA HISTORICAL PREFECTURE COVERAGE ===")
    print(f"Calendar days: {profile['calendar_days']}")
    print(f"FDMA collection days: {profile['fdma_collection_days']}")
    print(f"Prefectures: {len(profile['prefectures'])}")
    print(f"Intersecting versions: {len(profile['assignments'])}")

    statuses = Counter(str(assignment["mapping_status"]) for assignment in profile["assignments"])

    print(f"Mapping statuses: {dict(sorted(statuses.items()))}")

    print(
        "\nCODE | PREFECTURE | MIN | MAX | MEAN | "
        "UNCOVERED | FDMA MIN | FDMA MAX | FDMA UNCOVERED | "
        "STABLE | FDMA STABLE"
    )

    for code, prefecture in profile["prefectures"].items():
        full = prefecture["calendar"]
        seasonal = prefecture["fdma_collection"]

        print(
            f"{code} | {prefecture['name_ja']} | "
            f"{full['minimum_stations']} | "
            f"{full['maximum_stations']} | "
            f"{full['mean_stations']:.3f} | "
            f"{full['uncovered_days']} | "
            f"{seasonal['minimum_stations']} | "
            f"{seasonal['maximum_stations']} | "
            f"{seasonal['uncovered_days']} | "
            f"{len(full['stable_station_ids'])} | "
            f"{len(seasonal['stable_station_ids'])}"
        )

    print(f"\nUnresolved station-days: {sum(day['unresolved'] for day in profile['daily'])}")

    print(f"Outside-domain station-days: {sum(day['outside_domain'] for day in profile['daily'])}")

    print(f"\nReport: {REPORT}")


if __name__ == "__main__":
    main()
