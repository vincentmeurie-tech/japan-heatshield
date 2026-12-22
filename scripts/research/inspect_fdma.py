"""Audit historical FDMA observations without modifying source resources."""

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date, datetime
from hashlib import file_digest
from importlib import import_module
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Protocol, TypedDict, cast

# Support both the existing direct invocation and package imports in tests.
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from scripts.research.fdma_validation_rules import (  # noqa: E402
    ObservationKey,
    assess_coverage,
    evaluate_classification,
    expected_monthly_keys,
    is_valid_count,
    normalize_observation_date,
    normalize_prefecture_code,
)
from scripts.research.research_io import strict_json_loads  # noqa: E402

ROOT = Path("data/raw/fdma")
REFERENCE = "reference/heatstroke003_code.xlsx"
DATE = "日付"
CODE = "都道府県コード"
TOTAL = "搬送人員（計）"
AGE = tuple(f"年齢区分：{name}" for name in ("新生児", "乳幼児", "少年", "成人", "高齢者"))
UNKNOWN = "年齢区分：不明"
SEVERITY = tuple(f"傷病程度：{name}" for name in ("死亡", "重症", "中等症", "軽症", "その他"))
LOCATION = tuple(
    f"発生場所：{name}"
    for name in (
        "住居",
        "仕事場①",
        "仕事場②",
        "教育機関",
        "公衆(屋内)",
        "公衆(屋外)",
        "道路",
        "その他",
    )
)
COMMON = frozenset((DATE, CODE, TOTAL, *AGE, *SEVERITY))
SCHEMAS = {
    COMMON | {UNKNOWN}: "A",
    COMMON | {UNKNOWN, *LOCATION}: "B",
    COMMON | set(LOCATION): "C",
}
BASELINES = {2024: (7191, 97578, 1130), 2025: (7191, 100510, 1156)}
BASELINE_HASHES = {
    2024: "d61357c11ae0c1824b5b85431d8acf131d69d341794766ba5416abc49e1b3d60",
    2025: "d7e0c764f0b1f83fbfdb62afcdd105701811bb9b5f96f0ba8ab673edddf49316",
}
REFERENCE_HASH = "ce39927260fc760f331f4da74dc08d599db31dfa921faaabc696eec5b4e25bb1"
EXCEPTION_HASH = "713af5a019e6a3b4bc32a65692331da7ed0936a8d91202fbe5614d94b0403644"
SHEET_PATTERN = re.compile(r"(\d{4})[_.](0[1-9]|1[0-2])")


type UnnamedCell = tuple[int, int, object, object, object]


class SheetReader(Protocol):
    """Minimal interface required by the spreadsheet audit."""

    @property
    def title(self) -> str: ...

    def iter_rows(self, *, values_only: bool) -> Iterator[tuple[object, ...]]: ...


class WorkbookReader(Protocol):
    """Read-only workbook operations used by this investigation."""

    @property
    def worksheets(self) -> list[SheetReader]: ...

    def __getitem__(self, title: str) -> SheetReader: ...

    def close(self) -> None: ...


def open_workbook(path: Path, *, data_only: bool) -> WorkbookReader:
    """Load the optional research dependency only when reading a workbook."""
    module = import_module("openpyxl")
    return cast(WorkbookReader, module.load_workbook(path, read_only=True, data_only=data_only))


class KeyReport(TypedDict):
    prefecture_code: int
    date: str


class RowIssue(TypedDict):
    row: int
    issues: list[str]


class SheetReport(TypedDict):
    sheet: str
    year: int
    month: int
    schema_family: str
    source_exception: str | None
    expected_count: int
    observed_identity_rows: int
    coverage: float
    missing_keys: list[KeyReport]
    unexpected_keys: list[KeyReport]
    duplicate_keys: list[KeyReport]
    duplicate_excess_rows: int
    counts: dict[str, int]
    classifications: dict[str, dict[str, int]]
    row_issues: list[RowIssue]
    admissible_target_count: int
    admissible_transport_sum: int
    admissible_zero_count: int
    global_ambiguous_rows: list[int]


