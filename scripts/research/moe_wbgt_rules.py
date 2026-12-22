"""Research-only interpretation of the MOE historical WBGT API."""

import csv
import io
import re
from collections import Counter
from dataclasses import dataclass
from datetime import date, datetime, timedelta

from scripts.research.research_io import strict_json_loads

# MOE codes are not JIS prefecture codes. Only investigated scopes are admitted.
SCOPES = {
    14: (1, "01", "北海道", "石狩"),
    44: (3, "13", "関東", "東京"),
    9194: (11, "47", "沖縄", "沖縄"),
}
VALUE_FIELDS = ("wbgt_WO", "wbgt_Tw", "wbgt_Tg")
FIELDS = {
    "wbgt_no",
    "wbgt_date",
    "wbgt_class",
    "area_cd",
    "pref_cd",
    "wbgt_WI",
    *VALUE_FIELDS,
}
MASTER_FIELDS = (
    "地方",
    "振興局",
    "地点番号",
    "観測所名",
    "よみがな",
    "ローマ字表記",
    "所在地",
    "Latitude",
    "Latitude_3",
    "Longitude",
    "Longitude_4",
    "Start Year-Start Month-Start Day",
    "End Year-End Month-End Day",
    "Old Station Number",
    "実測開始日",
    "実測終了日",
    "特別警戒情報判定除外開始日",
    "特別警戒情報判定除外終了日",
)


@dataclass(frozen=True)
class Station:
    code: int
    region: str
    locality: str
    start: date
    end: date
    measured_start: date | None
    measured_end: date | None


@dataclass(frozen=True)
class Observation:
    station: int
    timestamp: datetime
    station_class: int
    area: int
    prefecture: int
    quality: int
    wbgt: int | None
    wet_bulb: int | None
    globe: int | None


def _end(value: str) -> date:
    return date.max if value == "9999-99-99" else date.fromisoformat(value)


def parse_station_master(raw: bytes) -> dict[int, Station]:
    reader = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
    if tuple(item.strip() for item in next(reader, [])) != MASTER_FIELDS:
        raise ValueError("Unexpected station master header")
    stations: dict[int, Station] = {}
    for line in reader:
        if len(line) != len(MASTER_FIELDS):
            raise ValueError("Unexpected station master row length")
        row = [value.strip() for value in line]
        if not re.fullmatch(r"[0-9]{5}", row[2]):
            raise ValueError("Invalid station code")
        code = int(row[2])
        start, end = date.fromisoformat(row[11]), _end(row[12])
        if bool(row[14]) != bool(row[15]):
            raise ValueError("Incomplete measured period")
        measured_start = date.fromisoformat(row[14]) if row[14] else None
        measured_end = _end(row[15]) if row[15] else None
        if start > end or (
            measured_start is not None
            and measured_end is not None
            and measured_start > measured_end
        ):
            raise ValueError("Reversed station period")
        if code in stations:
            raise ValueError("Duplicate station code")
        stations[code] = Station(code, row[0], row[1], start, end, measured_start, measured_end)
    if not stations:
        raise ValueError("Empty station master")
    return stations


def _integer(value: object, field: str) -> int:
    if not isinstance(value, int) or isinstance(value, bool):
        raise ValueError(f"Invalid integer: {field}")
    return value


def _tenths(value: object) -> int | None:
    if value is None:
        return None
    if not isinstance(value, str) or not re.fullmatch(r"-?[0-9]+\.[0-9]", value):
        raise ValueError("Expected decimal string at one decimal place or null")
    return int(value.replace(".", ""))


def parse_observation(row: object) -> Observation:
    if not isinstance(row, dict) or set(row) != FIELDS:
        raise ValueError("Unexpected observation fields")
    code = _integer(row["wbgt_no"], "wbgt_no")
    station_class = _integer(row["wbgt_class"], "wbgt_class")
    area = _integer(row["area_cd"], "area_cd")
    prefecture = _integer(row["pref_cd"], "pref_cd")
    quality = row["wbgt_WI"]
    timestamp = row["wbgt_date"]
    if not isinstance(timestamp, str) or not re.fullmatch(
        r"[0-9]{4}/[0-9]{2}/[0-9]{2} [0-9]{2}:00:00", timestamp
    ):
        raise ValueError("Invalid hourly observation timestamp")
    parsed = datetime.strptime(timestamp, "%Y/%m/%d %H:%M:%S")
    if not 0 <= code <= 99999 or station_class not in (0, 1):
        raise ValueError("Invalid station or class")
    if not isinstance(quality, str) or quality not in ("0.0", "1.0", "2.0", "3.0", "4.0"):
        raise ValueError("Unknown quality code")
    if prefecture not in SCOPES or SCOPES[prefecture][0] != area:
        raise ValueError("Unknown or inconsistent pilot geography")
    return Observation(
        code,
        parsed,
        station_class,
        area,
        prefecture,
        int(quality[0]),
        _tenths(row["wbgt_WO"]),
        _tenths(row["wbgt_Tw"]),
        _tenths(row["wbgt_Tg"]),
    )


