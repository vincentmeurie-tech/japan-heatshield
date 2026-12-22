"""Associate normalised JMA records with historical station configurations."""

import gzip
import json
from collections import Counter, defaultdict
from datetime import date, timedelta
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.research.acquire_jma_observations import ROOT, build_acquisition_plan
from scripts.research.inspect_fdma import REFERENCE, REFERENCE_HASH
from scripts.research.inspect_fdma import ROOT as FDMA_ROOT
from scripts.research.jma_acquisition_rules import (
    FIRST_YEAR,
    LAST_YEAR,
    MAX_STATIONS_PER_BATCH,
    expected_dates,
)
from scripts.research.jma_observation_rules import FIELD_NAMES
from scripts.research.jma_quality_rules import (
    QualityAssessment,
    assess_measurement,
    assess_station_day,
)
from scripts.research.jma_station_association_rules import (
    StationDayState,
    attach_reference,
    compare_station_days,
    documented_element_codes,
    events_in_window,
    resolve_prefecture,
    resolve_version,
)
from scripts.research.normalize_jma_historical_observations import (
    DATA_FILENAME,
    resource_digest,
    validate_baseline,
)
from scripts.research.normalize_jma_historical_observations import OUTPUT as NORMALIZED_ROOT
from scripts.research.normalize_jma_historical_observations import (
    REPORT_FILENAME as NORMALIZATION_REPORT_FILENAME,
)
from scripts.research.normalize_jma_pilot_reference import normalize_version
from scripts.research.profile_jma_prefecture_coverage import load_prefecture_names
from scripts.research.profile_jma_surface_discontinuities import (
    SOURCE_SHA256 as DISCONTINUITY_SHA256,
)
from scripts.research.profile_jma_surface_discontinuities import (
    SurfaceDiscontinuity,
    load_events,
)
from scripts.research.profile_jma_surface_history import (
    SOURCE_SHA256,
    group_versions,
    load_versions,
)
from scripts.research.research_io import json_bytes, write_new
from scripts.research.resolve_jma_pilot_stations import version_identifier

OUTPUT = ROOT / "association"
REFERENCE_FILENAME = "station-versions.json"
REPORT_FILENAME = "association-report.json"


