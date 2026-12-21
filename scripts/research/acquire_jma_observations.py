"""Acquire historical JMA daily resources using the calibrated download protocol."""

import argparse
import json
from collections import defaultdict
from collections.abc import Callable, Mapping
from dataclasses import asdict, dataclass
from datetime import UTC, date, datetime
from hashlib import sha256
from pathlib import Path
from time import sleep
from urllib.request import Request, urlopen

from scripts.research.jma_acquisition_rules import (
    FIRST_YEAR,
    LAST_YEAR,
    MAX_STATIONS_PER_BATCH,
    Batch,
    BatchInspection,
    expected_dates,
    inspect_batch_csv,
    normalize_station_name,
    plan_batches,
    request_body,
    select_stations,
    validate_batch_csv,
)
from scripts.research.profile_jma_surface_history import (
    SOURCE_SHA256,
    load_versions,
)

REFERENCE_ROOT = Path("data/raw/jma/reference")
ROOT = Path("data/raw/jma/observations/daily/historical")

COVERAGE_REPORT = REFERENCE_ROOT / "prefecture-coverage-profile.json"
RECONCILIATION_REPORT = REFERENCE_ROOT / "network-reconciliation-report.json"

ENDPOINT = "https://www.data.jma.go.jp/risk/obsdl/show/table"

EXPECTED_STATIONS = 155
EXPECTED_PREFECTURES = 47

REQUEST_TIMEOUT_SECONDS = 120
REQUEST_INTERVAL_SECONDS = 10


@dataclass(frozen=True, slots=True)
class Download:
    """An acquired HTTP response and its transport metadata."""

    content: bytes
    retrieved_at: str
    content_type: str
    content_disposition: str
    status: int


def fetch(body: bytes) -> Download:
    """Perform one HTTP request without automatic retries."""
    request = Request(
        ENDPOINT,
        data=body,
        headers={
            "Content-Type": "application/x-www-form-urlencoded",
            "Origin": "https://www.data.jma.go.jp",
            "Referer": "https://www.data.jma.go.jp/risk/obsdl/",
            "User-Agent": "JapanHeatShield/0.1 (research data acquisition)",
        },
        method="POST",
    )

    with urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
        if response.geturl() != ENDPOINT:
            raise ValueError("Unexpected acquisition endpoint after redirect.")

        content = response.read()

        return Download(
            content=content,
            retrieved_at=datetime.now(UTC).isoformat(),
            content_type=response.headers.get_content_type(),
            content_disposition=response.headers.get("Content-Disposition", ""),
            status=response.status,
        )


def json_bytes(value: object) -> bytes:
    """Serialize a structured report deterministically."""
    return (
        json.dumps(
            value,
            ensure_ascii=False,
            indent=2,
            sort_keys=True,
        )
        + "\n"
    ).encode("utf-8")


def write_new(path: Path, content: bytes) -> None:
    """Create a resource without overwriting existing bytes."""
    with path.open("xb") as stream:
        stream.write(content)


def finalize_batch(
    directory: Path,
    batch: Batch,
    station_name_index: Mapping[str, frozenset[str]],
) -> dict[str, object]:
    """Validate preserved acquisition resources and finalize their manifest."""
    manifest_path = directory / "manifest.json"

    if manifest_path.exists():
        raise ValueError(f"Acquisition already finalized: {directory}")

    body = (directory / "request.form").read_bytes()
    raw = (directory / "data.csv").read_bytes()

    metadata = json.loads((directory / "response.json").read_text(encoding="utf-8"))

    if body != request_body(batch):
        raise ValueError("Acquisition request differs from the planned request.")

    if (
        metadata["batch_id"] != batch.identifier
        or metadata["endpoint"] != ENDPOINT
        or metadata["method"] != "POST"
        or metadata["request_sha256"] != sha256(body).hexdigest()
        or metadata["resource_sha256"] != sha256(raw).hexdigest()
        or metadata["size_bytes"] != len(raw)
    ):
        raise ValueError("Acquisition metadata mismatch.")

    if metadata["status"] != 200:
        raise ValueError(f"Unexpected HTTP status: {metadata['status']}")

    if metadata["content_type"] != "application/octet-stream":
        raise ValueError(f"Unexpected content type: {metadata['content_type']}")

    if metadata["content_disposition"].split(";", 1)[0].strip().lower() != "attachment":
        raise ValueError("Expected an attachment response.")

    validation = validate_batch_csv(
        raw,
        batch,
        station_name_index,
    )

    manifest: dict[str, object] = {
        **metadata,
        "validation": validation,
    }

    temporary = directory / "manifest.json.part"

    write_new(temporary, json_bytes(manifest))
    temporary.rename(manifest_path)

    return manifest


