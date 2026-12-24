"""Behavioural acceptance of the verified fixture boundary."""

import hashlib
import json
from pathlib import Path

import pytest

from japan_heatshield.domain.observations import SourceReference
from japan_heatshield.infrastructure.sources.fixtures import FixtureResource, load_support


def resource(path: Path, text: str) -> FixtureResource:
    raw = text.encode("utf-8")
    path.write_bytes(raw)
    return FixtureResource(
        path, SourceReference(path.stem, "fixture-v1", hashlib.sha256(raw).hexdigest())
    )


def document(kind: str, rows: list[dict[str, object]]) -> str:
    return json.dumps({"schema": f"heatshield.fixture.{kind}.v1", "records": rows})


def key(code: str) -> dict[str, object]:
    return {"prefecture_code": code, "period_start": "2020-06-01"}


def vector(count: int, values: list[float | None]) -> dict[str, object]:
    return {
        "joint_count": count,
        "temperature_min_c": values[0],
        "temperature_mean_c": values[1],
        "temperature_max_c": values[2],
        "relative_humidity_pct": values[3],
    }


def weather_row(code: str) -> dict[str, object]:
    return {
        **key(code),
        "expected_stations": 2,
        "aggregation": "joint_station_arithmetic_mean",
        "units": {"temperature": "degC", "relative_humidity": "percent"},
        "primary_quality_codes": ["8"],
        "sensitivity_quality_codes": ["5", "8"],
        "primary": vector(0, [None] * 4),
        "sensitivity": vector(1, [20, 25, 30, 60]),
        "available_at": None,
        "availability_evidence": None,
    }


def fixture(tmp_path: Path) -> tuple[FixtureResource, FixtureResource, FixtureResource]:
    return (
        resource(
            tmp_path / "calendar.json", document("calendar", [key("01"), key("02"), key("03")])
        ),
        resource(
            tmp_path / "targets.json",
            document("targets", [{**key("01"), "count": 0}, {**key("02"), "count": None}]),
        ),
        resource(tmp_path / "weather.json", document("weather", [weather_row("01")])),
    )


def test_verified_fixture_preserves_support_and_metadata(tmp_path: Path) -> None:
    calendar, targets, weather = fixture(tmp_path)
    result = load_support(calendar, targets, weather)
    assert result.calendar_source == calendar.source
    assert result.target_source == targets.source
    assert result.weather_source == weather.source
    assert result.panel.report.expected == 3
    assert result.panel.report.reported_targets == 1
    assert result.panel.report.primary.zero_targets_excluded_by_weather == 1
    assert result.panel.report.sensitivity.joint_target_weather == 1
    assert result.panel.rows[1].target is not None
    assert result.panel.rows[2].target is None
    assert result.panel.rows[0].target is not None
    assert result.panel.rows[0].target.source_record_reference == "/records/0"
    assert result.panel.rows[0].weather is not None
    assert result.panel.rows[0].weather.source == weather.source
    detail = result.weather_details[0]
    assert detail.primary.temperature_min_c is None
    assert detail.sensitivity.temperature_mean_c == 25
    assert detail.available_at is None
    assert detail.availability_evidence is None


@pytest.mark.parametrize("index", [0, 1, 2])
def test_changed_bytes_fail_before_interpretation(tmp_path: Path, index: int) -> None:
    sources = fixture(tmp_path)
    sources[index].path.write_bytes(sources[index].path.read_bytes() + b" ")
    with pytest.raises(ValueError, match="SHA-256"):
        load_support(*sources)


@pytest.mark.parametrize(
    "text",
    [
        '{"schema":"heatshield.fixture.calendar.v1","records":[],"records":[]}',
        '{"schema":"heatshield.fixture.calendar.v1","records":[NaN]}',
        '{"schema":"heatshield.fixture.calendar.v2","records":[]}',
        '{"schema":"heatshield.fixture.calendar.v1","records":[],"extra":1}',
    ],
)
def test_strict_json_and_schema(tmp_path: Path, text: str) -> None:
    _, targets, weather = fixture(tmp_path)
    calendar = resource(tmp_path / "calendar.json", text)
    with pytest.raises(ValueError):
        load_support(calendar, targets, weather)


