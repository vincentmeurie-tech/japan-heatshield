"""Inspect FDMA annual workbooks without modifying source data."""

from calendar import monthrange
from collections import Counter
from datetime import datetime
from hashlib import file_digest
from pathlib import Path
from unicodedata import normalize

from openpyxl import load_workbook

ROOT = Path("data/raw/fdma")
REFERENCE_PATH = ROOT / "reference/heatstroke003_code.xlsx"

REQUIRED_COLUMNS = {
    "日付",
    "都道府県コード",
    "搬送人員（計）",
}

AGE_COLUMNS = {
    "年齢区分：新生児",
    "年齢区分：乳幼児",
    "年齢区分：少年",
    "年齢区分：成人",
    "年齢区分：高齢者",
}

SEVERITY_COLUMNS = {
    "傷病程度：死亡",
    "傷病程度：重症",
    "傷病程度：中等症",
    "傷病程度：軽症",
    "傷病程度：その他",
}

LOCATION_COLUMNS = {
    "発生場所：住居",
    "発生場所：仕事場①",
    "発生場所：仕事場②",
    "発生場所：教育機関",
    "発生場所：公衆(屋内)",
    "発生場所：公衆(屋外)",
    "発生場所：道路",
    "発生場所：その他",
}

OPTIONAL_COLUMNS = {
    "年齢区分：不明",
}

EXPECTED_COLUMNS = REQUIRED_COLUMNS | AGE_COLUMNS | SEVERITY_COLUMNS | LOCATION_COLUMNS

EXPECTED_TOTALS = {
    2024: 97578,
    2025: 100510,
}


def sha256(path: Path) -> str:
    """Return the SHA-256 digest of a source resource."""
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def is_valid_count(value: object) -> bool:
    """Reject missing, negative and non-integer counts."""
    return type(value) is int and value >= 0


def normalize_prefecture_code(value: object) -> int:
    """Normalize and validate a source prefecture identifier."""

    if type(value) is int:
        code = value

    elif isinstance(value, str):
        normalized = normalize("NFKC", value).strip()

        if not normalized.isascii() or not normalized.isdecimal():
            raise ValueError(f"Invalid prefecture code: {value!r}")

        code = int(normalized)

    else:
        raise ValueError(
            f"Unsupported prefecture code type: {type(value).__name__}, value={value!r}"
        )

    if not 1 <= code <= 47:
        raise ValueError(f"Prefecture code outside valid range: {code}")

    return code


def load_prefecture_codes() -> set[int]:
    """Read and validate prefecture identifiers from the FDMA reference."""

    workbook = load_workbook(
        REFERENCE_PATH,
        read_only=True,
        data_only=True,
    )

    try:
        sheet = workbook["都道府県コード"]
        codes: list[int] = []

        for row_number, row in enumerate(
            sheet.iter_rows(
                min_row=2,
                max_col=2,
                values_only=True,
            ),
            start=2,
        ):
            raw_code, name = row

            try:
                code = normalize_prefecture_code(raw_code)
            except ValueError as exc:
                raise ValueError(
                    f"Invalid reference at row {row_number}: code={raw_code!r}, name={name!r}"
                ) from exc

            codes.append(code)

        if len(codes) != 47:
            raise ValueError(f"Expected 47 reference records, found {len(codes)}.")

        if len(set(codes)) != len(codes):
            raise ValueError("Duplicate normalized prefecture codes.")

        if set(codes) != set(range(1, 48)):
            raise ValueError("Unexpected prefecture reference coverage.")

        return set(codes)

    finally:
        workbook.close()