def verify_existing_batch(
    root: Path,
    batch: Batch,
    station_name_index: Mapping[str, frozenset[str]],
) -> tuple[str, BatchInspection]:
    """Verify a completed acquisition without performing an HTTP request."""
    directory = root / batch.identifier

    request_path = directory / "request.form"
    source_path = directory / "data.csv"
    manifest_path = directory / "manifest.json"

    if not all(path.is_file() for path in (request_path, source_path, manifest_path)):
        raise ValueError(f"Incomplete acquisition: {directory}. Manual assessment required.")

    body = request_body(batch)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    raw = source_path.read_bytes()
    fingerprint = sha256(raw).hexdigest()

    if request_path.read_bytes() != body:
        raise ValueError(f"Existing request mismatch: {directory}")

    if (
        manifest["batch_id"] != batch.identifier
        or manifest["endpoint"] != ENDPOINT
        or manifest["request_sha256"] != sha256(body).hexdigest()
        or manifest["resource_sha256"] != fingerprint
        or manifest["size_bytes"] != len(raw)
        or manifest["status"] != 200
        or manifest["content_type"] != "application/octet-stream"
        or manifest["content_disposition"].split(";", 1)[0].strip().lower() != "attachment"
    ):
        raise ValueError(f"Existing acquisition provenance mismatch: {directory}")

    inspection = inspect_batch_csv(
        raw,
        batch,
        station_name_index,
    )

    if manifest["validation"] != inspection.report:
        raise ValueError(f"Existing acquisition validation mismatch: {directory}")

    return fingerprint, inspection


def acquire_batch(
    root: Path,
    batch: Batch,
    station_name_index: Mapping[str, frozenset[str]],
    transport: Callable[[bytes], Download],
) -> bool:
    """Acquire one batch or verify an existing completed acquisition."""
    directory = root / batch.identifier

    if directory.exists():
        verify_existing_batch(
            root,
            batch,
            station_name_index,
        )
        return False

    body = request_body(batch)
    request_path = directory / "request.form"
    source_path = directory / "data.csv"

    directory.mkdir()
    write_new(request_path, body)

    download = transport(body)

    write_new(source_path, download.content)

    metadata = {
        "batch_id": batch.identifier,
        "endpoint": ENDPOINT,
        "method": "POST",
        "request_sha256": sha256(body).hexdigest(),
        "resource_sha256": sha256(download.content).hexdigest(),
        "size_bytes": len(download.content),
        "retrieved_at": download.retrieved_at,
        "content_type": download.content_type,
        "content_disposition": download.content_disposition,
        "status": download.status,
        "transport_metadata_origin": "HTTP_RESPONSE",
        "content_disposition_complete": True,
    }

    write_new(
        directory / "response.json",
        json_bytes(metadata),
    )

    finalize_batch(
        directory,
        batch,
        station_name_index,
    )

    return True


def load_station_name_index() -> dict[str, frozenset[str]]:
    """Construct the name index from the verified historical reference."""
    candidates: dict[str, set[str]] = defaultdict(set)

    for version in load_versions():
        if version.name_ja:
            candidates[normalize_station_name(version.name_ja)].add(version.station_id)

    return {name: frozenset(identifiers) for name, identifiers in candidates.items()}


def build_acquisition_plan(
    batch_size: int,
) -> tuple[tuple[Batch, ...], dict[str, object]]:
    """Construct the acquisition plan from the verified reference reports."""
    coverage_raw = COVERAGE_REPORT.read_bytes()
    reconciliation_raw = RECONCILIATION_REPORT.read_bytes()

    coverage = json.loads(coverage_raw)
    reconciliation = json.loads(reconciliation_raw)

    if (
        coverage["scope"] != "HISTORICAL_SURFACE_REFERENCE_COVERAGE"
        or coverage["coverage_kind"] != "REFERENCE_ONLY"
        or coverage["period_interpretation"] != "CANDIDATE_INCLUSIVE"
        or coverage["jma_reference_sha256"] != SOURCE_SHA256
    ):
        raise ValueError("Unexpected geographical coverage report.")

    if date.fromisoformat(coverage["study_start"]) > date(FIRST_YEAR, 4, 1) or date.fromisoformat(
        coverage["study_end"]
    ) < date(LAST_YEAR, 9, 30):
        raise ValueError("Acquisition period exceeds the examined reference domain.")

    surface_reconciliation = reconciliation["surface_identifier_reconciliation"]

    if not surface_reconciliation["candidate_bijection"]:
        raise ValueError("Surface identifier correspondence is not established.")

    stable_by_prefecture = {
        code: record["calendar"]["stable_station_ids"]
        for code, record in coverage["prefectures"].items()
    }

    if set(stable_by_prefecture) != {f"{code:02d}" for code in range(1, EXPECTED_PREFECTURES + 1)}:
        raise ValueError("Unexpected prefectural acquisition domain.")

    stations = select_stations(
        stable_by_prefecture,
        surface_reconciliation["mapping"],
    )

    if len(stations) != EXPECTED_STATIONS:
        raise ValueError("Unexpected historical stable network size.")

    batches = plan_batches(stations, batch_size)
    dates = expected_dates(FIRST_YEAR, LAST_YEAR)

    station_days = len(stations) * len(dates)
    measurement_slots = 4 * station_days

    plan = {
        "scope": "HISTORICAL_STABLE_SURFACE_NETWORK_ACQUISITION",
        "endpoint": ENDPOINT,
        "jma_reference_sha256": SOURCE_SHA256,
        "coverage_report_sha256": sha256(coverage_raw).hexdigest(),
        "reconciliation_report_sha256": sha256(reconciliation_raw).hexdigest(),
        "identifier_correspondence": "CANDIDATE_REQUIRING_RESPONSE_VALIDATION",
        "first_year": FIRST_YEAR,
        "last_year": LAST_YEAR,
        "annual_period_start": "04-01",
        "annual_period_end_inclusive": "09-30",
        "batch_size": batch_size,
        "stations": len(stations),
        "dates": len(dates),
        "station_days": station_days,
        "measurement_slots": measurement_slots,
        "batches": [asdict(batch) for batch in batches],
    }

    return batches, plan


