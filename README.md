
# Japan HeatShield

日本の熱中症リスク予測

An open-source research and engineering project exploring
probabilistic forecasting of heat-related emergency medical
demand in Japan.

## Motivation

Extreme heat and demographic ageing pose significant
challenges to public health and emergency medical services
in Japan.

Japan HeatShield investigates how publicly available Japanese
weather, demographic and emergency transport data can support
heat-related risk assessment and resource planning.

## Research question

Can publicly available weather and demographic data help
Japanese local authorities anticipate heat-related emergency
medical demand?

## Objectives

- Build reproducible data pipelines using Japanese public data.
- Investigate territorial differences in heat vulnerability.
- Develop interpretable statistical forecasting models.
- Quantify predictive uncertainty.
- Provide accessible visualisations of heat-related risks.
- Explore potential applications in public health planning.

## Candidate data sources

| Institution | Data |
| --- | --- |
| FDMA | Heat-related emergency medical transports |
| JMA | Meteorological observations |
| e-Stat | Population and demographic statistics |
| Ministry of the Environment | Heat stress indicators (WBGT) |

Data availability, historical coverage and licensing conditions
will be documented during the data investigation phase.

## Development status

Early development. No operational forecasting model is
currently available.

## Development setup

Requirements:

- Python 3.13 or later
- Git

Create a virtual environment:

    python -m venv .venv

Activate it, then install the project and development tools:

    python -m pip install -e ".[dev]"

Run the quality checks:

    python -m pytest
    python -m ruff check .
    python -m ruff format --check .
    python -m mypy

## Disclaimer

Japan HeatShield is an independent experimental research
project. It is not affiliated with any Japanese government
agency and must not replace official heatstroke alerts,
medical guidance or emergency response procedures.

## License

The source code is licensed under the MIT License.
Third-party datasets remain subject to their respective
terms of use.
