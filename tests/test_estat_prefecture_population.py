"""Verify population interpretation, round-off and geographical support."""

from pathlib import Path

import pytest
from scripts.research.estat_prefecture_population_rules import (
    direct_counts,
    five_year_counts,
    population_count,
)
from scripts.research.profile_estat_prefecture_population import (
    CODES,
    Sheet,
    annual_population,
    compare_annual,
    historical_five_year_population,
    publish_report,
)


@pytest.mark.parametrize("value", [True, -1, 1.5, float("nan"), "", None, "12"])
def test_invalid_count(value: object) -> None:
    with pytest.raises(ValueError, match="Invalid population count"):
        population_count(value)


def test_published_unit_and_rounding() -> None:
    counts = direct_counts(1165, 114, 634, 416, 227)
    assert counts.total == 1165
    assert counts.age_residual == 1
    assert counts.rounding_compatible
    assert not direct_counts(1200, 114, 634, 416, 227).rounding_compatible


def test_five_year_aggregation() -> None:
    counts = five_year_counts(180, (10,) * 18)
    assert (counts.age_0_14, counts.age_15_64, counts.age_65_plus, counts.age_75_plus) == (
        30,
        100,
        50,
        30,
    )
    assert counts.age_partition_terms == 18
    assert five_year_counts(189, (10,) * 18).rounding_compatible
    assert not five_year_counts(190, (10,) * 18).rounding_compatible
    with pytest.raises(ValueError, match="18 five-year"):
        five_year_counts(100, (10,) * 17)


def test_age_subset() -> None:
    with pytest.raises(ValueError, match=r"75\+ count exceeds"):
        direct_counts(10, 2, 4, 4, 5)


def annual_fixture() -> tuple[Sheet, Sheet]:
    totals: list[tuple[object, ...]] = [(None,) * 16 for _ in range(63)]
    ages = totals.copy()
    totals[0] = ("2024年10月1日現在",)
    ages[0] = totals[0]
    totals[3] = ("（単位 千人）",)
    ages[3] = totals[3]
    totals[5] = (None,) * 4 + ("総 人 口", None, None, None, "日本人人口")
    totals[8] = (None,) * 4 + ("男女計", "男", "女")
    ages[5] = (None,) * 4 + ("男女計", None, None, None, "男", None, None, None, "女")
    ages[8] = (None,) * 4 + ("15歳未満", "15～64歳", "65歳以上")
    ages[10] = (None,) * 7 + ("75歳以上",)
    for index, code in enumerate(CODES, 12):
        totals[index] = (None, code, code, None, 10, 4, 6)
        ages[index + 1] = (None, code, code, None, 2, 4, 4, 2)
    return Sheet("第2表", tuple(totals)), Sheet("第3表", tuple(ages))


def test_annual_population() -> None:
    totals, ages = annual_fixture()
    records = annual_population(2024, totals, ages)
    assert tuple(record.code for record in records) == CODES
    assert records[0].counts.total == 10
    assert (records[0].total_row, records[0].age_row) == (13, 14)
    assert compare_annual(records, records) == {
        "changed_total_count": 0,
        "net_total_difference_thousands": 0,
        "changed_65_plus_count": 0,
    }


def test_reject_swapped_geography() -> None:
    totals, ages = annual_fixture()
    rows = list(ages.rows)
    rows[13], rows[14] = rows[14], rows[13]
    with pytest.raises(ValueError, match="Unexpected prefecture row"):
        annual_population(2024, totals, Sheet(ages.name, tuple(rows)))


def test_wrong_year_and_missing_age_table() -> None:
    totals, ages = annual_fixture()
    with pytest.raises(ValueError, match="reference year"):
        annual_population(2023, totals, ages)
    with pytest.raises(ValueError, match="age table is required"):
        annual_population(2024, totals)


def test_report_publication(tmp_path: Path) -> None:
    path = tmp_path / "report.json"
    assert publish_report(path, {"a": 1}) == path
    stamp = path.stat().st_mtime_ns
    publish_report(path, {"a": 1})
    assert path.stat().st_mtime_ns == stamp
    with pytest.raises(ValueError, match="Existing population profile differs"):
        publish_report(path, {"a": 2})


def test_legacy_five_year_terminal_age() -> None:
    counts = five_year_counts(170, (10,) * 17, terminal_age=80)
    assert counts.age_65_plus == 40
    assert counts.age_75_plus == 20
    assert counts.age_partition_terms == 17


def test_census_uses_total_population_block() -> None:
    rows: list[tuple[object, ...]] = [(None,) * 25 for _ in range(201)]
    rows[1] = ("平成22年10月1日現在",)
    rows[5] = ("（単位 千人）",)
    rows[11] = (
        (None,) * 6
        + ("総数", "0～4歳")
        + tuple(f"{age}～{age + 4}" for age in range(5, 85, 5))
        + ("85歳以上",)
    )
    for index, code in enumerate(CODES, 18):
        rows[index] = (None, None, code, code, None, None, 180) + (10,) * 18
        rows[index + 60] = (None, None, code, code, None, None, 90) + (5,) * 18
    records = annual_population(2010, Sheet("第２表", tuple(rows)))
    assert records[0].counts.total == 180
    assert records[0].counts.age_75_plus == 30
    assert records[-1].total_row == 65


def test_revised_table_nine_legacy_support() -> None:
    rows: list[tuple[object, ...]] = [(None,) * 22 for _ in range(199)]
    rows[4] = ("（単位 千人）",)
    rows[8] = (
        (None,) * 4
        + ("総数", "0～4歳")
        + tuple(f"{age}～{age + 4}" for age in range(5, 80, 5))
        + ("80歳以上",)
    )
    for index, code in enumerate(CODES, 13):
        rows[index] = (None, code, code, None, 170) + (10,) * 17
    records = historical_five_year_population(Sheet("第9表（平成12年）", tuple(rows)), 2000)
    assert records[0].counts.age_75_plus == 20
    assert records[0].counts.age_partition_terms == 17