def main() -> None:
    """Construct and optionally execute the historical acquisition plan."""
    parser = argparse.ArgumentParser(description=__doc__)

    parser.add_argument(
        "--batch-size",
        type=int,
        default=MAX_STATIONS_PER_BATCH,
    )

    parser.add_argument(
        "--acquire",
        action="store_true",
        help="Perform HTTP acquisition instead of planning only.",
    )

    parser.add_argument(
        "--max-new-batches",
        type=int,
        default=1,
        help="Maximum number of new HTTP requests during this execution.",
    )

    parser.add_argument(
        "--recover-batch",
        type=int,
        help="Finalize a preserved batch without performing an HTTP request.",
    )

    args = parser.parse_args()

    if args.acquire and args.recover_batch is not None:
        parser.error("--acquire and --recover-batch are mutually exclusive.")

    if args.max_new_batches < 1:
        parser.error("--max-new-batches must be positive.")

    batches, plan = build_acquisition_plan(args.batch_size)
    dates = expected_dates(FIRST_YEAR, LAST_YEAR)

    print("=== JMA HISTORICAL ACQUISITION PLAN ===")
    print(f"Prefectures: {EXPECTED_PREFECTURES}")
    print(f"Stations: {plan['stations']}")
    print(f"Observation dates: {plan['dates']}")
    print(f"Station-days: {plan['station_days']}")
    print(f"Measurement slots: {plan['measurement_slots']}")
    print(f"Batches: {len(batches)}")

    print("\nBATCH | STATIONS | MEASUREMENTS | HTTP IDENTIFIERS")

    for batch in batches:
        identifiers = ", ".join(station.http_id for station in batch.stations)

        print(
            f"{batch.identifier} | "
            f"{len(batch.stations)} | "
            f"{len(batch.stations) * len(dates) * 4} | "
            f"{identifiers}"
        )

    if not args.acquire and args.recover_batch is None:
        print("\nPlanning only. No HTTP requests performed.")
        return

    station_name_index = load_station_name_index()

    ROOT.mkdir(parents=True, exist_ok=True)

    plan_path = ROOT / "acquisition-plan.json"
    if args.recover_batch is not None and not plan_path.is_file():
        raise ValueError("Recovery requires an existing acquisition plan.")
    serialized_plan = json_bytes(plan)

    if plan_path.exists():
        if plan_path.read_bytes() != serialized_plan:
            raise ValueError("Existing acquisition plan differs from current plan.")
    else:
        write_new(plan_path, serialized_plan)

    if args.recover_batch is not None:
        if not 1 <= args.recover_batch <= len(batches):
            parser.error("Recovery batch number outside the acquisition plan.")

        batch = batches[args.recover_batch - 1]

        manifest = finalize_batch(
            ROOT / batch.identifier,
            batch,
            station_name_index,
        )

        print("\n=== OFFLINE BATCH RECOVERY ===")
        print(json.dumps(manifest, ensure_ascii=False, indent=2))
        print("Recovery: PASS")
        print("HTTP requests: 0")

        return

    acquired = 0
    verified = 0

    for batch in batches:
        if acquired >= args.max_new_batches:
            break

        directory = ROOT / batch.identifier

        if not directory.exists() and acquired:
            sleep(REQUEST_INTERVAL_SECONDS)

        created = acquire_batch(
            ROOT,
            batch,
            station_name_index,
            fetch,
        )

        if created:
            acquired += 1
            print(f"{batch.identifier}: ACQUIRED", flush=True)
        else:
            verified += 1
            print(f"{batch.identifier}: VERIFIED", flush=True)

    print("\n=== ACQUISITION SUMMARY ===")
    print(f"New batches: {acquired}")
    print(f"Previously acquired batches verified: {verified}")


if __name__ == "__main__":
    main()
