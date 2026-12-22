"""Exercise territorial topology and population support independently of raw data."""

import json
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import pytest
from scripts.research import run_estat_population_profile as investigation
from scripts.research.estat_population_rules import GeodeticDatum
from scripts.research.mlit_territorial_rules import (
    MeshRelation,
    Territory,
    classify_mesh,
    compare_support,
    read_territory,
    summarize_support,
)
from shapely.geometry import box

MEMBER = "boundary.geojson"
DATUM = GeodeticDatum.JGD2011
# The southwest corner of 53390000 is 139 E, 35 degrees 20 minutes N.
WEST = 139.0
SOUTH = 127200 / 3600
EAST = 500445 / 3600
NORTH = 127230 / 3600


def archive(document: dict[str, object]) -> bytes:
    stream = BytesIO()
    with ZipFile(stream, "w") as zipped:
        zipped.writestr(MEMBER, json.dumps(document))
    return stream.getvalue()


def document(ring: list[list[float]]) -> dict[str, object]:
    return {
        "type": "FeatureCollection",
        "crs": {"type": "name", "properties": {"name": "EPSG:6668"}},
        "features": [
            {
                "type": "Feature",
                "properties": {"N03_001": "Tokyo"},
                "geometry": {"type": "Polygon", "coordinates": [ring]},
            }
        ],
    }


def ring() -> list[list[float]]:
    return [[139, 35], [140, 35], [140, 36], [139, 36], [139, 35]]


def test_read_territory() -> None:
    result = read_territory(archive(document(ring())), MEMBER, "Tokyo")
    assert result.feature_count == 1
    assert result.geometry.bounds == (139, 35, 140, 36)


@pytest.mark.parametrize(
    ("bounds", "expected"),
    [
        ((WEST, SOUTH, EAST, NORTH), MeshRelation.FULLY_COVERED),
        ((WEST, SOUTH, (WEST + EAST) / 2, NORTH), MeshRelation.PARTIAL_INTERSECTION),
        ((EAST, SOUTH, EAST + 0.1, NORTH), MeshRelation.BOUNDARY_CONTACT_ONLY),
        ((EAST + 0.1, SOUTH, EAST + 0.2, NORTH), MeshRelation.DISJOINT),
    ],
)
def test_mesh_relation(bounds: tuple[float, float, float, float], expected: MeshRelation) -> None:
    assert classify_mesh(Territory(box(*bounds), 1), "53390000", datum=DATUM) == expected


def test_wrong_datum() -> None:
    with pytest.raises(ValueError, match="JGD2011"):
        classify_mesh(
            Territory(box(WEST, SOUTH, EAST, NORTH), 1),
            "53390000",
            datum=GeodeticDatum.JGD2000,
        )


def test_wrong_crs() -> None:
    data = document(ring())
    data["crs"] = {"type": "name", "properties": {"name": "EPSG:4326"}}
    with pytest.raises(ValueError, match="CRS"):
        read_territory(archive(data), MEMBER, "Tokyo")


def test_wrong_prefecture() -> None:
    with pytest.raises(ValueError, match="prefecture"):
        read_territory(archive(document(ring())), MEMBER, "Other")


def test_unclosed_ring() -> None:
    with pytest.raises(ValueError, match="Unclosed"):
        read_territory(archive(document(ring()[:-1])), MEMBER, "Tokyo")


def test_invalid_polygon() -> None:
    crossing: list[list[float]] = [
        [139, 35],
        [140, 36],
        [139, 36],
        [140, 35],
        [139, 35],
    ]
    with pytest.raises(ValueError, match="Invalid"):
        read_territory(archive(document(crossing)), MEMBER, "Tokyo")


def test_missing_member() -> None:
    with pytest.raises(ValueError, match="member"):
        read_territory(archive(document(ring())), "other.geojson", "Tokyo")


