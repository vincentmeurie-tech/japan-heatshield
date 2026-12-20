"""Associate verified JMA pilot station versions with FDMA prefectures."""

import json
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

from scripts.research.fdma_validation_rules import (
    normalize_prefecture_code,
)
from scripts.research.inspect_fdma import (
    REFERENCE,
    REFERENCE_HASH,
    load_reference,
    open_workbook,
    sha256,
)
from scripts.research.inspect_fdma import (
    ROOT as FDMA_ROOT,
)
from scripts.research.inspect_jma_observations import (
    PILOTS,
    ROOT,
)
from scripts.research.normalize_jma_pilot_observations import (
    REPORT as OBSERVATION_REPORT,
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
    load_versions,
)
from scripts.research.resolve_jma_pilot_stations import (
    STATION_CORRESPONDENCES,
    station_identifier,
    version_identifier,
)

REPORT = ROOT / "pilot-prefecture-mapping-report.json"

# Explicit administrative correspondences for the inspected pilot stations.
PREFECTURE_BY_STATION: dict[str, tuple[int, str]] = {
    "412": (1, "北海道"),
    "662": (13, "東京都"),
    "772": (27, "大阪府"),
    "936": (47, "沖縄県"),
}

EXPECTED_PREFECTURE_COUNTS = {
    1: 62,
    13: 123,
    27: 62,
    47: 62,
}


def canonical_prefecture_code(value: object) -> str:
    """Represent a validated prefecture identifier using two digits."""
    return f"{normalize_prefecture_code(value):02d}"


def load_verified_prefecture_reference(
    path: Path,
) -> frozenset[int]:
    """Verify the FDMA reference and relevant prefecture names."""
    if sha256(path) != REFERENCE_HASH:
        raise ValueError("Unexpected FDMA reference fingerprint.")

    codes = load_reference(path)

    expected_names = {code: name for code, name in PREFECTURE_BY_STATION.values()}

    observed_names: dict[int, str] = {}

    workbook = open_workbook(path, data_only=True)

    try:
        rows = workbook["都道府県コード"].iter_rows(values_only=True)
        next(rows)

        for row in rows:
            if not any(value is not None for value in row):
                continue

            code = normalize_prefecture_code(row[0])

            if code not in expected_names:
                continue

            name = row[1]

            if not isinstance(name, str):
                raise ValueError(f"Invalid prefecture name for code {code}.")

            observed_names[code] = name

    finally:
        workbook.close()

    if observed_names != expected_names:
        raise ValueError("Unexpected FDMA prefecture names.")

    return codes


def resolve_prefecture_code(
    station_id: str,
    station_name: str,
    historical_region: str,
    reference_codes: frozenset[int],
) -> int:
    """Resolve an authorized pilot station to a prefecture."""
    correspondence = PREFECTURE_BY_STATION.get(station_id)

    if correspondence is None:
        raise ValueError(f"Unauthorized pilot station: {station_id!r}.")

    matching_station_ids = {
        expected_id
        for (_, name), (expected_id, regions) in STATION_CORRESPONDENCES.items()
        if name == station_name and historical_region in regions
    }

    if matching_station_ids != {station_id}:
        raise ValueError(
            "Unexpected historical station identity or region: "
            f"{station_id!r}, {station_name!r}, "
            f"{historical_region!r}."
        )

    code, _ = correspondence

    code = normalize_prefecture_code(code)

    if code not in reference_codes:
        raise ValueError(f"Prefecture code outside verified reference: {code}.")

    return code


def expected_station_days() -> set[tuple[str, date]]:
    """Construct the established pilot station-day domain."""
    keys: set[tuple[str, date]] = set()

    for _, start, end, stations, _ in PILOTS:
        for region, name in stations:
            station_id, _ = STATION_CORRESPONDENCES[(region, name)]

            for offset in range((end - start).days + 1):
                key = station_id, start + timedelta(days=offset)

                if key in keys:
                    raise ValueError("Duplicate expected pilot key.")

                keys.add(key)

    return keys


