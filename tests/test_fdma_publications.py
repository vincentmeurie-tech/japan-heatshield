"""Tests for the selected publication comparison."""

from dataclasses import replace
from datetime import date
from hashlib import sha256
from pathlib import Path

import pytest

openpyxl = pytest.importorskip("openpyxl")

from scripts.research.compare_fdma_publications import (  # noqa: E402
    CODES,
    MONTHLY_COUNTS,
    PUBLICATIONS,
    WeeklyPublication,
    compare_month,
    compare_week,
    load_month,
    preliminary_counts,
    verify_resource,
)
from scripts.research.fdma_validation_rules import expected_monthly_keys  # noqa: E402


@pytest.mark.parametrize("publication", PUBLICATIONS)
def test_transcription(publication: WeeklyPublication) -> None:
    counts = preliminary_counts(publication)
    assert set(counts) == CODES
    assert sum(counts.values()) == publication.national_total
    assert len(publication.sha256) == 64


def test_invalid_transcription() -> None:
    with pytest.raises(ValueError):
        preliminary_counts(replace(PUBLICATIONS[0], national_total=0))


def test_revision_compensation() -> None:
    publication = PUBLICATIONS[0]
    panel = dict.fromkeys(expected_monthly_keys(2026, 6, CODES), 0)
    for code, count in preliminary_counts(publication).items():
        panel[code, publication.start] = count
    panel[1, publication.start] += 5
    panel[2, publication.start] -= 5
    result = compare_week(publication, panel)
    assert result.net_revision == 0
    assert result.absolute_revision == 10
    assert (result.increased, result.decreased, result.unchanged) == (1, 1, 45)


def test_missing_week_key() -> None:
    publication = PUBLICATIONS[0]
    panel = dict.fromkeys(expected_monthly_keys(2026, 6, CODES), 0)
    del panel[1, publication.start]
    with pytest.raises(ValueError):
        compare_week(publication, panel)


def test_monthly_agreement() -> None:
    panel = dict.fromkeys(expected_monthly_keys(2026, 7, CODES), 0)
    for day, count in enumerate(MONTHLY_COUNTS, 1):
        panel[1, date(2026, 7, day)] = count
    assert compare_month(panel)["matching_days"] == 31
    panel[1, date(2026, 7, 1)] += 1
    assert compare_month(panel)["matching_days"] == 30


def test_resource_fingerprint(tmp_path: Path) -> None:
    path = tmp_path / "resource.pdf"
    path.write_bytes(b"example")
    verify_resource(path, sha256(b"example").hexdigest())
    with pytest.raises(ValueError):
        verify_resource(path, sha256(b"other").hexdigest())


@pytest.mark.parametrize("duplicate", [False, True])
def test_month_loader(tmp_path: Path, duplicate: bool) -> None:
    workbook = openpyxl.Workbook()
    sheet = workbook.active
    assert sheet is not None
    sheet.title = "2026_06"
    sheet.append(["日付", "都道府県コード", "搬送人員（計）"])
    for code, day in sorted(expected_monthly_keys(2026, 6, CODES)):
        sheet.append([day, code, 0])
    if duplicate:
        sheet.append([date(2026, 6, 1), 1, 0])
    path = tmp_path / "archive.xlsx"
    workbook.save(path)
    workbook.close()
    if duplicate:
        with pytest.raises(ValueError):
            load_month(path, 2026, 6)
    else:
        assert len(load_month(path, 2026, 6)) == 1410
