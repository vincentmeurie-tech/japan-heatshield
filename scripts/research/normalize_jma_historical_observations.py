"""Normalise verified national JMA observations without network access."""

import gzip
import json
from collections import Counter
from datetime import date
from hashlib import file_digest, sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.research.acquire_jma_observations import (
    ROOT,
    build_acquisition_plan,
    load_station_name_index,
    verify_existing_batch,
)
from scripts.research.jma_acquisition_rules import MAX_STATIONS_PER_BATCH
from scripts.research.jma_observation_rules import (
    FIELD_NAMES,
    iter_station_days,
    normalize_station_day,
)
from scripts.research.research_io import json_bytes, write_new

OUTPUT = ROOT / "normalization"
DATA_FILENAME = "station-days.jsonl.gz"
REPORT_FILENAME = "normalization-report.json"

EXPECTED_QUALITY = {
    "temperature_mean_c": {
        "0": 8,
        "1": 149,
        "4": 258,
        "5": 1228,
        "8": 537292,
    },
    "temperature_max_c": {
        "0": 8,
        "1": 152,
        "4": 299,
        "5": 2056,
        "8": 536420,
    },
    "temperature_min_c": {
        "0": 8,
        "1": 153,
        "4": 280,
        "5": 1476,
        "8": 537018,
    },
    "relative_humidity_pct": {
        "0": 8,
        "1": 487,
        "4": 1144,
        "5": 1738,
        "8": 535558,
    },
}


def resource_digest(path: Path) -> str:
    """Calculate a resource fingerprint without loading the complete file."""
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def validate_baseline(
    quality: dict[str, Counter[str]],
    counts: Counter[str],
) -> None:
    """Compare the selected national acquisition with its observed baseline."""
    if quality != EXPECTED_QUALITY:
        raise ValueError("Unexpected national measurement quality distribution.")

    expected = {
        "batches": 26,
        "stations": 155,
        "dates": 3477,
        "station_days": 538935,
        "measurement_slots": 2155740,
        "missing_values": 973,
        "missing_homogeneity_fields": 0,
        "primary_station_days": 534181,
        "sensitivity_station_days": 537204,
    }

    if any(counts[key] != value for key, value in expected.items()):
        raise ValueError(f"National baseline mismatch: {dict(counts)}")


def main() -> None:
    """Verify, normalise and publish the research resources locally."""
    batches, plan = build_acquisition_plan(MAX_STATIONS_PER_BATCH)
    plan_raw = (ROOT / "acquisition-plan.json").read_bytes()

    if plan_raw != json_bytes(plan):
        raise ValueError("Existing acquisition plan differs from the verified plan.")

    station_name_index = load_station_name_index()

    keys: set[tuple[str, date]] = set()
    station_ids: set[str] = set()
    dates: set[date] = set()

    quality: dict[str, Counter[str]] = {field: Counter() for field in FIELD_NAMES}

    missing_by_year: Counter[int] = Counter()
    missing_by_station: Counter[str] = Counter()
    missing_by_field: Counter[str] = Counter()

    counts: Counter[str] = Counter()
    resources: list[dict[str, object]] = []
    content_hash = sha256()

    with TemporaryDirectory(
        prefix=".normalization-",
        dir=ROOT,
    ) as temporary:
        stage = Path(temporary) / "normalization"
        stage.mkdir()

        data_path = stage / DATA_FILENAME

        with (
            data_path.open("xb") as stream,
            gzip.GzipFile(
                filename="",
                mode="wb",
                fileobj=stream,
                mtime=0,
            ) as compressed,
        ):
            for batch in batches:
                fingerprint, inspection = verify_existing_batch(
                    ROOT,
                    batch,
                    station_name_index,
                )

                resource = f"{batch.identifier}/data.csv"
                downloaded = inspection.report["source_download_timestamp"]

                if not isinstance(downloaded, str):
                    raise ValueError("Invalid source download timestamp.")

                batch_days = 0

                for day in iter_station_days(batch, inspection):
                    observed = day.observation.observation_date
                    station = day.station.source_id
                    key = (station, observed)

                    if key in keys:
                        raise ValueError(f"Duplicate national observation: {key!r}")

                    keys.add(key)
                    station_ids.add(station)
                    dates.add(observed)

                    batch_days += 1

                    counts["primary_station_days"] += int(day.primary_eligible)

                    counts["sensitivity_station_days"] += int(day.sensitivity_eligible)

                    for field, measurement in zip(
                        FIELD_NAMES,
                        day.observation.measurements,
                        strict=True,
                    ):
                        quality[field][measurement.quality] += 1
                        counts["measurement_slots"] += 1

                        counts["missing_homogeneity_fields"] += int(not measurement.homogeneity)

                        if measurement.value is None:
                            counts["missing_values"] += 1
                            missing_by_year[observed.year] += 1
                            missing_by_station[station] += 1
                            missing_by_field[field] += 1

                    record = normalize_station_day(
                        day,
                        resource,
                        fingerprint,
                        downloaded,
                    )

                    line = (
                        json.dumps(
                            record,
                            ensure_ascii=False,
                            allow_nan=False,
                            separators=(",", ":"),
                            sort_keys=True,
                        )
                        + "\n"
                    ).encode("utf-8")

                    content_hash.update(line)
                    compressed.write(line)

                if batch_days != inspection.report["station_days"]:
                    raise ValueError(f"Normalised batch coverage mismatch: {batch.identifier}")

                counts["batches"] += 1

                resources.append(
                    {
                        "resource": resource,
                        "sha256": fingerprint,
                        "station_days": batch_days,
                    }
                )

                print(
                    f"{batch.identifier}: {batch_days} station-days",
                    flush=True,
                )

        counts["station_days"] = len(keys)
        counts["stations"] = len(station_ids)
        counts["dates"] = len(dates)

        validate_baseline(quality, counts)

        report = {
            "scope": "HISTORICAL_OBSERVATION_NORMALIZATION",
            "station_version_resolution": "PENDING",
            "acquisition_plan_sha256": sha256(plan_raw).hexdigest(),
            "data_file": DATA_FILENAME,
            "data_sha256": resource_digest(data_path),
            "uncompressed_sha256": content_hash.hexdigest(),
            "counts": dict(counts),
            "quality_by_field": {
                field: dict(distribution) for field, distribution in quality.items()
            },
            "missing_by_field": dict(missing_by_field),
            "missing_by_year": dict(missing_by_year),
            "missing_by_station": dict(missing_by_station),
            "resources": resources,
        }

        report_raw = json_bytes(report)

        write_new(
            stage / REPORT_FILENAME,
            report_raw,
        )

        if OUTPUT.exists():
            if (OUTPUT / REPORT_FILENAME).read_bytes() != report_raw or resource_digest(
                OUTPUT / DATA_FILENAME
            ) != report["data_sha256"]:
                raise ValueError("Existing normalisation differs from the reproduced result.")

            print("Existing normalisation verified.")

        else:
            stage.rename(OUTPUT)

    print("\n=== NATIONAL JMA NORMALISATION ===")
    print(json.dumps(dict(counts), indent=2, sort_keys=True))
    print("Physical and value-quality validation: PASS")
    print("National baseline: PASS")
    print("HTTP requests: 0")
    print(f"Report: {OUTPUT / REPORT_FILENAME}")


if __name__ == "__main__":
    main()