def inspect_workbook(
    path: Path,
    year: int,
    prefecture_codes: set[int],
) -> None:
    """Inspect annual coverage, schema and count consistency."""

    print("\n" + "=" * 70)
    print(f"FILE: {path.name}")
    print(f"YEAR: {year}")
    print(f"SHA256: {sha256(path)}")
    print("=" * 70)

    workbook = load_workbook(
        path,
        read_only=True,
        data_only=True,
    )

    annual_total = 0
    annual_rows = 0
    annual_zeros = 0
    annual_unknown_age = 0
    annual_errors: Counter[str] = Counter()

    age_unknown_available = True

    try:
        expected_sheets = {f"{year}_{month:02d}" for month in range(5, 10)}

        if set(workbook.sheetnames) != expected_sheets:
            raise ValueError("Unexpected monthly sheet coverage.")

        for sheet in workbook.worksheets:
            month = int(sheet.title.split("_")[1])
            days = monthrange(year, month)[1]

            rows = sheet.iter_rows(values_only=True)
            raw_header = next(rows)

            if any(not isinstance(value, str) for value in raw_header):
                raise ValueError(f"{sheet.title}: invalid header.")

            header = [value.strip() for value in raw_header]

            if len(header) != len(set(header)):
                raise ValueError(f"{sheet.title}: duplicate column names.")

            missing_columns = EXPECTED_COLUMNS - set(header)
            unexpected_columns = set(header) - EXPECTED_COLUMNS - OPTIONAL_COLUMNS

            if missing_columns or unexpected_columns:
                raise ValueError(
                    f"{sheet.title}: schema mismatch. "
                    f"Missing={missing_columns}, "
                    f"Unexpected={unexpected_columns}"
                )

            age_columns = AGE_COLUMNS.copy()

            if "年齢区分：不明" in header:
                age_columns.add("年齢区分：不明")
            else:
                age_unknown_available = False

            expected_keys = {
                (datetime(year, month, day).date(), code)
                for day in range(1, days + 1)
                for code in prefecture_codes
            }

            observed_keys: Counter[tuple] = Counter()
            errors: Counter[str] = Counter()

            monthly_total = 0
            monthly_rows = 0
            monthly_zeros = 0

            for row in rows:
                monthly_rows += 1
                record = dict(zip(header, row, strict=True))

                date_value = record["日付"]
                prefecture_code = record["都道府県コード"]
                transport_count = record["搬送人員（計）"]

                if not isinstance(date_value, datetime):
                    errors["invalid_date"] += 1
                elif date_value.time() != datetime.min.time():
                    errors["unexpected_time_component"] += 1
                elif type(prefecture_code) is not int or prefecture_code not in prefecture_codes:
                    errors["invalid_prefecture_code"] += 1
                else:
                    key = (date_value.date(), prefecture_code)
                    observed_keys[key] += 1

                if not is_valid_count(transport_count):
                    errors["invalid_transport_count"] += 1
                else:
                    monthly_total += transport_count

                    if transport_count == 0:
                        monthly_zeros += 1

                for name, columns in (
                    ("age", age_columns),
                    ("severity", SEVERITY_COLUMNS),
                    ("location", LOCATION_COLUMNS),
                ):
                    values = [record[column] for column in columns]

                    if not all(is_valid_count(value) for value in values):
                        errors[f"{name}_invalid_count"] += 1
                    elif is_valid_count(transport_count) and sum(values) != transport_count:
                        errors[f"{name}_reconciliation"] += 1

                if "年齢区分：不明" in record:
                    unknown_count = record["年齢区分：不明"]

                    if is_valid_count(unknown_count):
                        annual_unknown_age += unknown_count

            missing_keys = expected_keys - observed_keys.keys()
            unexpected_keys = observed_keys.keys() - expected_keys

            duplicate_rows = sum(count - 1 for count in observed_keys.values() if count > 1)

            errors["missing_keys"] += len(missing_keys)
            errors["unexpected_keys"] += len(unexpected_keys)
            errors["duplicate_rows"] += duplicate_rows

            annual_rows += monthly_rows
            annual_total += monthly_total
            annual_zeros += monthly_zeros
            annual_errors.update(errors)

            print(f"\nSHEET: {sheet.title}")
            print(f"Columns: {len(header)}")
            print(f"Expected rows: {len(expected_keys):,}")
            print(f"Actual rows: {monthly_rows:,}")
            print(f"Unique keys: {len(observed_keys):,}")
            print(f"Transport count: {monthly_total:,}")
            print(f"Zero-count observations: {monthly_zeros:,}")

            violations = {key: value for key, value in errors.items() if value > 0}

            print(f"Validation violations: {violations or 'None'}")

        print("\nANNUAL SUMMARY")
        print(f"Rows: {annual_rows:,}")
        print(f"Total transports: {annual_total:,}")
        print(f"Zero-count observations: {annual_zeros:,}")

        if annual_rows:
            print(f"Zero proportion: {annual_zeros / annual_rows:.2%}")

        if age_unknown_available:
            print(f"Unknown age count: {annual_unknown_age:,}")
        else:
            print("Unknown age count: Not fully available")

        expected_total = EXPECTED_TOTALS.get(year)

        if expected_total is not None:
            print(f"Reference total: {expected_total:,}")
            print(f"Difference: {annual_total - expected_total:,}")

        violations = {key: value for key, value in annual_errors.items() if value > 0}

        print(f"Annual validation violations: {violations or 'None'}")
        if violations:
            raise ValueError(f"FDMA validation failed for {year}: {violations}")

        if expected_total is not None and annual_total != expected_total:
            raise ValueError(
                f"Annual total reconciliation failed for {year}: "
                f"expected {expected_total}, observed {annual_total}"
            )

    finally:
        workbook.close()


def main() -> None:
    """Run the initial FDMA source investigation."""

    print(f"REFERENCE SHA256: {sha256(REFERENCE_PATH)}")

    prefecture_codes = load_prefecture_codes()
    print(f"Reference prefectures: {len(prefecture_codes)}")
    print(f"Reference codes: {sorted(prefecture_codes)}")

    for year, filename in (
        (2024, "heatstroke003_data_r6.xlsx"),
        (2025, "heatstroke003_data_r7.xlsx"),
    ):
        inspect_workbook(
            ROOT / filename,
            year,
            prefecture_codes,
        )


if __name__ == "__main__":
    main()