def main() -> None:
    """Verify inputs, associate observations and publish the research outputs."""
    batches, plan = build_acquisition_plan(MAX_STATIONS_PER_BATCH)
    plan_raw = (ROOT / "acquisition-plan.json").read_bytes()
    plan_hash = sha256(plan_raw).hexdigest()

    if plan_raw != json_bytes(plan):
        raise ValueError("Existing acquisition plan differs from the verified plan.")

    normalization_raw = (NORMALIZED_ROOT / NORMALIZATION_REPORT_FILENAME).read_bytes()
    normalization = json.loads(normalization_raw)
    input_path = NORMALIZED_ROOT / DATA_FILENAME

    if (
        normalization["scope"] != "HISTORICAL_OBSERVATION_NORMALIZATION"
        or normalization["station_version_resolution"] != "PENDING"
        or normalization["data_file"] != DATA_FILENAME
        or normalization["acquisition_plan_sha256"] != plan_hash
        or normalization["data_sha256"] != resource_digest(input_path)
    ):
        raise ValueError("Normalisation resource or provenance mismatch.")

    stations = {station.source_id: station for batch in batches for station in batch.stations}

    resources_by_station = {
        station.source_id: f"{batch.identifier}/data.csv"
        for batch in batches
        for station in batch.stations
    }

    resource_hashes = {entry["resource"]: entry["sha256"] for entry in normalization["resources"]}

    if len(resource_hashes) != len(normalization["resources"]) or set(resource_hashes) != set(
        resources_by_station.values()
    ):
        raise ValueError("Unexpected normalised source resource domain.")

    dates = expected_dates(FIRST_YEAR, LAST_YEAR)
    date_set = frozenset(dates)

    prefectures = load_prefecture_names(FDMA_ROOT / REFERENCE)
    grouped = group_versions(load_versions())
    international_to_source = {
        station.international_id: station.source_id for station in stations.values()
    }

    events_by_station: dict[str, list[SurfaceDiscontinuity]] = defaultdict(list)
    documented_events: list[dict[str, object]] = []
    event_counts: Counter[str] = Counter()

    for event in load_events():
        source_id = international_to_source.get(event.station_id)

        if source_id is None or not dates[0] <= event.event_date <= dates[-1]:
            continue

        events_by_station[source_id].append(event)
        on_acquired_date = event.event_date in date_set
        event_counts["acquired_date" if on_acquired_date else "acquisition_gap"] += 1
        codes = documented_element_codes(event)

        if any(code != "0" for code in codes.values()):
            event_counts["nonzero_selected_element"] += 1

        documented_events.append(
            {
                "source_line": event.source_line,
                "source_station_id": source_id,
                "international_station_id": event.station_id,
                "event_date": event.event_date.isoformat(),
                "event_code": event.event_code,
                "element_codes": codes,
                "description": event.description,
                "on_acquired_date": on_acquired_date,
            }
        )

    references: dict[str, dict[str, object]] = {}
    previous: dict[str, StationDayState] = {}
    station_counts: Counter[str] = Counter()
    version_counts: Counter[str] = Counter()
    prefecture_counts: Counter[str] = Counter()
    counts: Counter[str] = Counter()

    quality: dict[str, Counter[str]] = {field: Counter() for field in FIELD_NAMES}
    comparisons: Counter[str] = Counter()
    version_changes: Counter[str] = Counter()
    homogeneity_changes: dict[str, Counter[str]] = {
        relation: Counter() for relation in ("ADJACENT", "ACQUISITION_GAP")
    }
    unevaluated: dict[str, Counter[str]] = {
        relation: Counter() for relation in ("ADJACENT", "ACQUISITION_GAP")
    }
    findings: list[dict[str, object]] = []

    input_hash = sha256()
    output_hash = sha256()

    with TemporaryDirectory(prefix=".association-", dir=ROOT) as temporary:
        stage = Path(temporary) / "association"
        stage.mkdir()
        output_path = stage / DATA_FILENAME

        with (
            gzip.open(input_path, "rb") as source,
            output_path.open("xb") as stream,
            gzip.GzipFile(filename="", mode="wb", fileobj=stream, mtime=0) as destination,
        ):
            for line in source:
                input_hash.update(line)
                record = json.loads(line)

                source_id = record["source_station_id"]
                station = stations.get(source_id)
                observed = date.fromisoformat(record["period_start"])

                if station is None:
                    raise ValueError(f"Unknown station: {source_id!r}.")

                index = station_counts[source_id]

                if (
                    index >= len(dates)
                    or observed != dates[index]
                    or record["period_start"] != observed.isoformat()
                    or record["period_end_exclusive"] != (observed + timedelta(days=1)).isoformat()
                    or record["planned_prefecture_code"] != station.prefecture_code
                    or record["station_network"] != "JMA:SURFACE"
                    or record["available_at"] is not None
                ):
                    raise ValueError(
                        f"Unexpected observation identity or period: {source_id}, {observed}."
                    )

                metadata = record["source_metadata"]
                resource = resources_by_station[source_id]

                if (
                    metadata["observation_resource"] != resource
                    or metadata["observation_sha256"] != resource_hashes[resource]
                ):
                    raise ValueError(
                        f"Observation source provenance mismatch: {source_id}, {observed}."
                    )

                version = resolve_version(grouped.get(source_id, []), source_id, observed)
                identifier = version_identifier(version, SOURCE_SHA256)

                if identifier not in references:
                    reference = normalize_version(version, SOURCE_SHA256)
                    reference["prefecture_code"] = resolve_prefecture(
                        version,
                        prefectures,
                        station.prefecture_code,
                    )
                    references[identifier] = reference

                reference = references[identifier]
                enriched = attach_reference(record, reference)

                flags = record["quality_flags"]
                if set(flags) != set(FIELD_NAMES):
                    raise ValueError("Unexpected observation quality field domain.")

                assessments: list[QualityAssessment] = []
                segments: list[str] = []

                for field in FIELD_NAMES:
                    code = flags[field]["source_quality_code"]
                    segment = flags[field]["source_homogeneity_number"]
                    value = record[field]

                    if not isinstance(code, str) or not isinstance(segment, str):
                        raise ValueError("Invalid source quality or homogeneity representation.")

                    if segment and (
                        not segment.isascii() or not segment.isdigit() or int(segment) <= 0
                    ):
                        raise ValueError("Invalid source homogeneity number.")

                    assessments.append(assess_measurement(value, code))
                    segments.append(segment)
                    quality[field][code] += 1
                    counts["measurement_slots"] += 1
                    counts["missing_values"] += int(value is None)
                    counts["missing_homogeneity_fields"] += int(not segment)

                primary, sensitivity = assess_station_day(tuple(assessments))

                if (
                    record["primary_quality_eligible"] is not primary
                    or record["sensitivity_quality_eligible"] is not sensitivity
                ):
                    raise ValueError("Normalised observation quality eligibility mismatch.")

                state = StationDayState(source_id, observed, identifier, tuple(segments))

                if source_id in previous:
                    prior = previous[source_id]
                    transition = compare_station_days(prior, state)
                    relation = transition["relation"]
                    changes = transition["homogeneity_changes"]
                    missing = transition["unevaluated_fields"]
                    comparisons[relation] += 1
                    version_changes[relation] += int(transition["version_changed"])
                    homogeneity_changes[relation].update(changes.keys())
                    unevaluated[relation].update(missing)

                    if transition["version_changed"] or changes or missing:
                        window = events_in_window(
                            events_by_station.get(source_id, []),
                            prior.observation_date,
                            observed,
                        )
                        findings.append(
                            {
                                **transition,
                                "window_event_source_lines": [
                                    event.source_line for event in window
                                ],
                                "nonzero_event_lines_by_changed_field": {
                                    field: [
                                        event.source_line
                                        for event in window
                                        if documented_element_codes(event)[field] != "0"
                                    ]
                                    for field in changes
                                },
                            }
                        )

                previous[source_id] = state
                station_counts[source_id] += 1
                version_counts[identifier] += 1
                prefecture_counts[station.prefecture_code] += 1
                counts["station_days"] += 1
                counts["primary_station_days"] += int(primary)
                counts["sensitivity_station_days"] += int(sensitivity)

                encoded = (
                    json.dumps(
                        enriched,
                        ensure_ascii=False,
                        allow_nan=False,
                        separators=(",", ":"),
                        sort_keys=True,
                    )
                    + "\n"
                ).encode("utf-8")
                output_hash.update(encoded)
                destination.write(encoded)

                if counts["station_days"] % 100000 == 0:
                    print(f"Associated station-days: {counts['station_days']}", flush=True)

        if input_hash.hexdigest() != normalization["uncompressed_sha256"]:
            raise ValueError("Normalised content fingerprint mismatch.")

        if station_counts != Counter({source_id: len(dates) for source_id in stations}):
            raise ValueError("Incomplete national station-day association.")

        if set(prefecture_counts) != {station.prefecture_code for station in stations.values()}:
            raise ValueError("Incomplete prefectural observation domain.")

        counts["stations"] = len(station_counts)
        counts["dates"] = len(dates)
        counts["batches"] = len(resource_hashes)
        validate_baseline(quality, counts)

        if quality != normalization["quality_by_field"]:
            raise ValueError("Normalisation quality distribution mismatch.")

        if any(normalization["counts"][key] != value for key, value in counts.items()):
            raise ValueError("Normalisation baseline report mismatch.")

        expected_adjacent = sum((b - a).days == 1 for a, b in zip(dates, dates[1:], strict=False))
        expected_gaps = len(dates) - 1 - expected_adjacent

        if comparisons != Counter(
            {
                "ADJACENT": expected_adjacent * len(stations),
                "ACQUISITION_GAP": expected_gaps * len(stations),
            }
        ):
            raise ValueError("Unexpected station-day comparison coverage.")

        reference_raw = json_bytes(
            {
                "scope": "HISTORICAL_STATION_REFERENCE_ASSOCIATION",
                "jma_reference_sha256": SOURCE_SHA256,
                "fdma_reference_sha256": REFERENCE_HASH,
                "period_interpretation": "CANDIDATE_INCLUSIVE",
                "elevation_interpretation": "UNRESOLVED",
                "records": [references[key] for key in sorted(references)],
            }
        )

        write_new(stage / REFERENCE_FILENAME, reference_raw)

        report = {
            "scope": "HISTORICAL_STATION_DAY_ASSOCIATION",
            "period_interpretation": "CANDIDATE_INCLUSIVE",
            "normalization_report_sha256": sha256(normalization_raw).hexdigest(),
            "normalization_data_sha256": normalization["data_sha256"],
            "acquisition_plan_sha256": plan_hash,
            "jma_reference_sha256": SOURCE_SHA256,
            "fdma_reference_sha256": REFERENCE_HASH,
            "discontinuity_reference_sha256": DISCONTINUITY_SHA256,
            "data_file": DATA_FILENAME,
            "data_sha256": resource_digest(output_path),
            "uncompressed_sha256": output_hash.hexdigest(),
            "reference_file": REFERENCE_FILENAME,
            "reference_file_sha256": sha256(reference_raw).hexdigest(),
            "counts": dict(counts),
            "distinct_station_versions": len(references),
            "distinct_prefectures": len(prefecture_counts),
            "station_version_counts": dict(version_counts),
            "prefecture_counts": dict(prefecture_counts),
            "comparison_counts": dict(comparisons),
            "version_change_counts": dict(version_changes),
            "homogeneity_changes_by_field": homogeneity_changes,
            "unevaluated_comparisons_by_field": unevaluated,
            "event_window_interpretation": "PREVIOUS_DATE_EXCLUSIVE_CURRENT_DATE_INCLUSIVE",
            "documented_event_counts": dict(event_counts),
            "documented_events": documented_events,
            "transition_findings": findings,
        }

        report_raw = json_bytes(report)
        write_new(stage / REPORT_FILENAME, report_raw)

        if OUTPUT.exists():
            if (
                (OUTPUT / REPORT_FILENAME).read_bytes() != report_raw
                or resource_digest(OUTPUT / DATA_FILENAME) != report["data_sha256"]
                or resource_digest(OUTPUT / REFERENCE_FILENAME) != report["reference_file_sha256"]
            ):
                raise ValueError("Existing association differs from the reproduced result.")

            print("Existing association verified.")
        else:
            stage.rename(OUTPUT)

    print("\n=== NATIONAL JMA ASSOCIATION ===")
    print(f"Resolved station-days: {counts['station_days']}")
    print(f"Distinct station versions: {len(references)}")
    print(f"Distinct prefectures: {len(prefecture_counts)}")
    print(f"Comparisons: {dict(comparisons)}")
    print(f"Version changes: {dict(version_changes)}")
    print(f"Homogeneity changes: {homogeneity_changes}")
    print(f"Documented event counts: {dict(event_counts)}")
    print("Association and quality baseline: PASS")
    print("HTTP requests: 0")
    print(f"Report: {OUTPUT / REPORT_FILENAME}")


if __name__ == "__main__":
    main()
