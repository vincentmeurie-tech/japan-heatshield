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
| Japan Meteorological Agency (JMA) | Meteorological observations | National acquisition, normalization, historical association and descriptive prefectural indicator investigation completed; Tokyo population exposure weighting pilot completed; national representativeness unresolved |
| Statistics Bureau of Japan / e-Stat | Population and demographic characteristics | Historical mesh pilots and prefectural demographic profile completed; point-in-time eligibility and national historical geographical compatibility unresolved |
| Ministry of the Environment (MOE) | Wet Bulb Globe Temperature observations | Historical survey pilot completed; historical station compatibility, national coverage and point-in-time availability unresolved |
| Meteorological forecast archives | Historically available forecast information | MOE forecast archive and public JMA MSM decoding pilots completed; operational historical availability unresolved |

The FDMA investigation takes precedence because it concerns the quantity the project seeks to explain and predict.

If emergency medical demand cannot be observed at the proposed resolution, there is little reason to develop a meteorological integration pipeline on the assumption that it can.

The other investigations use the audited outcome domain as the reference for cross-source support. The resulting evidence does not establish eligibility for every intended experiment.

## 3. What has been established?

Nineteen annual FDMA workbooks have been acquired and examined for their actual collection seasons, not complete calendar years.

Their 85 monthly worksheets contain three physical schema families and 120,262 admissible reported transport counts.

These observations represent approximately 1.16 million recorded emergency transports.

The historical audit identified 1,503 absent observation keys, 388 missing totals and seventeen observations exhibiting contradictory daily classifications.

The nature and consequences of these findings have been documented. Explicit policies distinguish deterministic reconstruction from unsupported target imputation.

The period 2015-2026 provides twelve consecutive collection seasons with complete reported target coverage, representing 84,835 observations.

This establishes the existence of a daily prefecture-level outcome suitable for further research.

Retrospective compatibility has subsequently been quantified through the cross-source audit below. Exact historical information availability and predictive performance remain unestablished.

The investigation of historical information availability establishes that preliminary and archived FDMA counts are not generally interchangeable.

Any future operational experiment must exclude recent daily transport counts as predictive inputs unless the relevant historical versions can be demonstrated to have been available at issuance.

The investigation of JMA reference resources establishes that the properties of meteorological stations have changed substantially over the historical study period.

The AMeDAS historical reference contains 8,755 metadata versions associated with 1,868 distinct station identifiers. The surface observatory reference contains 3,054 metadata versions associated with 168 identifiers.

A current station record cannot substitute for its historical metadata: a persistent administrative identifier does not establish a persistent observation location or measurement method.

The reference investigation also establishes substantial geographical and temporal differences in documented measurement capabilities, particularly for humidity.

These findings led to a distinction between station identity, historical metadata versions, measurement capability, actual observation availability and statistical continuity.

The initial observation investigation examined 309 station-days across four surface observatories, representing 1,236 meteorological measurement slots. It established the physical structure of the original daily exports, the interpretation of their quality information and the conditions required for temporal association with historical station metadata.

The subsequent geographical investigation established complete historical reference coverage across the 47 Japanese prefectures.

Under the adopted candidate interpretation of historical validity periods, 155 surface observatory identifiers remain consistently represented within the prefectural domain throughout the study period.

This stable reference network provides at least one candidate observation location for every prefecture and every FDMA collection date.

The national historical acquisition has now established the availability of the corresponding meteorological resources.

Twenty-six original CSV resources were acquired for the recurring periods from 1 April to 30 September between 2008 and 2026. Together, they describe 538,935 station-days and contain 2,155,740 expected measurement slots for daily minimum temperature, maximum temperature, mean temperature and mean relative humidity.

Of these measurement slots, 973 contain no numerical value. Numerical availability consequently reaches 99.9549%, while measurements classified as normal by the JMA represent 99.5615% of the requested measurement domain.

The initial numerical examination identified no violations of the elementary temperature ordering, humidity bounds or value-quality consistency constraints.

The geographical distribution of the network nevertheless remains particularly uneven. Eight prefectures are represented by a single stable observatory, whereas Hokkaido is represented by twenty-two.

Nearly all the requested numbers are available. What remains to be established is whether they describe the quantity we actually wish to study.

The existence of a meteorological station within a prefecture establishes an administrative relationship, not the representativeness of its measurements for the population living there.

The national normalisation has subsequently reproduced the numerical results of the initial observation investigation through a version-controlled research implementation.

The resulting intermediate resource contains 538,935 unique station-day records, preserving the original meteorological values, element-specific quality information, homogeneity numbers and source cell references.

The associated research intermediate contains 538,935 station-day observations associated with 699 historical station configurations across the 47 prefectures. Nine observed homogeneity transition windows have been reconciled with documented institutional events. This establishes the documentary coherence of the selected network, not its representativeness of population exposure.

