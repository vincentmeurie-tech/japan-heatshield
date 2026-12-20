"""Audit the three original JMA daily observation pilot exports."""

import csv
import json
from collections import Counter
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from hashlib import sha256
from io import StringIO
from math import isfinite
from pathlib import Path

ROOT = Path("data/raw/jma/observations/daily/pilot")

STATIONS = (
    ("大阪", "大阪"),
    ("東京", "東京"),
    ("沖縄", "那覇"),
    ("石狩", "札幌"),
)

ELEMENTS = (
    "平均気温(℃)",
    "最高気温(℃)",
    "最低気温(℃)",
    "平均湿度(％)",
)

PILOTS = (
    (
        "2008-07",
        date(2008, 7, 1),
        date(2008, 7, 31),
        STATIONS,
        "22bd47503f7a834c286d87b2a1caaea800a7a6814b309ac9a1bd609f8445cc0c",
    ),
    (
        "2014-tokyo-relocation",
        date(2014, 11, 1),
        date(2014, 12, 31),
        (("東京", "東京"),),
        "68c0c29fcde2b8b12b0470c6c3bb72f08d9472c12def778ae37edc64c0426596",
    ),
    (
        "2024-07",
        date(2024, 7, 1),
        date(2024, 7, 31),
        STATIONS,
        "96e364fb30bc84185f414d92bf43d348ffbf1a4b9e5ceb15db89bca0afcca5fa",
    ),
)


@dataclass(frozen=True, slots=True)
class DailyMeasurement:
    """Represent one inspected meteorological measurement."""

    element: str
    raw_value: str
    value: float | None
    quality: str
    homogeneity: str
    source_column: int


