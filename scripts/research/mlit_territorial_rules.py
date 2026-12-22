"""Interpret MLIT administrative geometry and e-Stat mesh support."""

import json
from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
from io import BytesIO
from math import isfinite
from zipfile import BadZipFile, ZipFile

from scripts.research.estat_mesh_rules import decode_mesh_bounds
from scripts.research.estat_population_rules import GeodeticDatum
from shapely.geometry import MultiPolygon, Polygon, box
from shapely.ops import unary_union


class MeshRelation(StrEnum):
    """Distinguish area overlap from mere boundary contact."""

    DISJOINT = "DISJOINT"
    BOUNDARY_CONTACT_ONLY = "BOUNDARY_CONTACT_ONLY"
    PARTIAL_INTERSECTION = "PARTIAL_INTERSECTION"
    FULLY_COVERED = "FULLY_COVERED"


@dataclass(frozen=True, slots=True)
class Territory:
    """Validated union of the source administrative polygons."""

    geometry: Polygon | MultiPolygon
    feature_count: int


def _ring(value: object) -> list[tuple[float, float]]:
    """Validate a source ring before GEOS can implicitly close it."""
    if not isinstance(value, list) or len(value) < 4:
        raise ValueError("Invalid source polygon ring.")
    points: list[tuple[float, float]] = []
    for position in value:
        if (
            not isinstance(position, list)
            or len(position) != 2
            or any(type(component) not in (int, float) for component in position)
        ):
            raise ValueError("Invalid source coordinate.")
        longitude, latitude = map(float, position)
        if (
            not isfinite(longitude)
            or not isfinite(latitude)
            or not -180 <= longitude <= 180
            or not -90 <= latitude <= 90
        ):
            raise ValueError("Invalid source coordinate.")
        points.append((longitude, latitude))

    if points[0] != points[-1]:
        raise ValueError("Unclosed source polygon ring.")
    return points


def read_territory(raw: bytes, member: str, prefecture_name: str) -> Territory:
    """Read the selected JGD2011 GeoJSON member without changing source geometry."""
    try:
        with ZipFile(BytesIO(raw)) as archive:
            if archive.namelist().count(member) != 1:
                raise ValueError("Expected exactly one selected GeoJSON member.")
            data: object = json.loads(archive.read(member))
    except BadZipFile as exc:
        raise ValueError("Invalid territorial ZIP archive.") from exc

    if not isinstance(data, dict) or data.get("type") != "FeatureCollection":
        raise ValueError("Invalid territorial FeatureCollection.")
    if data.get("crs") != {"type": "name", "properties": {"name": "EPSG:6668"}}:
        raise ValueError("Unexpected territorial CRS; expected EPSG:6668.")

    features = data.get("features")
    if not isinstance(features, list) or not features:
        raise ValueError("No territorial features.")

    polygons: list[Polygon] = []
    for index, feature in enumerate(features, start=1):
        if not isinstance(feature, dict) or feature.get("type") != "Feature":
            raise ValueError(f"Invalid territorial feature {index}.")
        properties = feature.get("properties")
        if not isinstance(properties, dict) or properties.get("N03_001") != prefecture_name:
            raise ValueError(f"Unexpected prefecture in feature {index}.")
        geometry = feature.get("geometry")
        if not isinstance(geometry, dict) or geometry.get("type") != "Polygon":
            raise ValueError(f"Invalid polygon geometry in feature {index}.")
        coordinates = geometry.get("coordinates")
        if not isinstance(coordinates, list) or not coordinates:
            raise ValueError(f"Invalid polygon coordinates in feature {index}.")
        rings = [_ring(value) for value in coordinates]
        polygon = Polygon(rings[0], rings[1:])
        if polygon.is_empty or not polygon.is_valid:
            raise ValueError(f"Invalid or empty source polygon in feature {index}.")
        polygons.append(polygon)

    merged = unary_union(polygons)
    if not isinstance(merged, (Polygon, MultiPolygon)) or merged.is_empty or not merged.is_valid:
        raise ValueError("Invalid territorial polygon union.")

    return Territory(merged, len(polygons))


def classify_mesh(territory: Territory, code: str, *, datum: GeodeticDatum) -> MeshRelation:
    """Classify a mesh against the territory in the same angular reference."""
    if datum != GeodeticDatum.JGD2011:
        raise ValueError("Territorial comparison requires JGD2011.")

    south, west, north, east = decode_mesh_bounds(code)
    mesh = box(west / 3600, south / 3600, east / 3600, north / 3600)
    geometry = territory.geometry
    if geometry.disjoint(mesh):
        return MeshRelation.DISJOINT
    if geometry.covers(mesh):
        return MeshRelation.FULLY_COVERED
    if geometry.touches(mesh):
        return MeshRelation.BOUNDARY_CONTACT_ONLY
    return MeshRelation.PARTIAL_INTERSECTION


def summarize_support(
    populations: Mapping[str, int], relations: Mapping[str, MeshRelation]
) -> dict[str, dict[str, int]]:
    """Summarize disclosed counts without allocating population by area."""
    mesh_counts: Counter[str] = Counter()
    population_counts: Counter[str] = Counter()
    for code, population in populations.items():
        relation = relations[code].value
        mesh_counts[relation] += 1
        population_counts[relation] += population

    return {
        "mesh_counts": dict(mesh_counts),
        "population_by_mesh_category": dict(population_counts),
    }


def compare_support(
    primary: Mapping[str, int],
    prefecture: Mapping[str, int],
    relations: Mapping[str, MeshRelation],
    *,
    primary_code: str,
) -> dict[str, object]:
    """Compare reported totals within a common primary-grid scope."""
    if any(not code.startswith(primary_code) for code in primary):
        raise ValueError("Population outside the declared primary mesh.")

    scoped = {code for code in prefecture if code.startswith(primary_code)}
    common = scoped & primary.keys()
    missing = scoped - primary.keys()
    counts: Counter[str] = Counter()
    differences: Counter[str] = Counter()
    anomalies: list[dict[str, object]] = []
    for code in sorted(scoped | primary.keys()):
        relation = relations[code]
        primary_count = primary.get(code)
        prefecture_count = prefecture.get(code)
        reason = None
        if code in missing:
            reason = "MISSING_PRIMARY_RECORD"
        elif primary_count is not None and prefecture_count is not None:
            counts[relation.value] += 1
            differences[relation.value] += abs(primary_count - prefecture_count)
            if prefecture_count > primary_count:
                reason = "PREFECTURE_COUNT_EXCEEDS_PRIMARY"
            elif relation == MeshRelation.FULLY_COVERED and prefecture_count != primary_count:
                reason = "FULLY_COVERED_COUNT_MISMATCH"
            elif relation in (MeshRelation.DISJOINT, MeshRelation.BOUNDARY_CONTACT_ONLY):
                reason = "PREFECTURE_RECORD_WITHOUT_INTERIOR_OVERLAP"
        elif relation == MeshRelation.FULLY_COVERED:
            reason = "MISSING_PREFECTURE_RECORD_FOR_FULLY_COVERED_MESH"

        if reason is not None:
            anomalies.append(
                {
                    "mesh_code": code,
                    "relation": relation.value,
                    "primary_population": primary_count,
                    "prefecture_population": prefecture_count,
                    "reason": reason,
                }
            )

    return {
        "common_meshes": len(common),
        "prefecture_meshes_missing_from_primary": len(missing),
        "common_meshes_by_status": dict(counts),
        "absolute_population_difference_by_status": dict(differences),
        "anomaly_count": len(anomalies),
        "anomaly_samples": anomalies[:10],
    }
