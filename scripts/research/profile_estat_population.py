"""Profile population observations from an identified historical pilot archive."""

import csv
from collections.abc import Mapping
from hashlib import sha256
from io import BytesIO, StringIO
from typing import Literal, TypedDict
from zipfile import BadZipFile, ZipFile

from scripts.research.estat_mesh_rules import decode_mesh_bounds
from scripts.research.estat_population_rules import (
    ConfidentialityStatus,
    GeodeticDatum,
    PopulationRecord,
    PopulationSchema,
    parse_population_record,
    population_schema,
    validate_closed_population_groups,
)

DisseminationScope = Literal["prefecture", "primary_mesh"]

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
    Unavailable age and confidentiality statistics are None, not zero.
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
    record_count_by_status: dict[str, int] | None
    population_by_status: dict[str, int] | None
    age_totals: dict[str, int] | None
    suppressed_age_row_count: int | None
    group_population_total: int | None
    zero_population_mesh_count: int
    minimum_mesh_population: int
    maximum_mesh_population: int


def _member_name(scope: DisseminationScope, scope_code: str, schema: PopulationSchema) -> str:
    """Validate the declared dissemination code and derive the pilot member name."""
    if scope == "prefecture":
        if not schema.prefectural_scope:
            raise ValueError("Prefectural dissemination is not established for this table.")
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

    return f"tbl{schema.table_id}S{scope_code}.txt"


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
    payload: bytes,
    scope: DisseminationScope,
    scope_code: str,
    reference_year: int,
    schema: PopulationSchema,
) -> tuple[list[PopulationRecord], list[str]]:
    """Validate the calibrated table layout and interpret its observations."""
    header = schema.header
    metadata_count = len(schema.metadata_columns)
    cp932 = _decode_rows(payload, "cp932")
    shift_jis = _decode_rows(payload, "shift_jis")

    for rows in (cp932, shift_jis):
        if not rows or tuple(rows[0]) != header:
            raise ValueError("Unexpected population header.")

        if (
            len(rows) < 2
            or len(rows[1]) != len(header)
            or any(rows[1][:metadata_count])
            or not all(rows[1][metadata_count:])
        ):
            raise ValueError("Invalid population label row.")

    if cp932[2:] != shift_jis[2:]:
        raise ValueError("Observation records differ between decoders.")

    label_differences = [
        field
        for field, left, right in zip(header, cp932[1], shift_jis[1], strict=True)
        if left != right
    ]

    records: list[PopulationRecord] = []
    for line, row in enumerate(cp932[2:], start=3):
        if len(row) != len(header):
            raise ValueError(f"Invalid population row width at line {line}.")

        try:
            record = parse_population_record(
                dict(zip(header, row, strict=True)),
                reference_year=reference_year,
                datum=schema.datum,
            )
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

    if schema.age_indices is not None:
        validate_closed_population_groups(records)
    else:
        seen: set[str] = set()
        for record in records:
            if record.mesh_code in seen:
                raise ValueError(f"Duplicate population mesh code: {record.mesh_code}")
            seen.add(record.mesh_code)

    return records, label_differences


