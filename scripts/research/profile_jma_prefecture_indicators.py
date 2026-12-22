"""Investigate prefectural weather coverage and descriptive aggregation."""

import gzip
import json
import sqlite3
from collections import Counter, defaultdict
from datetime import date, timedelta
from hashlib import sha256
from itertools import groupby
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TypedDict

from scripts.research.acquire_jma_observations import (
    EXPECTED_PREFECTURES,
    EXPECTED_STATIONS,
    ROOT,
    build_acquisition_plan,
)
from scripts.research.associate_jma_historical_observations import (
    OUTPUT as ASSOCIATION_ROOT,
)
from scripts.research.associate_jma_historical_observations import REFERENCE_FILENAME
from scripts.research.associate_jma_historical_observations import (
    REPORT_FILENAME as ASSOCIATION_REPORT,
)
from scripts.research.jma_acquisition_rules import (
    FIRST_YEAR,
    LAST_YEAR,
    MAX_STATIONS_PER_BATCH,
    expected_dates,
)
from scripts.research.jma_observation_rules import FIELD_NAMES
from scripts.research.jma_prefecture_indicator_rules import (
    POLICIES,
    FieldSummary,
    StationVector,
    network_diameter_km,
    summarize_network,
)
from scripts.research.normalize_jma_historical_observations import (
    DATA_FILENAME as ASSOCIATED_DATA,
)
from scripts.research.normalize_jma_historical_observations import resource_digest
from scripts.research.profile_jma_prefecture_coverage import fdma_collection_dates
from scripts.research.research_io import json_bytes, write_new

OUTPUT = ROOT / "prefecture-indicators"
DATA_FILENAME = "prefecture-days.jsonl.gz"
REPORT_FILENAME = "indicator-profile.json"
EXPECTED_DATES = 3477


class SpatialSummary(TypedDict):
    """Range of contemporaneous network diameters."""

    stations: int
    min_diameter_km: float
    max_diameter_km: float
    max_diameter_date: str


def accumulate_summary(
    totals: dict[str, int | float], summary: FieldSummary, expected: int
) -> None:
    """Accumulate explicit sample support and descriptive sensitivity maxima."""
    count = summary["count"]
    totals["days"] += 1
    totals["eligible_station_days"] += count
    totals["expected_station_days"] += expected
    totals["empty_days"] += int(count == 0)
    totals["full_days"] += int(count == expected)
    totals["single_station_days"] += int(count == 1)

    for field, value in (
        ("maximum_spread", summary["spread"]),
        ("max_leave_one_out_delta", summary["max_leave_one_out_delta"]),
    ):
        if value is not None:
            totals[field] = max(totals[field], value)


def update_difference(
    totals: dict[str, int | float], left: float | None, right: float | None
) -> None:
    """Compare two means only on their common defined support."""
    if left is None or right is None:
        totals["undefined_pairs"] += 1
        return

    delta = abs(left - right)
    totals["defined_pairs"] += 1
    totals["sum_absolute_difference"] += delta
    totals["maximum_absolute_difference"] = max(totals["maximum_absolute_difference"], delta)