class DuplicateLocation(TypedDict):
    year: int
    sheet: str
    row: int
    total_repr: str


class DuplicateReport(KeyReport):
    locations: list[DuplicateLocation]


class ArchiveReport(TypedDict):
    report_kind: str
    reference_sha256: str
    annual_sha256: dict[int, str]
    annual: dict[int, dict[str, int]]
    worksheets: list[SheetReport]
    global_duplicate_keys: list[DuplicateReport]
    baseline_failures: list[int]
    reference_matches_baseline: bool


@dataclass(frozen=True, slots=True)
class Record:
    """An identified physical observation, not necessarily an accepted target."""

    key: ObservationKey
    total: object
    row: int
    sheet: str
    year: int
    in_domain: bool


@dataclass(slots=True)
class SheetAudit:
    """Intermediate result; archive-wide uniqueness is assessed afterwards."""

    report: SheetReport
    records: list[Record]


def sha256(path: Path) -> str:
    """Return the canonical lowercase resource digest."""
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def annual_filename(year: int) -> str:
    """Identify a workbook in the already discovered 2008-2026 inventory."""
    if not 2008 <= year <= 2026:
        raise ValueError(f"Year outside audited archive: {year}")
    suffix = f"h{year - 1988}" if year <= 2018 else f"r{year - 2018}"
    if year == 2015:
        suffix += "_2"
    return f"heatstroke003_data_{suffix}.xlsx"


def collection_months(year: int) -> range:
    """Return the observed worksheet calendar, not a proof of collection completeness."""
    if not 2008 <= year <= 2026:
        raise ValueError(f"Year outside audited archive: {year}")
    first = 7 if year <= 2009 else 6 if year <= 2014 or year == 2020 else 5
    return range(first, 10)


def load_reference(path: Path) -> frozenset[int]:
    """Validate the geographical reference independently of the observations."""
    workbook = open_workbook(path, data_only=True)
    try:
        rows = workbook["都道府県コード"].iter_rows(values_only=True)
        next(rows)
        codes = [
            normalize_prefecture_code(row[0])
            for row in rows
            if any(value is not None for value in row)
        ]
    finally:
        workbook.close()
    if len(codes) != 47 or set(codes) != set(range(1, 48)):
        raise ValueError("Invalid prefecture reference coverage or duplicate identifiers.")
    return frozenset(codes)


def key_json(key: ObservationKey) -> KeyReport:
    """Convert a key to its JSON representation."""
    return {"prefecture_code": key[0], "date": key[1].isoformat()}


def keys_json(keys: frozenset[ObservationKey]) -> list[KeyReport]:
    """Return deterministically ordered observation keys."""
    return [key_json(key) for key in sorted(keys)]


def known_exception(
    filename: str,
    fingerprint: str,
    sheet_name: str,
    cells: list[UnnamedCell],
) -> bool:
    """Recognize FDMA-008 only for the documented resource and observations."""
    return (
        filename == "heatstroke003_data_h20.xlsx"
        and fingerprint == EXCEPTION_HASH
        and sheet_name == "2008_08"
        and len(cells) == 16
        and {cell[0] for cell in cells} == set(range(482, 498))
        and all(
            col == 15
            and type(value) is int
            and value == 0
            and type(code) is int
            and code == 16
            and observed_date == datetime(2008, 8, row - 466)
            for row, col, value, observed_date, code in cells
        )
    )


