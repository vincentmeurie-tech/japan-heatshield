"""Identify schema families across FDMA historical workbooks."""

from collections import defaultdict
from datetime import datetime
from hashlib import file_digest
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path("data/raw/fdma")

KNOWN_ANOMALY_FILE = "heatstroke003_data_h20.xlsx"
KNOWN_ANOMALY_SHEET = "2008_08"
KNOWN_ANOMALY_SHA256 = "713af5a019e6a3b4bc32a65692331da7ed0936a8d91202fbe5614d94b0403644"
KNOWN_ANOMALY_ROWS = frozenset(range(482, 498))

EXPECTED_WORKBOOK_COUNT = 19
EXPECTED_WORKSHEET_COUNT = 85

type SchemaSignature = tuple[str, ...]
type UnnamedCell = tuple[int, int, object, object, object]


def sha256(path: Path) -> str:
    """Identify the exact binary version of a source resource."""
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def is_known_unnamed_column_anomaly(
    filename: str,
    fingerprint: str,
    sheet_name: str,
    cells: list[UnnamedCell],
) -> bool:
    """Recognize the documented August 2008 source anomaly."""
    if filename != KNOWN_ANOMALY_FILE:
        return False

    if sheet_name != KNOWN_ANOMALY_SHEET:
        return False

    if fingerprint != KNOWN_ANOMALY_SHA256:
        return False

    if len(cells) != len(KNOWN_ANOMALY_ROWS):
        return False

    observed_rows = {row_number for row_number, _, _, _, _ in cells}

    if observed_rows != KNOWN_ANOMALY_ROWS:
        return False

    return all(
        column_number == 15
        and type(value) is int
        and value == 0
        and type(prefecture_code) is int
        and prefecture_code == 16
        and date_value == datetime(2008, 8, row_number - 466)
        for (
            row_number,
            column_number,
            value,
            date_value,
            prefecture_code,
        ) in cells
    )


def main() -> None:
    """Report workbook structures and group equivalent schemas."""

    families: dict[SchemaSignature, list[str]] = defaultdict(list)

    paths = sorted(ROOT.glob("*.xlsx"))

    worksheet_count = 0
    classified_count = 0
    rejected_count = 0
    documented_exception_count = 0

    rejected_worksheets: list[str] = []

    print(f"WORKBOOKS: {len(paths)}")

    if len(paths) != EXPECTED_WORKBOOK_COUNT:
        raise ValueError(f"Expected {EXPECTED_WORKBOOK_COUNT} workbooks, found {len(paths)}.")

    for path in paths:
        fingerprint = sha256(path)

        print("\n" + "=" * 70)
        print(f"FILE: {path.name}")
        print(f"SHA256: {fingerprint}")

        workbook = load_workbook(
            path,
            read_only=True,
            data_only=True,
        )

        try:
            for sheet in workbook.worksheets:
                worksheet_count += 1

                member = f"{path.name}:{sheet.title}"

                print(f"{sheet.title} | Rows={sheet.max_row} | Columns={sheet.max_column}")

                rows = sheet.iter_rows(values_only=True)

                raw_header = next(rows, ())
                header = list(raw_header)

                while header and header[-1] is None:
                    header.pop()

                ignored_columns = len(raw_header) - len(header)

                if ignored_columns:
                    print(f"INFO: {ignored_columns} trailing empty header cells.")

                if not header:
                    print("WARNING: Empty worksheet header.")
                    rejected_count += 1
                    rejected_worksheets.append(member)
                    continue

                if any(not isinstance(value, str) for value in header):
                    print(f"WARNING: Irregular header: {header!r}")
                    rejected_count += 1
                    rejected_worksheets.append(member)
                    continue

                normalized = [value.strip() for value in header]

                if any(not value for value in normalized):
                    print("WARNING: Blank normalized header.")
                    rejected_count += 1
                    rejected_worksheets.append(member)
                    continue

                if len(normalized) != len(set(normalized)):
                    print("WARNING: Duplicate normalized headers.")
                    rejected_count += 1
                    rejected_worksheets.append(member)
                    continue

                required_columns = {
                    "日付",
                    "都道府県コード",
                    "搬送人員（計）",
                }

                missing_columns = required_columns - set(normalized)

                if missing_columns:
                    print(f"WARNING: Missing required columns: {sorted(missing_columns)}")
                    rejected_count += 1
                    rejected_worksheets.append(member)
                    continue

                date_index = normalized.index("日付")
                prefecture_index = normalized.index("都道府県コード")

                unnamed_cells: list[UnnamedCell] = []

                if ignored_columns:
                    for row_number, row in enumerate(rows, start=2):
                        for column_number, value in enumerate(
                            row[len(header) :],
                            start=len(header) + 1,
                        ):
                            if value is not None:
                                unnamed_cells.append(
                                    (
                                        row_number,
                                        column_number,
                                        value,
                                        row[date_index],
                                        row[prefecture_index],
                                    )
                                )

                    if unnamed_cells:
                        recognized = is_known_unnamed_column_anomaly(
                            filename=path.name,
                            fingerprint=fingerprint,
                            sheet_name=sheet.title,
                            cells=unnamed_cells,
                        )

                        if not recognized:
                            print(
                                "WARNING: Unrecognized data "
                                "in unnamed columns: "
                                f"{len(unnamed_cells)} cells."
                            )
                            rejected_count += 1
                            rejected_worksheets.append(member)
                            continue

                        documented_exception_count += 1

                        print(
                            "WARNING [FDMA-008]: "
                            "16 documented zero-valued cells "
                            "in column O. Excluded from "
                            "schema classification."
                        )

                    else:
                        print("INFO: Trailing unnamed columns contain no data.")

                signature = tuple(sorted(normalized))

                families[signature].append(member)

                classified_count += 1

        finally:
            workbook.close()

    print("\n" + "=" * 70)
    print("PROFILE SUMMARY")
    print(f"Workbooks: {len(paths)}")
    print(f"Worksheets: {worksheet_count}")
    print(f"Classified worksheets: {classified_count}")
    print(f"Rejected worksheets: {rejected_count}")
    print(f"Schema families: {len(families)}")
    print(f"Documented exceptions: {documented_exception_count}")

    for index, (columns, members) in enumerate(
        families.items(),
        start=1,
    ):
        print(f"\nFAMILY {index}")
        print(f"Column count: {len(columns)}")
        print(f"Worksheet count: {len(members)}")

        print("\nColumns:")

        for column in columns:
            print(f"  {column}")

        print("\nMembers:")

        for member in members:
            print(f"  {member}")

    if rejected_worksheets:
        print("\nREJECTED WORKSHEETS")

        for member in rejected_worksheets:
            print(f"  {member}")

    if worksheet_count != EXPECTED_WORKSHEET_COUNT:
        raise ValueError(
            f"Expected {EXPECTED_WORKSHEET_COUNT} worksheets, found {worksheet_count}."
        )

    if classified_count + rejected_count != worksheet_count:
        raise RuntimeError("Inconsistent worksheet classification counters.")

    if rejected_count:
        raise ValueError(f"Schema profiling failed: {rejected_count} rejected worksheets.")


if __name__ == "__main__":
    main()
