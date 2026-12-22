"""Integration tests for the historical FDMA audit using synthetic workbooks."""

import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import pytest
from scripts.research import inspect_fdma as audit

openpyxl = pytest.importorskip("openpyxl")
Workbook = openpyxl.Workbook
load_workbook = openpyxl.load_workbook


def headers(family: str) -> list[str]:
    fields = [audit.DATE, audit.CODE, audit.TOTAL, *audit.AGE]
    if family != "C":
        fields.append(audit.UNKNOWN)
    fields.extend(audit.SEVERITY)
    if family != "A":
        fields.extend(audit.LOCATION)
    return fields


def observation(
    when: datetime,
    code: object,
    *,
    family: str = "B",
    total: int = 2,
    unknown: object = 0,
) -> list[object]:
    values: dict[str, object] = dict.fromkeys(headers(family), 0)
    values.update({audit.DATE: when, audit.CODE: code, audit.TOTAL: total})
    values[audit.AGE[-1]] = total
    values[audit.SEVERITY[-1]] = total
    if family != "C":
        values[audit.UNKNOWN] = unknown
    if family != "A":
        values[audit.LOCATION[0]] = total
    return [values[field] for field in headers(family)]


def inspect_synthetic(
    tmp_path: Path,
    year: int,
    month: int,
    family: str,
    rows: list[list[object]],
    *,
    unnamed: object = None,
) -> audit.SheetAudit:
    path = tmp_path / f"{year}_{month:02}.xlsx"
    workbook = Workbook()
    sheet = workbook.active
    assert sheet is not None
    sheet.title = f"{year}_{month:02}"
    sheet.append(headers(family))
    for row in rows:
        sheet.append(row)
    if unnamed is not None:
        sheet.cell(2, len(headers(family)) + 1, unnamed)
    workbook.save(path)
    workbook.close()
    cached = load_workbook(path, read_only=True, data_only=True)
    raw = load_workbook(path, read_only=True, data_only=False)
    try:
        return audit.inspect_sheet(
            cached[sheet.title],
            raw[sheet.title],
            filename=path.name,
            fingerprint=audit.sha256(path),
            year=year,
            month=month,
            codes=frozenset({1, 2}),
        )
    finally:
        cached.close()
        raw.close()


@pytest.mark.parametrize("family", ["A", "B", "C"])
def test_recognizes_schema_families(tmp_path: Path, family: str) -> None:
    result = inspect_synthetic(
        tmp_path,
        2017,
        5,
        family,
        [
            observation(datetime(2017, 5, 1), "１", family=family),
        ],
    )
    assert result.report["schema_family"] == family
    assert result.report["classifications"]["age"] == {"PASS:RECONCILED": 1}
    expected_location = "NOT_EVALUATED:NOT_APPLICABLE" if family == "A" else "PASS:RECONCILED"
    assert result.report["classifications"]["location"] == {expected_location: 1}
    assert len(result.report["missing_keys"]) == 61


def test_missing_category_does_not_invalidate_target(tmp_path: Path) -> None:
    result = inspect_synthetic(
        tmp_path,
        2026,
        5,
        "B",
        [
            observation(datetime(2026, 5, 1), 1, unknown=None),
        ],
    )
    report = audit.summarize([result], {}, "synthetic")
    assert report["annual"][2026]["admissible"] == 1
    assert report["annual"][2026]["transports"] == 2
    assert report["annual"][2026]["classification_non_evaluated"] == 1
    assert result.report["counts"][f"missing_field:{audit.UNKNOWN}"] == 1


def test_duplicate_between_sheets_is_excluded_everywhere(tmp_path: Path) -> None:
    row = observation(datetime(2017, 5, 1), 1)
    may = inspect_synthetic(tmp_path, 2017, 5, "B", [row])
    june = inspect_synthetic(tmp_path, 2017, 6, "B", [row])
    report = audit.summarize([may, june], {}, "synthetic")
    assert report["annual"][2017]["admissible"] == 0
    assert report["annual"][2017]["global_ambiguous_rows"] == 2
    assert len(report["global_duplicate_keys"]) == 1
    assert len(june.report["unexpected_keys"]) == 1
    assert not may.report["duplicate_keys"]


def test_invalid_target_keeps_identity_coverage(tmp_path: Path) -> None:
    row = observation(datetime(2017, 5, 1), 1)
    row[2] = -1
    result = inspect_synthetic(tmp_path, 2017, 5, "B", [row])
    report = audit.summarize([result], {}, "synthetic")
    assert result.report["observed_identity_rows"] == 1
    assert report["annual"][2017]["invalid_total"] == 1
    assert report["annual"][2017]["admissible"] == 0


