"""Tests for the JMA daily observation pilot inspection."""

import csv
from datetime import date
from hashlib import sha256
from pathlib import Path

import pytest
from scripts.research import inspect_jma_observations as inspection

DIRECTORY = "synthetic-pilot"
START = date(2024, 7, 1)
END = date(2024, 7, 2)

STATIONS = (("東京", "東京"),)


def make_rows() -> list[list[str]]:
    return [
        ["ダウンロードした時刻：2026/12/21 06:00:00"],
        [],
        [""] + ["東京"] * 12,
        [""] + ["東京"] * 12,
        (
            ["年月日"]
            + ["平均気温(℃)"] * 3
            + ["最高気温(℃)"] * 3
            + ["最低気温(℃)"] * 3
            + ["平均湿度(％)"] * 3
        ),
        [""] * 13,
        [""] + ["", "品質情報", "均質番号"] * 4,
        [
            "2024/7/1",
            "28.0",
            "8",
            "1",
            "34.0",
            "8",
            "1",
            "23.0",
            "8",
            "1",
            "70",
            "8",
            "1",
        ],
        [
            "2024/7/2",
            "29.0",
            "8",
            "1",
            "35.0",
            "8",
            "1",
            "24.0",
            "8",
            "1",
            "72",
            "8",
            "1",
        ],
    ]


def write_resource(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    rows: list[list[str]],
) -> str:
    monkeypatch.setattr(inspection, "ROOT", tmp_path)

    directory = tmp_path / DIRECTORY
    directory.mkdir()

    path = directory / "data.csv"

    with path.open("w", encoding="cp932", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerows(rows)

    return sha256(path.read_bytes()).hexdigest()


def inspect_resource(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    rows: list[list[str]],
) -> dict[str, object]:
    fingerprint = write_resource(tmp_path, monkeypatch, rows)

    return inspection.inspect(
        DIRECTORY,
        START,
        END,
        STATIONS,
        fingerprint,
    )


def test_valid_resource(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    report = inspect_resource(tmp_path, monkeypatch, make_rows())

    assert report["days"] == 2
    assert report["stations"] == 1
    assert report["station_days"] == 2
    assert report["measurement_slots"] == 8
    assert report["quality"] == {"8": 8}
    assert report["homogeneity"] == {"1": 8}
    assert report["missing_values"] == 0
    assert report["physical_violations"] == 0
    assert report["quality_findings"] == []
    assert report["homogeneity_changes"] == []


def test_resource_fingerprint_mismatch(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    write_resource(tmp_path, monkeypatch, make_rows())

    with pytest.raises(ValueError, match="Unexpected fingerprint"):
        inspection.inspect(
            DIRECTORY,
            START,
            END,
            STATIONS,
            "0" * 64,
        )


def test_missing_daily_row(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    rows = make_rows()
    rows.pop()

    with pytest.raises(ValueError, match="Unexpected row count"):
        inspect_resource(tmp_path, monkeypatch, rows)


def test_invalid_column_count(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    rows = make_rows()
    rows[7].pop()

    with pytest.raises(ValueError, match="Invalid width"):
        inspect_resource(tmp_path, monkeypatch, rows)


@pytest.mark.parametrize(
    ("row_index", "column", "value", "message"),
    [
        (2, 1, "大阪", "Invalid region"),
        (3, 1, "大阪", "Invalid station"),
        (4, 1, "unknown", "Invalid element"),
        (5, 1, "unexpected", "Unexpected sixth row"),
        (6, 2, "unknown", "Invalid field triplet"),
        (8, 0, "2024/7/1", "Invalid date"),
        (8, 0, "2024/7/3", "Invalid date"),
        (7, 2, "9", "Invalid quality"),
        (7, 3, "0", "Invalid segment"),
        (7, 3, "unknown", "Invalid segment"),
        (7, 1, "", "Invalid value"),
        (7, 1, "nan", "Non-finite value"),
        (7, 1, "inf", "Non-finite value"),
    ],
)
def test_invalid_source_record(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    row_index: int,
    column: int,
    value: str,
    message: str,
) -> None:
    rows = make_rows()
    rows[row_index][column] = value

    with pytest.raises(ValueError, match=message):
        inspect_resource(tmp_path, monkeypatch, rows)


def test_quasi_normal_value_is_preserved(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    rows = make_rows()
    rows[7][5] = "5"

    report = inspect_resource(tmp_path, monkeypatch, rows)

    assert report["quality"] == {"8": 7, "5": 1}
    assert report["missing_values"] == 0

    assert report["quality_findings"] == [
        {
            "date": "2024-07-01",
            "station": "東京",
            "element": "最高気温(℃)",
            "value": "34.0",
            "quality": "5",
        }
    ]


def test_missing_value_remains_missing(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    rows = make_rows()

    rows[7][1] = ""
    rows[7][2] = "1"

    report = inspect_resource(tmp_path, monkeypatch, rows)

    assert report["missing_values"] == 1
    assert report["quality"] == {"8": 7, "1": 1}
    assert report["physical_violations"] == 0


def test_quality_value_contradiction(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    rows = make_rows()
    rows[7][2] = "1"

    with pytest.raises(ValueError, match="Invalid value"):
        inspect_resource(tmp_path, monkeypatch, rows)


def test_physical_constraint_violations(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    rows = make_rows()

    rows[7][1] = "40.0"
    rows[7][10] = "101"

    report = inspect_resource(tmp_path, monkeypatch, rows)

    assert report["physical_violations"] == 2


def test_homogeneity_change_is_element_specific(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    rows = make_rows()
    rows[8][3] = "2"

    report = inspect_resource(tmp_path, monkeypatch, rows)

    assert report["homogeneity"] == {"1": 7, "2": 1}

    assert report["homogeneity_changes"] == [
        {
            "date": "2024-07-02",
            "station": "東京",
            "element": "平均気温(℃)",
            "from": 1,
            "to": 2,
        }
    ]