def inspect_population_archive(
    archive: bytes,
    *,
    expected_sha256: str,
    scope: DisseminationScope,
    scope_code: str,
    reference_year: int = 2020,
    datum: GeodeticDatum = GeodeticDatum.JGD2000,
) -> tuple[PopulationProfile, dict[str, int]]:
    """Validate one identified census pilot and retain its observed mesh totals.

    The caller must establish the resource vintage, datum and dissemination scope.
    A valid prefecture code is not proof of territorial membership.
    """
    archive_digest = sha256(archive).hexdigest()
    if archive_digest != expected_sha256.lower():
        raise ValueError("Archive SHA-256 mismatch.")

    schema = population_schema(reference_year, datum=datum)
    member_name = _member_name(scope, scope_code, schema)
    payload = _read_member(archive, member_name)
    records, label_differences = _population_records(
        payload, scope, scope_code, reference_year, schema
    )

    populations = {record.mesh_code: record.population_total for record in records}
    population_total = sum(populations.values())
    record_counts = None
    population_by_status = None
    age_totals = None
    group_population_total = None

    if schema.age_indices is not None:
        record_counts = dict.fromkeys((status.value for status in ConfidentialityStatus), 0)
        population_by_status = record_counts.copy()
        age_totals = dict.fromkeys(AGE_FIELDS, 0)
        group_population_total = 0

        for record in records:
            if record.status is None:
                raise ValueError("Missing disclosed confidentiality status.")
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

    profile: PopulationProfile = {
        "table_id": schema.table_id,
        "reference_year": reference_year,
        "scope": scope,
        "scope_code": scope_code,
        "archive_sha256": archive_digest,
        "member_name": member_name,
        "member_sha256": sha256(payload).hexdigest(),
        "column_count": len(schema.header),
        "label_difference_columns": label_differences,
        "row_count": len(records),
        "population_total": population_total,
        "population_male": sum(record.population_male for record in records),
        "population_female": sum(record.population_female for record in records),
        "record_count_by_status": record_counts,
        "population_by_status": population_by_status,
        "age_totals": age_totals,
        "suppressed_age_row_count": (
            record_counts[ConfidentialityStatus.SUPPRESSED.value]
            if record_counts is not None
            else None
        ),
        "group_population_total": group_population_total,
        "zero_population_mesh_count": sum(total == 0 for total in populations.values()),
        "minimum_mesh_population": min(populations.values()),
        "maximum_mesh_population": max(populations.values()),
    }

    return profile, populations


def profile_population_archive(
    archive: bytes,
    *,
    expected_sha256: str,
    scope: DisseminationScope,
    scope_code: str,
    reference_year: int = 2020,
    datum: GeodeticDatum = GeodeticDatum.JGD2000,
) -> PopulationProfile:
    """Profile one independently identified census pilot resource."""
    profile, _ = inspect_population_archive(
        archive,
        expected_sha256=expected_sha256,
        scope=scope,
        scope_code=scope_code,
        reference_year=reference_year,
        datum=datum,
    )
    return profile


class PopulationChange(TypedDict):
    """Describe changes in reported support and population between two vintages."""

    common: int
    added: int
    lost: int
    population_added: int
    population_lost: int
    change_common: int
    delta: int
    common_unchanged: int


def compare_population_support(
    before: Mapping[str, int], after: Mapping[str, int]
) -> PopulationChange:
    """Compare validated totals using the same mesh coding and dissemination scope.

    Added and lost refer to reported keys, not to imputed population changes.
    Across datums, a common code does not establish a common physical cell.
    """
    common = before.keys() & after.keys()
    added = after.keys() - before.keys()
    lost = before.keys() - after.keys()
    return {
        "common": len(common),
        "added": len(added),
        "lost": len(lost),
        "population_added": sum(after[code] for code in added),
        "population_lost": sum(before[code] for code in lost),
        "change_common": sum(after[code] - before[code] for code in common),
        "delta": sum(after.values()) - sum(before.values()),
        "common_unchanged": sum(before[code] == after[code] for code in common),
    }


class DatumPopulationChange(PopulationChange):
    """Measure discrepancies on common codes, not movements of individuals."""

    changed_common_meshes: int
    absolute_population_difference_common: int
    maximum_absolute_difference: int | None


def compare_datum_population_support(
    before: Mapping[str, int], after: Mapping[str, int]
) -> DatumPopulationChange:
    """Compare published totals across datums for matched statistical scopes."""
    change = compare_population_support(before, after)
    differences = [abs(after[code] - before[code]) for code in before.keys() & after.keys()]
    return {
        **change,
        "changed_common_meshes": sum(value != 0 for value in differences),
        "absolute_population_difference_common": sum(differences),
        "maximum_absolute_difference": max(differences, default=None),
    }