def inspect_sheet(
    sheet: SheetReader,
    raw_sheet: SheetReader,
    *,
    filename: str,
    fingerprint: str,
    year: int,
    month: int,
    codes: frozenset[int],
) -> SheetAudit:
    """Inspect every physical row and preserve distinct validation dimensions."""
    expected = expected_monthly_keys(year, month, codes)
    rows = sheet.iter_rows(values_only=True)
    raw_rows = raw_sheet.iter_rows(values_only=True)
    raw_header = next(raw_rows, ())
    cached_header = next(rows, ())
    if raw_header != cached_header:
        raise ValueError(f"{sheet.title}: header differs between formula and cached views")
    header = list(raw_header)
    while header and header[-1] is None:
        header.pop()
    if not header or any(not isinstance(value, str) or not value.strip() for value in header):
        raise ValueError(f"{sheet.title}: invalid header")
    names = [str(value).strip() for value in header]
    if len(names) != len(set(names)) or frozenset(names) not in SCHEMAS:
        raise ValueError(f"{sheet.title}: unrecognized or duplicate schema: {names!r}")
    family = SCHEMAS[frozenset(names)]
    index = {name: i for i, name in enumerate(names)}
    groups: dict[str, tuple[str, ...] | None] = {
        "age": (*AGE, UNKNOWN) if UNKNOWN in index else AGE,
        "severity": SEVERITY,
        "location": LOCATION if set(LOCATION) <= index.keys() else None,
    }
    counts: Counter[str] = Counter()
    category_counts: dict[str, Counter[str]] = {name: Counter() for name in groups}
    records: list[Record] = []
    issues: list[RowIssue] = []
    unnamed: list[UnnamedCell] = []
    for number, (row, raw_row) in enumerate(zip(rows, raw_rows, strict=True), start=2):
        counts["physical_rows"] += 1
        for column, value in enumerate(raw_row[len(names) :], start=len(names) + 1):
            if value is not None:
                unnamed.append((number, column, value, row[index[DATE]], row[index[CODE]]))
        if all(value is None for value in raw_row[: len(names)]):
            counts["blank_named_rows"] += 1
            continue
        counts["nonblank_named_rows"] += 1
        for field, column in index.items():
            raw_value = raw_row[column]
            if isinstance(raw_value, str) and raw_value.startswith("="):
                counts[f"formula_field:{field}"] += 1
        total = row[index[TOTAL]]
        row_issues: list[str] = []
        if not is_valid_count(total):
            counts["invalid_total"] += 1
            row_issues.append(f"invalid_total: {total!r}")
        observed_date: date | None
        try:
            observed_date = normalize_observation_date(row[index[DATE]])
        except ValueError:
            counts["invalid_date"] += 1
            row_issues.append(f"invalid_date: {row[index[DATE]]!r}")
            observed_date = None
        code: int | None
        try:
            code = normalize_prefecture_code(row[index[CODE]])
            if code not in codes:
                raise ValueError("Code outside reference")
        except ValueError:
            counts["invalid_code"] += 1
            row_issues.append(f"invalid_code: {row[index[CODE]]!r}")
            code = None
        if code is not None and observed_date is not None:
            key = (code, observed_date)
            records.append(Record(key, total, number, sheet.title, year, key in expected))
            if key not in expected:
                row_issues.append("unexpected_key")
        for group, fields in groups.items():
            values = [row[index[field]] for field in fields] if fields is not None else None
            result = evaluate_classification(total, values)
            category_counts[group][f"{result.status.value}:{result.reason.value}"] += 1
            if result.status.value == "FAIL" or result.reason.value == "MISSING_CATEGORY_COUNT":
                row_issues.append(f"{group}:{result.reason.value}")
            if fields is not None:
                for field in fields:
                    if row[index[field]] is None:
                        counts[f"missing_field:{field}"] += 1
        if row_issues:
            issues.append({"row": number, "issues": row_issues})
    exception = None
    if unnamed:
        if not known_exception(filename, fingerprint, sheet.title, unnamed):
            raise ValueError(f"{sheet.title}: unexplained unnamed cells: {unnamed[:5]!r}")
        exception = "FDMA-008"
    coverage = assess_coverage(expected, (record.key for record in records))
    report: SheetReport = {
        "sheet": sheet.title,
        "year": year,
        "month": month,
        "schema_family": family,
        "source_exception": exception,
        "expected_count": coverage.expected_count,
        "observed_identity_rows": coverage.observed_row_count,
        "coverage": coverage.coverage,
        "missing_keys": keys_json(coverage.missing_keys),
        "unexpected_keys": keys_json(coverage.unexpected_keys),
        "duplicate_keys": keys_json(coverage.duplicate_keys),
        "duplicate_excess_rows": coverage.duplicate_excess_rows,
        "counts": dict(counts),
        "classifications": {k: dict(v) for k, v in category_counts.items()},
        "row_issues": issues,
        "admissible_target_count": 0,
        "admissible_transport_sum": 0,
        "admissible_zero_count": 0,
        "global_ambiguous_rows": [],
    }
    return SheetAudit(report, records)