def test_duplicate_calendar_rejected(tmp_path: Path) -> None:
    _, targets, weather = fixture(tmp_path)
    calendar = resource(tmp_path / "calendar.json", document("calendar", [key("01"), key("01")]))
    with pytest.raises(ValueError, match="Duplicate"):
        load_support(calendar, targets, weather)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("units", {"temperature": "K", "relative_humidity": "percent"}),
        ("aggregation", "population_weighted"),
        ("primary_quality_codes", ["5", "8"]),
        ("sensitivity_quality_codes", ["8"]),
        ("primary", vector(0, [0, None, None, None])),
        ("sensitivity", vector(1, [20, None, 30, 60])),
        ("sensitivity", vector(1, [30, 25, 20, 60])),
        ("sensitivity", vector(1, [20, 25, 30, 101])),
        ("sensitivity", vector(1, [20, 25, 30, True])),
        ("available_at", "2020-06-02T00:00:00+09:00"),
        ("availability_evidence", "unpaired"),
    ],
)
def test_invalid_weather_metadata_or_vector(tmp_path: Path, field: str, value: object) -> None:
    calendar, targets, _ = fixture(tmp_path)
    row = weather_row("01")
    row[field] = value
    weather = resource(tmp_path / "weather.json", document("weather", [row]))
    with pytest.raises(ValueError):
        load_support(calendar, targets, weather)


def test_known_availability_requires_offset_and_completed_day(tmp_path: Path) -> None:
    calendar, targets, _ = fixture(tmp_path)
    row = weather_row("01")
    row["availability_evidence"] = "synthetic release record"
    for stamp in ("2020-06-01T23:59:59+09:00", "2020-06-02T00:00:00"):
        row["available_at"] = stamp
        weather = resource(tmp_path / "weather.json", document("weather", [row]))
        with pytest.raises(ValueError):
            load_support(calendar, targets, weather)
    row["available_at"] = "2020-06-01T15:00:00+00:00"
    weather = resource(tmp_path / "weather.json", document("weather", [row]))
    assert load_support(calendar, targets, weather).weather_details[0].available_at is not None


def test_duplicate_target_fails_in_core(tmp_path: Path) -> None:
    calendar, _, weather = fixture(tmp_path)
    row = {**key("01"), "count": 0}
    targets = resource(tmp_path / "targets.json", document("targets", [row, row]))
    with pytest.raises(ValueError, match="Duplicate target"):
        load_support(calendar, targets, weather)


@pytest.mark.parametrize("value", [True, -1, 1.0, "1"])
def test_invalid_expected_stations(tmp_path: Path, value: object) -> None:
    calendar, targets, _ = fixture(tmp_path)
    row = weather_row("01")
    row["expected_stations"] = value
    weather = resource(tmp_path / "weather.json", document("weather", [row]))
    with pytest.raises(ValueError):
        load_support(calendar, targets, weather)


def test_equal_nested_counts_require_equal_means(tmp_path: Path) -> None:
    calendar, targets, _ = fixture(tmp_path)
    row = weather_row("01")
    row["primary"] = vector(1, [20, 26, 30, 60])
    weather = resource(tmp_path / "weather.json", document("weather", [row]))
    with pytest.raises(ValueError, match="identical"):
        load_support(calendar, targets, weather)


def test_empty_selected_sources_retain_fingerprints(tmp_path: Path) -> None:
    calendar, _, _ = fixture(tmp_path)
    targets = resource(tmp_path / "targets.json", document("targets", []))
    weather = resource(tmp_path / "weather.json", document("weather", []))
    result = load_support(calendar, targets, weather)
    assert result.target_source == targets.source
    assert result.weather_source == weather.source
    assert result.panel.report.reported_targets == 0
    assert result.weather_details == ()


def test_resource_identity_cannot_collide(tmp_path: Path) -> None:
    calendar, targets, weather = fixture(tmp_path)
    with pytest.raises(ValueError, match="distinct"):
        load_support(calendar, targets, FixtureResource(weather.path, targets.source))


@pytest.mark.parametrize("day", ["20200601", "2020-W23-1", "2020-06-31"])
def test_noncanonical_or_invalid_day(tmp_path: Path, day: str) -> None:
    _, targets, weather = fixture(tmp_path)
    calendar = resource(
        tmp_path / "calendar.json", document("calendar", [{**key("01"), "period_start": day}])
    )
    with pytest.raises(ValueError):
        load_support(calendar, targets, weather)
