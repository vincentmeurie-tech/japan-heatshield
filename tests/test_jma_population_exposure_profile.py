"""Verify daily comparison domains and immutable report publication."""

from pathlib import Path

import pytest
from scripts.research.jma_population_exposure_rules import summarize_population_support
from scripts.research.profile_jma_population_exposure import publish_report, summarize_days


def test_comparison_preserves_full_support_domain() -> None:
    weights = {"a": 9, "b": 1}
    full = summarize_population_support(
        weights, {"a": (30.0, 30.0, 30.0, 50.0), "b": (20.0, 20.0, 20.0, 60.0)}
    )
    partial = summarize_population_support(weights, {"b": (20.0, 20.0, 20.0, 60.0)})
    missing = summarize_population_support(weights, {})
    report = summarize_days([full, partial, missing])

    assert report["coverage"] == {
        "minimum": 0.0,
        "mean": pytest.approx(1.1 / 3),
        "full_support_days": 1,
        "zero_support_days": 1,
    }
    assert report["weighted_vs_unweighted"] == {
        field: {"count": 2, "mean_absolute_difference": 2.0, "maximum_absolute_difference": 4.0}
        for field in (
            "temperature_mean_c",
            "temperature_max_c",
            "temperature_min_c",
            "relative_humidity_pct",
        )
    }
    assert report["weighted_vs_unweighted_full_population_support"] == {
        field: {"count": 1, "mean_absolute_difference": 4.0, "maximum_absolute_difference": 4.0}
        for field in (
            "temperature_mean_c",
            "temperature_max_c",
            "temperature_min_c",
            "relative_humidity_pct",
        )
    }


def test_publication_is_immutable(tmp_path: Path) -> None:
    output = tmp_path / "report.json"
    assert publish_report(output, {"population": 10}) == output
    stamp = output.stat().st_mtime_ns
    original = output.read_bytes()
    assert publish_report(output, {"population": 10}) == output
    assert output.stat().st_mtime_ns == stamp

    with pytest.raises(ValueError, match="Existing population exposure report differs"):
        publish_report(output, {"population": 11})
    assert output.read_bytes() == original
