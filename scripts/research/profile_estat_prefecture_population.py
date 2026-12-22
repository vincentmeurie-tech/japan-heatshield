"""Audit preserved prefectural population releases and historical revisions."""

import json
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from datetime import datetime
from hashlib import sha256
from importlib import import_module
from io import BytesIO
from pathlib import Path
from typing import cast
from unicodedata import normalize
from urllib.parse import urlparse

from scripts.research.estat_prefecture_population_rules import (
    PopulationCounts,
    direct_counts,
    five_year_counts,
    population_count,
)
from scripts.research.estat_prefecture_resources import WORKBOOK_SHA256
from scripts.research.research_io import json_bytes, write_new

ROOT = Path("data/raw/estat/prefecture-population")
OUTPUT = Path("artifacts/research/estat/prefecture-population/population-profile.json")
CENSUS_YEARS = (2010, 2015, 2020, 2025)
YEARS = tuple(range(2006, 2026))
PUBLICATION_DATES = {
    2006: "2007-04-16",
    2007: "2008-04-15",
    2008: "2009-04-16",
    2009: "2010-04-16",
    2010: None,  # Conflicting dates in the release index and dataset catalogue.
    2011: "2012-04-17",
    2012: "2013-04-16",
    2013: "2014-04-15",
    2014: "2015-04-17",
    2015: "2016-11-24",
    2016: "2017-04-14",
    2017: "2018-04-13",
    2018: "2019-04-12",
    2019: "2020-04-14",
    2020: "2021-12-20",
    2021: "2022-04-15",
    2022: "2023-04-12",
    2023: "2024-04-12",
    2024: "2025-04-14",
    2025: "2026-11-20",
}
CODES = tuple(f"{code:02}" for code in range(1, 48))
Row = tuple[object, ...]


@dataclass(frozen=True, slots=True)
class Sheet:
    """A read-only representation of a source worksheet."""

    name: str
    rows: tuple[Row, ...]


@dataclass(frozen=True, slots=True)
class PrefecturePopulation:
    """Retain the reported geography and row locations in their source sheets."""

    code: str
    name: str
    counts: PopulationCounts
    total_row: int
    age_row: int


def compact(value: object) -> str:
    """Normalise typography for header and name comparison only."""
    return "".join(normalize("NFKC", str(value)).split())


def row_at(sheet: Sheet, number: int) -> Row:
    """Retrieve a one-based row, failing on a truncated source."""
    if not 1 <= number <= len(sheet.rows):
        raise ValueError(f"Missing row {number} in {sheet.name}.")
    return sheet.rows[number - 1]


def require_labels(row: Row, columns: Sequence[int], labels: Sequence[str]) -> None:
    """Validate the selected source columns before interpreting cells."""
    if any(
        col >= len(row) or compact(row[col]) != label
        for col, label in zip(columns, labels, strict=True)
    ):
        raise ValueError("Unexpected population column labels.")


def require_unit(sheet: Sheet, row: int) -> None:
    """Reject workbooks whose declared population scale is not thousands."""
    if not any("単位千人" in compact(value) for value in row_at(sheet, row)):
        raise ValueError("Expected source unit of one thousand persons.")


def geography(row: Row, column: int, code: str) -> str:
    """Check positional geography against the explicit two-digit source code."""
    if row[column] != code or not isinstance(row[column + 1], str):
        raise ValueError(f"Unexpected prefecture row for {code}.")
    name = compact(row[column + 1])
    if not name:
        raise ValueError(f"Missing prefecture name for {code}.")
    return name


def require_year(sheet: Sheet, year: int, title_row: int) -> None:
    """Check the reference date against the Japanese or Gregorian title."""
    title = compact("".join(str(value) for value in row_at(sheet, title_row)))
    dates = [f"{year}年10月1日"]
    if year <= 2018:
        dates.append(f"平成{year - 1988}年10月1日")
    if not any(date in title for date in dates):
        raise ValueError(f"Unexpected population reference year: {year}.")


def validate_age_header(row: Row, total_col: int, *, terminal_age: int) -> None:
    """Check all five-year categories, including the open-ended terminal band."""
    labels = (
        ("総数", "0~4歳")
        + tuple(f"{age}~{age + 4}" for age in range(5, terminal_age, 5))
        + (f"{terminal_age}歳以上",)
    )
    require_labels(row, range(total_col, total_col + len(labels)), labels)


