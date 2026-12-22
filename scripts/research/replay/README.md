# Historical research replay

These probes support the Phase 2 findings. They preserve the original
sample-specific algorithms, rather than define general-purpose production
parsers or an operational forecasting pipeline.

The original institutional responses, their sidecars and generated
reports are not included. Replay requires the preserved inputs at the
paths recorded in the source investigation documents. The numerical
findings cannot be reproduced from hashes alone.

Run commands from the repository root with the research environment
installed (`python -m pip install -e ".[dev,research]"`).

## Synthetic checks (no data or network)

```powershell
python -m pytest tests/test_research_replay.py -q
```

## Empirical replay (requires preserved local resources)

```powershell
python -m scripts.research.replay.probe_joint_support
python -m scripts.research.replay.profile_resources
```

The joint-support probe reads the nineteen FDMA workbooks, the pinned
population report and verified meteorological intermediate data. It
rejects an existing conflicting output and can reproduce its original
report byte for byte. The footprint probe verifies the joint-support
report and measures the *current* local environment. Its totals and
timings are not fixed historical benchmarks.

For the public MSM sample, the standard-library packing probe can be run
independently:

```powershell
python -m scripts.research.replay.probe_packing
```

The ecCodes probe additionally requires the original decoder versions
(Python 3.13.17, ecCodes Python and library 2.51.0, NumPy 2.5.5).
The original Windows wrapper creates a temporary isolated environment
and may retrieve the pinned wheels if not cached:

```powershell
& .\scripts\research\replay\run-probe.ps1
```

These decoder dependencies are not production or standard CI
requirements. Both GRIB probes write their results to standard output;
the original reports must not be overwritten. For comparison with the
original run, compare the parsed report data rather than text encoding
or line endings.

The historical wrappers `run-joint-support.ps1`,
`run-packing-probe.ps1` and `run-final-audit.ps1` require a clean
working tree and use the Windows development environment. The audit
records a new local transcript, rather than reproducing the original
timings or disk footprint. The two acquisition wrappers are retained
for reference; they can make HTTP requests and must not be invoked to
replace the pinned historical snapshots.

See the [joint-support investigation](../../../docs/data-sources/joint-support.md),
[JMA sample investigation](../../../docs/data-sources/jma-forecast.md)
and [feasibility decision](../../../docs/phase2-feasibility.md) for
the original reference hashes and interpretation limits.
