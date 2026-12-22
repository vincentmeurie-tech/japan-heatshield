"""Verify reciprocal confidentiality links within a closed T001100 scope."""

import pytest
from scripts.research.estat_population_rules import (
    PopulationRecord,
    parse_population_record,
    validate_closed_population_groups,
)


def make_record(
    code: str,
    *,
    total: int = 10,
    status: str = "0",
    destination: str = "",
    sources: tuple[str, ...] = (),
    ages: tuple[int, int, int, int] = (0, 0, 0, 0),
) -> PopulationRecord:
    fields = ("T001100004", "T001100010", "T001100019", "T001100022")
    tokens = ("*",) * 4 if status == "2" else tuple(str(age) for age in ages)

    return parse_population_record(
        {
            "KEY_CODE": code,
            "HTKSYORI": status,
            "HTKSAKI": destination,
            "GASSAN": ";".join(sources),
            "T001100001": str(total),
            "T001100002": str(total // 2),
            "T001100003": str(total - total // 2),
            **dict(zip(fields, tokens, strict=True)),
        }
    )


def closed_group(ages: tuple[int, int, int, int]) -> list[PopulationRecord]:
    return [
        make_record("53392343", total=2, status="2", destination="53392353"),
        make_record("53392344", total=3, status="2", destination="53392353"),
        make_record(
            "53392353",
            total=5,
            status="1",
            sources=("53392343", "53392344"),
            ages=ages,
        ),
    ]


@pytest.mark.parametrize("ages", [(1, 2, 7, 5), (0, 1, 6, 3)])
def test_valid_group_support(ages: tuple[int, int, int, int]) -> None:
    records = closed_group(ages)
    records.append(make_record("53392354", total=0))
    original = records.copy()

    validate_closed_population_groups(records)
    validate_closed_population_groups(tuple(reversed(records)))

    assert records == original
    assert records[0].population_65_plus is None
    assert records[1].population_65_plus is None


def test_empty_scope_satisfies_group_constraints() -> None:
    validate_closed_population_groups([])


def test_scope_without_regrouping() -> None:
    validate_closed_population_groups([make_record("53392343"), make_record("53392344")])


def test_duplicate_mesh_code() -> None:
    records = [make_record("53392343"), make_record("53392343", total=20)]

    with pytest.raises(ValueError, match="Duplicate population mesh code"):
        validate_closed_population_groups(records)


def test_destination_outside_scope() -> None:
    records = [make_record("53392343", status="2", destination="53392353")]

    with pytest.raises(ValueError, match="Non-reciprocal aggregation link"):
        validate_closed_population_groups(records)


def test_source_outside_scope() -> None:
    records = [make_record("53392353", status="1", sources=("53392343",))]

    with pytest.raises(ValueError, match="Non-reciprocal aggregation link"):
        validate_closed_population_groups(records)


def test_destination_is_not_recipient() -> None:
    records = [
        make_record("53392343", status="2", destination="53392353"),
        make_record("53392353"),
    ]

    with pytest.raises(ValueError, match="Non-reciprocal aggregation link"):
        validate_closed_population_groups(records)


def test_recipient_claims_unsuppressed_source() -> None:
    records = [
        make_record("53392343"),
        make_record("53392353", status="1", sources=("53392343",)),
    ]

    with pytest.raises(ValueError, match="Non-reciprocal aggregation link"):
        validate_closed_population_groups(records)


def test_recipient_omits_declared_source() -> None:
    records = [
        make_record("53392343", status="2", destination="53392353"),
        make_record("53392344", status="2", destination="53392353"),
        make_record("53392353", status="1", sources=("53392344",)),
    ]

    with pytest.raises(ValueError, match="Non-reciprocal aggregation link"):
        validate_closed_population_groups(records)


def test_source_claimed_by_multiple_recipients() -> None:
    records = [
        make_record("53392343", status="2", destination="53392353"),
        make_record("53392353", status="1", sources=("53392343",)),
        make_record("53392354", status="1", sources=("53392343",)),
    ]

    with pytest.raises(ValueError, match="Non-reciprocal aggregation link"):
        validate_closed_population_groups(records)


@pytest.mark.parametrize("ages", [(0, 0, 11, 0), (3, 4, 4, 1)])
def test_group_age_counts_exceed_population(ages: tuple[int, int, int, int]) -> None:
    records = closed_group(ages)

    with pytest.raises(ValueError, match="Age counts exceed group population"):
        validate_closed_population_groups(records)
