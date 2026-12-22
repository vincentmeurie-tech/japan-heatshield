
# Japan HeatShield

日本の熱中症リスク予測

[![Python CI](https://github.com/vincentmeurie-tech/japan-heatshield/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/vincentmeurie-tech/japan-heatshield/actions/workflows/ci.yml)

## Why study emergency transports associated with heat?

Between May and September 2025, the Japanese Fire and Disaster Management
Agency (FDMA) recorded 100,510 people transported by emergency services for
heat-related conditions. The corresponding figure in 2024 was 97,578, an
increase of approximately 3%.

These figures measure emergency transports, not the incidence of all
heat-related illness. They also tell us rather little about how demand
varies from one day to the next within a prefecture. Yet this variability,
and the uncertainty surrounding it, matter when considering emergency
service capacity.

Temperature alone is unlikely to explain the observed differences.
Population size and age structure, humidity, previous heat exposure,
geography and reporting practices are among the factors that may contribute.
Their respective predictive value is an empirical question.

Japan HeatShield is an independent investigation of that question using
Japanese institutional data. It does not currently provide forecasts.

## Research question and statistical scope

To what extent can weather, demographic and territorial information improve
the estimation and, where historical information permits it, the prediction
of heat-related emergency medical transport demand in Japan?

The observed outcome is the number of people transported in prefecture $g$
during day $t$, denoted by $Y_{g,t}$. Although local authorities might
benefit from finer geographical information, the audited outcome does not
establish municipal-level resolution.

Two experiments must be distinguished. A retrospective conditional model
estimates a distribution of the form

$$
\mathbb{P}(Y_{g,t}=k\mid X_{g,t},Z_{g,t}),
\qquad k\in\mathbb{N}_0,
$$

where $X_{g,t}$ denotes realised weather indicators and $Z_{g,t}$ denotes
the retrospective demographic and other contextual information selected
under the analytical protocol. This experiment assesses conditional
associations and out-of-sample predictive performance given those inputs.
It does not establish an advance forecasting capability.

An operational forecast for target day $t$ issued at an earlier time $s$
instead seeks

$$
\mathbb{P}(Y_{g,t}=k\mid\mathcal{F}_s),
\qquad k\in\mathbb{N}_0,
$$

where $\mathcal{F}_s$ contains only information available at issuance.
Realised target-day weather cannot be substituted for an archived forecast
that was available at $s$. The same restriction applies to revised counts
and demographic versions.

The first experiment is the candidate next step. The second requires
evidence of historical information availability that has not yet been
established.

## What the data investigation found

The investigation has covered five institutional sources.

| Source | Evidence examined |
| --- | --- |
| [FDMA](docs/data-sources/fdma.md) (消防庁) | Historical prefecture-day emergency transport totals and reporting definitions |
| [JMA](docs/data-sources/jma.md) (気象庁) | Observations, station history, quality and geographical coverage |
| [Statistics Bureau / e-Stat](docs/data-sources/estat.md) | Prefectural population, age composition, census mesh data and statistical vintages |
| [MLIT](docs/data-sources/estat.md) (国土交通省) | Administrative boundaries used in the Tokyo territorial pilot |
| [MOE](docs/data-sources/moe.md) (環境省) | Historical Wet Bulb Globe Temperature (WBGT) observations and archived forecasts |

The [joint-support investigation](docs/data-sources/joint-support.md) quantifies
the intersection of the outcome and weather observation domains rather
than relying on the coverage rate of either source separately.

| Empirical quantity | Observed value |
| --- | ---: |
| FDMA collection seasons investigated, 2008-2026 | 19 |
| Expected prefecture-day keys in those seasons | 122,153 |
| Admissible reported outcome keys | 120,262 |
| People transported on those keys | 1,159,778 |
| Common outcome and weather keys, primary quality policy | 120,170 |
| Common outcome and weather keys, sensitivity policy | 120,240 |
| Common primary keys in candidate 2015-2025 domain | 77,591 / 77,644 |

The primary policy retains approximately 98.38% of the expected collection
domain. The remaining keys cannot simply be assigned zero demand. Nor does
this high coverage establish that the excluded observations are independent
of weather or emergency demand.

The eleven seasons from 2015 to 2025 provide a candidate retrospective
domain with both common outcome-weather support and same-reference-year
population statistics. The population reference date follows the summer
season; a denominator policy must therefore be specified. The 2020
collection season also differs in length from most recent seasons. None
of these counts represents an accepted analytical dataset or an
independent sample of observations.

Weather support is based on eligible stations, not on a validated measure
of population exposure. The Tokyo pilot demonstrates the difference:
on dates with full assigned-population support, the difference between
population-weighted and equal-weight daily maximum temperature indicators
reached 8.90 °C. This result is specific to the pilot.

Historical versions matter as well. In a separate FDMA comparison, 134 of
188 preliminary prefecture-week counts were subsequently revised. The
cumulative absolute revision equalled 2.09% of the preliminary volume.
Earlier demographic publication dates have been identified, but exact
historically available versions have not been established.

The [MOE forecast archive pilot](docs/data-sources/moe-forecast.md) and
the [JMA numerical forecast investigation](docs/data-sources/jma-forecast.md)
show that sampled archive responses can be retrieved and a public MSM
GRIB2 example can be decoded locally. They do not establish the
recoverability of the exact forecast versions available at past issuance
times.

## Scientific evaluation

The planned retrospective experiment will compare simple historical
and seasonal references with conditional count models, initially including
Poisson and negative binomial regression. The data must first be assembled
under explicit quality, demographic and spatial aggregation policies.

Training, validation and final evaluation periods will be defined
chronologically before model selection. Because successive days and
neighbouring prefectures may be dependent, the number of prefecture-day
keys is not a measure of the number of independent observations.

Evaluation will use point prediction errors, proper probabilistic scoring
rules, calibration, interval coverage and width, and diagnostics during
high-demand periods and across prefectures. Model complexity will be
justified by comparison with simpler alternatives, not assumed to be
beneficial.

No model has yet been fitted or evaluated. The retrospective experiment
cannot establish causal effects or operational forecast skill.

## Software architecture

The project is designed to run on an ordinary workstation without paid
cloud infrastructure. The proposed modular monolith separates acquisition,
data processing, statistical modelling, inference and presentation.
Python, Parquet and DuckDB are the initial technical choices; the latter
two are design decisions rather than an implemented storage pipeline.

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

This is the intended architecture. At present, the implemented research
utilities establish properties of institutional source data and preserve
the evidence used to inform the design. They are separate from the
future production components.

## Reproducibility and current status

Source files and their acquisition metadata are preserved locally with
SHA-256 fingerprints. Raw resources and generated research artifacts remain
outside Git. Their availability and permitted use cannot be inferred
from the software's MIT licence.

The investigative scripts, including the historical replay probes, are
version-controlled. Replaying a preserved snapshot is distinct from
downloading the resource again, since its provider may have revised it.
The [replay instructions](scripts/research/replay/README.md) document the
required inputs and environments.

The Phase 2 investigation supports proceeding conditionally to retrospective
dataset construction. The local review-remediation run passed 584 tests
and 26 subtests, strict Mypy checks over 81 source files, Ruff and formatting
checks. All 390 local raw and artifact fingerprints were preserved during
the final FDMA replay. The 52% measured test coverage includes historical
research scripts, and is not a measure of scientific validity or of
production readiness.

| Phase | Scope | Status |
| --- | --- | --- |
| 0 | Environment setup | Complete |
| 1 | Requirements and system design | Complete |
| 2 | Data source investigation | Investigation complete; conditional feasibility |
| 3 | Data engineering | Planned; subject to dataset acceptance gates |
| 4 | Exploratory data analysis | Planned |
| 5 | Statistical modelling | Planned |
| 6 | Model evaluation | Planned |
| 7-10 | Application, integration and release | Planned |

The [Phase 2 feasibility decision](docs/phase2-feasibility.md) records
the remaining requirements for retrospective and operational experiments.
No independently verified operational readiness, medical usefulness
or predictive performance is claimed.

## Documentation

| Document | Scope |
| --- | --- |
| [Phase 2 feasibility decision](docs/phase2-feasibility.md) | Findings, evidence and restrictions on further development |
| [Source investigation index](docs/data-sources/README.md) | Institutional source documentation and research tools |
| [Source usage and publication boundaries](docs/data-sources/source-usage.md) | Conditions to examine before expanded use or redistribution |
| [Project charter](docs/project-charter.md) | Research objectives and scope |
| [System requirements](docs/requirements.md) | Functional and non-functional requirements |
| [Mathematical framework](docs/mathematical-framework.md) | Statistical formulation |
| [Scientific validation strategy](docs/validation-strategy.md) | Evaluation methodology |
| [Functional decomposition](docs/functional-decomposition.md) | Responsibilities and data flows |
| [Domain model](docs/domain-model.md) | Domain concepts and invariants |
| [Software architecture](docs/architecture.md) | Architecture and dependency rules |
| [Data contracts](docs/data-contracts.md) | Canonical schemas, integrity and temporal constraints |
| [Architecture decision records](docs/adr/README.md) | Architectural decisions and consequences |
| [Design review](docs/design-review.md) | Design consistency and empirical follow-up |
| [Contributing](CONTRIBUTING.md) | Development workflow, quality checks and type-checking exclusions |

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
