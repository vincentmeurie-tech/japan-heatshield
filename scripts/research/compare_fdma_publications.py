"""Compare selected FDMA preliminary publications with the historical archive."""

import json
import sys
from collections import Counter
from dataclasses import asdict, dataclass
from datetime import date
from hashlib import file_digest
from pathlib import Path

# Support direct execution and package imports with a single module identity.
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from scripts.research.fdma_validation_rules import (  # noqa: E402
    assess_coverage,
    expected_monthly_keys,
    is_valid_count,
    normalize_observation_date,
    normalize_prefecture_code,
)
from scripts.research.inspect_fdma import open_workbook  # noqa: E402

ROOT = Path("data/raw/fdma")
CODES = frozenset(range(1, 48))
ARCHIVE_HASH = "6360e478b7d315934052692cfb573a1d135486538545fa0f2b6d1426d331e5b4"
MONTHLY_HASH = "ca885a054f8e665419404180baf6e8a7350c2913eb0b669c447d2f6a2df48cc9"
MONTHLY_COUNTS = (
    146,
    144,
    188,
    149,
    130,
    132,
    357,
    521,
    773,
    907,
    926,
    1052,
    1152,
    1633,
    1876,
    1966,
    1435,
    1295,
    1671,
    2312,
    3436,
    4134,
    3030,
    2177,
    2298,
    1393,
    1384,
    953,
    1030,
    1306,
    1268,
)


@dataclass(frozen=True, slots=True)
class WeeklyPublication:
    """Immutable transcription of a weekly publication, page 5."""

    start: date
    end: date
    sha256: str
    national_total: int
    counts: tuple[int, ...]

    @property
    def filename(self) -> str:
        return f"heatstroke_sokuhouti_{self.start:%Y%m%d}.pdf"


PUBLICATIONS = (
    WeeklyPublication(
        date(2026, 6, 1),
        date(2026, 6, 7),
        "65694f31eb625a1a867a0563abea62f36dba602b97eb0036f0cbbeefa6a100a4",
        867,
        (
            75,
            18,
            10,
            11,
            14,
            17,
            10,
            24,
            8,
            12,
            54,
            29,
            62,
            21,
            18,
            8,
            13,
            3,
            2,
            17,
            6,
            6,
            33,
            9,
            5,
            25,
            56,
            30,
            12,
            6,
            10,
            7,
            16,
            23,
            4,
            5,
            5,
            9,
            7,
            47,
            8,
            14,
            17,
            9,
            7,
            20,
            45,
        ),
    ),
    WeeklyPublication(
        date(2026, 7, 6),
        date(2026, 7, 12),
        "d89e90a647e06086e44a35e9e9c0a7929b74061187a271d9cc3bc2e7dda6fe0b",
        4580,
        (
            57,
            35,
            46,
            66,
            37,
            53,
            74,
            80,
            26,
            66,
            225,
            132,
            255,
            137,
            94,
            38,
            56,
            33,
            32,
            82,
            77,
            53,
            203,
            73,
            43,
            116,
            230,
            205,
            62,
            40,
            52,
            80,
            94,
            114,
            77,
            43,
            49,
            82,
            29,
            456,
            110,
            101,
            192,
            107,
            62,
            162,
            44,
        ),
    ),
    WeeklyPublication(
        date(2026, 7, 13),
        date(2026, 7, 19),
        "ef81ee2c22463e622938a82c1916e80f0e9d20f1177a7bbaeeb4042deef51f25",
        10857,
        (
            205,
            71,
            90,
            159,
            50,
            63,
            157,
            214,
            114,
            161,
            564,
            403,
            783,
            443,
            131,
            68,
            126,
            49,
            63,
            153,
            199,
            286,
            797,
            222,
            100,
            321,
            1041,
            659,
            166,
            147,
            87,
            79,
            279,
            302,
            132,
            125,
            113,
            211,
            109,
            496,
            83,
            110,
            135,
            190,
            155,
            161,
            85,
        ),
    ),
    WeeklyPublication(
        date(2026, 7, 20),
        date(2026, 7, 26),
        "0e6e3b361976a058c8fd158bae36694a50e9b7b1e66f0cfea6dc8a558d0eac80",
        18591,
        (
            152,
            37,
            69,
            264,
            22,
            68,
            191,
            434,
            265,
            369,
            1382,
            1010,
            2063,
            1057,
            182,
            98,
            141,
            81,
            153,
            260,
            380,
            545,
            1493,
            371,
            181,
            529,
            1667,
            1048,
            296,
            222,
            85,
            78,
            395,
            403,
            164,
            157,
            173,
            196,
            140,
            573,
            124,
            140,
            220,
            203,
            155,
            228,
            127,
        ),
    ),
)


def verify_resource(path: Path, expected: str) -> None:
    """Check the exact source version."""
    with path.open("rb") as stream:
        actual = file_digest(stream, "sha256").hexdigest()
    if actual != expected.lower():
        raise ValueError(f"Unexpected fingerprint: {path}: {actual}")


def preliminary_counts(publication: WeeklyPublication) -> dict[int, int]:
    """Validate the period and transcription."""
    if (publication.end - publication.start).days != 6:
        raise ValueError("Expected seven consecutive days.")
    if len(publication.counts) != 47 or not all(map(is_valid_count, publication.counts)):
        raise ValueError("Invalid preliminary counts.")
    if sum(publication.counts) != publication.national_total:
        raise ValueError("Preliminary national total mismatch.")
    return dict(enumerate(publication.counts, 1))


