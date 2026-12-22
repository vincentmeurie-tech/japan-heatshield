"""Regression tests for deterministic, standards-compliant reports."""

import unittest

from scripts.research.research_io import json_bytes


class TestResearchIO(unittest.TestCase):
    def test_nonfinite_values_rejected(self) -> None:
        for value in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=value), self.assertRaises(ValueError):
                json_bytes({"nested": [value]})

    def test_finite_report_bytes_unchanged(self) -> None:
        self.assertEqual(
            json_bytes({"z": None, "a": [1, 2.5]}),
            b'{\n  "a": [\n    1,\n    2.5\n  ],\n  "z": null\n}\n',
        )