Descriptive prefectural aggregation now covers 163,419 expected prefecture-days. Within the FDMA collection calendar, 122,059 of 122,153 prefecture-days have at least one station satisfying the primary joint quality policy. The corresponding figure under the sensitivity policy is 122,131. These results establish numerical availability, not the representativeness of the selected stations. The maximum observed effect of removing one eligible station reaches 7.17 degrees Celsius for daily minimum temperature.

The initial demographic investigation has interpreted two 2020 census mesh resources, containing 1,611 prefectural records for Tokyo and 4,691 records for primary grid square 5339. Their population totals are approximately 14.05 million and 30.22 million, respectively.

The two files share 1,446 mesh identifiers, of which 160 have different published population totals. An observation is consequently not identified by a mesh code alone. Confidentiality regrouping also gives certain age counts a geographical support different from that of the local total population.

The pilot preserves these distinctions, reproduces the separate population totals exactly and generates an integrity-verified local profile. It does not establish historical population availability or compatibility with meteorological station locations.

The historical pilot has interpreted four census vintages within primary grid square 5339. Published total population increased from 27.61 million in 2005 to 30.22 million in 2020. Of 4,790 distinct reported mesh codes, 4,637 occur in all four vintages. The selected 2005 and 2010 tables contain no age counts.

The institutional publication dates establish a distinction between the census reference date and the availability of grid statistics, but do not establish the release chronology of the exact archived versions. The paired 2020 population tables in JGD2000 and JGD2011 exhibit differences on 2,774 of 4,691 common mesh codes in primary square 5339, despite a difference of only six persons in the reported total. The examined Tokyo administrative archive declares JGD2011. The subsequent territorial pilot validates the 6,173 source polygons and compares both JGD2011 population scopes against the Tokyo boundary. All 1,205 fully covered common meshes reconcile exactly; the sum of absolute population differences on the 242 partially intersecting common meshes is 576,972. The Tokyo comparison does not establish historical geographical compatibility nationally.

The Tokyo 2020 population-weighted pilot assigns 99.826% of the reported population to one of the six selected stations. On days with full assigned-population support, the difference between the weighted and equal-weight daily maximum temperature indicators reaches 8.9021 C. The primary quality policy provides full assigned-population coverage on 175 of 183 dates, compared with 180 under the sensitivity policy. These are retrospective estimator comparisons, not evidence of forecasting performance. The separate prefectural population investigation now covers all 47 prefectures from 2006 to 2025. Summed reported population aged 65 or above increased from 26.61 million to 36.14 million, while total population declined from 127.77 million to 122.97 million. All 940 annual observations satisfy the stated rounding compatibility bound. Differences between annual and revised series establish that demographic vintage must be preserved; exact historical availability remains unestablished.

The MOE pilot examines 6,696 historical hourly WBGT records in eight windows across Tokyo, Ishikari and Okinawa. Every returned station has 72 hourly records in its respective window; one WBGT is missing. Quality code 0 nevertheless accompanies a numerical WBGT in 72 records, and 144 records fall outside the activity periods in the contemporary station master. The ministry documents retrospective replacements of observations and forecasts, including a September 2026 event within the pilot. Historical availability and national exposure representativeness remain unestablished.

The MOE forecast pilot reproduces 4,068 rows from ten responses, representing 4,046 distinct station-origin-valid-time keys. The six missing Tokyo origins on 20 July 2026 match the institutional notice. All 198 returned station-origin pairs follow the candidate three-hour valid-time grid. The archive confirms that historical forecasts can be retrieved, not that the retrieved versions were available at their stated origins. The operational forecast information requirement remains unresolved.

The JMA forecast investigation decodes a public MSM sample containing 742 fields, including 190 surface fields and 46,151,950 decoded surface values. Independent binary inspection verifies the exact 1.5 m temperature and humidity height, the one-hour interval support and the humidity packing extrema. The public sample establishes local technical decodability, not historical archive access or point-in-time eligibility.

The cross-source audit establishes 120,170 common FDMA target and JMA primary-quality weather keys out of 122,153 expected, and 120,240 under sensitivity criteria. Of the primary common keys, 112,985 have a same-reference-year demographic representation; all have an earlier documented release candidate but none has established exact historical demographic version availability. These are support counts, not a model-ready dataset.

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
| [e-Stat demographic source investigation](estat.md) | Historical population mesh pilots, prefectural demographic profiles, dissemination scopes, confidentiality, provenance and publication chronology |
| [MOE WBGT investigation](moe.md) | Historical hourly survey responses, product class, input availability, station reference discrepancies and retrospective revisions |
| [MOE WBGT forecast archive](moe-forecast.md) | Historical origins, valid-time support, response overlap, corrections and point-in-time eligibility |
| [JMA numerical weather forecast products](jma-forecast.md) | Public MSM sample, multi-field GRIB2 decoding, packing, physical and temporal descriptors, archive access constraints |
| [Cross-source support and feasibility](joint-support.md) | Common prefecture-day domain, missingness, demographic release screening and candidate retrospective scope |
| [Source usage and publication boundaries](source-usage.md) | General institutional policies, restrictions and publication controls |
| [Phase 2 feasibility decision](../phase2-feasibility.md) | Consolidated findings, final local audit and conditional scope of Phase 3 |