@pytest.mark.parametrize("value", [0, "=0"])
def test_unknown_column_data_is_not_silently_discarded(tmp_path: Path, value: object) -> None:
    with pytest.raises(ValueError, match="unexplained unnamed cells"):
        inspect_synthetic(
            tmp_path,
            2017,
            5,
            "B",
            [
                observation(datetime(2017, 5, 1), 1),
            ],
            unnamed=value,
        )


def test_exception_matches_only_documented_resource() -> None:
    cells: list[audit.UnnamedCell] = [
        (row, 15, 0, datetime(2008, 8, row - 466), 16) for row in range(482, 498)
    ]
    filename = "heatstroke003_data_h20.xlsx"
    assert audit.known_exception(filename, audit.EXCEPTION_HASH, "2008_08", cells)
    assert not audit.known_exception(filename, "different", "2008_08", cells)
    assert not audit.known_exception(filename, audit.EXCEPTION_HASH, "2008_08", cells[:-1])
    altered = [*cells[:-1], (497, 15, 1, datetime(2008, 8, 31), 16)]
    assert not audit.known_exception(filename, audit.EXCEPTION_HASH, "2008_08", altered)


def test_archive_calendar_and_inventory() -> None:
    from calendar import monthrange

    assert sum(len(audit.collection_months(year)) for year in range(2008, 2027)) == 85
    assert (
        sum(
            monthrange(year, month)[1] * 47
            for year in range(2008, 2027)
            for month in audit.collection_months(year)
        )
        == 122153
    )
    assert audit.annual_filename(2015) == "heatstroke003_data_h27_2.xlsx"
    assert audit.annual_filename(2019) == "heatstroke003_data_r1.xlsx"


def test_cli_full_synthetic_archive_reports_baseline_failure(tmp_path: Path) -> None:
    reference = tmp_path / audit.REFERENCE
    reference.parent.mkdir()
    workbook = Workbook()
    sheet = workbook.active
    assert sheet is not None
    sheet.title = "都道府県コード"
    sheet.append(["code"])
    for code in range(1, 48):
        sheet.append([code])
    workbook.save(reference)
    workbook.close()
    for year in range(2008, 2027):
        workbook = Workbook()
        active = workbook.active
        assert active is not None
        workbook.remove(active)
        family = "A" if year <= 2016 else "C" if year == 2024 else "B"
        for month in audit.collection_months(year):
            separator = "." if year == 2013 and month > 6 else "_"
            sheet = workbook.create_sheet(f"{year}{separator}{month:02}")
            sheet.append(headers(family))
            sheet.append(observation(datetime(year, month, 1), 1, family=family))
        workbook.save(tmp_path / audit.annual_filename(year))
        workbook.close()
    original = tmp_path / "historical-validation-report.json"
    original.write_bytes(b'{"preserved": true}')
    command = [sys.executable, str(Path(audit.__file__).resolve()), "--root", str(tmp_path)]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    assert result.returncode == 1, result.stderr
    assert original.read_bytes() == b'{"preserved": true}'
    report = json.loads(
        (tmp_path / "historical-validation-report.failed.json").read_text(encoding="utf-8")
    )
    assert len(report["worksheets"]) == 85
    assert sum(year["expected"] for year in report["annual"].values()) == 122153
    assert sum(year["admissible"] for year in report["annual"].values()) == 85
    assert report["baseline_failures"] == [2024, 2025]
    assert not report["reference_matches_baseline"]


def test_matching_baseline_is_accepted(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    result = inspect_synthetic(
        tmp_path,
        2024,
        5,
        "C",
        [
            observation(datetime(2024, 5, day), code, family="C")
            for day in range(1, 32)
            for code in (1, 2)
        ],
    )
    monkeypatch.setattr(audit, "BASELINES", {2024: (62, 124, 0)})
    monkeypatch.setattr(audit, "BASELINE_HASHES", {2024: "synthetic"})
    report = audit.summarize([result], {2024: "synthetic"}, audit.REFERENCE_HASH)
    assert report["baseline_failures"] == []
    assert report["reference_matches_baseline"]
    changed = audit.summarize([result], {2024: "changed"}, audit.REFERENCE_HASH)
    assert changed["baseline_failures"] == [2024]


def test_cli_preserves_existing_successful_report(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(audit, "BASELINES", {})
    report = audit.summarize([], {}, audit.REFERENCE_HASH)
    monkeypatch.setattr(audit, "inspect_archive", lambda root: report)
    monkeypatch.setattr(sys, "argv", ["inspect_fdma", "--root", str(tmp_path)])
    destination = tmp_path / "historical-validation-report.json"
    original = json.dumps(report, ensure_ascii=False).encode("utf-8")
    destination.write_bytes(original)

    audit.main()
    assert destination.read_bytes() == original

    report["reference_sha256"] = "different"
    with pytest.raises(ValueError, match="Existing report differs"):
        audit.main()
    assert destination.read_bytes() == original
