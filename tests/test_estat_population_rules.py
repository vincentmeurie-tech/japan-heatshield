"""Verify the observed and suppressed population fields in e-Stat T001100."""

import pytest
from scripts.research.estat_population_rules import (
    ConfidentialityStatus,
    parse_population_record,
)

AGE_FIELDS = ("T001100004", "T001100010", "T001100019", "T001100022")


@pytest.fixture
def row() -> dict[str, str]:
    return {
        "KEY_CODE": "53392343",
        "HTKSYORI": "0",
        "HTKSAKI": "",
        "GASSAN": "",
        "T001100001": "10",
        "T001100002": "4",
        "T001100003": "6",
        "T001100004": "1",
        "T001100010": "3",
        "T001100019": "4",
        "T001100022": "2",
    }


@pytest.fixture
def recipient_row(row: dict[str, str]) -> dict[str, str]:
    return row | {
        "HTKSYORI": "1",
        "GASSAN": "53392344;53392353",
        "T001100019": "12",
        "T001100022": "5",
    }


@pytest.fixture
def suppressed_row(row: dict[str, str]) -> dict[str, str]:
    return row | {
        "HTKSYORI": "2",
        "HTKSAKI": "53392344",
        **dict.fromkeys(AGE_FIELDS, "*"),
    }


def test_unsuppressed_population(row: dict[str, str]) -> None:
    result = parse_population_record(row)

    assert result.mesh_code == "53392343"
    assert result.status == ConfidentialityStatus.UNSUPPRESSED
    assert (result.population_total, result.population_male, result.population_female) == (10, 4, 6)
    assert (
        result.population_0_14,
        result.population_15_64,
        result.population_65_plus,
        result.population_75_plus,
    ) == (1, 3, 4, 2)
    assert result.aggregation_destination is None
    assert result.aggregated_source_meshes == ()


def test_population_record_uses_slots(row: dict[str, str]) -> None:
    result = parse_population_record(row)

    assert not hasattr(result, "__dict__")


def test_observed_zero_is_not_missing(row: dict[str, str]) -> None:
    row.update({field: "0" for field in row if field.startswith("T001100")})

    result = parse_population_record(row)

    assert result.population_total == 0
    assert result.population_65_plus == 0
    assert result.population_75_plus == 0


def test_recipient_counts_retain_their_group_support(recipient_row: dict[str, str]) -> None:
    result = parse_population_record(recipient_row)

    assert result.status == ConfidentialityStatus.RECIPIENT
    assert result.population_total == 10
    assert result.population_65_plus == 12
    assert result.population_75_plus == 5
    assert result.aggregation_destination is None
    assert result.aggregated_source_meshes == ("53392344", "53392353")


def test_suppressed_counts_are_not_reconstructed(suppressed_row: dict[str, str]) -> None:
    result = parse_population_record(suppressed_row)

    assert result.status == ConfidentialityStatus.SUPPRESSED
    assert result.population_total == 10
    assert (result.population_male, result.population_female) == (4, 6)
    assert result.population_0_14 is None
    assert result.population_15_64 is None
    assert result.population_65_plus is None
    assert result.population_75_plus is None
    assert result.aggregation_destination == "53392344"
    assert result.aggregated_source_meshes == ()


def test_source_record_is_not_modified(row: dict[str, str]) -> None:
    row["T001100050"] = "unused field"
    original = row.copy()

    parse_population_record(row)

    assert row == original


@pytest.mark.parametrize(
    "field",
    [
        "KEY_CODE",
        "HTKSYORI",
        "HTKSAKI",
        "GASSAN",
        "T001100001",
        "T001100002",
        "T001100003",
        *AGE_FIELDS,
    ],
)
def test_missing_required_field(row: dict[str, str], field: str) -> None:
    del row[field]

    with pytest.raises(ValueError, match=f"Missing required population field: {field}"):
        parse_population_record(row)