The remaining source investigations are conditional on the intended analytical experiment and its information requirements.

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
| `scripts/research/jma_acquisition_rules.py` | Deterministic acquisition planning, station identifier reconciliation and structural validation of meteorological CSV resources |
| `scripts/research/acquire_jma_observations.py` | Sequential historical HTTP acquisition, resource integrity verification, provenance preservation and offline recovery |
| `scripts/research/jma_observation_rules.py` | Pure station-day interpretation, measurement validation, quality assessment and provenance-preserving normalisation rules |
| `scripts/research/normalize_jma_historical_observations.py` | National offline observation normalisation, reproducible numerical validation and integrity-controlled publication |
| `scripts/research/jma_station_association_rules.py` | Deterministic historical configuration resolution, geographical association and element-specific continuity comparison |
| `scripts/research/associate_jma_historical_observations.py` | National station-day association, reference integrity verification and institutional discontinuity reconciliation |
| `scripts/research/jma_prefecture_indicator_rules.py` | Pure descriptive aggregation, quality support and station deletion sensitivity rules |
| `scripts/research/profile_jma_prefecture_indicators.py` | National prefectural indicator investigation, geographical dispersion and estimator comparison |
| `scripts/research/estat_mesh_rules.py` | Exact interpretation of tertiary grid bounds |
| `scripts/research/estat_population_rules.py` | Population observation interpretation and closed confidentiality group validation |
| `scripts/research/profile_estat_population.py` | Deterministic profiling and comparison of historical population archives and geodetic references |
| `scripts/research/mlit_territorial_rules.py` | Validation and union of administrative polygons, mesh topology and population support comparison |
| `scripts/research/run_estat_population_profile.py` | Offline resource verification, provenance preservation and separate pilot, historical, geodetic and territorial reports |
| `scripts/research/jma_population_exposure_rules.py` | Conditional nearest-station population weights, spatial sensitivity and daily population support |
| `scripts/research/profile_jma_population_exposure.py` | Retrospective Tokyo population-weighted indicator investigation under two joint quality policies |
| `scripts/research/estat_prefecture_population_rules.py` | Population units, age aggregation and rounding compatibility |
| `scripts/research/estat_prefecture_resources.py` | Fingerprints of the 38 observed demographic workbooks |
| `scripts/research/profile_estat_prefecture_population.py` | Offline prefectural demographic profiling, vintage comparison and provenance verification |
| `scripts/research/moe_wbgt_resources.py` | Fingerprints of the 14 acquired MOE pilot resources |
| `scripts/research/moe_wbgt_rules.py` | Historical hourly WBGT response interpretation and support diagnostics |
| `scripts/research/profile_moe_wbgt.py` | Offline survey profiling, provenance verification and immutable publication |
| `scripts/research/moe_forecast_resources.py` | Pinned forecast response and sidecar fingerprints and requested origins |
| `scripts/research/moe_forecast_rules.py` | Forecast record interpretation, support and overlap diagnostics |
| `scripts/research/profile_moe_forecast.py` | Offline forecast archive profiling and immutable publication |
| `scripts/research/research_io.py` | Shared deterministic JSON serialization and exclusive resource creation |
| [Research replay](../../scripts/research/replay/README.md) | Standalone joint-support, public MSM sample and local audit probes |

These tools serve to establish the properties that the future production components will need to accommodate.

They are not yet a complete implementation of the acquisition, persistence and validation interfaces defined in the software architecture.

Original institutional resources remain outside the Git repository.

## 6. Criteria for proceeding to data engineering

A source may be accepted for a defined analytical use when its statistical meaning, geographical identity, temporal resolution, observation coverage and conditions of use have been established to the extent required by the intended research.

Remaining uncertainties must be documented rather than replaced by assumptions of completeness.

For meteorological sources, this assessment must distinguish reference coverage, documented measurement capability, actual observation availability and the representativeness of derived territorial indicators.

Establishing any one of these properties does not establish the others.

For retrospective analysis, the relevant question is whether observations can be aligned over a common geographical and temporal domain.

For operational forecasting, a further condition applies: the information used by a model must have been available at the time the forecast would have been issued.

The two conditions are not interchangeable.

The [Phase 2 feasibility decision](../phase2-feasibility.md) supports proceeding conditionally to retrospective dataset construction. It does not accept a feature dataset, establish operational historical information eligibility or resolve the conditions of expanded use and redistribution.