def inspect_archive(root: Path) -> ArchiveReport:
    """Inspect the known archive and reject unexplained structural changes."""
    codes = load_reference(root / REFERENCE)
    paths = {year: root / annual_filename(year) for year in range(2008, 2027)}
    if set(root.glob("*.xlsx")) != set(paths.values()):
        raise ValueError("Annual workbook inventory differs from the documented 19 resources.")
    audits: list[SheetAudit] = []
    fingerprints: dict[int, str] = {}
    for year, path in paths.items():
        fingerprint = sha256(path)
        fingerprints[year] = fingerprint
        cached = open_workbook(path, data_only=True)
        try:
            raw = open_workbook(path, data_only=False)
            try:
                seen: set[int] = set()
                for sheet in cached.worksheets:
                    match = SHEET_PATTERN.fullmatch(sheet.title)
                    if match is None or int(match[1]) != year:
                        raise ValueError(
                            f"Unexpected worksheet identity: {path.name}:{sheet.title}"
                        )
                    month = int(match[2])
                    if month not in collection_months(year) or month in seen:
                        raise ValueError(f"Unexpected or repeated month: {path.name}:{sheet.title}")
                    seen.add(month)
                    audits.append(
                        inspect_sheet(
                            sheet,
                            raw[sheet.title],
                            filename=path.name,
                            fingerprint=fingerprint,
                            year=year,
                            month=month,
                            codes=codes,
                        )
                    )
                if seen != set(collection_months(year)):
                    raise ValueError(f"Missing worksheets for {year}")
            finally:
                raw.close()
        finally:
            cached.close()
        print(f"Inspected {year}: {len(seen)} worksheets", flush=True)
    return summarize(audits, fingerprints, sha256(root / REFERENCE))


