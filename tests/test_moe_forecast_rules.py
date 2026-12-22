"""Tests for the historical forecast pilot."""

import json
import unittest
from datetime import datetime, timedelta

from scripts.research.moe_forecast_rules import (
    candidate_valid_times,
    compare_responses,
    parse_forecast,
    parse_response,
    summarize,
)

ISSUE = datetime(2026, 8, 1, 6)


def record(**changes: object) -> dict[str, object]:
    row: dict[str, object] = {
        "wbgt_no": 44132,
        "reference_time": "2026/08/01 06:00:00",
        "forecast_time": "2026/08/01 09:00:00",
        "forecast_val": "250",
        "flag": 0,
    }
    row.update(changes)
    return row


class TestForecast(unittest.TestCase):
    def test_raw_value_preserved(self) -> None:
        row = parse_forecast(record())
        self.assertEqual(row.raw_value, 250)
        self.assertEqual(row.flag, 0)
        self.assertEqual(parse_forecast(record(forecast_val="-10")).raw_value, -10)
        self.assertIsNone(parse_forecast(record(forecast_val=None)).raw_value)

    def test_invalid_rows(self) -> None:
        for row in (
            record(wbgt_no=True),
            record(flag=False),
            record(forecast_val="25.0"),
            record(forecast_val="NaN"),
            record(forecast_time="2026/08/01 09:30:00"),
            record(forecast_time="2026/08/01 06:00:00"),
            record(forecast_time="2026/08/01 03:00:00"),
            record(extra=1),
        ):
            with self.subTest(row=row), self.assertRaises(ValueError):
                parse_forecast(row)

    def test_empty_success_is_not_error(self) -> None:
        self.assertEqual(parse_response(b'{"status":"success","data":[],"count":0}'), [])
        with self.assertRaises(ValueError):
            parse_response(b'{"status":"error","errMsg":"unavailable"}')
        with self.assertRaises(ValueError):
            parse_response(b'{"status":"success","data":[],"count":1}')

    def test_duplicate_envelope_keys_rejected(self) -> None:
        raw = b'{"status":"error","status":"success","data":[],"count":0}'
        with self.assertRaisesRegex(ValueError, "Duplicate JSON key"):
            parse_response(raw)

    def test_duplicate_record_keys_rejected(self) -> None:
        raw_row = json.dumps(record())[:-1] + ', "flag": 0}'
        raw = ('{"status":"success","data":[' + raw_row + '],"count":1}').encode()
        with self.assertRaisesRegex(ValueError, "Duplicate JSON key"):
            parse_response(raw)

    def test_nonempty_response(self) -> None:
        raw = json.dumps({"status": "success", "data": [record()], "count": 1})
        self.assertEqual(len(parse_response(raw.encode())), 1)

    def test_grid_depends_on_issue_hour(self) -> None:
        self.assertEqual(len(candidate_valid_times(ISSUE)), 22)
        other = ISSUE.replace(hour=23)
        grid = candidate_valid_times(other)
        self.assertEqual(len(grid), 17)
        self.assertEqual(min(grid), datetime(2026, 8, 2))
        self.assertEqual(max(grid), datetime(2026, 8, 4))
        self.assertEqual(len(candidate_valid_times(ISSUE.replace(hour=0))), 24)

    def test_support_not_assumed_from_count(self) -> None:
        row = parse_forecast(record())
        result = summarize([row], (44132,), ISSUE, ISSUE + timedelta(hours=1))
        self.assertEqual(result["requested_station_issue_pairs"], 2)
        self.assertEqual(result["returned_station_issue_pairs"], 1)
        self.assertEqual(result["candidate_missing_valid_slots_in_returned_issues"], 21)
        self.assertEqual(result["candidate_slots_in_absent_issues"], 22)
        self.assertEqual(
            result["missing_station_issue_pairs"],
            [{"station": 44132, "issue": "2026-08-01T07:00:00"}],
        )

    def test_duplicate_and_scope_mismatch(self) -> None:
        row = parse_forecast(record())
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            summarize([row, row], (44132,), ISSUE, ISSUE)
        with self.assertRaisesRegex(ValueError, "outside"):
            summarize([row], (91197,), ISSUE, ISSUE)

    def test_comparison_preserves_conflicts(self) -> None:
        row = parse_forecast(record())
        changed = parse_forecast(record(flag=1))
        self.assertEqual(
            compare_responses([row], [changed]),
            {"common": 1, "different_value_or_flag": 1, "left_only": 0, "right_only": 0},
        )
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            compare_responses([row, row], [changed])
