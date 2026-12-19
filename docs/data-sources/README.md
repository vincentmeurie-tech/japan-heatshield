# Institutional Data Source Investigation

## 1. From a research question to an observable phenomenon

A statistical model can only describe relationships between quantities for which observations, or defensible estimates, are available.

Japan HeatShield seeks to investigate the relationship between heat exposure, population characteristics and emergency medical demand in Japan. The existence of these phenomena does not establish that they have been measured at compatible geographical and temporal resolutions.

Meteorological observations may describe a station rather than a prefecture. Population statistics may describe an annual reference date rather than a daily population. Emergency transport counts may become available several days after the events they describe.

Combining these quantities requires more than establishing that they can be downloaded.

Their definitions, observation domains and information availability must first be understood.

The purpose of this investigation is to establish that foundation before constructing the analytical datasets.

## 2. Candidate institutional sources

| Institution | Statistical contribution | Investigation |
|---|---|---|
| Fire and Disaster Management Agency (FDMA) | Heat-related emergency transport counts | In progress |
| Japan Meteorological Agency (JMA) | Meteorological observations | Pending |
| Statistics Bureau of Japan / e-Stat | Population and demographic characteristics | Pending |
| Ministry of the Environment (MOE) | Wet Bulb Globe Temperature observations | Pending |
| Meteorological forecast archives | Historically available forecast information | Pending |

The FDMA investigation takes precedence because it concerns the quantity the project seeks to explain and predict.

If emergency medical demand cannot be observed at the proposed resolution, there is little reason to develop a meteorological integration pipeline on the assumption that it can.

The other sources will be investigated once the outcome's usable observation domain has been established.

## 3. What has been established?

Nineteen annual FDMA workbooks, covering the collection seasons from 2008 to 2026, have been acquired.

Their 85 monthly worksheets have been classified into three physical schema families. One source-specific exception was required to account for unnamed numerical cells in the August 2008 worksheet.

The fields identifying the geographical territory, observation date and total transport count are common to the identified schema families.

Exhaustive observation-level validation has been completed for 2024 and 2025. These two seasons contain 14,382 distinct daily prefecture-level observations, representing 198,088 reported transports.

The observed coverage is complete within the corresponding collection periods, and the calculated transport totals agree with the annual reference publications.

These results establish the existence of the proposed outcome variable for the two validated seasons.

They do not yet establish complete historical coverage, compatibility with other institutional sources or the ability to reproduce the information available at a historical forecast issuance time.

## 4. Investigation documents

| Document | Scope |
|---|---|
| [FDMA source investigation](fdma.md) | Statistical definitions, historical structure, validation results and limitations |
| [FDMA source anomaly register](fdma-source-anomalies.md) | Source irregularities, documented exceptions and unresolved findings |

Further source investigations will be added as their empirical basis becomes available.

## 5. Investigation tools

The research scripts are maintained separately from the production package.

| Tool | Responsibility |
|---|---|
| `scripts/research/acquire_fdma.py` | Discovery and acquisition of historical FDMA resources |
| `scripts/research/profile_fdma_schemas.py` | Identification of physical schema families |
| `scripts/research/inspect_fdma.py` | Exhaustive inspection of the 2024 and 2025 workbooks |

These tools serve to establish the properties that the future production components will need to accommodate.

They are not yet a complete implementation of the acquisition, persistence and validation interfaces defined in the software architecture.

Original institutional resources remain outside the Git repository.

## 6. Criteria for proceeding to data engineering

A source will be considered suitable for integration when its statistical meaning, geographical identity, temporal resolution, observation coverage and conditions of use have been established to the extent required by the intended research.

Remaining uncertainties must be documented rather than replaced by assumptions of completeness.

For retrospective analysis, the relevant question is whether observations can be aligned over a common geographical and temporal domain.

For operational forecasting, a further condition applies: the information used by a model must have been available at the time the forecast would have been issued.

The two conditions are not interchangeable.

The final feasibility assessment will determine which parts of the proposed research can be supported by the available sources and which require changes to the initial design.
