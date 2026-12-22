"""Research rules for the MOE forecast archive, without point-in-time assertions."""

import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, time, timedelta

from scripts.research.research_io import strict_json_loads

FIELDS = {"wbgt_no", "reference_time", "forecast_time", "forecast_val", "flag"}
HOUR = timedelta(hours=1)
STEP = timedelta(hours=3)


@dataclass(frozen=True)
class Forecast:
    station: int
    issue: datetime
    valid: datetime
    raw_value: int | None
    flag: int

    @property
    def key(self) -> tuple[int, datetime, datetime]:
        return self.station, self.issue, self.valid


def _hour(value: object) -> datetime:
    if not isinstance(value, str) or not re.fullmatch(
        r"[0-9]{4}/[0-9]{2}/[0-9]{2} [0-9]{2}:00:00", value
    ):
        raise ValueError("Invalid source hour")
    return datetime.strptime(value, "%Y/%m/%d %H:%M:%S")


def _int(value: object) -> int:
    if not isinstance(value, int) or isinstance(value, bool):
        raise ValueError("Expected integer")
    return value


def parse_forecast(row: object) -> Forecast:
    if not isinstance(row, dict) or set(row) != FIELDS:
        raise ValueError("Unexpected forecast fields")
    station = _int(row["wbgt_no"])
    flag = _int(row["flag"])
    issue = _hour(row["reference_time"])
    valid = _hour(row["forecast_time"])
    value = row["forecast_val"]
    if not 0 <= station <= 99999 or valid <= issue:
        raise ValueError("Invalid station or nonpositive lead")
    if value is not None and (not isinstance(value, str) or not re.fullmatch(r"-?[0-9]+", value)):
        raise ValueError("Expected raw integer string or null")
    return Forecast(station, issue, valid, None if value is None else int(value), flag)


def parse_response(raw: bytes) -> list[Forecast]:
    response = strict_json_loads(raw)
    if not isinstance(response, dict) or set(response) != {"status", "data", "count"}:
        raise ValueError("Unexpected forecast response")
    if response["status"] != "success" or not isinstance(response["data"], list):
        raise ValueError("Unsuccessful forecast response")
    count = _int(response["count"])
    if count != len(response["data"]) or not 0 <= count <= 25000:
        raise ValueError("Unexpected forecast count")
    return [parse_forecast(row) for row in response["data"]]


def candidate_valid_times(issue: datetime) -> set[datetime]:
    """Empirical pilot grid, not a universal or operational availability contract."""
    first = issue + timedelta(hours=3 - issue.hour % 3)
    last = datetime.combine(issue.date() + timedelta(days=3), time())
    return {first + i * STEP for i in range((last - first) // STEP + 1)}


def summarize(
    rows: list[Forecast], stations: tuple[int, ...], start: datetime, end: datetime
) -> dict[str, object]:
    if start > end or not stations or len(set(stations)) != len(stations):
        raise ValueError("Invalid forecast scope")
    expected = {
        (station, start + i * HOUR)
        for station in stations
        for i in range((end - start) // HOUR + 1)
    }
    groups: dict[tuple[int, datetime], set[datetime]] = defaultdict(set)
    keys: set[tuple[int, datetime, datetime]] = set()
    for row in rows:
        group = (row.station, row.issue)
        if group not in expected:
            raise ValueError("Forecast outside requested station or issue scope")
        if row.key in keys:
            raise ValueError("Duplicate station-issue-valid key")
        keys.add(row.key)
        groups[group].add(row.valid)
    missing = expected - groups.keys()
    candidate_missing_present = sum(
        len(candidate_valid_times(issue) - valid) for (_, issue), valid in groups.items()
    )
    candidate_extra_present = sum(
        len(valid - candidate_valid_times(issue)) for (_, issue), valid in groups.items()
    )
    values = [row.raw_value for row in rows if row.raw_value is not None]
    leads = [(row.valid - row.issue) // HOUR for row in rows]
    return {
        "record_count": len(rows),
        "station_codes": sorted({row.station for row in rows}),
        "requested_station_issue_pairs": len(expected),
        "returned_station_issue_pairs": len(groups),
        "missing_station_issue_pairs": [
            {"station": station, "issue": issue.isoformat()} for station, issue in sorted(missing)
        ],
        "candidate_missing_valid_slots_in_returned_issues": candidate_missing_present,
        "candidate_extra_valid_slots_in_returned_issues": candidate_extra_present,
        "candidate_slots_in_absent_issues": sum(
            len(candidate_valid_times(issue)) for _, issue in missing
        ),
        "lead_hours": sorted(set(leads)),
        "raw_minimum": min(values, default=None),
        "raw_maximum": max(values, default=None),
        "raw_not_multiple_of_ten_count": sum(value % 10 != 0 for value in values),
        "null_value_count": len(rows) - len(values),
        "flag_counts": dict(Counter(str(row.flag) for row in rows)),
    }


def compare_responses(a: list[Forecast], b: list[Forecast]) -> dict[str, int]:
    left = {row.key: (row.raw_value, row.flag) for row in a}
    right = {row.key: (row.raw_value, row.flag) for row in b}
    if len(left) != len(a) or len(right) != len(b):
        raise ValueError("Duplicate forecast keys in comparison")
    common = left.keys() & right.keys()
    return {
        "common": len(common),
        "different_value_or_flag": sum(left[k] != right[k] for k in common),
        "left_only": len(left.keys() - right.keys()),
        "right_only": len(right.keys() - left.keys()),
    }