def main() -> None:
    """Establish and verify the pilot geographical correspondences."""
    prefecture_path = FDMA_ROOT / REFERENCE

    prefecture_codes = load_verified_prefecture_reference(
        prefecture_path,
    )

    reference = json.loads(REFERENCE_REPORT.read_text(encoding="utf-8"))

    observations = json.loads(OBSERVATION_REPORT.read_text(encoding="utf-8"))

    for report in (reference, observations):
        if report["reference_sha256"] != SOURCE_SHA256:
            raise ValueError("Unexpected JMA reference fingerprint.")

        if report["period_interpretation"] != "CANDIDATE_INCLUSIVE":
            raise ValueError("Unexpected historical period interpretation.")

    versions = load_versions()

    versions_by_id = {version_identifier(version, SOURCE_SHA256): version for version in versions}

    mappings: dict[str, dict[str, object]] = {}
    codes_by_version: dict[str, int] = {}

    for record in reference["records"]:
        identifier = record["station_version_id"]

        if identifier in mappings:
            raise ValueError("Duplicate station version mapping.")

        version = versions_by_id.get(identifier)

        if version is None:
            raise ValueError("Unknown historical station version.")

        if record != normalize_version(version, SOURCE_SHA256):
            raise ValueError("Normalized station reference mismatch.")

        code = resolve_prefecture_code(
            version.station_id,
            version.name_ja,
            version.administrative_region,
            prefecture_codes,
        )

        _, prefecture_name = PREFECTURE_BY_STATION[version.station_id]

        codes_by_version[identifier] = code

        mappings[identifier] = {
            "station_id": station_identifier(version),
            "station_version_id": identifier,
            "source_station_id": version.station_id,
            "source_region_label": version.administrative_region,
            "prefecture_code": canonical_prefecture_code(code),
            "fdma_prefecture_code": code,
            "prefecture_name_ja": prefecture_name,
            "valid_from": record["valid_from"],
            "valid_to_exclusive": record["valid_to_exclusive"],
            "mapping_method": "DOCUMENTED_ADMINISTRATIVE_CORRESPONDENCE",
            "jma_reference_sha256": SOURCE_SHA256,
            "jma_reference_source_line": version.source_line,
            "fdma_reference_sha256": REFERENCE_HASH,
        }

    if len(mappings) != EXPECTED_VERSIONS:
        raise ValueError("Unexpected station version mapping count.")

    counts: Counter[int] = Counter()

    observed_keys: set[tuple[str, date]] = set()
    observed_stations: set[str] = set()
    observed_versions: set[str] = set()

    for record in observations["records"]:
        identifier = record["station_version_id"]

        if identifier not in mappings:
            raise ValueError("Observation has no prefecture mapping.")

        version = versions_by_id[identifier]

        if record["station_id"] != station_identifier(version):
            raise ValueError("Observation station identity mismatch.")

        observed_date = date.fromisoformat(record["period_start"])

        if not version.active_on(observed_date):
            raise ValueError("Mapping is not applicable to observation date.")

        expected_end = (observed_date + timedelta(days=1)).isoformat()

        if record["period_end_exclusive"] != expected_end:
            raise ValueError("Unexpected observation period.")

        key = version.station_id, observed_date

        if key in observed_keys:
            raise ValueError(f"Duplicate station-day key: {key!r}")

        observed_keys.add(key)
        observed_stations.add(version.station_id)
        observed_versions.add(identifier)

        counts[codes_by_version[identifier]] += 1

    if observed_keys != expected_station_days():
        raise ValueError("Unexpected pilot geographical or temporal coverage.")

    if len(observed_keys) != EXPECTED_STATION_DAYS:
        raise ValueError("Unexpected station-day count.")

    if len(observed_stations) != EXPECTED_STATIONS:
        raise ValueError("Unexpected station count.")

    if observed_versions != set(mappings):
        raise ValueError("Incomplete station version mapping coverage.")

    if dict(counts) != EXPECTED_PREFECTURE_COUNTS:
        raise ValueError("Unexpected prefecture observation distribution.")

    report = {
        "scope": "PILOT_PREFECTURE_MAPPING",
        "jma_reference_sha256": SOURCE_SHA256,
        "fdma_reference_sha256": REFERENCE_HASH,
        "period_interpretation": "CANDIDATE_INCLUSIVE",
        "mapping_method": "DOCUMENTED_ADMINISTRATIVE_CORRESPONDENCE",
        "station_days": len(observed_keys),
        "distinct_stations": len(observed_stations),
        "distinct_station_versions": len(mappings),
        "distinct_prefectures": len(counts),
        "prefecture_counts": {
            canonical_prefecture_code(code): count for code, count in sorted(counts.items())
        },
        "mappings": [mappings[identifier] for identifier in sorted(mappings)],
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

    print("=== JMA PILOT PREFECTURE MAPPING ===")
    print(f"FDMA reference prefectures: {len(prefecture_codes)}")
    print(f"Mapped station-days: {len(observed_keys)}")
    print(f"Distinct stations: {len(observed_stations)}")
    print(f"Mapped station versions: {len(mappings)}")
    print(f"Distinct prefectures: {len(counts)}")

    print("\nPREFECTURE | STATION-DAYS")

    for code, count in sorted(counts.items()):
        print(f"{canonical_prefecture_code(code)} | {count}")

    print(f"\nReport: {REPORT}")


if __name__ == "__main__":
    main()
