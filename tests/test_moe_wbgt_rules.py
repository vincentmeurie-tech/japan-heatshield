"""Fail-closed parsing and descriptive support of MOE WBGT pilot observations."""

import csv
import io
import json
import tempfile
import unittest
from datetime import date, datetime, timedelta
from hashlib import sha256
from pathlib import Path

from scripts.research.moe_wbgt_rules import (
    MASTER_FIELDS,
    Station,
    parse_observation,
    parse_response,
    parse_station_master,
    summarize_survey,
)
from scripts.research.profile_moe_wbgt import publish_report, read_source

START = datetime(2020, 8, 1)


def row(**changes: object) -> dict[str, object]:
    record: dict[str, object] = {
        "wbgt_no": 44046,
        "wbgt_date": "2020/08/01 00:00:00",
        "wbgt_class": 0,
        "area_cd": 3,
        "pref_cd": 44,
        "wbgt_WI": "0.0",
        "wbgt_WO": "22.5",
        "wbgt_Tw": "22.0",
        "wbgt_Tg": "23.7",
    }
    record.update(changes)
    return record


def station() -> Station:
    return Station(44046, "関東", "東京", date(2021, 1, 1), date.max, None, None)


class TestWbgt(unittest.TestCase):
    def test_quality_zero_numeric_and_null(self) -> None:
        numeric = parse_observation(row())
        missing = parse_observation(row(wbgt_WO=None, wbgt_Tw=None, wbgt_Tg=None))
        self.assertEqual(numeric.wbgt, 225)
        self.assertEqual(numeric.quality, 0)
        self.assertIsNone(missing.wbgt)
        self.assertEqual(parse_observation(row(wbgt_WO="-0.1")).wbgt, -1)

    def test_invalid_records(self) -> None:
        for record in (
            row(wbgt_WI="5.0"),
            row(wbgt_class=True),
            row(wbgt_WO="NaN"),
            row(wbgt_date="2020/08/01 00:30:00"),
            row(pref_cd=13),
            row(area_cd=1),
            row(extra=1),
        ):
            with self.subTest(record=record), self.assertRaises(ValueError):
                parse_observation(record)

    def test_response_count_and_error(self) -> None:
        for payload in (
            {"status": "error", "data": [], "count": 0},
            {"status": "success", "data": [row()], "count": 2},
            {"status": "success", "data": [], "count": 0},
        ):
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                parse_response(json.dumps(payload).encode())
        payload = {"status": "success", "data": [row()], "count": 1}
        self.assertEqual(len(parse_response(json.dumps(payload).encode())), 1)

    def test_duplicate_envelope_keys_rejected(self) -> None:
        raw = (
            '{"status":"error","status":"success","data":[' + json.dumps(row()) + '],"count":1}'
        ).encode()
        with self.assertRaisesRegex(ValueError, "Duplicate JSON key"):
            parse_response(raw)

    def test_duplicate_record_keys_rejected(self) -> None:
        raw_row = json.dumps(row())[:-1] + ', "wbgt_WI": "0.0"}'
        raw = ('{"status":"success","data":[' + raw_row + '],"count":1}').encode()
        with self.assertRaisesRegex(ValueError, "Duplicate JSON key"):
            parse_response(raw)

    def test_master_open_end_and_measured_period(self) -> None:
        stream = io.StringIO()
        writer = csv.writer(stream)
        writer.writerow(MASTER_FIELDS)
        writer.writerow(
            [
                "関東",
                "東京",
                "44046",
                "",
                "",
                "",
                "",
                "35",
                "1",
                "139",
                "1",
                "2012-01-01",
                "9999-99-99",
                "44046",
                "2010-05-01",
                "2011-01-01",
                "",
                "",
            ]
        )
        result = parse_station_master(stream.getvalue().encode("utf-8-sig"))
        self.assertEqual(result[44046].end, date.max)
        self.assertEqual(result[44046].measured_start, date(2010, 5, 1))
        with self.assertRaises(ValueError):
            parse_station_master(b"wrong,header")

    def test_scope_and_support(self) -> None:
        a = parse_observation(row())
        b = parse_observation(row(wbgt_class=1, wbgt_WI="3.0", wbgt_WO=None))
        result = summarize_survey([a, b], {44046: station()}, 44, START, START + timedelta(hours=1))
        self.assertEqual(result["distinct_station_hours"], 1)
        self.assertEqual(result["missing_reported_station_hours"], 1)
        self.assertEqual(result["excess_class_records"], 1)
        self.assertEqual(result["outside_master_period"], {44046: 2})
        self.assertEqual(result["class_master_period_disagreements"], {44046: 1})
        self.assertEqual(result["numeric_wbgt_quality_zero"], 1)
        self.assertEqual(result["class_quality_counts"], {"0:0": 1, "1:3": 1})

    def test_duplicate_and_unknown_station(self) -> None:
        a = parse_observation(row())
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            summarize_survey([a, a], {44046: station()}, 44, START, START)
        with self.assertRaisesRegex(ValueError, "Unknown station"):
            summarize_survey([a], {}, 44, START, START)

    def test_scope_mismatch(self) -> None:
        a = parse_observation(row())
        with self.assertRaisesRegex(ValueError, "outside"):
            summarize_survey([a], {44046: station()}, 14, START, START)
        with self.assertRaisesRegex(ValueError, "outside"):
            end = START - timedelta(hours=1)
            summarize_survey([a], {44046: station()}, 44, end, end)

    def test_source_fingerprint(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            raw = b"sample"
            digest = sha256(raw).hexdigest()
            path = root / "sample.json"
            path.write_bytes(raw)
            metadata = {
                "sha256": digest,
                "size_bytes": len(raw),
                "http_status": 200,
                "requested_url": "https://www.wbgt.env.go.jp/api/v1/getSurveyData",
                "effective_url": "https://www.wbgt.env.go.jp/api/v1/getSurveyData",
                "retrieval_started_at_utc": "2026-12-22T00:00:00Z",
                "retrieval_completed_at_utc": "2026-12-22T00:00:01Z",
            }
            sidecar = json.dumps(metadata).encode()
            Path(str(path) + ".metadata.json").write_bytes(sidecar)
            pins = (digest, sha256(sidecar).hexdigest())
            data, provenance = read_source(root, path.name, pins)
            self.assertEqual(data, raw)
            self.assertTrue(provenance["original_pilot_metadata_match"])
            # A syntactically valid sidecar with changed retrieval evidence is not
            # the pinned acquisition, even though its payload fingerprint matches.
            changed = dict(metadata, retrieval_completed_at_utc="2026-12-22T00:00:02Z")
            Path(str(path) + ".metadata.json").write_bytes(json.dumps(changed).encode())
            with self.assertRaisesRegex(ValueError, "metadata fingerprint"):
                read_source(root, path.name, pins)
            Path(str(path) + ".metadata.json").write_bytes(sidecar)
            path.write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "fingerprint"):
                read_source(root, path.name, pins)

    def test_pinned_malformed_metadata_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "sample.json"
            content = b"sample"
            path.write_bytes(content)
            digest = sha256(content).hexdigest()
            metadata = {
                "sha256": digest,
                "size_bytes": len(content),
                "http_status": 200,
                "requested_url": "https://www.wbgt.env.go.jp/api/v1/getSurveyData",
                "effective_url": "https://www.wbgt.env.go.jp/api/v1/getSurveyData",
                "retrieval_started_at_utc": "2026-12-22T00:00:00Z",
                "retrieval_completed_at_utc": "2026-12-22T00:00:01Z",
            }
            prefix = json.dumps(metadata)[:-1]
            for suffix in (
                ', "http_status": 200}',
                ', "extra": NaN}',
                ', "extra": Infinity}',
                ', "extra": -Infinity}',
                ', "extra": 1e309}',
            ):
                with self.subTest(suffix=suffix), self.assertRaises(ValueError):
                    raw = (prefix + suffix).encode()
                    Path(str(path) + ".metadata.json").write_bytes(raw)
                    read_source(root, path.name, (digest, sha256(raw).hexdigest()))

    def test_nonfinite_report_not_published(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "report.json"
            with self.assertRaises(ValueError):
                publish_report(output, {"count": float("nan")})
            self.assertFalse(output.exists())
            publish_report(output, {"count": 1})
            before = output.read_bytes()
            with self.assertRaises(ValueError):
                publish_report(output, {"count": float("inf")})
            self.assertEqual(output.read_bytes(), before)

    def test_immutable_publication(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "report.json"
            publish_report(output, {"count": 1})
            stamp = output.stat().st_mtime_ns
            publish_report(output, {"count": 1})
            self.assertEqual(output.stat().st_mtime_ns, stamp)
            with self.assertRaises(ValueError):
                publish_report(output, {"count": 2})
