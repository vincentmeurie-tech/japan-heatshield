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
| Japan Meteorological Agency (JMA) | Meteorological observations | Historical reference, pilot observation and national reference coverage investigations completed; measurement completeness and representativeness pending |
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

The investigation of JMA reference resources establishes that the properties of meteorological stations have changed substantially over the historical study period.

The AMeDAS historical reference contains 8,755 metadata versions associated with 1,868 distinct station identifiers. The surface observatory reference contains 3,054 metadata versions associated with 168 identifiers.

A station's current properties cannot consequently be assumed to describe the conditions under which its historical measurements were obtained.

The reference investigation also establishes substantial geographical and temporal differences in documented measurement capabilities, particularly for humidity.

The resulting refinements distinguish station identity, historical metadata versions, measurement capability and statistical continuity.

The subsequent investigation examined three original meteorological exports containing 309 station-day observations and 1,236 measurements across four stations.

All observations were associated with a unique historical station configuration. The resulting eight configurations were then reconciled with the prefectural identifier system established during the FDMA investigation.

Of the 1,236 meteorological measurements, 1,234 carry normal quality codes and two carry quasi-normal quality codes.

A primary quality policy and a separate sensitivity policy have been proposed to investigate the consequences of admitting observations calculated from incomplete source measurements.

These investigations establish that the selected meteorological observations can be preserved, normalized and associated with the geographical domain of the emergency transport records.

They do not establish that the population of a prefecture experiences the conditions measured at a particular weather station.

The remaining meteorological investigation must therefore address national historical coverage and the construction of territorial indicators suitable for describing population exposure.

The national geographical investigation establishes that the historical
JMA surface observatory reference covers all 47 prefectures throughout
the examined period.

A total of 155 station identifiers remain continuously referenced
within their respective prefectures.

The distribution of these stations is nevertheless uneven. Eight
prefectures have only one continuously referenced observatory,
whereas Hokkaido has twenty-two.

Complete administrative coverage and adequate observation of
population exposure are different properties.

The next investigation concerns the acquisition of historical
measurements from the candidate network and the assessment of
their actual coverage and quality.

## 4. Investigation documents

| Document | Scope |
|---|---|
| [FDMA source investigation](fdma.md) | Statistical definitions, historical structure, validation results and limitations |
| [FDMA source anomaly register](fdma-source-anomalies.md) | Source irregularities, documented exceptions and unresolved findings |
| [FDMA data quality policy](fdma-data-quality-policy.md) | Reconstruction conditions, data preservation and analytical eligibility |
| [FDMA historical information availability](fdma-information-availability.md) | Publication granularity, statistical revisions and point-in-time eligibility |
| [JMA source investigation](jma.md) | Historical station references, pilot observation normalization, geographical reconciliation and integration constraints |
| [JMA source anomaly register](jma-source-anomalies.md) | Historical metadata irregularities, source representation differences and unresolved findings |
| [JMA data quality policy](jma-data-quality-policy.md) | Measurement quality, statistical homogeneity and proposed analytical eligibility policies |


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
| `scripts/research/inspect_jma_reference.py` | Physical inspection and integrity verification of JMA reference resources |
| `scripts/research/profile_jma_amedas_history.py` | Historical AMeDAS station metadata and measurement capability profiling |
| `scripts/research/profile_jma_surface_history.py` | Historical surface observatory metadata profiling |
| `scripts/research/profile_jma_surface_discontinuities.py` | Examination of documented meteorological discontinuities |
| `scripts/research/reconcile_jma_references.py` | Reconciliation of historical and contemporary station identifier systems |
| `scripts/research/inspect_jma_observations.py` | Inspection and validation of original daily meteorological pilot exports |
| `scripts/research/resolve_jma_pilot_stations.py` | Resolution of historical station configurations for individual observations |
| `scripts/research/normalize_jma_pilot_reference.py` | Normalization of historical station coordinates and validity periods |
| `scripts/research/normalize_jma_pilot_observations.py` | Normalization of meteorological observations with source quality and provenance |
| `scripts/research/map_jma_pilot_prefectures.py` | Association of verified station configurations with FDMA prefectural identifiers |
| `scripts/research/jma_quality_rules.py` | Reusable interpretation of measurement quality and analytical eligibility rules |
| `scripts/research/assess_jma_pilot_quality.py` | Assessment of primary and sensitivity quality eligibility across the pilot resources |
| `scripts/research/jma_geographical_rules.py` | Deterministic interpretation of historical meteorological regional designations |
| `scripts/research/profile_jma_prefecture_coverage.py` | Daily prefectural reference coverage and historical network stability |


These tools serve to establish the properties that the future production components will need to accommodate.

They are not yet a complete implementation of the acquisition, persistence and validation interfaces defined in the software architecture.

Original institutional resources remain outside the Git repository.

## 6. Criteria for proceeding to data engineering

A source will be considered suitable for integration when its statistical meaning, geographical identity, temporal resolution, observation coverage and conditions of use have been established to the extent required by the intended research.

Remaining uncertainties must be documented rather than replaced by assumptions of completeness.

For meteorological sources, this assessment must distinguish reference coverage, documented measurement capability, actual observation availability and the representativeness of derived territorial indicators.

Establishing any one of these properties does not establish the others.

For retrospective analysis, the relevant question is whether observations can be aligned over a common geographical and temporal domain.

For operational forecasting, a further condition applies: the information used by a model must have been available at the time the forecast would have been issued.

The two conditions are not interchangeable.

The final feasibility assessment will determine which parts of the proposed research can be supported by the available sources and which require changes to the initial design.
