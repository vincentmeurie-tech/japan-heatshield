"""Profile population observations from a single T001100 pilot archive."""

import csv
from hashlib import sha256
from io import BytesIO, StringIO
from typing import Literal, TypedDict
from zipfile import BadZipFile, ZipFile

from scripts.research.estat_mesh_rules import decode_mesh_bounds
from scripts.research.estat_population_rules import (
    ConfidentialityStatus,
    PopulationRecord,
    parse_population_record,
    validate_closed_population_groups,
)

DisseminationScope = Literal["prefecture", "primary_mesh"]

HEADER = ("KEY_CODE", "HTKSYORI", "HTKSAKI", "GASSAN") + tuple(
    f"T001100{index:03d}" for index in range(1, 51)
)
AGE_FIELDS = (
    "population_0_14",
    "population_15_64",
    "population_65_plus",
    "population_75_plus",
)


class PopulationProfile(TypedDict):
    """Describe one pilot archive, not the completeness of its territory.

    Age totals sum disclosed counts on their mesh or group support, not
    reconstructed local counts. Suppressed rows are counted separately.
    The reference year identifies the pilot vintage, not publication time.
    """

    table_id: str
    reference_year: int
    scope: DisseminationScope
    scope_code: str
    archive_sha256: str
    member_name: str
    member_sha256: str
    column_count: int
    label_difference_columns: list[str]
    row_count: int
    population_total: int
    population_male: int
    population_female: int
    record_count_by_status: dict[str, int]
    population_by_status: dict[str, int]
    age_totals: dict[str, int]
    suppressed_age_row_count: int
    group_population_total: int
    zero_population_mesh_count: int
    minimum_mesh_population: int
    maximum_mesh_population: int


def _member_name(scope: DisseminationScope, scope_code: str) -> str:
    """Validate the declared dissemination code and derive the pilot member name."""
    if scope == "prefecture":
        if (
            len(scope_code) != 2
            or not scope_code.isascii()
            or not scope_code.isdecimal()
            or not 1 <= int(scope_code) <= 47
        ):
            raise ValueError(f"Invalid dissemination scope code: {scope_code!r}")
    elif scope == "primary_mesh":
        try:
            decode_mesh_bounds(scope_code + "0000")
        except ValueError as exc:
            raise ValueError(f"Invalid dissemination scope code: {scope_code!r}") from exc
    else:
        raise ValueError(f"Invalid dissemination scope: {scope!r}")

    return f"tblT001100S{scope_code}.txt"


def _read_member(archive: bytes, member_name: str) -> bytes:
    """Read the unique expected member, including the ZIP CRC check."""
    try:
        with ZipFile(BytesIO(archive)) as resource:
            if resource.namelist() != [member_name]:
                raise ValueError("Unexpected population archive members.")

            return resource.read(member_name)
    except BadZipFile as exc:
        raise ValueError("Invalid population ZIP archive.") from exc


def _decode_rows(payload: bytes, encoding: str) -> list[list[str]]:
    """Read strict CSV records in the calibrated one-record-per-line layout."""
    try:
        text = payload.decode(encoding, errors="strict")
    except UnicodeDecodeError as exc:
        raise ValueError(f"Unsupported pilot text encoding: {encoding}.") from exc

    reader = csv.reader(StringIO(text, newline=""), strict=True)
    rows: list[list[str]] = []

    try:
        for line, row in enumerate(reader, start=1):
            if line != reader.line_num:
                raise ValueError(f"Multiline population record at line {line}.")

            rows.append(row)
    except csv.Error as exc:
        raise ValueError(f"Invalid population CSV at line {reader.line_num}.") from exc

    return rows


