"""Network-independent tests of historical JMA resource acquisition."""

import csv
import json
from datetime import date
from io import StringIO
from pathlib import Path

import pytest
from scripts.research.acquire_jma_observations import (
    Download,
    acquire_batch,
    finalize_batch,
)
from scripts.research.jma_acquisition_rules import (
    ELEMENT_NAMES,
    Batch,
    Station,
    expected_dates,
    validate_batch_csv,
)

BATCH = Batch(
    number=1,
    stations=(Station("662", "47662", "13"),),
    first_year=2008,
    last_year=2008,
)

NAME_INDEX = {"東京": frozenset({"662"})}


def synthetic_csv(
    *,
    station_name: str = "東京",
    quality: str = "8",
    segment: str = "1",
    omitted_date: date | None = None,
) -> bytes:
    """Construct a synthetic resource matching the calibrated CSV format."""
    stream = StringIO(newline="")
    writer = csv.writer(stream)

    writer.writerow(["ダウンロードした時刻：2026/12/21 18:00:00"])
    writer.writerow([])
    writer.writerow(["", *["東京"] * 12])
    writer.writerow(["", *[station_name] * 12])

    writer.writerow(
        [
            "年月日",
            *(element for element in ELEMENT_NAMES for _ in range(3)),
        ]
    )

    writer.writerow([""] * 13)
    writer.writerow(["", *(["", "品質情報", "均質番号"] * 4)])

    for day in expected_dates(2008, 2008):
        if day == omitted_date:
            continue

        writer.writerow(
            [
                f"{day.year}/{day.month}/{day.day}",
                "20.0",
                quality,
                segment,
                "25.0",
                quality,
                segment,
                "15.0",
                quality,
                segment,
                "70",
                quality,
                segment,
            ]
        )

    return stream.getvalue().encode("cp932")


def synthetic_download(content: bytes) -> Download:
    """Represent a successful offline HTTP response."""
    return Download(
        content=content,
        retrieved_at="2026-12-21T09:00:00+00:00",
        content_type="application/octet-stream",
        content_disposition='attachment; filename="data.csv"',
        status=200,
    )


def test_valid_resource() -> None:
    result = validate_batch_csv(
        synthetic_csv(),
        BATCH,
        NAME_INDEX,
    )

    assert result["observation_dates"] == 183
    assert result["station_days"] == 183
    assert result["measurement_slots"] == 732
    assert result["columns"] == 13
    assert result["missing_homogeneity_fields"] == 0


def test_missing_observation_date() -> None:
    with pytest.raises(ValueError, match="Unexpected acquisition row count"):
        validate_batch_csv(
            synthetic_csv(omitted_date=date(2008, 7, 1)),
            BATCH,
            NAME_INDEX,
        )


@pytest.mark.parametrize("quality", ["", "9", "invalid"])
def test_invalid_quality_information(quality: str) -> None:
    with pytest.raises(ValueError, match="quality information"):
        validate_batch_csv(
            synthetic_csv(quality=quality),
            BATCH,
            NAME_INDEX,
        )


def test_missing_homogeneity_is_reported() -> None:
    result = validate_batch_csv(
        synthetic_csv(segment=""),
        BATCH,
        NAME_INDEX,
    )

    assert result["missing_homogeneity_fields"] == 732


def test_invalid_homogeneity_representation() -> None:
    with pytest.raises(ValueError, match="Invalid homogeneity"):
        validate_batch_csv(
            synthetic_csv(segment="invalid"),
            BATCH,
            NAME_INDEX,
        )


def test_unknown_station_header() -> None:
    with pytest.raises(ValueError, match="Unresolved or ambiguous"):
        validate_batch_csv(
            synthetic_csv(station_name="大阪"),
            BATCH,
            NAME_INDEX,
        )


def test_ambiguous_station_header() -> None:
    with pytest.raises(ValueError, match="Unresolved or ambiguous"):
        validate_batch_csv(
            synthetic_csv(),
            BATCH,
            {"東京": frozenset({"662", "772"})},
        )


def test_wrong_station_identity() -> None:
    with pytest.raises(ValueError, match="Unexpected acquisition station domain"):
        validate_batch_csv(
            synthetic_csv(),
            BATCH,
            {"東京": frozenset({"772"})},
        )


def test_acquisition_and_resume(tmp_path: Path) -> None:
    calls: list[bytes] = []
    raw = synthetic_csv()

    def transport(body: bytes) -> Download:
        calls.append(body)
        return synthetic_download(raw)

    assert acquire_batch(tmp_path, BATCH, NAME_INDEX, transport)
    assert not acquire_batch(tmp_path, BATCH, NAME_INDEX, transport)

    assert len(calls) == 1

    directory = tmp_path / BATCH.identifier

    assert (directory / "data.csv").read_bytes() == raw
    assert (directory / "request.form").read_bytes() == calls[0]

    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))

    assert manifest["batch_id"] == BATCH.identifier
    assert manifest["validation"]["measurement_slots"] == 732


def test_modified_resource_is_rejected(tmp_path: Path) -> None:
    def transport(_: bytes) -> Download:
        return synthetic_download(synthetic_csv())

    acquire_batch(tmp_path, BATCH, NAME_INDEX, transport)

    source = tmp_path / BATCH.identifier / "data.csv"
    source.write_bytes(b"modified")

    with pytest.raises(ValueError, match="provenance mismatch"):
        acquire_batch(tmp_path, BATCH, NAME_INDEX, transport)


def test_invalid_response_is_preserved(tmp_path: Path) -> None:
    raw = b"<html>Unexpected response</html>"

    def transport(_: bytes) -> Download:
        return Download(
            content=raw,
            retrieved_at="2026-12-21T09:00:00+00:00",
            content_type="text/html",
            content_disposition="",
            status=200,
        )

    with pytest.raises(ValueError, match="Unexpected content type"):
        acquire_batch(tmp_path, BATCH, NAME_INDEX, transport)

    directory = tmp_path / BATCH.identifier

    assert (directory / "data.csv").read_bytes() == raw
    assert not (directory / "manifest.json").exists()


def test_incomplete_acquisition_is_not_repeated(tmp_path: Path) -> None:
    directory = tmp_path / BATCH.identifier
    directory.mkdir()

    def transport(_: bytes) -> Download:
        pytest.fail("No network acquisition should have been attempted.")

    with pytest.raises(ValueError, match="Incomplete acquisition"):
        acquire_batch(tmp_path, BATCH, NAME_INDEX, transport)


def test_failed_validation_can_be_finalized_offline(
    tmp_path: Path,
) -> None:
    raw = synthetic_csv()

    def transport(_: bytes) -> Download:
        return synthetic_download(raw)

    with pytest.raises(ValueError, match="Unresolved or ambiguous"):
        acquire_batch(
            tmp_path,
            BATCH,
            {},
            transport,
        )

    directory = tmp_path / BATCH.identifier

    assert (directory / "response.json").is_file()
    assert (directory / "data.csv").read_bytes() == raw
    assert not (directory / "manifest.json").exists()

    manifest = finalize_batch(
        directory,
        BATCH,
        NAME_INDEX,
    )

    assert manifest["batch_id"] == BATCH.identifier
    assert (directory / "manifest.json").is_file()

    # A completed acquisition can be resumed without network access.
    def forbidden_transport(_: bytes) -> Download:
        pytest.fail("Unexpected repeated acquisition.")

    assert not acquire_batch(
        tmp_path,
        BATCH,
        NAME_INDEX,
        forbidden_transport,
    )
