"""Verify offline e-Stat pilot provenance and controlled report publication."""

import csv
import json
from dataclasses import replace
from hashlib import sha256
from io import BytesIO, StringIO
from pathlib import Path
from zipfile import ZipFile, ZipInfo

import pytest
from scripts.research import run_estat_population_profile as investigation

URL = "https://example.test/fixture"


def archive_bytes(scope_code: str, mesh: str, total: int) -> bytes:
    header = ["KEY_CODE", "HTKSYORI", "HTKSAKI", "GASSAN"] + [
        f"T001100{index:03d}" for index in range(1, 51)
    ]
    values = dict.fromkeys(header, "0")
    values.update(
        KEY_CODE=mesh,
        HTKSAKI="",
        GASSAN="",
        T001100001=str(total),
        T001100002=str(total),
    )
    text = StringIO(newline="")
    writer = csv.writer(text, lineterminator="\r\n")
    writer.writerows((header, [""] * 4 + ["Label"] * 50, [values[key] for key in header]))

    stream = BytesIO()
    with ZipFile(stream, "w") as archive:
        archive.writestr(ZipInfo(f"tblT001100S{scope_code}.txt"), text.getvalue().encode("cp932"))
    return stream.getvalue()


def metadata_path(root: Path, source: investigation.SourceResource) -> Path:
    path = root / source.relative_path
    return path.with_name(path.name + ".metadata.json")


def write_fixture(
    root: Path, relative: Path, content: bytes, *, with_metadata: bool
) -> investigation.SourceResource:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    digest = sha256(content).hexdigest()
    source = investigation.SourceResource(relative, digest)

    if not with_metadata:
        return source

    metadata = {
        "requested_url": URL,
        "effective_url": URL,
        "retrieval_started_at_utc": "2026-12-21T22:19:36.6788995Z",
        "retrieval_completed_at_utc": "2026-12-21T22:19:43.5840648Z",
        "http_status": 200,
        "content_type": "application/octet-stream",
        "size_bytes": len(content),
        "sha256": digest.upper(),
    }
    raw = json.dumps(metadata).encode("utf-8-sig")
    metadata_path(root, source).write_bytes(raw)
    return replace(source, metadata_sha256=sha256(raw).hexdigest(), requested_url=URL)


