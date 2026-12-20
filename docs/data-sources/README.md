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
| Fire and Disaster Management Agency (FDMA) | Heat-related emergency transport counts | Historical audit and information availability investigation completed |
| Japan Meteorological Agency (JMA) | Meteorological observations | Pending |
| Statistics Bureau of Japan / e-Stat | Population and demographic characteristics | Pending |
| Ministry of the Environment (MOE) | Wet Bulb Globe Temperature observations | Pending |
| Meteorological forecast archives | Historically available forecast information | Pending |

The FDMA investigation takes precedence because it concerns the quantity the project seeks to explain and predict.

If emergency medical demand cannot be observed at the proposed resolution, there is little reason to develop a meteorological integration pipeline on the assumption that it can.

The other sources will be investigated once the outcome's usable observation domain has been established.

## 3. What has been established?

Nineteen annual FDMA workbooks have been acquired and examined.

Their 85 monthly worksheets contain three physical schema families and 120,262 admissible reported transport counts.

These observations represent approximately 1.16 million recorded emergency transports.

The historical audit identified 1,503 absent observation keys, 388 missing totals and seventeen observations exhibiting contradictory daily classifications.

The nature and consequences of these findings have been documented. Explicit policies distinguish deterministic reconstruction from unsupported target imputation.

The period 2015-2026 provides twelve consecutive collection seasons with complete reported target coverage, representing 84,835 observations.

This establishes the existence of a daily prefecture-level outcome suitable for further research.

Historical information availability, compatibility with meteorological and demographic observations, and predictive performance remain to be established.

The investigation of historical information availability establishes that preliminary and archived FDMA counts are not generally interchangeable.

The initial operational forecasting model will exclude recent daily transport counts as predictive inputs unless their historical availability can be demonstrated.

The investigation now proceeds to the meteorological observations provided by the Japan Meteorological Agency.

## 4. Investigation documents

| Document | Scope |
|---|---|
| [FDMA source investigation](fdma.md) | Statistical definitions, historical structure, validation results and limitations |
| [FDMA source anomaly register](fdma-source-anomalies.md) | Source irregularities, documented exceptions and unresolved findings |
| [FDMA data quality policy](fdma-data-quality-policy.md) | Reconstruction conditions, data preservation and analytical eligibility |
| [FDMA historical information availability](fdma-information-availability.md) | Publication granularity, statistical revisions and point-in-time eligibility |

Further source investigations will be added as their empirical basis becomes available.

## 5. Investigation tools

The research scripts are maintained separately from the production package.

| Tool | Responsibility |
|---|---|
| `scripts/research/acquire_fdma.py` | Discovery and acquisition of historical FDMA resources |
| `scripts/research/profile_fdma_schemas.py` | Identification of physical schema families |
| `scripts/research/fdma_validation_rules.py` | Reusable observation and reconciliation rules |
| `scripts/research/inspect_fdma.py` | Historical observation audit across the nineteen annual workbooks |
| `scripts/research/investigate_fdma_anomalies.py` | Targeted examination of historical numerical anomalies |
| `scripts/research/compare_fdma_publications.py` | Comparison of preliminary weekly publications, final monthly statistics and archived observations |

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