def parse_response(raw: bytes) -> list[Observation]:
    payload = strict_json_loads(raw)
    if not isinstance(payload, dict) or set(payload) != {"status", "data", "count"}:
        raise ValueError("Unexpected response envelope")
    if payload["status"] != "success" or not isinstance(payload["data"], list):
        raise ValueError("Unsuccessful survey response")
    count = _integer(payload["count"], "count")
    if count != len(payload["data"]) or not 0 < count <= 25000:
        raise ValueError("Unexpected response count")
    return [parse_observation(row) for row in payload["data"]]


def summarize_survey(
    observations: list[Observation],
    stations: dict[int, Station],
    prefecture: int,
    start: datetime,
    end: datetime,
) -> dict[str, object]:
    if start > end or prefecture not in SCOPES or not observations:
        raise ValueError("Invalid survey scope")
    area, jis, region, locality = SCOPES[prefecture]
    keys: set[tuple[int, datetime, int]] = set()
    station_hours: set[tuple[int, datetime]] = set()
    codes: set[int] = set()
    quality: Counter[str] = Counter()
    classes: Counter[str] = Counter()
    joint: Counter[str] = Counter()
    outside: Counter[int] = Counter()
    class_conflicts: Counter[int] = Counter()
    missing: Counter[str] = Counter()
    values: list[int] = []
    numeric_quality_zero = 0
    for obs in observations:
        if not start <= obs.timestamp <= end or (obs.area, obs.prefecture) != (area, prefecture):
            raise ValueError("Observation outside requested survey")
        station = stations.get(obs.station)
        if station is None:
            raise ValueError("Unknown station")
        if (station.region, station.locality) != (region, locality):
            raise ValueError("Station master geography mismatch")
        key = (obs.station, obs.timestamp, obs.station_class)
        if key in keys:
            raise ValueError("Duplicate observation key")
        keys.add(key)
        station_hours.add((obs.station, obs.timestamp))
        codes.add(obs.station)
        quality[str(obs.quality)] += 1
        classes[str(obs.station_class)] += 1
        joint[f"{obs.station_class}:{obs.quality}"] += 1
        day = obs.timestamp.date()
        if not station.start <= day <= station.end:
            outside[obs.station] += 1
        measured = (
            station.measured_start is not None
            and station.measured_end is not None
            and station.measured_start <= day <= station.measured_end
        )
        if measured != bool(obs.station_class):
            class_conflicts[obs.station] += 1
        for field, value in zip(VALUE_FIELDS, (obs.wbgt, obs.wet_bulb, obs.globe), strict=True):
            if value is None:
                missing[field] += 1
        if obs.wbgt is not None:
            values.append(obs.wbgt)
            numeric_quality_zero += int(obs.quality == 0)
    hours = (end - start) // timedelta(hours=1) + 1
    return {
        "moe_prefecture_code": prefecture,
        "jis_prefecture_code": jis,
        "territorial_scope": "SUBPREFECTURE" if prefecture == 14 else "PREFECTURE",
        "record_count": len(observations),
        "station_codes": sorted(codes),
        "requested_hours": hours,
        "distinct_station_hours": len(station_hours),
        "missing_reported_station_hours": len(codes) * hours - len(station_hours),
        "excess_class_records": len(keys) - len(station_hours),
        "class_counts": dict(classes),
        "quality_counts": dict(quality),
        "class_quality_counts": dict(joint),
        "null_counts": {field: missing[field] for field in VALUE_FIELDS},
        "numeric_wbgt_quality_zero": numeric_quality_zero,
        "minimum_wbgt_tenths_c": min(values, default=None),
        "maximum_wbgt_tenths_c": max(values, default=None),
        "outside_master_period": dict(outside),
        "class_master_period_disagreements": dict(class_conflicts),
    }