def historical_five_year_population(sheet: Sheet, year: int) -> tuple[PrefecturePopulation, ...]:
    """Read the both-sex total population block of revised Table 9."""
    require_unit(sheet, 5)
    header = row_at(sheet, 9)
    terminal_age = 80 if year <= 2006 else 85
    validate_age_header(header, 4, terminal_age=terminal_age)
    expected_name = f"第9表(平成{year - 1988}年)" if year < 2015 else f"総人口({year}年)"
    if compact(sheet.name) != expected_name:
        raise ValueError(f"Unexpected historical age sheet: {sheet.name}.")
    return tuple(
        PrefecturePopulation(
            code,
            geography(row := row_at(sheet, index), 1, code),
            five_year_counts(row[4], row[5 : 6 + terminal_age // 5], terminal_age=terminal_age),
            index,
            index,
        )
        for index, code in enumerate(CODES, 14)
    )


def annual_population(
    year: int, totals: Sheet, ages: Sheet | None = None
) -> tuple[PrefecturePopulation, ...]:
    """Interpret the three annual table families on their observed support."""
    if year not in YEARS:
        raise ValueError(f"Unsupported population year: {year}.")
    if year == 2006:
        require_year(totals, year, 1)
        require_unit(totals, 3)
        require_labels(row_at(totals, 5), (3, 4, 5, 6), ("総数", "0~14歳", "15~64歳", "65歳以上"))
        require_labels(row_at(totals, 7), (8,), ("75歳以上",))
        return tuple(
            PrefecturePopulation(
                code,
                geography(row := row_at(totals, index), 0, code),
                direct_counts(row[3], row[4], row[5], row[6], population_count(row[8])),
                index,
                index,
            )
            for index, code in enumerate(CODES, 9)
        )
    if year in CENSUS_YEARS:
        new = year == 2025
        require_year(totals, year, 4 if new else 2)
        require_unit(totals, 8 if new else 6)
        total_col = 12 if new else 6
        code_col = 8 if new else 2
        header = row_at(totals, 14 if new else 12)
        require_labels(header, (total_col,), ("総数",))
        validate_age_header(header, total_col, terminal_age=85)
        return tuple(
            PrefecturePopulation(
                code,
                geography(row := row_at(totals, index), code_col, code),
                five_year_counts(row[total_col], row[total_col + 1 : total_col + 19]),
                index,
                index,
            )
            for index, code in enumerate(CODES, 21 if new else 19)
        )
    if ages is None:
        raise ValueError("Annual age table is required.")
    require_year(totals, year, 1)
    require_year(ages, year, 1)
    require_unit(totals, 4)
    require_unit(ages, 4)
    require_labels(row_at(totals, 6), (4, 8), ("総人口", "日本人人口"))
    require_labels(row_at(totals, 9), (4, 5, 6), ("男女計", "男", "女"))
    require_labels(row_at(ages, 6), (4, 8, 12), ("男女計", "男", "女"))
    young_label = "0~14歳" if year < 2016 else "15歳未満"
    adult_label = "15~64" if year < 2016 else "15~64歳"
    require_labels(row_at(ages, 9), (4, 5, 6), (young_label, adult_label, "65歳以上"))
    require_labels(row_at(ages, 11), (7,), ("75歳以上",))
    result = []
    for index, code in enumerate(CODES, 13):
        total_row, age_row = row_at(totals, index), row_at(ages, index + 1)
        name = geography(total_row, 1, code)
        if geography(age_row, 1, code) != name:
            raise ValueError(f"Inconsistent prefecture names for {code}.")
        result.append(
            PrefecturePopulation(
                code,
                name,
                direct_counts(
                    total_row[4], age_row[4], age_row[5], age_row[6], population_count(age_row[7])
                ),
                index,
                index + 1,
            )
        )
    return tuple(result)


def revised_population(
    totals: Sheet, ages: Sheet, *, start: int, end: int
) -> dict[int, tuple[PrefecturePopulation, ...]]:
    """Compare tables 5 and 10 without substituting one total for the other."""
    if (start, end) not in ((2000, 2015), (2015, 2020)):
        raise ValueError("Unexpected historical sheet period.")
    require_unit(totals, 5)
    require_unit(ages, 5)
    early = start == 2000
    width = 4 if early else 6
    result = {}
    for year in range(start, end + 1):
        col = 4 + year - start
        age_col = 4 + width * (year - start)
        expected_year = str(year) if early else f"{year}年"
        if compact(row_at(totals, 9)[col]) != expected_year:
            raise ValueError("Unexpected revised total year.")
        if compact(row_at(ages, 8)[age_col + 2]) != expected_year:
            raise ValueError("Unexpected revised age year.")
        require_labels(
            row_at(ages, 9 if early else 10),
            range(age_col, age_col + width),
            ("総数", "15歳未満", "15~64", "65歳以上")
            if early
            else ("総数", "15歳未満", "15~64", "65歳以上", "65~74歳", "75歳以上"),
        )
        records = []
        for index, code in enumerate(CODES, 12):
            total_row = row_at(totals, index)
            age_index = index if early else index + 1
            age_row = row_at(ages, age_index)
            name = geography(total_row, 1, code)
            if geography(age_row, 1, code) != name:
                raise ValueError(f"Inconsistent historical prefecture name: {code}.")
            values = direct_counts(
                age_row[age_col],
                age_row[age_col + 1],
                age_row[age_col + 2],
                age_row[age_col + 3],
                None if early else population_count(age_row[age_col + 5]),
            )
            # The table 5 population is retained separately, in the report.
            population_count(total_row[col])
            records.append(PrefecturePopulation(code, name, values, index, age_index))
        result[year] = tuple(records)
    return result


def read_workbook(raw: bytes, suffix: str) -> tuple[Sheet, ...]:
    """Read source files through optional research dependencies."""
    if suffix == ".xls":
        book = import_module("xlrd").open_workbook(file_contents=raw)
        try:
            return tuple(
                Sheet(sheet.name, tuple(tuple(sheet.row_values(i)) for i in range(sheet.nrows)))
                for sheet in book.sheets()
            )
        finally:
            book.release_resources()
    if suffix != ".xlsx":
        raise ValueError(f"Unexpected workbook format: {suffix}.")
    book = import_module("openpyxl").load_workbook(BytesIO(raw), read_only=True, data_only=True)
    try:
        return tuple(Sheet(sheet.title, tuple(sheet.values)) for sheet in book.worksheets)
    finally:
        book.close()


def source(root: Path, relative: Path) -> tuple[bytes, dict[str, object]]:
    """Verify preserved bytes against their acquisition sidecar."""
    path = root / relative
    raw = path.read_bytes()
    sidecar = Path(str(path) + ".metadata.json").read_bytes()
    metadata = cast(dict[str, object], json.loads(sidecar))
    fingerprint = sha256(raw).hexdigest()
    if path.suffix in (".xls", ".xlsx") and WORKBOOK_SHA256.get(relative.as_posix()) != fingerprint:
        raise ValueError(f"Unexpected acquired workbook: {path}.")
    if (
        str(metadata.get("sha256")).lower() != fingerprint
        or metadata.get("size_bytes") != len(raw)
        or metadata.get("http_status") != 200
    ):
        raise ValueError(f"Population resource fingerprint mismatch: {path}.")
    for field in ("requested_url", "effective_url"):
        url = urlparse(str(metadata[field]))
        if url.scheme != "https" or url.hostname not in (
            "www.stat.go.jp",
            "www.e-stat.go.jp",
            "stat.go.jp",
            "e-stat.go.jp",
        ):
            raise ValueError(f"Unexpected institutional URL for {path}.")
    times = [
        datetime.fromisoformat(str(metadata[field]))
        for field in ("retrieval_started_at_utc", "retrieval_completed_at_utc")
    ]
    if any(time.utcoffset() is None for time in times) or times[0] > times[1]:
        raise ValueError(f"Invalid acquisition timestamps for {path}.")
    return raw, {
        "relative_path": relative.as_posix(),
        "sha256": fingerprint,
        "metadata_sha256": sha256(sidecar).hexdigest(),
        "acquisition_metadata": metadata,
        "available_at": None,
    }


def publish_report(output: Path, report: object) -> Path:
    """Preserve an identical report and reject a conflicting existing version."""
    raw = json_bytes(report)
    output.parent.mkdir(parents=True, exist_ok=True)
    try:
        write_new(output, raw)
    except FileExistsError:
        if output.read_bytes() != raw:
            raise ValueError(f"Existing population profile differs: {output}.") from None
    return output


def summary(records: Sequence[PrefecturePopulation]) -> dict[str, object]:
    """Describe the population support without silently reconciling rounding."""
    return {
        "prefectures": len(records),
        "population_total_thousands": sum(record.counts.total for record in records),
        "age_65_plus_thousands": sum(record.counts.age_65_plus for record in records),
        "nonzero_age_residuals": sum(record.counts.age_residual != 0 for record in records),
        "outside_rounding_bound": sum(not record.counts.rounding_compatible for record in records),
        "maximum_absolute_age_residual_thousands": max(
            abs(record.counts.age_residual) for record in records
        ),
    }


def compare_annual(
    annual: Sequence[PrefecturePopulation] | None,
    revised: Sequence[PrefecturePopulation],
) -> dict[str, int] | None:
    """Compare like-named counts, without claiming their publication dates agree."""
    if annual is None:
        return None
    if tuple(r.code for r in annual) != tuple(r.code for r in revised):
        raise ValueError("Incompatible prefectural comparison support.")
    pairs = tuple(zip(annual, revised, strict=True))
    return {
        "changed_total_count": sum(a.counts.total != b.counts.total for a, b in pairs),
        "net_total_difference_thousands": sum(b.counts.total - a.counts.total for a, b in pairs),
        "changed_65_plus_count": sum(
            a.counts.age_65_plus != b.counts.age_65_plus for a, b in pairs
        ),
    }


def run_profile(repo: Path) -> Path:
    """Publish an offline audit; do not infer historical availability from acquisition."""
    root = repo / ROOT
    evidence: list[dict[str, object]] = []
    for name in (
        "publication-chronology",
        "historical-catalogue",
        "2006-publication",
        "2010-census-catalogue",
        "2015-census-catalogue",
        "2020-census-catalogue",
        "2025-publication",
    ):
        _, details = source(root, Path(f"reference/{name}.html"))
        evidence.append(details)
    annual: list[dict[str, object]] = []
    annual_counts: dict[int, tuple[PrefecturePopulation, ...]] = {}

    def load(stem: str) -> Sheet:
        paths = [root / (stem + ext) for ext in (".xls", ".xlsx")]
        found = [path for path in paths if path.is_file()]
        if len(found) != 1:
            raise ValueError(f"Expected one population workbook for {stem}.")
        raw, details = source(root, found[0].relative_to(root))
        evidence.append(details)
        sheets = read_workbook(raw, found[0].suffix)
        if len(sheets) != 1:
            raise ValueError(f"Unexpected annual worksheet count for {stem}.")
        return sheets[0]

    for year in YEARS:
        totals = load(f"annual/{year}-table-{'03' if year == 2006 else '02'}")
        ages = None if year == 2006 or year in CENSUS_YEARS else load(f"annual/{year}-table-03")
        records = annual_population(year, totals, ages)
        annual_counts[year] = records
        age_table = "02" if year in CENSUS_YEARS else "03"
        annual.append(
            {
                "reference_year": year,
                "reference_date": f"{year}-10-01",
                "documented_publication_date": PUBLICATION_DATES[year],
                "available_at": None,
                "total_resource_stem": f"annual/{year}-table-{'03' if year == 2006 else '02'}",
                "age_resource_stem": f"annual/{year}-table-{age_table}",
                "total_sheet": totals.name,
                "age_sheet": totals.name if ages is None else ages.name,
                "summary": summary(records),
                "records": [asdict(record) for record in records],
            }
        )

    historical: dict[int, tuple[Sheet, ...]] = {}
    for table in (5, 9, 10):
        path = Path(f"revised/2000-2020-table-{table:02}.xlsx")
        raw, details = source(root, path)
        evidence.append(details)
        historical[table] = read_workbook(raw, path.suffix)
    if tuple(len(historical[table]) for table in (5, 9, 10)) != (4, 21, 6):
        raise ValueError("Unexpected historical workbook structure.")

    fine_ages = [
        {
            "reference_year": year,
            "sheet": sheet.name,
            "records": [asdict(record) for record in historical_five_year_population(sheet, year)],
        }
        for year, sheet in zip(range(2000, 2021), historical[9], strict=True)
    ]

    revisions = []
    for start, end, total_index, age_index in ((2000, 2015, 0, 0), (2015, 2020, 2, 3)):
        totals = historical[5][total_index]
        ages = historical[10][age_index]
        for year, records in revised_population(totals, ages, start=start, end=end).items():
            col = 4 + year - start
            differences = [
                population_count(row_at(totals, r.total_row)[col]) - r.counts.total for r in records
            ]
            revisions.append(
                {
                    "reference_year": year,
                    "sheet_period": [start, end],
                    "total_sheet": totals.name,
                    "age_sheet": ages.name,
                    "summary": summary(records),
                    "different_totals": sum(delta != 0 for delta in differences),
                    "net_difference_thousands": sum(differences),
                    "maximum_absolute_difference_thousands": max(map(abs, differences)),
                    "annual_comparison": compare_annual(annual_counts.get(year), records),
                    "records": [
                        {
                            **asdict(record),
                            "table_5_total": record.counts.total + difference,
                        }
                        for record, difference in zip(records, differences, strict=True)
                    ],
                }
            )
    return publish_report(
        repo / OUTPUT,
        {
            "scope": "PREFECTURAL_POPULATION_INVESTIGATION",
            "unit": "THOUSAND_PERSONS",
            "source_root": ROOT.as_posix(),
            "historical_availability_established": False,
            "annual": annual,
            "historical_revisions": revisions,
            "historical_five_year_ages": fine_ages,
            "source_resources": evidence,
        },
    )


if __name__ == "__main__":
    print(run_profile(Path.cwd()))