def _population_records(
    payload: bytes, scope: DisseminationScope, scope_code: str
) -> tuple[list[PopulationRecord], list[str]]:
    """Validate the calibrated table layout and interpret its observations."""
    cp932 = _decode_rows(payload, "cp932")
    shift_jis = _decode_rows(payload, "shift_jis")

    for rows in (cp932, shift_jis):
        if not rows or tuple(rows[0]) != HEADER:
            raise ValueError("Unexpected population header.")

        if len(rows) < 2 or len(rows[1]) != len(HEADER) or any(rows[1][:4]) or not all(rows[1][4:]):
            raise ValueError("Invalid population label row.")

    if cp932[2:] != shift_jis[2:]:
        raise ValueError("Observation records differ between decoders.")

    label_differences = [
        field
        for field, left, right in zip(HEADER, cp932[1], shift_jis[1], strict=True)
        if left != right
    ]

    records: list[PopulationRecord] = []
    for line, row in enumerate(cp932[2:], start=3):
        if len(row) != len(HEADER):
            raise ValueError(f"Invalid population row width at line {line}.")

        try:
            record = parse_population_record(dict(zip(HEADER, row, strict=True)))
        except ValueError as exc:
            raise ValueError(f"Invalid population record at line {line}: {exc}") from exc

        if scope == "primary_mesh" and not record.mesh_code.startswith(scope_code):
            raise ValueError(
                f"Population mesh {record.mesh_code} outside primary mesh {scope_code} "
                f"at line {line}."
            )

        records.append(record)

    if not records:
        raise ValueError("No population observations.")

    validate_closed_population_groups(records)

    return records, label_differences


def profile_population_archive(
    archive: bytes,
    *,
    expected_sha256: str,
    scope: DisseminationScope,
    scope_code: str,
) -> PopulationProfile:
    """Validate and profile one independently identified 2020 pilot resource.

    The caller must establish the resource vintage and dissemination scope.
    A valid prefecture code is not proof of territorial membership.
    """
    archive_digest = sha256(archive).hexdigest()
    if archive_digest != expected_sha256.lower():
        raise ValueError("Archive SHA-256 mismatch.")

    member_name = _member_name(scope, scope_code)
    payload = _read_member(archive, member_name)
    records, label_differences = _population_records(payload, scope, scope_code)

    record_counts = dict.fromkeys((status.value for status in ConfidentialityStatus), 0)
    population_by_status = record_counts.copy()
    age_totals = dict.fromkeys(AGE_FIELDS, 0)
    populations = {record.mesh_code: record.population_total for record in records}
    population_total = sum(populations.values())
    group_population_total = 0

    for record in records:
        record_counts[record.status.value] += 1
        population_by_status[record.status.value] += record.population_total

        if record.status == ConfidentialityStatus.SUPPRESSED:
            continue

        group_population_total += record.population_total + sum(
            populations[source] for source in record.aggregated_source_meshes
        )
        ages = (
            record.population_0_14,
            record.population_15_64,
            record.population_65_plus,
            record.population_75_plus,
        )
        for field, count in zip(AGE_FIELDS, ages, strict=True):
            if count is not None:
                age_totals[field] += count

    if group_population_total != population_total:
        raise ValueError("Population is not conserved across confidentiality groups.")

    return {
        "table_id": "T001100",
        "reference_year": 2020,
        "scope": scope,
        "scope_code": scope_code,
        "archive_sha256": archive_digest,
        "member_name": member_name,
        "member_sha256": sha256(payload).hexdigest(),
        "column_count": len(HEADER),
        "label_difference_columns": label_differences,
        "row_count": len(records),
        "population_total": population_total,
        "population_male": sum(record.population_male for record in records),
        "population_female": sum(record.population_female for record in records),
        "record_count_by_status": record_counts,
        "population_by_status": population_by_status,
        "age_totals": age_totals,
        "suppressed_age_row_count": record_counts[ConfidentialityStatus.SUPPRESSED.value],
        "group_population_total": group_population_total,
        "zero_population_mesh_count": sum(total == 0 for total in populations.values()),
        "minimum_mesh_population": min(populations.values()),
        "maximum_mesh_population": max(populations.values()),
    }