@dataclass(frozen=True, slots=True)
class DailyStationObservation:
    """Represent one inspected daily station record."""

    observation_date: date
    region: str
    station_name: str
    source_row: int
    measurements: tuple[DailyMeasurement, ...]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def inspect_with_observations(
    directory: str,
    start: date,
    end: date,
    stations: tuple[tuple[str, str], ...],
    expected_hash: str,
) -> tuple[dict[str, object], list[DailyStationObservation]]:
    """Inspect an original resource and retain its parsed observations."""
    path = ROOT / directory / "data.csv"
    raw = path.read_bytes()
    fingerprint = sha256(raw).hexdigest()

    require(
        fingerprint == expected_hash,
        f"Unexpected fingerprint: {path}",
    )

    rows = list(
        csv.reader(
            StringIO(raw.decode("cp932"), newline=""),
            strict=True,
        )
    )

    days = (end - start).days + 1
    width = 1 + 12 * len(stations)

    require(len(rows) == 7 + days, f"Unexpected row count: {path}")
    require(len(rows[0]) == 1 and not rows[1], f"Invalid preamble: {path}")

    prefix = "ダウンロードした時刻："

    require(
        rows[0][0].startswith(prefix),
        f"Invalid timestamp: {path}",
    )

    downloaded = datetime.strptime(
        rows[0][0][len(prefix) :],
        "%Y/%m/%d %H:%M:%S",
    )

    require(
        all(len(row) == width for row in rows[2:]),
        f"Invalid width: {path}",
    )

    require(not any(rows[5]), f"Unexpected sixth row: {path}")
    require(rows[4][0] == "年月日", f"Invalid date header: {path}")

    require(
        all(not rows[i][0] for i in (2, 3, 5, 6)),
        f"Invalid header: {path}",
    )

    for station_index, (region, name) in enumerate(stations):
        for element_index, element in enumerate(ELEMENTS):
            i = 1 + 12 * station_index + 3 * element_index

            require(
                rows[2][i : i + 3] == [region] * 3,
                f"Invalid region: {path}",
            )

            require(
                rows[3][i : i + 3] == [name] * 3,
                f"Invalid station: {path}",
            )

            require(
                rows[4][i : i + 3] == [element] * 3,
                f"Invalid element: {path}",
            )

            require(
                rows[6][i : i + 3] == ["", "品質情報", "均質番号"],
                f"Invalid field triplet: {path}",
            )

    quality: Counter[str] = Counter()
    homogeneity: Counter[str] = Counter()

    findings: list[dict[str, object]] = []
    changes: list[dict[str, object]] = []

    previous: dict[tuple[str, str], int] = {}

    observations: list[DailyStationObservation] = []

    missing = 0
    violations = 0

    for offset, row in enumerate(rows[7:]):
        observed = datetime.strptime(row[0], "%Y/%m/%d").date()

        require(
            observed == start + timedelta(days=offset),
            f"Invalid date: {path}",
        )

        for station_index, (region, name) in enumerate(stations):
            values: list[float | None] = []
            measurements: list[DailyMeasurement] = []

            for element_index, element in enumerate(ELEMENTS):
                i = 1 + 12 * station_index + 3 * element_index

                value, code, segment = row[i : i + 3]

                require(
                    code in {"0", "1", "2", "4", "5", "8"},
                    f"Invalid quality: {path}",
                )

                require(
                    segment.isascii() and segment.isdigit(),
                    f"Invalid segment: {path}",
                )

                segment_id = int(segment)

                require(
                    segment_id > 0,
                    f"Invalid segment: {path}",
                )

                quality[code] += 1
                homogeneity[segment] += 1

                require(
                    bool(value) == (code in {"4", "5", "8"}),
                    f"Invalid value: {path}",
                )

                number = float(value) if value else None

                if number is not None:
                    require(
                        isfinite(number),
                        f"Non-finite value: {path}",
                    )
                else:
                    missing += 1

                values.append(number)
                measurements.append(
                    DailyMeasurement(
                        element=element,
                        raw_value=value,
                        value=number,
                        quality=code,
                        homogeneity=segment,
                        source_column=i + 1,
                    )
                )

                detail = {
                    "date": observed.isoformat(),
                    "station": name,
                    "element": element,
                }

                if code != "8":
                    findings.append(
                        {
                            **detail,
                            "value": value,
                            "quality": code,
                        }
                    )

                key = (name, element)

                if key in previous and previous[key] != segment_id:
                    changes.append(
                        {
                            **detail,
                            "from": previous[key],
                            "to": segment_id,
                        }
                    )

                previous[key] = segment_id

            mean, maximum, minimum, humidity = values

            if minimum is not None and maximum is not None:
                if minimum > maximum:
                    violations += 1
                elif mean is not None:
                    violations += int(not minimum <= mean <= maximum)

            if humidity is not None:
                violations += int(not 0 <= humidity <= 100)

            observations.append(
                DailyStationObservation(
                    observation_date=observed,
                    region=region,
                    station_name=name,
                    source_row=offset + 8,
                    measurements=tuple(measurements),
                )
            )

    report: dict[str, object] = {
        "resource": path.as_posix(),
        "sha256": fingerprint,
        "size_bytes": len(raw),
        "encoding": "cp932",
        "source_download_timestamp": downloaded.isoformat(),
        "start": start.isoformat(),
        "end": end.isoformat(),
        "days": days,
        "stations": len(stations),
        "station_days": days * len(stations),
        "measurement_slots": days * len(stations) * len(ELEMENTS),
        "quality": dict(quality),
        "homogeneity": dict(homogeneity),
        "missing_values": missing,
        "physical_violations": violations,
        "quality_findings": findings,
        "homogeneity_changes": changes,
    }
    return report, observations


def inspect(
    directory: str,
    start: date,
    end: date,
    stations: tuple[tuple[str, str], ...],
    expected_hash: str,
) -> dict[str, object]:
    """Inspect an original resource without retaining its observations."""
    report, _ = inspect_with_observations(
        directory,
        start,
        end,
        stations,
        expected_hash,
    )

    return report


def main() -> None:
    reports = [inspect(*pilot) for pilot in PILOTS]

    for report in reports:
        print(json.dumps(report, ensure_ascii=False, indent=2))

    report_path = ROOT / "pilot-observation-inspection-report.json"

    report_path.write_text(
        json.dumps(reports, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"Report: {report_path}")

    if any(report["physical_violations"] != 0 for report in reports):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