def summarize(
    audits: list[SheetAudit], fingerprints: dict[int, str], reference_hash: str
) -> ArchiveReport:
    """Assess uniqueness across the whole archive and compare known baselines."""
    locations: dict[ObservationKey, list[Record]] = defaultdict(list)
    for audit in audits:
        for record in audit.records:
            locations[record.key].append(record)
    duplicates = {key: records for key, records in locations.items() if len(records) > 1}
    annual: dict[int, Counter[str]] = defaultdict(Counter)
    baseline_failures: list[int] = []
    for audit in audits:
        report = audit.report
        year = report["year"]
        valid_totals: list[int] = []
        for record in audit.records:
            if record.in_domain and record.key not in duplicates and is_valid_count(record.total):
                valid_totals.append(record.total)
        report["admissible_target_count"] = len(valid_totals)
        report["admissible_transport_sum"] = sum(valid_totals)
        report["admissible_zero_count"] = valid_totals.count(0)
        report["global_ambiguous_rows"] = [r.row for r in audit.records if r.key in duplicates]
        annual[year].update(
            {
                "expected": report["expected_count"],
                "admissible": len(valid_totals),
                "transports": sum(valid_totals),
                "zeros": valid_totals.count(0),
            }
        )
        for results in report["classifications"].values():
            annual[year]["classification_failures"] += sum(
                n for k, n in results.items() if k.startswith("FAIL:")
            )
            annual[year]["classification_non_evaluated"] += sum(
                n
                for k, n in results.items()
                if k.startswith("NOT_EVALUATED:") and not k.endswith(":NOT_APPLICABLE")
            )
        annual[year].update(report["counts"])
        annual[year]["missing_keys"] += len(report["missing_keys"])
        annual[year]["unexpected_keys"] += len(report["unexpected_keys"])
        annual[year]["duplicate_keys"] += len(report["duplicate_keys"])
        annual[year]["global_ambiguous_rows"] += len(report["global_ambiguous_rows"])
    for year, baseline in BASELINES.items():
        if year not in annual:
            continue
        result = annual[year]
        actual = (result["admissible"], result["transports"], result["zeros"])
        if (
            actual != baseline
            or fingerprints.get(year) != BASELINE_HASHES[year]
            or any(
                result[k]
                for k in (
                    "missing_keys",
                    "unexpected_keys",
                    "duplicate_keys",
                    "global_ambiguous_rows",
                    "invalid_total",
                    "invalid_date",
                    "invalid_code",
                    "classification_failures",
                    "classification_non_evaluated",
                    "blank_named_rows",
                )
            )
        ):
            baseline_failures.append(year)
    global_duplicates: list[DuplicateReport] = [
        {
            "prefecture_code": key[0],
            "date": key[1].isoformat(),
            "locations": [
                {"year": r.year, "sheet": r.sheet, "row": r.row, "total_repr": repr(r.total)}
                for r in records
            ],
        }
        for key, records in sorted(duplicates.items())
    ]
    return {
        "report_kind": "historical_audit_not_dataset_acceptance",
        "reference_sha256": reference_hash,
        "annual_sha256": fingerprints,
        "annual": {year: dict(counts) for year, counts in sorted(annual.items())},
        "worksheets": [audit.report for audit in audits],
        "global_duplicate_keys": global_duplicates,
        "baseline_failures": baseline_failures,
        "reference_matches_baseline": reference_hash == REFERENCE_HASH,
    }


def publish_archive_report(root: Path, report: ArchiveReport) -> Path:
    """Preserve existing evidence and keep failed audits separate."""
    accepted = not report["baseline_failures"] and report["reference_matches_baseline"]
    filename = (
        "historical-validation-report.json"
        if accepted
        else "historical-validation-report.failed.json"
    )
    destination = root / filename
    raw = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False).encode("utf-8")
    expected = strict_json_loads(raw)
    # Stage the complete file on the same filesystem and publish without replacement.
    with TemporaryDirectory(dir=root) as staging:
        temporary = Path(staging) / filename
        temporary.write_bytes(raw)
        try:
            destination.hardlink_to(temporary)
        except FileExistsError:
            if strict_json_loads(destination.read_bytes()) != expected:
                raise ValueError(f"Existing report differs: {destination}") from None
    return destination


def main() -> None:
    """Write a local report; fail on structural errors or baseline regressions."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    report = inspect_archive(args.root)
    destination = publish_archive_report(args.root, report)
    print("YEAR | EXPECTED | ADMISSIBLE | TRANSPORTS | MISSING | UNEXPECTED | AMBIGUOUS ROWS")
    for year, counts in report["annual"].items():
        print(
            f"{year} | {counts['expected']} | {counts['admissible']} | {counts['transports']} | "
            f"{counts.get('missing_keys', 0)} | {counts.get('unexpected_keys', 0)} | "
            f"{counts.get('global_ambiguous_rows', 0)}"
        )
    print(f"Report: {destination}")
    print(f"Baseline failures: {report['baseline_failures']}")
    print(f"Reference matches baseline: {report['reference_matches_baseline']}")
    if report["baseline_failures"] or not report["reference_matches_baseline"]:
        raise SystemExit(1)
    print("Audit completed; historical findings require assessment before dataset acceptance.")


if __name__ == "__main__":
    main()