def test_population_support() -> None:
    populations = {"53390000": 10, "53390001": 20}
    relations = {
        "53390000": MeshRelation.FULLY_COVERED,
        "53390001": MeshRelation.PARTIAL_INTERSECTION,
    }
    assert summarize_support(populations, relations) == {
        "mesh_counts": {"FULLY_COVERED": 1, "PARTIAL_INTERSECTION": 1},
        "population_by_mesh_category": {"FULLY_COVERED": 10, "PARTIAL_INTERSECTION": 20},
    }
    result = compare_support(
        populations, {"53390000": 10, "53390001": 3}, relations, primary_code="5339"
    )
    assert result["common_meshes"] == 2
    assert result["absolute_population_difference_by_status"] == {
        "FULLY_COVERED": 0,
        "PARTIAL_INTERSECTION": 17,
    }
    assert result["anomaly_count"] == 0


def test_population_anomalies() -> None:
    primary = {"53390000": 10, "53390001": 20, "53390002": 10}
    prefecture = {"53390000": 9, "53390001": 21, "53390003": 1, "53400000": 9}
    relations = {
        "53390000": MeshRelation.FULLY_COVERED,
        "53390001": MeshRelation.PARTIAL_INTERSECTION,
        "53390002": MeshRelation.DISJOINT,
        "53390003": MeshRelation.PARTIAL_INTERSECTION,
        "53400000": MeshRelation.FULLY_COVERED,
    }
    result = compare_support(primary, prefecture, relations, primary_code="5339")
    assert result["prefecture_meshes_missing_from_primary"] == 1
    assert result["anomaly_count"] == 3


def test_territorial_report(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    raw = archive(document(ring()))
    # The runner has a pinned Japanese prefecture designation.
    with ZipFile(BytesIO(raw)) as zipped:
        payload = zipped.read(MEMBER).replace(b"Tokyo", "東京都".encode())
    stream = BytesIO()
    with ZipFile(stream, "w") as zipped:
        zipped.writestr(MEMBER, payload)
    boundary = stream.getvalue()
    (tmp_path / "boundary.zip").write_bytes(boundary)
    monkeypatch.setattr(
        investigation,
        "MLIT_RESOURCE",
        investigation.SourceResource(Path("boundary.zip"), sha256(boundary).hexdigest()),
        raising=False,
    )
    monkeypatch.setattr(investigation, "MLIT_MEMBER", MEMBER, raising=False)

    resources = []
    for scope, code in (("primary_mesh", "5339"), ("prefecture", "13")):
        header = ("KEY_CODE", "HTKSYORI", "HTKSAKI", "GASSAN") + tuple(
            f"T001140{i:03d}" for i in range(1, 51)
        )
        labels = ("", "", "", "") + header[4:]
        fields = ["0"] * 50
        fields[:3] = ["10", "4", "6"]
        observation = ("53390000", "0", "", "", *fields)
        content = "\n".join(",".join(row) for row in (header, labels, observation))
        stream = BytesIO()
        with ZipFile(stream, "w") as zipped:
            zipped.writestr(f"tblT001140S{code}.txt", content)
        body = stream.getvalue()
        relative = Path(f"{code}.zip")
        (tmp_path / relative).write_bytes(body)
        source = investigation.SourceResource(relative, sha256(body).hexdigest())
        # Construct the two literal scopes without relying on type narrowing.
        if scope == "primary_mesh":
            resource = investigation.PopulationResource(source, "primary_mesh", code, datum=DATUM)
        else:
            resource = investigation.PopulationResource(source, "prefecture", code, datum=DATUM)
        resources.append(resource)
    monkeypatch.setattr(
        investigation, "DATUM_RESOURCE_PAIRS", tuple((item, item) for item in resources)
    )

    output = investigation.run_territorial_profile(tmp_path)
    report = json.loads(output.read_bytes())
    assert report["comparison"]["anomaly_count"] == 0
    assert report["comparison"]["common_meshes"] == 1
    assert report["boundary"]["source"]["acquisition_metadata"] is None
    assert report["population_allocation_performed"] is False
    stamp = output.stat().st_mtime_ns
    assert investigation.run_territorial_profile(tmp_path) == output
    assert output.stat().st_mtime_ns == stamp

    output.write_bytes(b"conflict")
    with pytest.raises(ValueError, match="Existing population profile differs"):
        investigation.run_territorial_profile(tmp_path)
    assert output.read_bytes() == b"conflict"
