"""Publish the offline e-Stat population pilot investigation."""

import argparse
import json
import re
from dataclasses import dataclass
from datetime import datetime
from hashlib import sha256
from pathlib import Path
from typing import TypedDict

from scripts.research.estat_population_rules import GeodeticDatum
from scripts.research.profile_estat_population import (
    DisseminationScope,
    PopulationProfile,
    compare_datum_population_support,
    compare_population_support,
    inspect_population_archive,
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
    reference_year: int = 2020
    datum: GeodeticDatum = GeodeticDatum.JGD2000


PILOT_ROOT = Path("data/raw/estat/mesh/2020/pilot")
REFERENCE_ROOT = Path("data/raw/estat/reference")
OUTPUT = Path("artifacts/research/estat/mesh/2020/pilot/population-profile.json")

PRIMARY_2020_RESOURCE = PopulationResource(
    SourceResource(
        PILOT_ROOT / "T001100-primary-5339.zip",
        "3a3fbad283be760891cce8b2ccd6e82928b7768d99afd2b5a87eba1160e74d57",
        "2c7d77c253a55505b76c2954c403c5c380c26f47466b0d1d3b4dbcf386abd752",
        "https://www.e-stat.go.jp/gis/statmap-search/data?statsId=T001100&code=5339&downloadType=2",
    ),
    "primary_mesh",
    "5339",
)

PREFECTURE_2020_RESOURCE = PopulationResource(
    SourceResource(
        PILOT_ROOT / "tblT001100S13.zip",
        "c21c930053ca9cee10ca24f5657f34996976450e5e800202d52e52578da09110",
    ),
    "prefecture",
    "13",
)
PILOT_RESOURCES = (PREFECTURE_2020_RESOURCE, PRIMARY_2020_RESOURCE)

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

HISTORICAL_OUTPUT = Path("artifacts/research/estat/mesh/historical/pilot/population-profile.json")
HISTORICAL_RESOURCES = (
    PopulationResource(
        SourceResource(
            Path("data/raw/estat/mesh/2005/pilot/T000148-primary-5339.zip"),
            "eca4eb658ddad4874cba2897f946ce37de4f6ff4df13c350641168714f1e0c78",
            "21c7928de09c5d40608281752290e81862c27de71328dc6f02d74997aa547c2b",
            "https://www.e-stat.go.jp/gis/statmap-search/data?"
            "statsId=T000148&code=5339&downloadType=2",
        ),
        "primary_mesh",
        "5339",
        2005,
    ),
    PopulationResource(
        SourceResource(
            Path("data/raw/estat/mesh/2010/pilot/T000608-primary-5339.zip"),
            "c1cc6ff4f3f5f13664059ae5a40deb44bddb5d4fc999b3f321667a11359bf62f",
            "b1a923c48accfd4fdee1f59ba4aa04685820ccb12b474e664d75eae166586bfd",
            "https://www.e-stat.go.jp/gis/statmap-search/data?"
            "statsId=T000608&code=5339&downloadType=2",
        ),
        "primary_mesh",
        "5339",
        2010,
    ),
    PopulationResource(
        SourceResource(
            Path("data/raw/estat/mesh/2015/pilot/T000846-primary-5339.zip"),
            "75d0995740a4c904ccab5d2bf6ccbbf4d26df48b923da9fa7391602d7ea3170f",
            "0921d36f1f7bda9ef1c0a9674744169f4b9da4a47013ae94399a794e542bd666",
            "https://www.e-stat.go.jp/gis/statmap-search/data?"
            "statsId=T000846&code=5339&downloadType=2",
        ),
        "primary_mesh",
        "5339",
        2015,
    ),
    PRIMARY_2020_RESOURCE,
)
HISTORICAL_REFERENCE_RESOURCES = (
    *REFERENCE_RESOURCES,
    SourceResource(
        Path("data/raw/estat/mesh/2005/pilot/T000148.pdf"),
        "7fd97be512ed2655f6375ceb39e6b3bd71063856d966d52ce75a21fe269c29f5",
        "fba00c3dd2c41ce3e4c349717b7ba66a624e55f838ff6fe0d30067ddc5aaf86e",
        "https://www.e-stat.go.jp/help/data-definition-information/downloaddata/T000148.pdf",
    ),
    SourceResource(
        Path("data/raw/estat/mesh/2010/pilot/T000608.pdf"),
        "bff245fa7fdbd02d8f2e914058d9e5002fdaa1cf07965a4d5b2285f4e1b551df",
        "72fa5e2a22b605cdc3fcba6a097e08e0c098dcd220722108a325b814554d12c0",
        "https://www.e-stat.go.jp/help/data-definition-information/downloaddata/T000608.pdf",
    ),
    SourceResource(
        Path("data/raw/estat/mesh/2015/pilot/T000846.pdf"),
        "793910c7db50ce2bb07796999b154f95d1a336b56aa246443e108c425aaf9f48",
        "f022a24df940ab86c64be921e00a1168fc49419f192f4bb41a9a19d42e451ef1",
        "https://www.e-stat.go.jp/help/data-definition-information/downloaddata/T000846.pdf",
    ),
    SourceResource(
        Path("data/raw/estat/reference/historical-availability/2005-summary.html"),
        "16efd74141ffc705179aa70972f1ec9ad10f78aa129945bb68bfbd361ab4d36e",
        "14a022b198e3a55adb78058f80ce0c92d031b2781a4aec494933453ff349371f",
        "https://www.stat.go.jp/data/mesh/h17_w.html",
    ),
    SourceResource(
        Path("data/raw/estat/reference/historical-availability/2010-summary.html"),
        "c6d8ec3f44e8532888f33f6e49aba897acb8d9b3d47514a4c65c87d9d6bdd007",
        "88de487599bdfe5edd5499431ed94c0d5800c3060b31e0e8819c73e5cbd5b7c0",
        "https://www.stat.go.jp/data/mesh/h22_w.htm",
    ),
    SourceResource(
        Path("data/raw/estat/reference/historical-availability/2015-summary.html"),
        "26c709854f9a90bb77a7c0047dfefade336833efb5c560e8f97d316632f0ca4e",
        "fda5e9e5cf79059336a05a54647e15f51fd954c10aaaf24e61ba6fbb8e1c86a3",
        "https://www.stat.go.jp/data/mesh/h27_w.html",
    ),
    SourceResource(
        Path("data/raw/estat/reference/historical-availability/2020-summary.html"),
        "d18c292b4dbaca052044b91ae4289619bad9e453d59e79ea7fec820538d3e945",
        "46ff7f5e85ef056f5056738af596137e36f9367a15bfef6a018075115f311b4b",
        "https://www.stat.go.jp/data/mesh/r2_w.html",
    ),
    SourceResource(
        Path("data/raw/estat/reference/historical-availability/estat-download-guide.html"),
        "91ab69ea334c0189de8c3589bdb43582c82f0fa5642631a1b8a39f50a9258b56",
        "fecc284cae5abfb4ad361cf24dcc2bc85a89dd869079350b15fab7c13e55d7b9",
        "https://www.e-stat.go.jp/help/data-definition-information/download",
    ),
    SourceResource(
        Path("data/raw/estat/reference/historical-availability/mesh-download-notes.pdf"),
        "4743ae4c9085c9145925ff791c16f5101b91133b51b316361740f3b677858c95",
        "62941c1cf5b005fd4b35bdaae5582d9d8b4b89a42cb8dc9ddbd0ebd6c9931747",
        "https://www.stat.go.jp/data/mesh/pdf/ryuijikou.pdf",
    ),
    SourceResource(
        Path("data/raw/estat/reference/historical-availability/mesh-index.html"),
        "7323cb9226f5f85fe1bf7ee13d2edc66906d68cad33d6a9a37b1799b9a12de21",
        "47649116da6301403ab4f3102d7d00244fdb969228fd08a91ec4f9065b5578a8",
        "https://www.stat.go.jp/data/mesh/index.html",
    ),
)


DATUM_OUTPUT = Path("artifacts/research/estat/mesh/2020/pilot/datum-comparison.json")
DATUM_RESOURCE_PAIRS = (
    (
        PRIMARY_2020_RESOURCE,
        PopulationResource(
            SourceResource(
                PILOT_ROOT / "T001140-primary-5339.zip",
                "c4f70bd95e623ed8b4047a7ed156f11bf01444c77e1c69e799201a2c0ee93860",
                "ab71c04d301146f72449a7762a51c1b999835104e903a457ca4b6a2b8dc09dc8",
                "https://www.e-stat.go.jp/gis/statmap-search/data?"
                "statsId=T001140&code=5339&downloadType=2",
            ),
            "primary_mesh",
            "5339",
            datum=GeodeticDatum.JGD2011,
        ),
    ),
    (
        PREFECTURE_2020_RESOURCE,
        PopulationResource(
            SourceResource(
                PILOT_ROOT / "T001140-prefecture-13.zip",
                "3b2f89ac1a8e9c169f313b1c2257f8689455281d0c49905e8171f644feff3746",
                "273ae76fa9d05f55e2aba9ee414ed8d29a322e8ca67c69eb878b2d4549502d35",
                "https://www.e-stat.go.jp/gis/statmap-search/data?"
                "statsId=T001140&code=13&downloadType=2",
            ),
            "prefecture",
            "13",
            datum=GeodeticDatum.JGD2011,
        ),
    ),
)
DATUM_REFERENCE_RESOURCES = (
    *REFERENCE_RESOURCES,
    SourceResource(
        PILOT_ROOT / "T001140.pdf",
        "bf420f207ba9e3a6114b27168ca37250896131b12bf64bb0b729bf6a6ba2f7a7",
        "03f78d195db943ec3c0c095bfd5baca32dad736863e1c1c9e66c32724f924b38",
        "https://www.e-stat.go.jp/help/data-definition-information/downloaddata/T001140.pdf",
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


def _inspect_resource(
    root: Path, resource: PopulationResource
) -> tuple[SourceEvidence, PopulationProfile, dict[str, int]]:
    """Profile a pinned archive and retain counts on its reported mesh codes."""
    content, source = _read_source(root, resource.source)
    profile, populations = inspect_population_archive(
        content,
        expected_sha256=resource.source.sha256,
        scope=resource.scope,
        scope_code=resource.scope_code,
        reference_year=resource.reference_year,
        datum=resource.datum,
    )
    return source, profile, populations


def run_pilot_profile(root: Path) -> Path:
    """Verify all pilot inputs and publish a deterministic report without overwriting."""
    references = [_read_source(root, source)[1] for source in REFERENCE_RESOURCES]
    population_resources: list[PopulationEvidence] = []

    for resource in PILOT_RESOURCES:
        evidence, profile, _ = _inspect_resource(root, resource)
        population_resources.append({"source": evidence, "profile": profile})

    report = {
        "scope": "ESTAT_POPULATION_PILOT_PROFILE",
        "historical_availability_established": False,
        "reference_resources": references,
        "population_resources": population_resources,
    }
    return _publish_report(root / OUTPUT, report)


def _publish_report(output: Path, value: object) -> Path:
    """Publish a deterministic report without replacing existing bytes."""
    report = json_bytes(value)
    output.parent.mkdir(parents=True, exist_ok=True)

    try:
        write_new(output, report)
    except FileExistsError:
        if output.read_bytes() != report:
            raise ValueError(f"Existing population profile differs: {output}") from None

    return output


def run_historical_profile(root: Path) -> Path:
    """Compare preserved historical population tables on one primary-grid scope."""
    years = [resource.reference_year for resource in HISTORICAL_RESOURCES]
    if len(years) < 2 or years != sorted(set(years)):
        raise ValueError("Historical resources require distinct increasing reference years.")
    if any(
        resource.scope != "primary_mesh"
        or resource.scope_code != "5339"
        or resource.datum != GeodeticDatum.JGD2000
        for resource in HISTORICAL_RESOURCES
    ):
        raise ValueError("Historical resources require the calibrated primary mesh 5339.")

    references = [_read_source(root, source)[1] for source in HISTORICAL_REFERENCE_RESOURCES]
    population_resources: list[PopulationEvidence] = []
    populations: dict[int, dict[str, int]] = {}
    for resource in HISTORICAL_RESOURCES:
        evidence, profile, totals = _inspect_resource(root, resource)
        population_resources.append({"source": evidence, "profile": profile})
        populations[resource.reference_year] = totals

    pairs = list(zip(years[:-1], years[1:], strict=True))
    if len(years) > 2:
        pairs.append((years[0], years[-1]))
    comparisons = [
        {
            "start": start,
            "end": end,
            **compare_population_support(populations[start], populations[end]),
        }
        for start, end in pairs
    ]
    supports = [set(totals) for totals in populations.values()]
    return _publish_report(
        root / HISTORICAL_OUTPUT,
        {
            "scope": "ESTAT_HISTORICAL_POPULATION_PILOT_PROFILE",
            "historical_availability_established": False,
            "reference_resources": references,
            "population_resources": population_resources,
            "union_mesh_count": len(set.union(*supports)),
            "common_mesh_count": len(set.intersection(*supports)),
            "comparisons": comparisons,
        },
    )


def run_datum_profile(root: Path) -> Path:
    """Compare two disclosed datums without interpreting shared codes as shared cells."""
    references = [_read_source(root, source)[1] for source in DATUM_REFERENCE_RESOURCES]
    comparisons = []
    for before, after in DATUM_RESOURCE_PAIRS:
        if (
            before.datum != GeodeticDatum.JGD2000
            or after.datum != GeodeticDatum.JGD2011
            or before.reference_year != after.reference_year
            or before.scope != after.scope
            or before.scope_code != after.scope_code
        ):
            raise ValueError(
                "Matched population datum comparison requires equal vintage and scope."
            )

        old_source, old_profile, old_populations = _inspect_resource(root, before)
        new_source, new_profile, new_populations = _inspect_resource(root, after)
        comparisons.append(
            {
                "before": {
                    "datum": before.datum.value,
                    "source": old_source,
                    "profile": old_profile,
                },
                "after": {
                    "datum": after.datum.value,
                    "source": new_source,
                    "profile": new_profile,
                },
                "change": compare_datum_population_support(old_populations, new_populations),
            }
        )

    return _publish_report(
        root / DATUM_OUTPUT,
        {
            "scope": "ESTAT_POPULATION_DATUM_COMPARISON",
            "historical_availability_established": False,
            "reference_resources": references,
            "comparisons": comparisons,
        },
    )


TERRITORIAL_OUTPUT = Path("artifacts/research/estat/mesh/2020/pilot/territorial-support.json")
MLIT_RESOURCE = SourceResource(
    Path("data/raw/mlit/n03/2020/pilot/N03-20200101_13_GML.zip"),
    "d3a6a011550c0b035e7f6cb55e5b3c09db8d00eb659f4537f8e9f0ba352009f1",
)
MLIT_MEMBER = "N03-20_13_200101.geojson"


def run_territorial_profile(root: Path) -> Path:
    """Compare the two JGD2011 dissemination scopes against the Tokyo boundary."""
    from scripts.research.mlit_territorial_rules import (
        classify_mesh,
        compare_support,
        read_territory,
        summarize_support,
    )
    from shapely import __version__ as shapely_version
    from shapely import geos_version_string

    resources = [after for _, after in DATUM_RESOURCE_PAIRS]
    if [(item.scope, item.scope_code) for item in resources] != [
        ("primary_mesh", "5339"),
        ("prefecture", "13"),
    ] or any(
        item.reference_year != 2020 or item.datum != GeodeticDatum.JGD2011 for item in resources
    ):
        raise ValueError("Territorial pilot requires the two calibrated JGD2011 resources.")

    boundary_raw, boundary_source = _read_source(root, MLIT_RESOURCE)
    territory = read_territory(boundary_raw, MLIT_MEMBER, "東京都")
    primary_source, primary_profile, primary = _inspect_resource(root, resources[0])
    prefecture_source, prefecture_profile, prefecture = _inspect_resource(root, resources[1])
    relations = {
        code: classify_mesh(territory, code, datum=GeodeticDatum.JGD2011)
        for code in sorted(primary.keys() | prefecture.keys())
    }

    return _publish_report(
        root / TERRITORIAL_OUTPUT,
        {
            "scope": "ESTAT_MLIT_TERRITORIAL_SUPPORT_PILOT",
            "datum": GeodeticDatum.JGD2011.value,
            "historical_availability_established": False,
            "population_allocation_performed": False,
            "boundary_reference_date": "2020-01-01",
            "population_reference_date": "2020-10-01",
            "geometry_engine": {"shapely": shapely_version, "geos": geos_version_string},
            "boundary": {
                "source": boundary_source,
                "member": MLIT_MEMBER,
                "crs": "EPSG:6668",
                "feature_count": territory.feature_count,
                "geometry_type": territory.geometry.geom_type,
                "bounds": territory.geometry.bounds,
            },
            "primary_mesh": {
                "source": primary_source,
                "profile": primary_profile,
                **summarize_support(primary, relations),
            },
            "prefecture": {
                "source": prefecture_source,
                "profile": prefecture_profile,
                **summarize_support(prefecture, relations),
            },
            "comparison": compare_support(primary, prefecture, relations, primary_code="5339"),
        },
    )


def main() -> None:
    """Profile the preserved pilot resources from the repository root."""
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument(
        "--historical", action="store_true", help="Compare historical pilot vintages."
    )
    modes.add_argument("--datum-comparison", action="store_true", help="Compare 2020 pilot datums.")
    modes.add_argument("--territorial", action="store_true", help="Compare territorial support.")
    arguments = parser.parse_args()
    if arguments.historical:
        run = run_historical_profile
    elif arguments.datum_comparison:
        run = run_datum_profile
    elif arguments.territorial:
        run = run_territorial_profile
    else:
        run = run_pilot_profile
    print(run(Path.cwd()))


if __name__ == "__main__":
    main()
