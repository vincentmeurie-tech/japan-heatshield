"""Pure interpretation rules for e-Stat T001100 population records."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from enum import StrEnum

from scripts.research.estat_mesh_rules import decode_mesh_bounds


class ConfidentialityStatus(StrEnum):
    """Describe the source confidentiality treatment."""

    UNSUPPRESSED = "0"
    RECIPIENT = "1"
    SUPPRESSED = "2"


@dataclass(frozen=True, slots=True)
class PopulationRecord:
    """Preserve T001100 counts and their disclosed geographical support.

    Total and sex-specific counts refer to the individual mesh. Age counts
    refer to the mesh when unsuppressed and to the confidentiality group
    when it receives aggregated counts. Suppressed age counts are None,
    not zero. Grouped age counts must not be divided by the local population.
    """

    mesh_code: str
    status: ConfidentialityStatus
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


def parse_population_record(row: Mapping[str, str]) -> PopulationRecord:
    """Interpret one T001100 observation without reconstructing suppressed counts."""
    age_fields = ("T001100004", "T001100010", "T001100019", "T001100022")

    try:
        mesh_code = row["KEY_CODE"]
        status = ConfidentialityStatus(row["HTKSYORI"])
        destination = row["HTKSAKI"] or None
        sources_token = row["GASSAN"]
        total = _parse_count(row["T001100001"], "T001100001")
        male = _parse_count(row["T001100002"], "T001100002")
        female = _parse_count(row["T001100003"], "T001100003")
        age_tokens = tuple(row[field] for field in age_fields)
    except KeyError as exc:
        raise ValueError(f"Missing required population field: {exc.args[0]}") from exc

    decode_mesh_bounds(mesh_code)

    if male + female != total:
        raise ValueError(f"Population by sex does not reconcile for {mesh_code}.")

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
    by_code: dict[str, PopulationRecord] = {}
    outgoing: set[tuple[str, str]] = set()
    incoming: set[tuple[str, str]] = set()

    for record in records:
        code = record.mesh_code
        if code in by_code:
            raise ValueError(f"Duplicate population mesh code: {code}")

        by_code[code] = record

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
