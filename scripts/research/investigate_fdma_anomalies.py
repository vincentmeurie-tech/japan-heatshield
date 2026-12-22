"""Investigate unresolved FDMA observation anomalies."""

import json
from collections import Counter
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path("data/raw/fdma")
REPORT_PATH = ROOT / "historical-validation-report.json"

SOURCE_FILES = {
    2008: "heatstroke003_data_h20.xlsx",
    2009: "heatstroke003_data_h21.xlsx",
    2014: "heatstroke003_data_h26.xlsx",
}


def inspect_2014() -> None:
    """Investigate missing target counts in June 2014."""
    path = ROOT / SOURCE_FILES[2014]

    workbook = load_workbook(path, read_only=True, data_only=False)
    cached = load_workbook(path, read_only=True, data_only=True)

    types: Counter[str] = Counter()
    prefectures: Counter[str] = Counter()
    dates: Counter[str] = Counter()
    classifications: Counter[str] = Counter()
    examples = []

    try:
        sheet = workbook["2014_06"]
        cached_sheet = cached["2014_06"]

        rows = sheet.iter_rows(min_row=2)
        cached_rows = cached_sheet.iter_rows(min_row=2, values_only=True)

        for row_number, (row, values) in enumerate(
            zip(rows, cached_rows, strict=True),
            start=2,
        ):
            if values[2] is not None:
                continue

            cell = row[2]

            cell_type = type(cell).__name__
            value_type = type(cell.value).__name__
            data_type = getattr(cell, "data_type", None)

            types[f"{cell_type}:{data_type}:{value_type}"] += 1

            prefectures[str(values[1])] += 1
            dates[str(values[0])] += 1

            age = values[3:9]
            severity = values[9:14]

            if all(type(value) is int and value >= 0 for value in (*age, *severity)):
                age_sum = sum(age)
                severity_sum = sum(severity)

                if age_sum == severity_sum:
                    classifications["matching_sums"] += 1
                    classifications[f"matching_total:{age_sum}"] += 1
                else:
                    classifications["different_sums"] += 1
            else:
                classifications["incomplete_or_invalid_categories"] += 1

            if len(examples) < 10:
                examples.append(
                    {
                        "cell": f"C{row_number}",
                        "cell_type": cell_type,
                        "data_type": data_type,
                        "raw_value": repr(cell.value),
                        "cached_row": list(values),
                    }
                )

    finally:
        workbook.close()
        cached.close()

    print("\n=== FDMA-009: JUNE 2014 ===")
    print("Physical cell types:", dict(types))
    print("Affected prefectures:", dict(prefectures))
    print("Affected dates:", dict(dates))
    print("Classification results:", dict(classifications))

    print("\nExamples:")
    for example in examples:
        print(example)


def inspect_reconciliation_failures(
    report: dict,
) -> None:
    """Examine rows with contradictory classifications."""

    print("\n=== FDMA-010: RECONCILIATION FAILURES ===")

    for result in report["worksheets"]:
        year = result["year"]

        if year not in (2008, 2009):
            continue

        issues = result["row_issues"]

        if not issues:
            continue

        path = ROOT / SOURCE_FILES[year]

        workbook = load_workbook(
            path,
            read_only=False,
            data_only=True,
        )

        try:
            sheet = workbook[result["sheet"]]

            print(f"\nWorksheet: {sheet.title}")

            for issue in issues:
                row_number = issue["row"]

                values = [cell.value for cell in sheet[row_number]]

                age = values[3:9]
                severity = values[9:14]

                total = values[2]
                age_sum = sum(age)
                severity_sum = sum(severity)

                print(
                    f"Row={row_number} | "
                    f"Date={values[0]} | "
                    f"Prefecture={values[1]} | "
                    f"Total={total} | "
                    f"Age sum={age_sum} | "
                    f"Severity sum={severity_sum}"
                )

                print(f"  Age categories: {age}")
                print(f"  Severity categories: {severity}")
                print(f"  Issues: {issue['issues']}")

        finally:
            workbook.close()


def main() -> None:
    """Run the targeted historical investigation."""
    with REPORT_PATH.open(encoding="utf-8") as stream:
        report = json.load(stream)

    inspect_2014()
    inspect_reconciliation_failures(report)


if __name__ == "__main__":
    main()