@pytest.fixture
def pilot(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> tuple[investigation.PopulationResource, investigation.PopulationResource]:
    first = investigation.PopulationResource(
        write_fixture(
            tmp_path,
            Path("raw/prefecture.zip"),
            archive_bytes("13", "53390000", 3),
            with_metadata=False,
        ),
        "prefecture",
        "13",
    )
    second = investigation.PopulationResource(
        write_fixture(
            tmp_path,
            Path("raw/primary.zip"),
            archive_bytes("5339", "53390000", 7),
            with_metadata=True,
        ),
        "primary_mesh",
        "5339",
    )
    reference = write_fixture(
        tmp_path, Path("raw/reference.pdf"), b"reference fixture", with_metadata=False
    )
    monkeypatch.setattr(investigation, "PILOT_RESOURCES", (first, second))
    monkeypatch.setattr(investigation, "REFERENCE_RESOURCES", (reference,))
    return first, second


def test_separate_population_scopes_preserve_provenance(
    tmp_path: Path, pilot: tuple[investigation.PopulationResource, investigation.PopulationResource]
) -> None:
    output = investigation.run_pilot_profile(tmp_path)
    assert output == tmp_path / investigation.OUTPUT
    report = json.loads(output.read_bytes())

    assert report["scope"] == "ESTAT_POPULATION_PILOT_PROFILE"
    assert report["historical_availability_established"] is False
    assert "population_total" not in report

    first, second = report["population_resources"]
    assert first["profile"]["population_total"] == 3
    assert second["profile"]["population_total"] == 7
    assert first["profile"]["scope"] == "prefecture"
    assert second["profile"]["scope"] == "primary_mesh"
    assert first["source"]["relative_path"] == "raw/prefecture.zip"
    assert first["source"]["sha256"] == pilot[0].source.sha256
    assert first["source"]["acquisition_metadata"] is None
    assert first["source"]["metadata_sha256"] is None
    assert second["source"]["metadata_sha256"] == pilot[1].source.metadata_sha256
    assert second["source"]["acquisition_metadata"]["requested_url"] == URL
    assert second["source"]["available_at"] is None
    assert first["source"]["available_at"] is None
    assert report["reference_resources"][0]["relative_path"] == "raw/reference.pdf"


def test_identical_report_is_not_rewritten(
    tmp_path: Path, pilot: tuple[investigation.PopulationResource, investigation.PopulationResource]
) -> None:
    output = investigation.run_pilot_profile(tmp_path)
    original = output.read_bytes()
    timestamp = output.stat().st_mtime_ns

    assert investigation.run_pilot_profile(tmp_path) == output
    assert output.read_bytes() == original
    assert output.stat().st_mtime_ns == timestamp


def test_conflicting_report_is_preserved(
    tmp_path: Path, pilot: tuple[investigation.PopulationResource, investigation.PopulationResource]
) -> None:
    output = tmp_path / investigation.OUTPUT
    output.parent.mkdir(parents=True)
    output.write_bytes(b"existing report")

    with pytest.raises(ValueError, match="Existing population profile differs"):
        investigation.run_pilot_profile(tmp_path)

    assert output.read_bytes() == b"existing report"


def test_modified_archive_is_rejected(
    tmp_path: Path, pilot: tuple[investigation.PopulationResource, investigation.PopulationResource]
) -> None:
    (tmp_path / pilot[0].source.relative_path).write_bytes(b"modified")
    with pytest.raises(ValueError, match="Source SHA-256 mismatch"):
        investigation.run_pilot_profile(tmp_path)
    assert not (tmp_path / investigation.OUTPUT).exists()


def test_modified_reference_is_rejected(
    tmp_path: Path, pilot: tuple[investigation.PopulationResource, investigation.PopulationResource]
) -> None:
    (tmp_path / investigation.REFERENCE_RESOURCES[0].relative_path).write_bytes(b"modified")
    with pytest.raises(ValueError, match="Source SHA-256 mismatch"):
        investigation.run_pilot_profile(tmp_path)
    assert not (tmp_path / investigation.OUTPUT).exists()


def test_missing_expected_metadata(
    tmp_path: Path, pilot: tuple[investigation.PopulationResource, investigation.PopulationResource]
) -> None:
    metadata_path(tmp_path, pilot[1].source).unlink()
    with pytest.raises(ValueError, match="Missing expected acquisition metadata"):
        investigation.run_pilot_profile(tmp_path)
    assert not (tmp_path / investigation.OUTPUT).exists()


def test_unexpected_metadata_is_not_silently_ignored(
    tmp_path: Path, pilot: tuple[investigation.PopulationResource, investigation.PopulationResource]
) -> None:
    metadata_path(tmp_path, pilot[0].source).write_bytes(b"{}")
    with pytest.raises(ValueError, match="Unexpected acquisition metadata"):
        investigation.run_pilot_profile(tmp_path)
    assert not (tmp_path / investigation.OUTPUT).exists()


def test_metadata_digest_mismatch(
    tmp_path: Path, pilot: tuple[investigation.PopulationResource, investigation.PopulationResource]
) -> None:
    metadata_path(tmp_path, pilot[1].source).write_bytes(b"{}")
    with pytest.raises(ValueError, match="Acquisition metadata SHA-256 mismatch"):
        investigation.run_pilot_profile(tmp_path)
    assert not (tmp_path / investigation.OUTPUT).exists()


@pytest.mark.parametrize(
    "updates",
    [
        pytest.param({"size_bytes": 1}, id="size"),
        pytest.param({"sha256": "0" * 64}, id="digest"),
        pytest.param({"http_status": 404}, id="http-status"),
        pytest.param({"effective_url": "https://example.test/other"}, id="effective-url"),
        pytest.param({"retrieval_completed_at_utc": "2026-12-20T00:00:00Z"}, id="time-order"),
        pytest.param({"retrieval_started_at_utc": "2026-12-21T22:00:00"}, id="missing-timezone"),
    ],
)
def test_inconsistent_metadata_is_rejected(
    tmp_path: Path,
    pilot: tuple[investigation.PopulationResource, investigation.PopulationResource],
    monkeypatch: pytest.MonkeyPatch,
    updates: dict[str, object],
) -> None:
    first, second = pilot
    path = metadata_path(tmp_path, second.source)
    metadata = json.loads(path.read_bytes())
    metadata.update(updates)
    raw = json.dumps(metadata).encode("utf-8")
    path.write_bytes(raw)

    source = replace(second.source, metadata_sha256=sha256(raw).hexdigest())
    changed = replace(second, source=source)
    monkeypatch.setattr(investigation, "PILOT_RESOURCES", (first, changed))

    with pytest.raises(ValueError, match="Acquisition metadata mismatch"):
        investigation.run_pilot_profile(tmp_path)
    assert not (tmp_path / investigation.OUTPUT).exists()