def load_month(path: Path, year: int, month: int) -> dict[tuple[int, date], int]:
    """Read and validate a full monthly panel before aggregation."""
    expected = expected_monthly_keys(year, month, CODES)
    observed: list[tuple[int, date]] = []
    values: dict[tuple[int, date], int] = {}
    workbook = open_workbook(path, data_only=True)
    try:
        rows = workbook[f"{year}_{month:02d}"].iter_rows(values_only=True)
        header = [str(value).strip() for value in next(rows)]
        if len(header) != len(set(header)):
            raise ValueError("Duplicate column names.")
        d, g, y = (header.index(name) for name in ("日付", "都道府県コード", "搬送人員（計）"))
        for row in rows:
            key = (normalize_prefecture_code(row[g]), normalize_observation_date(row[d]))
            count = row[y]
            if not is_valid_count(count):
                raise ValueError(f"Invalid target: {key}")
            observed.append(key)
            values[key] = count
    finally:
        workbook.close()
    if not assess_coverage(expected, observed).is_complete:
        raise ValueError("Monthly panel coverage or uniqueness failure.")
    return values


@dataclass(frozen=True, slots=True)
class RevisionResult:
    """Weekly comparison metrics and prefecture-level values."""

    start: str
    end: str
    source_sha256: str
    preliminary_total: int
    archived_total: int
    net_revision: int
    absolute_revision: int
    mean_absolute_revision: float
    max_absolute_revision: int
    increased: int
    decreased: int
    unchanged: int
    revised_proportion: float
    relative_absolute_revision: float | None
    rows: tuple[tuple[int, int, int, int], ...]


def compare_week(
    publication: WeeklyPublication, panel: dict[tuple[int, date], int]
) -> RevisionResult:
    """Compare identical geographical and temporal domains."""
    preliminary = preliminary_counts(publication)
    selected = {
        key: value for key, value in panel.items() if publication.start <= key[1] <= publication.end
    }
    expected = frozenset(
        (code, date.fromordinal(day))
        for code in CODES
        for day in range(publication.start.toordinal(), publication.end.toordinal() + 1)
    )
    if set(selected) != expected or not all(map(is_valid_count, selected.values())):
        raise ValueError("Invalid weekly panel.")
    archived: Counter[int] = Counter()
    for (code, _), value in selected.items():
        archived[code] += value
    rows = tuple(
        (code, preliminary[code], archived[code], archived[code] - preliminary[code])
        for code in sorted(CODES)
    )
    delta = [row[3] for row in rows]
    absolute = sum(map(abs, delta))
    total = sum(preliminary.values())
    return RevisionResult(
        publication.start.isoformat(),
        publication.end.isoformat(),
        publication.sha256,
        total,
        sum(archived.values()),
        sum(delta),
        absolute,
        absolute / 47,
        max(map(abs, delta)),
        sum(v > 0 for v in delta),
        sum(v < 0 for v in delta),
        delta.count(0),
        (47 - delta.count(0)) / 47,
        absolute / total if total else None,
        rows,
    )


def compare_month(panel: dict[tuple[int, date], int]) -> dict[str, object]:
    """Reconcile July national daily aggregates against the published totals."""
    if sum(MONTHLY_COUNTS) != 41174 or len(MONTHLY_COUNTS) != 31:
        raise ValueError("Invalid monthly transcription.")
    if set(panel) != expected_monthly_keys(2026, 7, CODES):
        raise ValueError("Invalid July domain.")
    totals: Counter[date] = Counter()
    for (_, day), value in panel.items():
        if not is_valid_count(value):
            raise ValueError("Invalid July target.")
        totals[day] += value
    delta = [totals[date(2026, 7, day)] - count for day, count in enumerate(MONTHLY_COUNTS, 1)]
    return {
        "published_total": 41174,
        "archived_total": sum(totals.values()),
        "matching_days": delta.count(0),
        "absolute_difference": sum(map(abs, delta)),
        "daily_differences": delta,
    }


def main() -> None:
    """Audit four selected weeks and preserve the July baseline."""
    archive = ROOT / "heatstroke003_data_r8.xlsx"
    verify_resource(archive, ARCHIVE_HASH)
    verify_resource(ROOT / "publications/monthly/heatstroke_geppou_202607.pdf", MONTHLY_HASH)
    for publication in PUBLICATIONS:
        verify_resource(ROOT / "publications/weekly" / publication.filename, publication.sha256)
        preliminary_counts(publication)
    june = load_month(archive, 2026, 6)
    july = load_month(archive, 2026, 7)
    panel = june | july
    results = [compare_week(publication, panel) for publication in PUBLICATIONS]
    monthly = compare_month(july)
    baseline = results[2]
    failures = []
    if (
        baseline.archived_total,
        baseline.net_revision,
        baseline.absolute_revision,
        baseline.increased,
        baseline.decreased,
        baseline.unchanged,
    ) != (11028, 171, 257, 31, 6, 10):
        failures.append("Weekly baseline mismatch")
    if monthly["matching_days"] != 31:
        failures.append("Monthly baseline mismatch")
    report = {
        "archive_sha256": ARCHIVE_HASH,
        "monthly_sha256": MONTHLY_HASH,
        "weeks": [asdict(result) for result in results],
        "monthly": monthly,
        "baseline_failures": failures,
    }
    destination = ROOT / "publication-comparison-report.json"
    destination.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("START | PRELIMINARY | ARCHIVED | NET | ABSOLUTE | REVISED")
    for result in results:
        print(
            f"{result.start} | {result.preliminary_total} | {result.archived_total} | "
            f"{result.net_revision:+d} | {result.absolute_revision} | {47 - result.unchanged}/47"
        )
    print("Monthly reconciliation:", monthly)
    print("Baseline failures:", failures)
    print("Report:", destination)
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
