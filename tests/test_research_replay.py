"""Smoke tests exercise the standalone synthetic probes without source downloads."""

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("name", ["probe_grib", "probe_packing", "probe_joint_support"])
def test_synthetic_replay(name: str) -> None:
    result = subprocess.run(
        [sys.executable, "-m", f"scripts.research.replay.{name}", "--selftest"],
        cwd=ROOT,
        check=True,
        text=True,
        capture_output=True,
    )
    assert "PASS" in result.stdout