@pytest.mark.parametrize(
    ("updates", "reason"),
    [
        pytest.param({"KEY_CODE": "53398343"}, "outside the supported domain", id="invalid-mesh"),
        pytest.param({"HTKSYORI": "3"}, "not a valid ConfidentialityStatus", id="unknown-status"),
        pytest.param(
            {"HTKSAKI": "53392344"},
            "Confidentiality status and aggregation links disagree",
            id="unexpected-destination",
        ),
        pytest.param(
            {"GASSAN": "53392344"},
            "Confidentiality status and aggregation links disagree",
            id="unexpected-sources",
        ),
        pytest.param(
            {"T001100001": "*"},
            "Invalid population count in T001100001",
            id="suppressed-total",
        ),
        pytest.param(
            {"T001100002": "-1"},
            "Invalid population count in T001100002",
            id="negative-male",
        ),
        pytest.param(
            {"T001100003": "6.0"},
            "Invalid population count in T001100003",
            id="fractional-female",
        ),
        pytest.param(
            {"T001100001": "11"},
            "Population by sex does not reconcile",
            id="sex-total-mismatch",
        ),
        pytest.param(
            {"T001100004": ""},
            "Invalid population count in T001100004",
            id="empty-young",
        ),
        pytest.param(
            {"T001100010": " 3"},
            "Invalid population count in T001100010",
            id="padded-adult",
        ),
        pytest.param(
            {"T001100019": "*"},
            "Invalid population count in T001100019",
            id="suppressed-senior",
        ),
        pytest.param(
            {"T001100019": "\uff14"},
            "Invalid population count in T001100019",
            id="non-ascii-senior",
        ),
        pytest.param({"T001100022": "5"}, "Age counts are not nested", id="older-exceeds-senior"),
        pytest.param(
            {"T001100019": "11"},
            "Disjoint age counts exceed total population",
            id="senior-exceeds-total",
        ),
        pytest.param(
            {"T001100004": "4"},
            "Disjoint age counts exceed total population",
            id="age-sum-exceeds-total",
        ),
    ],
)
def test_invalid_unsuppressed_row(
    row: dict[str, str], updates: dict[str, str], reason: str
) -> None:
    row.update(updates)

    with pytest.raises(ValueError, match=reason):
        parse_population_record(row)


@pytest.mark.parametrize(
    ("updates", "reason"),
    [
        pytest.param(
            {"GASSAN": ""},
            "Confidentiality status and aggregation links disagree",
            id="missing-sources",
        ),
        pytest.param(
            {"GASSAN": "53392343"},
            "Self-reference or duplicate aggregation link",
            id="self-reference",
        ),
        pytest.param(
            {"GASSAN": "53392344;53392344"},
            "Self-reference or duplicate aggregation link",
            id="duplicate-source",
        ),
        pytest.param({"GASSAN": "53392344;"}, "Expected eight ASCII digits", id="empty-source"),
        pytest.param({"GASSAN": "53399344"}, "outside the supported domain", id="invalid-source"),
        pytest.param(
            {"HTKSAKI": "53392344"},
            "Confidentiality status and aggregation links disagree",
            id="unexpected-destination",
        ),
        pytest.param({"T001100022": "13"}, "Age counts are not nested", id="older-exceeds-senior"),
        pytest.param(
            {"T001100019": "*"},
            "Invalid population count in T001100019",
            id="suppressed-senior",
        ),
    ],
)
def test_invalid_recipient_row(
    recipient_row: dict[str, str], updates: dict[str, str], reason: str
) -> None:
    recipient_row.update(updates)

    with pytest.raises(ValueError, match=reason):
        parse_population_record(recipient_row)


@pytest.mark.parametrize(
    ("updates", "reason"),
    [
        pytest.param(
            {"HTKSAKI": ""},
            "Confidentiality status and aggregation links disagree",
            id="missing-destination",
        ),
        pytest.param(
            {"HTKSAKI": "53392343"},
            "Self-reference or duplicate aggregation link",
            id="self-reference",
        ),
        pytest.param(
            {"HTKSAKI": "53399344"},
            "outside the supported domain",
            id="invalid-destination",
        ),
        pytest.param(
            {"GASSAN": "53392353"},
            "Confidentiality status and aggregation links disagree",
            id="unexpected-sources",
        ),
        pytest.param({"T001100019": "0"}, "Expected suppressed age counts", id="disclosed-senior"),
        pytest.param(
            {"T001100001": "*"},
            "Invalid population count in T001100001",
            id="suppressed-total",
        ),
    ],
)
def test_invalid_suppressed_row(
    suppressed_row: dict[str, str], updates: dict[str, str], reason: str
) -> None:
    suppressed_row.update(updates)

    with pytest.raises(ValueError, match=reason):
        parse_population_record(suppressed_row)
