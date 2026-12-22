"""Profile preserved MOE WBGT samples without network access or imputation."""

from datetime import datetime, timedelta
from hashlib import sha256
from pathlib import Path
from typing import cast
from urllib.parse import urlparse

from scripts.research.moe_wbgt_resources import RESOURCE_PINS
from scripts.research.moe_wbgt_rules import parse_response, parse_station_master, summarize_survey
from scripts.research.research_io import json_bytes, strict_json_loads, write_new

ROOT = Path("data/raw/moe/wbgt")
OUTPUT = Path("artifacts/research/moe/wbgt/pilot/survey-profile.json")
SURVEYS = (
    ("2010/pilot/tokyo-august.json", 44, datetime(2010, 8, 1)),
    ("2015/pilot/tokyo-august.json", 44, datetime(2015, 8, 1)),
    ("2020/pilot/tokyo-august.json", 44, datetime(2020, 8, 1)),
    ("2025/pilot/tokyo-august.json", 44, datetime(2025, 8, 1)),
    ("2026/pilot/tokyo-august.json", 44, datetime(2026, 8, 1)),
    ("2020/pilot/ishikari-august.json", 14, datetime(2020, 8, 1)),
    ("2020/pilot/okinawa-august.json", 9194, datetime(2020, 8, 1)),
    ("2026/pilot/tokyo-september.json", 44, datetime(2026, 9, 19)),
)


def read_source(
    root: Path, relative: str, pins: tuple[str, str]
) -> tuple[bytes, dict[str, object]]:
    path = root / relative
    raw = path.read_bytes()
    sidecar = Path(str(path) + ".metadata.json").read_bytes()
    fingerprint, metadata_hash = sha256(raw).hexdigest(), sha256(sidecar).hexdigest()
    if fingerprint != pins[0]:
        raise ValueError(f"Unexpected raw fingerprint: {relative}")
    if metadata_hash != pins[1]:
        raise ValueError(f"Unexpected metadata fingerprint: {relative}")
    parsed = strict_json_loads(sidecar.decode("utf-8-sig"))
    if not isinstance(parsed, dict):
        raise ValueError("Invalid metadata envelope")
    metadata = cast(dict[str, object], parsed)
    if (
        str(metadata.get("sha256")).lower() != fingerprint
        or metadata.get("size_bytes") != len(raw)
        or metadata.get("http_status") != 200
    ):
        raise ValueError(f"Acquisition metadata mismatch: {relative}")
    for field in ("requested_url", "effective_url"):
        url = urlparse(str(metadata.get(field)))
        if url.scheme != "https" or url.hostname not in (
            "www.wbgt.env.go.jp",
            "wbgt.env.go.jp",
            "www.env.go.jp",
            "env.go.jp",
        ):
            raise ValueError(f"Unexpected acquisition URL: {relative}")
    started = datetime.fromisoformat(str(metadata["retrieval_started_at_utc"]))
    completed = datetime.fromisoformat(str(metadata["retrieval_completed_at_utc"]))
    if started.utcoffset() != timedelta(0) or completed.utcoffset() != timedelta(0):
        raise ValueError("Acquisition timestamps must be UTC")
    if started > completed:
        raise ValueError("Reversed acquisition timestamps")
    return raw, {
        "relative_path": (ROOT / relative).as_posix(),
        "sha256": fingerprint,
        "size_bytes": len(raw),
        "metadata_sha256": metadata_hash,
        "original_pilot_metadata_sha256": pins[1],
        "original_pilot_metadata_match": metadata_hash == pins[1],
        "acquisition_metadata": metadata,
        "available_at": None,
    }


def publish_report(output: Path, report: object) -> Path:
    raw = json_bytes(report)
    output.parent.mkdir(parents=True, exist_ok=True)
    try:
        write_new(output, raw)
    except FileExistsError:
        if output.read_bytes() != raw:
            raise ValueError(f"Existing WBGT report differs: {output}") from None
    return output


def run_profile(repo: Path) -> Path:
    sources: dict[str, dict[str, object]] = {}
    payloads: dict[str, bytes] = {}
    for relative, pins in RESOURCE_PINS.items():
        raw, provenance = read_source(repo / ROOT, relative, pins)
        sources[relative] = provenance
        payloads[relative] = raw
    master = parse_station_master(payloads["reference/station-master.csv"])
    surveys: dict[str, object] = {}
    for relative, prefecture, start in SURVEYS:
        end = start + timedelta(hours=71)
        profile = summarize_survey(
            parse_response(payloads[relative]), master, prefecture, start, end
        )
        profile["start_source_time"] = start.isoformat()
        profile["end_source_time"] = end.isoformat()
        surveys[relative] = profile
    return publish_report(
        repo / OUTPUT,
        {
            "scope": "MOE_WBGT_HISTORICAL_PILOT_ONLY",
            "source_clock_timezone": "JST_ASSUMED_NOT_ESTABLISHED",
            "historical_availability": "NOT_ESTABLISHED",
            "historical_station_coordinates": "NOT_ESTABLISHED",
            "station_master": {
                "record_count": len(master),
                "open_end_count": sum(s.end == datetime.max.date() for s in master.values()),
                "documented_measured_period_count": sum(
                    s.measured_start is not None for s in master.values()
                ),
            },
            "quality_interpretation": "COMPONENT_AVAILABILITY_NOT_ACCURACY",
            "sources": sources,
            "surveys": surveys,
        },
    )


if __name__ == "__main__":
    print(run_profile(Path.cwd()))
