"""Publish the offline e-Stat population pilot investigation."""

import json
import re
from dataclasses import dataclass
from datetime import datetime
from hashlib import sha256
from pathlib import Path
from typing import TypedDict

from scripts.research.profile_estat_population import (
    DisseminationScope,
    PopulationProfile,
    profile_population_archive,
)
from scripts.research.research_io import json_bytes, write_new


@dataclass(frozen=True, slots=True)
class SourceResource:
    """Identify a preserved source and its expected acquisition evidence."""

    relative_path: Path
    sha256: str
    metadata_sha256: str | None = None
    requested_url: str | None = None


@dataclass(frozen=True, slots=True)
class PopulationResource:
    """Identify a population archive and its declared dissemination scope."""

    source: SourceResource
    scope: DisseminationScope
    scope_code: str


PILOT_ROOT = Path("data/raw/estat/mesh/2020/pilot")
REFERENCE_ROOT = Path("data/raw/estat/reference")
OUTPUT = Path("artifacts/research/estat/mesh/2020/pilot/population-profile.json")

PILOT_RESOURCES = (
    PopulationResource(
        SourceResource(
            PILOT_ROOT / "tblT001100S13.zip",
            "c21c930053ca9cee10ca24f5657f34996976450e5e800202d52e52578da09110",
        ),
        "prefecture",
        "13",
    ),
    PopulationResource(
        SourceResource(
            PILOT_ROOT / "T001100-primary-5339.zip",
            "3a3fbad283be760891cce8b2ccd6e82928b7768d99afd2b5a87eba1160e74d57",
            "2c7d77c253a55505b76c2954c403c5c380c26f47466b0d1d3b4dbcf386abd752",
            "https://www.e-stat.go.jp/gis/statmap-search/data?"
            "statsId=T001100&code=5339&downloadType=2",
        ),
        "primary_mesh",
        "5339",
    ),
)
REFERENCE_RESOURCES = (
    SourceResource(
        PILOT_ROOT / "T001100.pdf",
        "04d17472f1ad555ab7cbe76f9c14f213adc1fbacb5e48504a13c5da3548f35a8",
    ),
    SourceResource(
        REFERENCE_ROOT / "00200511.xlsx",
        "06af191368906d2f132d1457fbc76c659b0a6f4f51b70c72146db92790cdd06e",
        "c772803fce271529a15c2531fea86c43594525f3e3bb156f2830efe9d4df3f38",
        "https://www.e-stat.go.jp/help/data-definition-information/shuroku/00200511.xlsx",
    ),
)


class SourceEvidence(TypedDict):
    """Preserve verified resource identity and acquisition evidence, when available."""

    relative_path: str
    sha256: str
    size_bytes: int
    metadata_relative_path: str | None
    metadata_sha256: str | None
    acquisition_metadata: dict[str, object] | None
    available_at: None


class PopulationEvidence(TypedDict):
    """Associate a verified source with its separate population profile."""

    source: SourceEvidence
    profile: PopulationProfile


def _utc_timestamp(value: object) -> tuple[datetime, int]:
    """Interpret the observed UTC timestamp format without losing fractional precision."""
    if not isinstance(value, str):
        raise ValueError("Expected a UTC timestamp.")

    match = re.fullmatch(
        r"([0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2})(?:\.([0-9]{1,7}))?Z",
        value,
    )
    if match is None:
        raise ValueError("Expected a UTC timestamp.")

    return datetime.fromisoformat(match[1]), int((match[2] or "").ljust(7, "0"))


def _validate_metadata(
    raw: bytes, source: SourceResource, digest: str, size: int
) -> dict[str, object]:
    """Check acquisition evidence against the expected source and preserved bytes."""
    metadata: object = json.loads(raw)
    if not isinstance(metadata, dict):
        raise ValueError("Expected an acquisition metadata object.")

    if (
        source.requested_url is None
        or metadata.get("requested_url") != source.requested_url
        or metadata.get("effective_url") != source.requested_url
        or metadata.get("http_status") != 200
        or type(metadata.get("http_status")) is not int
        or metadata.get("size_bytes") != size
        or type(metadata.get("size_bytes")) is not int
    ):
        raise ValueError("HTTP identity, status or resource size differs.")

    declared_digest = metadata.get("sha256")
    content_type = metadata.get("content_type")
    if (
        not isinstance(declared_digest, str)
        or declared_digest.lower() != digest
        or not isinstance(content_type, str)
        or not content_type
    ):
        raise ValueError("Resource digest or content type is inconsistent.")

    start = _utc_timestamp(metadata.get("retrieval_started_at_utc"))
    end = _utc_timestamp(metadata.get("retrieval_completed_at_utc"))
    if end < start:
        raise ValueError("Acquisition completion precedes its start.")

    return metadata


def _read_source(root: Path, source: SourceResource) -> tuple[bytes, SourceEvidence]:
    """Verify original bytes and distinguish absent from verified acquisition evidence."""
    path = root / source.relative_path
    content = path.read_bytes()
    digest = sha256(content).hexdigest()

    if digest != source.sha256.lower():
        raise ValueError(f"Source SHA-256 mismatch: {source.relative_path}")

    sidecar = path.with_name(path.name + ".metadata.json")
    metadata: dict[str, object] | None = None
    metadata_digest: str | None = None
    metadata_relative_path: str | None = None

    if source.metadata_sha256 is None:
        if sidecar.exists():
            raise ValueError(f"Unexpected acquisition metadata: {sidecar}")
    else:
        if not sidecar.is_file():
            raise ValueError(f"Missing expected acquisition metadata: {sidecar}")

        raw = sidecar.read_bytes()
        metadata_digest = sha256(raw).hexdigest()
        if metadata_digest != source.metadata_sha256.lower():
            raise ValueError(f"Acquisition metadata SHA-256 mismatch: {sidecar}")

        try:
            metadata = _validate_metadata(raw, source, digest, len(content))
        except ValueError as exc:
            raise ValueError(f"Acquisition metadata mismatch: {sidecar}: {exc}") from exc

        metadata_relative_path = sidecar.relative_to(root).as_posix()

    return content, {
        "relative_path": source.relative_path.as_posix(),
        "sha256": digest,
        "size_bytes": len(content),
        "metadata_relative_path": metadata_relative_path,
        "metadata_sha256": metadata_digest,
        "acquisition_metadata": metadata,
        "available_at": None,
    }


def run_pilot_profile(root: Path) -> Path:
    """Verify all pilot inputs and publish a deterministic report without overwriting."""
    references = [_read_source(root, source)[1] for source in REFERENCE_RESOURCES]
    population_resources: list[PopulationEvidence] = []

    for resource in PILOT_RESOURCES:
        content, evidence = _read_source(root, resource.source)
        profile = profile_population_archive(
            content,
            expected_sha256=resource.source.sha256,
            scope=resource.scope,
            scope_code=resource.scope_code,
        )
        population_resources.append({"source": evidence, "profile": profile})

    report = json_bytes(
        {
            "scope": "ESTAT_POPULATION_PILOT_PROFILE",
            "historical_availability_established": False,
            "reference_resources": references,
            "population_resources": population_resources,
        }
    )
    output = root / OUTPUT
    output.parent.mkdir(parents=True, exist_ok=True)

    try:
        write_new(output, report)
    except FileExistsError:
        if output.read_bytes() != report:
            raise ValueError(f"Existing population profile differs: {output}") from None

    return output


def main() -> None:
    """Profile the preserved pilot resources from the repository root."""
    print(run_pilot_profile(Path.cwd()))


if __name__ == "__main__":
    main()