def main() -> None:
    """Validate associated data, calculate indicators, and publish research outputs."""
    batches, plan = build_acquisition_plan(MAX_STATIONS_PER_BATCH)
    plan_raw = (ROOT / "acquisition-plan.json").read_bytes()
    if plan_raw != json_bytes(plan):
        raise ValueError("Acquisition plan mismatch.")

    report_raw = (ASSOCIATION_ROOT / ASSOCIATION_REPORT).read_bytes()
    report = json.loads(report_raw)
    input_path = ASSOCIATION_ROOT / ASSOCIATED_DATA
    reference_path = ASSOCIATION_ROOT / REFERENCE_FILENAME

    if (
        report["scope"] != "HISTORICAL_STATION_DAY_ASSOCIATION"
        or report["period_interpretation"] != "CANDIDATE_INCLUSIVE"
        or report["acquisition_plan_sha256"] != sha256(plan_raw).hexdigest()
        or report["data_file"] != ASSOCIATED_DATA
        or report["reference_file"] != REFERENCE_FILENAME
        or report["data_sha256"] != resource_digest(input_path)
        or report["reference_file_sha256"] != resource_digest(reference_path)
    ):
        raise ValueError("Association resource or provenance mismatch.")

    reference_report = json.loads(reference_path.read_bytes())
    if (
        reference_report["scope"] != "HISTORICAL_STATION_REFERENCE_ASSOCIATION"
        or reference_report["period_interpretation"] != "CANDIDATE_INCLUSIVE"
        or reference_report["jma_reference_sha256"] != report["jma_reference_sha256"]
        or reference_report["fdma_reference_sha256"] != report["fdma_reference_sha256"]
    ):
        raise ValueError("Association reference provenance mismatch.")

    references = {record["station_version_id"]: record for record in reference_report["records"]}
    if len(references) != len(reference_report["records"]):
        raise ValueError("Duplicate historical reference identity.")

    by_prefecture: dict[str, set[str]] = defaultdict(set)
    for batch in batches:
        for station in batch.stations:
            by_prefecture[station.prefecture_code].add(station.source_id)

    expected = {code: frozenset(ids) for code, ids in by_prefecture.items()}
    station_codes = {station: code for code, stations in expected.items() for station in stations}
    dates = expected_dates(FIRST_YEAR, LAST_YEAR)
    date_set = frozenset(dates)
    collection = fdma_collection_dates(dates)
    if not collection or not collection <= date_set:
        raise ValueError("Unexpected FDMA collection calendar.")

    if (
        len(station_codes) != EXPECTED_STATIONS
        or sum(len(ids) for ids in expected.values()) != len(station_codes)
        or set(expected) != {f"{code:02d}" for code in range(1, EXPECTED_PREFECTURES + 1)}
        or len(dates) != EXPECTED_DATES
        or len(date_set) != len(dates)
        or report["counts"]["station_days"] != len(station_codes) * len(dates)
    ):
        raise ValueError("Unexpected national investigation domain.")

    # Use temporary SQLite solely to order observations by prefecture and date.
    # The source records are batch-ordered; no assumption about station ordering
    # within a batch or about the physical order of distinct batches is needed.
    counters: Counter[str] = Counter()
    versions: Counter[str] = Counter()
    input_digest = sha256()
    output_digest = sha256()
    summaries: dict[tuple[str, str, str, str, str], dict[str, int | float]] = defaultdict(
        lambda: defaultdict(int)
    )
    differences: dict[tuple[str, str, str, str], dict[str, int | float]] = defaultdict(
        lambda: defaultdict(int)
    )
    spatial: dict[str, SpatialSummary] = {}
    diameter_cache: dict[tuple[str, ...], float] = {}

    with TemporaryDirectory(prefix=".indicators-", dir=ROOT) as temporary:
        stage = Path(temporary) / "prefecture-indicators"
        stage.mkdir()
        connection = sqlite3.connect(Path(temporary) / "ordering.sqlite")
        try:
            connection.execute(
                "CREATE TABLE observations ("
                " prefecture TEXT NOT NULL, observed TEXT NOT NULL,"
                " station TEXT NOT NULL, version TEXT NOT NULL, payload TEXT NOT NULL,"
                " PRIMARY KEY(prefecture, observed, station)) WITHOUT ROWID"
            )

            with gzip.open(input_path, "rb") as source, connection:
                for line in source:
                    input_digest.update(line)
                    record = json.loads(line)
                    station = record["source_station_id"]
                    code = record["prefecture_code"]
                    version = record["station_version_id"]
                    observed_day = date.fromisoformat(record["period_start"])
                    reference = references[version]

                    if (
                        station_codes.get(station) != code
                        or reference["source_station_id"] != station
                        or reference["station_id"] != record["station_id"]
                        or reference["prefecture_code"] != code
                        or observed_day not in date_set
                        or observed_day.isoformat() != record["period_start"]
                        or record["period_end_exclusive"]
                        != (observed_day + timedelta(days=1)).isoformat()
                        or observed_day.isoformat() < reference["valid_from"]
                        or (
                            reference["valid_to_exclusive"] is not None
                            and observed_day.isoformat() >= reference["valid_to_exclusive"]
                        )
                    ):
                        raise ValueError(
                            f"Unexpected station association: {station}, {observed_day}."
                        )

                    flags = record["quality_flags"]
                    if set(flags) != set(FIELD_NAMES):
                        raise ValueError("Unexpected quality field domain.")
                    payload = json.dumps(
                        [
                            [record[field] for field in FIELD_NAMES],
                            [flags[field]["source_quality_code"] for field in FIELD_NAMES],
                            record["primary_quality_eligible"],
                            record["sensitivity_quality_eligible"],
                        ],
                        allow_nan=False,
                        separators=(",", ":"),
                    )
                    connection.execute(
                        "INSERT INTO observations VALUES (?, ?, ?, ?, ?)",
                        (code, observed_day.isoformat(), station, version, payload),
                    )
                    counters["station_days"] += 1
                    versions[version] += 1

            if (
                input_digest.hexdigest() != report["uncompressed_sha256"]
                or dict(versions) != report["station_version_counts"]
                or set(versions) != set(references)
                or counters["station_days"] != report["counts"]["station_days"]
            ):
                raise ValueError("Association content or station-version counts mismatch.")

            output_path = stage / DATA_FILENAME
            cursor = connection.execute(
                "SELECT prefecture, observed, station, version, payload "
                "FROM observations ORDER BY prefecture, observed, station"
            )
            groups = groupby(cursor, key=lambda row: (row[0], row[1]))
            seen: set[tuple[str, str]] = set()

            with (
                output_path.open("xb") as stream,
                gzip.GzipFile(filename="", mode="wb", fileobj=stream, mtime=0) as destination,
            ):
                for (code, observed), rows in groups:
                    vectors: list[StationVector] = []
                    baseline: Counter[str] = Counter()

                    for _, _, station, version, payload in rows:
                        values, codes, primary, sensitivity = json.loads(payload)
                        if not isinstance(primary, bool) or not isinstance(sensitivity, bool):
                            raise ValueError("Invalid station-vector eligibility representation.")
                        baseline["primary"] += primary
                        baseline["sensitivity"] += sensitivity
                        vectors.append(StationVector(station, version, tuple(values), tuple(codes)))

                    policies = summarize_network(vectors, expected[code])
                    for policy in POLICIES:
                        if policies[policy]["joint_count"] != baseline[policy]:
                            raise ValueError(f"Quality baseline mismatch: {code}, {observed}.")
                        counters[f"{policy}_station_days"] += baseline[policy]

                    version_ids = tuple(vector.version_id for vector in vectors)
                    if version_ids not in diameter_cache:
                        coordinates = [
                            (references[v]["latitude"], references[v]["longitude"])
                            for v in version_ids
                        ]
                        diameter_cache[version_ids] = network_diameter_km(coordinates)

                    diameter = diameter_cache[version_ids]
                    entry = spatial.setdefault(
                        code,
                        {
                            "stations": len(expected[code]),
                            "min_diameter_km": diameter,
                            "max_diameter_km": diameter,
                            "max_diameter_date": observed,
                        },
                    )
                    entry["min_diameter_km"] = min(entry["min_diameter_km"], diameter)
                    if diameter > entry["max_diameter_km"]:
                        entry["max_diameter_km"] = diameter
                        entry["max_diameter_date"] = observed

                    on_collection = date.fromisoformat(observed) in collection
                    scopes = ("all", "fdma_collection") if on_collection else ("all",)
                    for scope in scopes:
                        for policy in POLICIES:
                            for mode, fields in (
                                ("fieldwise", policies[policy]["fieldwise"]),
                                ("joint", policies[policy]["joint"]),
                            ):
                                for field, summary in fields.items():
                                    accumulate_summary(
                                        summaries[(scope, code, policy, mode, field)],
                                        summary,
                                        len(expected[code]),
                                    )
                            for field in FIELD_NAMES:
                                update_difference(
                                    differences[
                                        (scope, code, f"{policy}_fieldwise_vs_joint", field)
                                    ],
                                    policies[policy]["fieldwise"][field]["mean"],
                                    policies[policy]["joint"][field]["mean"],
                                )
                        for mode, primary_fields, sensitivity_fields in (
                            (
                                "fieldwise",
                                policies["primary"]["fieldwise"],
                                policies["sensitivity"]["fieldwise"],
                            ),
                            (
                                "joint",
                                policies["primary"]["joint"],
                                policies["sensitivity"]["joint"],
                            ),
                        ):
                            for field in FIELD_NAMES:
                                update_difference(
                                    differences[
                                        (scope, code, f"{mode}_primary_vs_sensitivity", field)
                                    ],
                                    primary_fields[field]["mean"],
                                    sensitivity_fields[field]["mean"],
                                )

                    record = {
                        "prefecture_code": code,
                        "period_start": observed,
                        "fdma_collection_date": on_collection,
                        "expected_stations": len(expected[code]),
                        "station_version_ids": version_ids,
                        "network_diameter_km": diameter,
                        "policies": policies,
                    }
                    encoded = (
                        json.dumps(record, sort_keys=True, allow_nan=False, separators=(",", ":"))
                        + "\n"
                    ).encode("utf-8")
                    destination.write(encoded)
                    output_digest.update(encoded)
                    seen.add((code, observed))
                    counters["prefecture_days"] += 1
                    counters["fdma_collection_prefecture_days"] += int(on_collection)

            expected_groups = {(code, day.isoformat()) for code in expected for day in dates}
            if seen != expected_groups:
                raise ValueError("Incomplete prefecture-day domain.")
            for policy in POLICIES:
                if counters[f"{policy}_station_days"] != report["counts"][f"{policy}_station_days"]:
                    raise ValueError("National joint quality baseline mismatch.")
        finally:
            connection.close()

        result = {
            "scope": "PREFECTURAL_NETWORK_DESCRIPTIVE_INVESTIGATION",
            "interpretation": "EQUAL_WEIGHT_SELECTED_STATIONS_NOT_POPULATION_EXPOSURE",
            "association_report_sha256": sha256(report_raw).hexdigest(),
            "association_data_sha256": report["data_sha256"],
            "association_reference_sha256": report["reference_file_sha256"],
            "counts": dict(counters),
            "data_file": DATA_FILENAME,
            "data_sha256": resource_digest(output_path),
            "uncompressed_sha256": output_digest.hexdigest(),
            "spatial": spatial,
            "coverage": [
                {
                    "scope": scope,
                    "prefecture_code": code,
                    "policy": policy,
                    "mode": mode,
                    "field": field,
                    **totals,
                }
                for (scope, code, policy, mode, field), totals in sorted(summaries.items())
            ],
            "mean_differences": [
                {
                    "scope": scope,
                    "prefecture_code": code,
                    "comparison": comparison,
                    "field": field,
                    **totals,
                }
                for (scope, code, comparison, field), totals in sorted(differences.items())
            ],
        }
        raw_result = json_bytes(result)
        write_new(stage / REPORT_FILENAME, raw_result)

        if OUTPUT.exists():
            if (OUTPUT / REPORT_FILENAME).read_bytes() != raw_result or resource_digest(
                OUTPUT / DATA_FILENAME
            ) != result["data_sha256"]:
                raise ValueError("Existing indicator outputs differ from reproduced results.")
            print("Existing indicator outputs verified.")
        else:
            stage.rename(OUTPUT)

    print("=== PREFECTURAL METEOROLOGICAL INDICATOR INVESTIGATION ===")
    print(json.dumps(dict(counters), indent=2, sort_keys=True))
    print(f"Distinct spatial configurations: {len(diameter_cache)}")
    print(f"Report: {OUTPUT / REPORT_FILENAME}")
    print("HTTP requests: 0")


if __name__ == "__main__":
    main()
