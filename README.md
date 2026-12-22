
# Japan HeatShield

日本の熱中症リスク予測

[![Python CI](https://github.com/vincentmeurie-tech/japan-heatshield/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/vincentmeurie-tech/japan-heatshield/actions/workflows/ci.yml)

## Why this project?

Human beings have a limited capacity to dissipate heat.
This capacity depends, among other factors, on air
temperature, humidity, physical activity, age and the
duration of exposure.

When temperatures remain high for several consecutive
days, particularly at night, the opportunity for
physiological recovery may become limited.

Japan faces this problem in a particular demographic
context: an ageing population distributed across
territories with markedly different climatic,
geographical and urban characteristics.

Between May and September 2025, the Japanese Fire and
Disaster Management Agency (FDMA) recorded 100,510 people
transported by emergency services for heat-related
conditions, compared with 97,578 during the same
period in 2024.

These figures describe emergency medical transports,
not the total number of heat-related illnesses.

Nor do they tell us, on their own, how many people
will require emergency assistance tomorrow, where
these transports will occur, or how uncertain such
an estimate might be.

These are the questions Japan HeatShield seeks to
investigate.

## The research problem

Emergency medical demand is not determined by
temperature alone.

Two prefectures experiencing similar meteorological
conditions may record substantially different numbers
of emergency transports. Population size, age structure,
urban characteristics, previous heat exposure and
differences in reporting or access to emergency services
may all contribute to this variation.

The question is whether these differences can be
described, and to what extent anticipated, using
publicly available Japanese data.

More precisely:

> To what extent can meteorological, demographic and
> territorial information improve the probabilistic
> prediction of heat-related emergency medical
> transport demand in Japan?

The initial unit of analysis is the prefecture.
Daily observations are preferred, provided that
the historical data support such a resolution.

Municipal-level analysis would offer greater geographical
detail, but developing a model at a resolution finer
than that of the available outcome data would require
additional assumptions that must first be justified.

## From observations to probabilities

The quantity of interest is a non-negative integer:
the number of people transported by emergency services
for heat-related conditions during a given period.

Let $Y_{g,t}$ denote this quantity for prefecture $g$
and period $t$.

A prediction issued at time $s$, for a horizon $h$,
seeks to estimate the conditional distribution:

$$
\mathbb{P}(Y_{g,s+h}=k \mid \mathcal{F}_s),
\qquad k \in \mathbb{N}_0
$$

where $\mathcal{F}_s$ represents the information
available at the time of issuance.

The distinction matters.

A model estimating 50 emergency transports with a
narrow predictive interval does not convey the same
information as a model estimating the same number
with substantial uncertainty.

For emergency resource planning, the distribution
of possible outcomes may be at least as informative
as the expected value itself.

The initial investigation will consider historical
reference models, Poisson regression and negative
binomial regression.

Population exposure, nonlinear meteorological
relationships, cumulative heat exposure and territorial
heterogeneity will be examined progressively.

More complex models will be considered if simpler
ones prove insufficient.

There is little scientific interest in adding
complexity unless it improves our understanding of
the phenomenon or our ability to predict it.

## Data

Japan HeatShield is intended to rely on Japanese
institutional data.

| Institution | Data of interest |
| --- | --- |
| [Fire and Disaster Management Agency](https://www.fdma.go.jp/) (消防庁) | Heat-related emergency medical transports |
| [Japan Meteorological Agency](https://www.jma.go.jp/) (気象庁) | Meteorological observations and forecasts |
| [e-Stat](https://www.e-stat.go.jp/) | Population and demographic statistics |
| [Ministry of the Environment](https://www.wbgt.env.go.jp/) (環境省) | Wet Bulb Globe Temperature and heat stress indicators |

The existence of a published statistic does not
necessarily imply that it can be used for historical
forecasting.

Its geographical resolution, reporting frequency,
publication delay, historical revisions and measurement
definitions determine what can legitimately be inferred
from it.

These properties will be investigated before the
corresponding datasets are integrated.

Data availability will determine the feasible scope
of the analysis, rather than the other way around.

## Scientific evaluation

A statistical model is of limited predictive interest
if it cannot outperform a simpler reference model.

Candidate models will therefore be evaluated against
historical and seasonal baselines using temporally
ordered, out-of-sample observations.

The evaluation will examine:

- Point prediction accuracy.
- Probabilistic scoring rules.
- Prediction interval coverage and width.
- Calibration of predictive distributions.
- Performance during extreme heat events.
- Differences in performance across prefectures.

Particular attention will be paid to the distinction
between retrospective estimation and operational
forecasting.

Explaining yesterday's emergency transport demand
using yesterday's observed temperature is not
equivalent to predicting tomorrow's demand using
information available today.

If historical meteorological forecasts cannot be
obtained, the corresponding limitation will be
reflected in the conclusions.

Results that fail to support the initial hypotheses
will be documented alongside those that do.

## Software architecture

The software architecture follows from the scientific
problem and the constraints under which it is studied.

The project must be executable on an ordinary
workstation, without requiring paid cloud
infrastructure or distributed computing.

The backend adopts a modular monolithic architecture
inspired by the ports and adapters approach.

Data acquisition, scientific processing, statistical
modelling, predictive inference and result presentation
are separated to allow their respective assumptions
and implementations to evolve independently.

```mermaid
flowchart TD
    S[Japanese institutional data]
    A[Acquisition and provenance]
    B[Normalisation and validation]
    C[Analytical datasets]
    D[Statistical modelling]
    E[Probabilistic inference]
    F[Scientific evaluation]
    G[Application and visualisation]

    S --> A
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    D --> E
    E --> F
    E --> G
    F --> G
```

The preferred initial technical environment consists
of Python, Parquet and DuckDB, with statistical
computations performed locally.

The physical implementation will be refined once
the actual source formats and data volumes are known.

## Reproducibility

A result whose origin cannot be reconstructed is
of limited scientific value.

Original source resources will be preserved alongside
their acquisition metadata and integrity checksums.

Derived datasets, fitted models and evaluation reports
will be associated with the relevant data versions,
transformation configurations and software revisions.

The objective is to make it possible to reconstruct
the sequence of operations that led from an
institutional source file to a statistical result.

Source-specific usage and redistribution conditions
will be documented. Acquired datasets and generated
scientific artifacts are excluded from Git by default.

## Technical and scientific documentation

| Document | Scope |
| --- | --- |
| [Project Charter](docs/project-charter.md) | Research objectives and scope |
| [System Requirements](docs/requirements.md) | Functional and non-functional requirements |
| [Mathematical Framework](docs/mathematical-framework.md) | Statistical formulation |
| [Functional Decomposition](docs/functional-decomposition.md) | Functional responsibilities and data flows |
| [Domain Model](docs/domain-model.md) | Domain concepts, UML and mathematical invariants |
| [Software Architecture](docs/architecture.md) | Architectural organisation and dependency rules |
| [Data Contracts](docs/data-contracts.md) | Canonical schemas, integrity and temporal constraints |
| [Scientific Validation Strategy](docs/validation-strategy.md) | Evaluation methodology and scoring rules |
| [Architecture Decision Records](docs/adr/README.md) | Rationale and consequences of architectural decisions |
| [Initial Design Review](docs/design-review.md) | Design consistency and unresolved feasibility questions |
| [Institutional Data Source Investigation](docs/data-sources/README.md) | Empirical assessment of institutional datasets |
| [FDMA Source Investigation](docs/data-sources/fdma.md) | Emergency transport data, historical schemas and validation findings |
| [FDMA Source Anomaly Register](docs/data-sources/fdma-source-anomalies.md) | Historical source irregularities and documented exceptions |
| [FDMA Data Quality Policy](docs/data-sources/fdma-data-quality-policy.md) | Reconstruction rules, provenance and analytical eligibility |
| [FDMA Historical Information Availability](docs/data-sources/fdma-information-availability.md) | Statistical revisions, publication granularity and historical information availability |

## Development status

The initial mathematical framework, system requirements,
software architecture and scientific evaluation
protocol have been defined.

The Python development environment and cross-platform
continuous integration pipeline are established.

The historical FDMA outcome audit has been completed.

The nineteen annual workbooks contain 120,262 admissible reported daily prefecture-level observations, representing approximately 1.16 million recorded emergency transports.

The period 2015-2026 provides twelve consecutive collection seasons with complete reported target coverage.

Historical anomalies have been investigated, and explicit policies have been established to distinguish reported information from deterministic reconstruction and unresolved missingness.

A comparison of four preliminary weekly publications with archived
observations establishes that 134 of the 188 prefecture-week counts
examined were subsequently revised.

The cumulative absolute revision represents 2.09% of the
preliminary transport volume.

The historical availability of recent daily prefecture-level
transport counts has not been established. These counts are
therefore excluded from the initial operational predictive inputs.

The next investigation concerns the availability, quality and
integration of historical meteorological observations.

Data integration, statistical estimation and predictive evaluation have not yet been completed.

| Phase | Scope | Status |
| --- | --- | --- |
| 0 | Environment setup | Complete |
| 1 | Requirements and system design | Complete |
| 2 | Data source investigation | In progress |
| 3 | Data engineering | Planned |
| 4 | Exploratory data analysis | Planned |
| 5 | Statistical modelling | Planned |
| 6 | Model evaluation | Planned |
| 7 | Backend development | Planned |
| 8 | Frontend development | Planned |
| 9 | Integration and DevOps | Planned |
| 10 | Research and software release | Planned |

## Development setup

Requirements:

- Python 3.13 or later
- Git

Clone the repository:

```bash
git clone https://github.com/vincentmeurie-tech/japan-heatshield.git
cd japan-heatshield
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Or on Linux:

```bash
source .venv/bin/activate
```

Install the project, development and research dependencies:

```bash
python -m pip install -e ".[dev,research]"
```

Run the automated quality checks:

```bash
python -m pip check
python -m pytest --cov --cov-report=term-missing
python -m ruff check .
python -m ruff format --check .
python -m mypy
python -m build
```

## References

- Fire and Disaster Management Agency (FDMA).
  Heat-related emergency transport statistics.
  May to September 2024 and 2025.
  https://www.fdma.go.jp/disaster/heatstroke/

- Gneiting, T. and Raftery, A. E. (2007).
  Strictly Proper Scoring Rules, Prediction, and
  Estimation.
  https://doi.org/10.1198/016214506000001437

- Czado, C., Gneiting, T. and Held, L. (2009).
  Predictive Model Assessment for Count Data.
  https://doi.org/10.1111/j.1541-0420.2009.01191.x

- Hyndman, R. J. and Athanasopoulos, G. (2021).
  Forecasting: Principles and Practice.
  https://otexts.com/fpp3/

## Author

Vincent Meurie-Ichai

## Disclaimer

Japan HeatShield is an independent research and
engineering project, without affiliation to any
Japanese government agency.

Its purpose is to investigate a public health problem
through statistical modelling and software engineering.

It is not a medical diagnostic tool, an official
warning system or a substitute for emergency
response procedures.

## License

The original source code is distributed under the
MIT License.

Third-party datasets remain subject to their
respective terms of use.
