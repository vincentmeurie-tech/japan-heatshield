"""Independent examples for the first retrospective processing slice."""

from datetime import date

import pytest
from scripts.research.fdma_validation_rules import is_valid_count, normalize_prefecture_code

from japan_heatshield.domain.observations import ObservationKey, SourceReference, Target, Weather
from japan_heatshield.scientific.processing.support import build_support

DAY = date(2020, 6, 1)
SOURCE = SourceReference("fixture-fdma", "v1", "a" * 64)
WEATHER_SOURCE = SourceReference("fixture-jma", "v1", "b" * 64)


def key(code: str, day: date = DAY) -> ObservationKey:
    return ObservationKey(code, day)


def target(code: str, count: int | None) -> Target:
    return Target(key(code), count, SOURCE, f"row-{code}")


def weather(code: str, primary: int, sensitivity: int) -> Weather:
    return Weather(key(code), 2, primary, sensitivity, WEATHER_SOURCE, f"row-{code}")


def test_calendar_and_reported_zero_are_preserved() -> None:
    expected = frozenset(key(code) for code in ("01", "02", "03", "04", "05"))
    panel = build_support(
        expected,
        [target("01", 0), target("02", 5), target("03", None), target("05", 9)],
        [weather("01", 1, 1), weather("02", 0, 1), weather("03", 1, 1), weather("04", 1, 1)],
    )
    assert tuple(row.key for row in panel.rows) == tuple(sorted(expected))
    assert [row.target_status for row in panel.rows] == [
        "OBSERVED",
        "OBSERVED",
        "MISSING",
        "MISSING",
        "OBSERVED",
    ]
    assert [row.target.count if row.target else None for row in panel.rows] == [0, 5, None, None, 9]
    assert panel.rows[2].target is not None  # The source record exists but its total is absent.
    assert panel.rows[3].target is None  # The source key itself is absent.
    assert panel.rows[4].weather is None  # No weather record is not a recorded zero-station vector.
    assert panel.report.expected == 5
    assert panel.report.reported_targets == 3
    assert panel.report.reported_transports == 14
    assert panel.report.primary.weather_supported == 3
    assert panel.report.primary.joint_target_weather == 1
    assert panel.report.primary.target_weather_excluded == 2
    assert panel.report.primary.transports_excluded_by_weather == 14
    assert panel.report.sensitivity.weather_supported == 4
    assert panel.report.sensitivity.joint_target_weather == 2
    assert panel.report.sensitivity.target_weather_excluded == 1
    assert panel.report.sensitivity.transports_excluded_by_weather == 9
    assert panel.lookup(key("01")) == panel.rows[0]
    assert panel.lookup(key("01", date(2020, 5, 31))) is None
    assert panel.rows[0].target == target("01", 0)
    assert panel.rows[0].weather == weather("01", 1, 1)


def test_zero_excluded_by_weather_is_counted_separately() -> None:
    panel = build_support(frozenset({key("01")}), [target("01", 0)], [weather("01", 0, 0)])
    assert panel.report.primary.target_weather_excluded == 1
    assert panel.report.primary.zero_targets_excluded_by_weather == 1
    assert panel.report.primary.transports_excluded_by_weather == 0


@pytest.mark.parametrize("code", ["1", "00", "48", "JP", "０１", "01 "])
def test_invalid_canonical_code(code: str) -> None:
    with pytest.raises(ValueError, match="prefecture"):
        key(code)


def test_half_open_daily_period_and_leap_day() -> None:
    observation = key("01", date(2020, 2, 29))
    assert observation.period_end_exclusive == date(2020, 3, 1)
    assert key("01", date(2020, 12, 31)).period_end_exclusive == date(2021, 1, 1)


@pytest.mark.parametrize("count", [-1, True, 1.0, float("nan"), "1"])
def test_invalid_reported_count(count: object) -> None:
    with pytest.raises(ValueError, match="count"):
        Target.from_source(key("01"), count, SOURCE, "row-01")
    assert not is_valid_count(count)


