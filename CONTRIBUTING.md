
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

    python -m pytest
    python -m ruff check .
    python -m ruff format --check .
    python -m mypy

## Data integrity

Never commit credentials, private information or datasets
whose redistribution rights have not been established.

Document data sources, transformations, assumptions and
known limitations.

Do not present experimental predictions as official
medical or public safety guidance.
