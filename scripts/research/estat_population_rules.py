"""Pure interpretation rules for historical e-Stat population records."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from enum import StrEnum

from scripts.research.estat_mesh_rules import decode_mesh_bounds


class GeodeticDatum(StrEnum):
    """Distinguish the calibrated population grid reference systems."""

    JGD2000 = "JGD2000"
    JGD2011 = "JGD2011"


class ConfidentialityStatus(StrEnum):
    """Describe the source confidentiality treatment."""

    UNSUPPRESSED = "0"
    RECIPIENT = "1"
    SUPPRESSED = "2"


@dataclass(frozen=True, slots=True)
class PopulationSchema:
    """Identify a calibrated census table and the disclosed age fields."""

    table_id: str
    field_count: int
    prefectural_scope: bool
    age_indices: tuple[int, int, int, int] | None
    datum: GeodeticDatum = GeodeticDatum.JGD2000

    @property
    def metadata_columns(self) -> tuple[str, ...]:
        """Return the physical identifier and disclosure columns."""
        if self.age_indices is None:
            return ("KEY_CODE",)
        return ("KEY_CODE", "HTKSYORI", "HTKSAKI", "GASSAN")

    @property
    def header(self) -> tuple[str, ...]:
        """Return the expected source column identifiers in order."""
        return self.metadata_columns + tuple(
            f"{self.table_id}{index:03d}" for index in range(1, self.field_count + 1)
        )


SCHEMAS = {
    (2005, GeodeticDatum.JGD2000): PopulationSchema("T000148", 4, False, None),
    (2010, GeodeticDatum.JGD2000): PopulationSchema("T000608", 4, False, None),
    (2015, GeodeticDatum.JGD2000): PopulationSchema("T000846", 41, True, (4, 10, 16, 19)),
    (2020, GeodeticDatum.JGD2000): PopulationSchema("T001100", 50, True, (4, 10, 19, 22)),
    (2020, GeodeticDatum.JGD2011): PopulationSchema(
        "T001140", 50, True, (4, 10, 19, 22), GeodeticDatum.JGD2011
    ),
}


def population_schema(
    reference_year: int, *, datum: GeodeticDatum = GeodeticDatum.JGD2000
) -> PopulationSchema:
    """Resolve a calibrated year and datum without guessing a schema."""
    if (reference_year, GeodeticDatum.JGD2000) not in SCHEMAS:
        raise ValueError(f"Unsupported population reference year: {reference_year}")

    try:
        return SCHEMAS[reference_year, datum]
    except KeyError as exc:
        raise ValueError(f"Unsupported population datum for {reference_year}: {datum}") from exc


@dataclass(frozen=True, slots=True)
class PopulationRecord:
    """Preserve population counts and their disclosed geographical support.

    Total and sex-specific counts refer to the individual mesh. Age counts
    refer to the mesh when unsuppressed and to the confidentiality group
    when it receives aggregated counts. Suppressed or undisclosed age counts
    are None, not zero. An undisclosed confidentiality status is also None.
    Grouped age counts must not be divided by the local population.
    """

    mesh_code: str
    datum: GeodeticDatum
    status: ConfidentialityStatus | None
    population_total: int
    population_male: int
    population_female: int
    population_0_14: int | None
    population_15_64: int | None
    population_65_plus: int | None
    population_75_plus: int | None
    aggregation_destination: str | None
    aggregated_source_meshes: tuple[str, ...]


def _parse_count(token: str, field: str) -> int:
    """Interpret an ASCII decimal token as a non-negative integer."""
    if not token.isascii() or not token.isdecimal():
        raise ValueError(f"Invalid population count in {field}: {token!r}")

    return int(token)


def parse_population_record(
    row: Mapping[str, str],
    *,
    reference_year: int = 2020,
    datum: GeodeticDatum = GeodeticDatum.JGD2000,
) -> PopulationRecord:
    """Interpret an identified census observation without reconstructing absent counts."""
    schema = population_schema(reference_year, datum=datum)
    total_field, male_field, female_field = (f"{schema.table_id}{i:03d}" for i in (1, 2, 3))

    try:
        mesh_code = row["KEY_CODE"]
        total = _parse_count(row[total_field], total_field)
        male = _parse_count(row[male_field], male_field)
        female = _parse_count(row[female_field], female_field)
    except KeyError as exc:
        raise ValueError(f"Missing required population field: {exc.args[0]}") from exc

    decode_mesh_bounds(mesh_code)

    if male + female != total:
        raise ValueError(f"Population by sex does not reconcile for {mesh_code}.")

    if schema.age_indices is None:
        return PopulationRecord(
            mesh_code=mesh_code,
            datum=schema.datum,
            status=None,
            population_total=total,
            population_male=male,
            population_female=female,
            population_0_14=None,
            population_15_64=None,
            population_65_plus=None,
            population_75_plus=None,
            aggregation_destination=None,
            aggregated_source_meshes=(),
        )

    age_fields = tuple(f"{schema.table_id}{index:03d}" for index in schema.age_indices)
    try:
        status = ConfidentialityStatus(row["HTKSYORI"])
        destination = row["HTKSAKI"] or None
        sources_token = row["GASSAN"]
        age_tokens = tuple(row[field] for field in age_fields)
    except KeyError as exc:
        raise ValueError(f"Missing required population field: {exc.args[0]}") from exc

    sources = tuple(sources_token.split(";")) if sources_token else ()

    expected_destination = status == ConfidentialityStatus.SUPPRESSED
    expected_sources = status == ConfidentialityStatus.RECIPIENT

    if (destination is not None) != expected_destination or bool(sources) != expected_sources:
        raise ValueError(f"Confidentiality status and aggregation links disagree for {mesh_code}.")

    related_codes = (destination,) if destination is not None else sources

    if mesh_code in related_codes or len(set(related_codes)) != len(related_codes):
        raise ValueError(f"Self-reference or duplicate aggregation link for {mesh_code}.")

    for related_code in related_codes:
        decode_mesh_bounds(related_code)

    ages: tuple[int | None, int | None, int | None, int | None]
    if status == ConfidentialityStatus.SUPPRESSED:
        if any(token != "*" for token in age_tokens):
            raise ValueError(f"Expected suppressed age counts for {mesh_code}.")

        ages = (None, None, None, None)
    else:
        young, adult, senior, older = (
            _parse_count(token, field) for field, token in zip(age_fields, age_tokens, strict=True)
        )

        if older > senior:
            raise ValueError(f"Age counts are not nested for {mesh_code}.")

        if status == ConfidentialityStatus.UNSUPPRESSED and young + adult + senior > total:
            raise ValueError(f"Disjoint age counts exceed total population for {mesh_code}.")

        ages = (young, adult, senior, older)

    return PopulationRecord(
        mesh_code=mesh_code,
        datum=schema.datum,
        status=status,
        population_total=total,
        population_male=male,
        population_female=female,
        population_0_14=ages[0],
        population_15_64=ages[1],
        population_65_plus=ages[2],
        population_75_plus=ages[3],
        aggregation_destination=destination,
        aggregated_source_meshes=sources,
    )


def validate_closed_population_groups(
    records: Sequence[PopulationRecord],
) -> None:
    """Validate reciprocal links and age totals within a closed population scope.

    Records must have passed parse_population_record and belong to one
    compatible statistical version, grid scheme and dissemination scope.
    The caller must establish that scope and preserve resource provenance.
    An empty collection satisfies these constraints but establishes no coverage.
    """
    if len({record.datum for record in records}) > 1:
        raise ValueError("Mixed population datums in confidentiality scope.")

    by_code: dict[str, PopulationRecord] = {}
    outgoing: set[tuple[str, str]] = set()
    incoming: set[tuple[str, str]] = set()

    for record in records:
        code = record.mesh_code
        if code in by_code:
            raise ValueError(f"Duplicate population mesh code: {code}")

        by_code[code] = record

        if record.status is None:
            raise ValueError(f"Confidentiality status is not disclosed for {code}.")

        if record.status == ConfidentialityStatus.SUPPRESSED:
            destination = record.aggregation_destination
            if destination is None:
                raise ValueError(f"Missing aggregation destination for {code}.")

            outgoing.add((code, destination))
        elif record.status == ConfidentialityStatus.RECIPIENT:
            incoming.update((source, code) for source in record.aggregated_source_meshes)

    if outgoing != incoming:
        unmatched = min(outgoing ^ incoming)
        raise ValueError(f"Non-reciprocal aggregation link: {unmatched!r}")

    for record in records:
        if record.status != ConfidentialityStatus.RECIPIENT:
            continue

        young = record.population_0_14
        adult = record.population_15_64
        senior = record.population_65_plus
        if young is None or adult is None or senior is None:
            raise ValueError(f"Missing grouped age counts for {record.mesh_code}.")

        group_population = record.population_total + sum(
            by_code[source].population_total for source in record.aggregated_source_meshes
        )

        if young + adult + senior > group_population:
            raise ValueError(f"Age counts exceed group population for {record.mesh_code}.")