@pytest.mark.parametrize("source_code", [1, "1", "01", "０１", " 01 "])
def test_source_code_normalization_parity(source_code: object) -> None:
    assert ObservationKey.from_source(source_code, DAY).prefecture_code == "01"
    assert normalize_prefecture_code(source_code) == 1


@pytest.mark.parametrize("counts", [(0, 0, 0), (2, -1, 1), (2, 2, 1), (2, 1, 3), (2, True, 1)])
def test_invalid_joint_support(counts: tuple[int, int, int]) -> None:
    with pytest.raises(ValueError, match="station"):
        Weather(key("01"), *counts, WEATHER_SOURCE, "row-01")


@pytest.mark.parametrize(
    "name,version,digest", [("", "v1", "a" * 64), ("fdma", "", "a" * 64), ("fdma", "v1", "x" * 64)]
)
def test_invalid_provenance(name: str, version: str, digest: str) -> None:
    with pytest.raises(ValueError):
        SourceReference(name, version, digest)


def test_duplicate_and_outside_calendar_fail_before_integration() -> None:
    expected = frozenset({key("01")})
    with pytest.raises(ValueError, match="Duplicate target"):
        build_support(expected, [target("01", 0), target("01", 5)], [])
    with pytest.raises(ValueError, match="Duplicate weather"):
        build_support(expected, [], [weather("01", 1, 1), weather("01", 0, 1)])
    with pytest.raises(ValueError, match="outside"):
        build_support(expected, [target("02", 0)], [])
    with pytest.raises(ValueError, match="outside"):
        build_support(expected, [], [weather("02", 1, 1)])
    with pytest.raises(ValueError, match="empty"):
        build_support(frozenset(), [], [])


def test_mixed_versions_and_missing_source_record_reference_rejected() -> None:
    alternate = SourceReference("fixture-fdma", "v2", "c" * 64)
    with pytest.raises(ValueError, match="version"):
        build_support(
            frozenset({key("01"), key("02")}),
            [target("01", 0), Target(key("02"), 1, alternate, "row-02")],
            [],
        )
    with pytest.raises(ValueError, match="reference"):
        Target(key("01"), 0, SOURCE, "")


def test_order_invariant() -> None:
    expected = frozenset({key("01"), key("02")})
    targets = [target("01", 0), target("02", 1)]
    weather_records = [weather("02", 1, 1), weather("01", 0, 1)]
    assert build_support(expected, targets, weather_records) == build_support(
        expected, list(reversed(targets)), list(reversed(weather_records))
    )


def test_distinct_resources_in_same_version_are_allowed_but_conflicts_fail() -> None:
    expected = frozenset({key("01"), key("02")})
    other = SourceReference("fixture-fdma-2", "v1", "d" * 64)
    panel = build_support(expected, [target("01", 0), Target(key("02"), 2, other, "r")], [])
    assert panel.report.reported_transports == 2
    conflict = SourceReference(SOURCE.resource_id, SOURCE.version_id, "d" * 64)
    with pytest.raises(ValueError, match="Conflicting target resource"):
        build_support(expected, [target("01", 0), Target(key("02"), 2, conflict, "r")], [])
    assert panel.report.missing_or_inadmissible_targets == 0


def test_no_observations_still_retains_calendar() -> None:
    panel = build_support(frozenset({key("01")}), [], [])
    assert panel.report.missing_or_inadmissible_targets == 1
    assert panel.report.primary.joint_target_weather == 0
    assert panel.rows[0].target_status == "MISSING"


def test_invalid_date_and_empty_weather_reference() -> None:
    with pytest.raises(ValueError, match="exclusive end"):
        key("01", date.max)
    with pytest.raises(ValueError, match="reference"):
        Weather(key("01"), 1, 1, 1, WEATHER_SOURCE, " ")


def test_source_count_factory_preserves_zero_and_null() -> None:
    assert Target.from_source(key("01"), 0, SOURCE, "r").count == 0
    assert Target.from_source(key("01"), None, SOURCE, "r").count is None
    with pytest.raises(ValueError, match="count"):
        Target(key("01"), -1, SOURCE, "r")
