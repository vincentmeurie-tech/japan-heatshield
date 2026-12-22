
# Contributing to Japan HeatShield

## Development principles

- Scientific integrity
- Reproducibility
- Test-driven development
- Explicit data provenance
- Maintainability
- Responsible communication of predictive uncertainty

## Branch naming

- feat/feature-name
- fix/bug-description
- docs/documentation-topic
- refactor/component-name
- chore/maintenance-task

## Commit conventions

Follow the Conventional Commits specification.

Examples:

    feat(ingestion): add FDMA data parser
    test(ingestion): cover malformed input files
    fix(weather): handle missing observations
    docs: document demographic data sources

## Development workflow

1. Define the problem and acceptance criteria.
2. Create a dedicated branch.
3. Write tests before implementing new behaviour.
4. Implement the smallest working solution.
5. Refactor while preserving behaviour.
6. Run all quality checks.
7. Open a pull request.

## Quality checks

    python -m pip install -e ".[dev,research]"
    python -m pip check
    python -m pytest --cov --cov-report=term-missing
    python -m ruff check .
    python -m ruff format --check .
    python -m mypy

Coverage includes the package and research scripts, with branch measurement enabled.
It measures execution by the instrumented test processes, not the completeness of
scientific validation. No minimum coverage threshold has been established.

Strict static type checking covers the package, tests and research scripts, except
the historical replay directory and the two early FDMA exploratory scripts
(`profile_fdma_schemas.py` and `investigate_fdma_anomalies.py`). These exclusions do
not remove the scripts from linting, formatting or the coverage inventory. The
replay probes are research evidence, not production components.

The Windows Python 3.13 environment used for the Phase 2 review is recorded in
`constraints/research-windows-py313.txt`. To request those package versions on a
compatible machine, use:

    python -m pip install -c constraints/research-windows-py313.txt -e ".[dev,research]"

This records installed distributions, not a hash-locked or cross-platform
environment. The ordinary CI installation remains independent of this snapshot.
The isolated GRIB replay has its own decoder dependencies.

## Data integrity

Never commit credentials, private information or datasets
whose redistribution rights have not been established.

Document data sources, transformations, assumptions and
known limitations.

Do not present experimental predictions as official
medical or public safety guidance.
