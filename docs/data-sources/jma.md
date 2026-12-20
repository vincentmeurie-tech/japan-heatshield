
# JMA Meteorological Data

## 1. What are we trying to measure?

The temperature of a prefecture is not a directly observable physical quantity.

A thermometer measures temperature at a particular location, under particular conditions. Two instruments situated within the same prefecture may record substantially different temperatures because of differences in elevation, proximity to the sea, urban development or local atmospheric conditions.

The quantity required by Japan HeatShield is therefore not simply the temperature recorded by a meteorological station. It is an estimate of the atmospheric conditions to which the population of a prefecture is exposed.

The distinction matters because the statistical outcome is observed at prefecture level, whereas the meteorological measurements originate from individual stations.

Before examining the measurements themselves, we must establish where the stations were located, which meteorological elements they could measure and how these properties changed over time.

## 2. Institutional reference resources

Eight reference and specification resources provided by the Japan Meteorological Agency have been acquired.

| Resource | Purpose |
|---|---|
| `amdmaster.index4` | Historical AMeDAS station reference |
| `ame_master.zip` | Contemporary AMeDAS station reference |
| `smaster.index.zip` | Historical surface observatory reference |
| `discnt_sfc.csv` | Documented surface observation discontinuities |
| `amdmasterindex4_format.pdf` | Historical AMeDAS reference specification |
| `amedas_instrumentation_20210226.pdf` | AMeDAS instrumentation documentation |
| `smasterindex_format.pdf` | Historical surface reference specification |
| `surface_discon_format.pdf` | Surface discontinuity reference specification |

The reference resources establish different properties of the meteorological observation system.

Their contents are complementary. None of these resources, considered in isolation, establishes the completeness or statistical suitability of the historical meteorological measurements.

## 3. How has the AMeDAS network evolved?

The historical AMeDAS reference contains 8,755 station metadata versions associated with 1,868 distinct station identifiers.

These figures describe the accumulated history of the network. They must not be interpreted as the number of stations operating simultaneously.

### 3.1. Historical station metadata

| Indicator | Count |
|---|---:|
| Station metadata versions | 8,755 |
| Distinct station identifiers | 1,868 |
| Adjacent transitions | 6,872 |
| Interrupted transitions | 12 |
| Overlapping transitions | 3 |
| Coordinate changes | 671 |
| Elevation changes | 1,367 |
| Measurement capability changes | 2,546 |

Several properties may change during the same metadata transition. The corresponding change counts are therefore not mutually exclusive.

The number of historical metadata versions is approximately 4.7 times the number of distinct station identifiers.

A contemporary station reference would consequently discard a substantial part of the information required to interpret the historical measurements.

The historical network contains interruptions and overlapping metadata intervals. These conditions must remain identifiable during temporal association.

### 3.2. Temperature and humidity capabilities

The historical reference permits an examination of the measurement capabilities associated with active station versions on selected dates.

| Reference date | Active identifiers | Temperature | Humidity | Both |
|---|---:|---:|---:|---:|
| 2008-07-01 | 1,359 | 924 | 0 | 0 |
| 2015-07-01 | 1,304 | 930 | 0 | 0 |
| 2020-07-01 | 1,296 | 923 | 0 | 0 |
| 2021-03-03 | 1,295 | 922 | 155 | 155 |
| 2021-03-04 | 1,296 | 922 | 156 | 156 |
| 2021-07-01 | 1,294 | 921 | 209 | 209 |
| 2022-07-01 | 1,286 | 916 | 312 | 312 |
| 2023-07-01 | 1,287 | 917 | 519 | 519 |
| 2024-07-01 | 1,286 | 916 | 589 | 589 |
| 2025-07-01 | 1,286 | 916 | 694 | 694 |
| 2026-07-01 | 1,286 | 916 | 843 | 843 |

The number of stations with documented temperature capability remains comparatively stable over the examined period.

The same cannot be said of the humidity capability recorded in this reference.

Between July 2021 and July 2026, the number of active station identifiers with documented temperature and humidity capabilities increased from 209 to 843.

By July 2026, approximately 92% of the temperature-capable AMeDAS station identifiers also had documented humidity capability.

The absence of documented AMeDAS humidity capability at the examined dates before 2021 must not be interpreted as proof that no historical humidity measurements exist within the wider JMA observation system.

It establishes a limitation of the inspected reference for the intended historical reconstruction.

A model requiring both temperature and humidity cannot consequently assume that the contemporary AMeDAS configuration is representative of the preceding eighteen years.

## 4. What do the surface observatory histories establish?

The historical surface observatory reference contains 3,054 station metadata versions associated with 168 distinct station identifiers.

### 4.1. Historical station metadata

| Indicator | Count |
|---|---:|
| Station metadata versions | 3,054 |
| Distinct station identifiers | 168 |
| Adjacent transitions | 2,885 |
| Interrupted transitions | 1 |
| Overlapping transitions | 0 |
| Coordinate changes | 67 |
| Elevation changes | 219 |
| Instrument changes | 322 |

The number of metadata versions per station identifier is considerably greater than in the AMeDAS reference.

This ratio must be interpreted in the context of the different historical periods, metadata definitions and recording practices of the two references.

It is not a measure of the relative physical stability of the networks.

### 4.2. Composition of the network

At the annual reference dates examined between 2008 and 2017, the surface reference contains 157 active station identifiers.

From 2018 to 2026, this number is 156.

The comparatively stable number of active identifiers makes the surface observatory network a candidate for the construction of historical meteorological series.

Stable network membership does not, however, establish that every meteorological element has been measured continuously or that the resulting observations are directly comparable over time.

The corresponding measurement archives must be examined before this question can be resolved.

### 4.3. Geographical designations

The surface reference contains 61 distinct regional designations among its active stations at the examined dates.

These designations do not correspond to 61 Japanese prefectures.

The reference distinguishes regional subdivisions within Hokkaido and also includes an Antarctic observatory.

A geographical correspondence must therefore be established independently of the original regional labels.

Meteorological stations situated outside the Japanese prefectural observation domain must not enter the prefecture-level analytical dataset.

The original reference records must nevertheless be preserved.

## 5. Does a station identifier establish statistical continuity?

A meteorological station may retain its identifier while its location, instrumentation or measurement methods change.

The effects of these changes depend on the meteorological element being measured.

Consequently, a long observation series associated with one station identifier is not necessarily a homogeneous statistical series.

### 5.1. Documented discontinuity events

The surface discontinuity reference contains 2,701 historical event records associated with 168 station identifiers.

Of these records, 423 fall within the study period.

Among the 423 records, 227 exhibit non-zero findings for at least one of the selected meteorological elements.

| Indicator | Count |
|---|---:|
| Historical event records | 2,701 |
| Distinct station identifiers | 168 |
| Study-period event records | 423 |
| Study-period records with selected findings | 227 |

These are event records, not counts of distinct affected stations or invalid meteorological observations.

### 5.2. Temperature and humidity findings

The selected daily temperature elements, relative humidity and vapour pressure exhibit the same distribution of discontinuity reference codes across the 423 study-period event records.

| Source code | Event records per element |
|---|---:|
| `0` | 412 |
| `2` | 1 |
| `3` | 8 |
| `5` | 1 |
| `9` | 1 |
| Total | 423 |

The selected elements concerned are mean temperature, maximum temperature, minimum temperature, relative humidity and vapour pressure.

The source codes must retain their documented institutional meanings.

A non-zero code is not, on its own, sufficient evidence that all measurements from the associated station must be excluded.

The treatment of affected observation series requires consideration of the event, meteorological element, observation period and intended statistical use.

No automatic correction or exclusion policy has been established at this stage.

## 6. Can the institutional references be reconciled?

### 6.1. Surface observatory identifiers

The historical station reference uses three-digit station identifiers, whereas the discontinuity reference uses five-digit international identifiers.

The inspected resources each contain 168 distinct identifiers.

Let $S$ denote the historical identifiers and $I$ the international identifiers.

The candidate correspondence is obtained through:

$$
f(i) = i \bmod 1000
$$

The reference reconciliation establishes that every historical identifier corresponds to exactly one international identifier under this rule.

| Reconciliation indicator | Result |
|---|---:|
| Historical identifiers | 168 |
| International identifiers | 168 |
| Candidate correspondences | 168 |
| Suffix collisions | 0 |
| Unmatched historical identifiers | 0 |
| Unmatched international identifiers | 0 |

The candidate correspondence is therefore bijective over the inspected identifier sets.

Of the 168 international identifiers, 167 begin with `47` and one begins with `89`.

The latter corresponds to the Antarctic station, identified as `532` in the historical reference and `89532` in the discontinuity reference.

The correspondence must not be implemented as unconditional concatenation of the prefix `47`.

The inspected results establish structural compatibility. Semantic confirmation and applicability to other resource versions remain separate questions.

### 6.2. Historical and contemporary AMeDAS references

The contemporary AMeDAS reference contains 1,316 records but only 1,286 distinct station identifiers.

Thirty identifiers each appear twice.

The historical reference contains 1,286 active station identifiers on 17 December 2026.

| Reconciliation indicator | Result |
|---|---:|
| Historical active identifiers | 1,286 |
| Contemporary reference records | 1,316 |
| Contemporary distinct identifiers | 1,286 |
| Common identifiers | 1,286 |
| Historical-only identifiers | 0 |
| Contemporary-only identifiers | 0 |
| Detected name disagreements | 0 |

Let $H_t$ and $C_t$ denote the historical and contemporary identifier sets at reference date $t$.

Their Jaccard similarity is:

$$
J(H_t,C_t) =
\frac{|H_t \cap C_t|}{|H_t \cup C_t|}
$$

For the examined reference date:

$$
J(H_t,C_t) = 1
$$

The historical reference reproduces the contemporary composition of the network in terms of station identifiers.

This agreement provides a consistency check on the historical reference interpretation. It does not validate every historical attribute or explain the repeated contemporary records.

## 7. Which network should be considered for historical analysis?

The candidate networks differ in geographical density, historical composition and documented measurement capabilities.

The AMeDAS reference establishes the existence of several hundred temperature-capable stations throughout the study period.

Its documented historical humidity capabilities are substantially less extensive before the recent instrumentation expansion.

The surface observatory network offers a smaller and comparatively stable set of station identifiers.

It therefore constitutes a candidate starting point for the acquisition of historical temperature and humidity measurements.

This choice is provisional.

The actual measurement availability, quality, geographical distribution and comparability must first be established.

A denser observation network is not necessarily a better representation of population exposure. Conversely, a long and stable measurement series is not necessarily representative of an entire prefecture.

The appropriate observation network and spatial aggregation procedure depend on the statistical quantity the model seeks to approximate.

## 8. Provenance and reproducibility

The original reference resources are maintained under `data/raw/jma/reference/`.

The associated specification documents are maintained under `data/raw/jma/reference/specifications/`.

Original resource bytes must remain unchanged.

### 8.1. Resource fingerprints

| Resource | SHA-256 |
|---|---|
| `amdmaster.index4` | `f6d6c8e9e61464835baf0de9a8e2e01f7cdc7a20b552b37b378414cf3b6386b9` |
| `ame_master.zip` | `4423eeb174199ad0a4324312f0cf42b2ef240c23f61339bca7d396a3e77c5727` |
| `discnt_sfc.csv` | `738b5616c1907d8702735cd9ec72dba177e749402c79456f4402d9668ca37ee1` |
| `smaster.index.zip` | `e17b77400317828b36b457bc3b205c193aed214536b4929a3e9cbed67ea513c3` |
| `amdmasterindex4_format.pdf` | `9b79adcac7c1802335d4385fa7f73c3f4a7b07e23559efaffd1a07124d407c81` |
| `amedas_instrumentation_20210226.pdf` | `03985b34f2f55f35e7de0de5df8abf92f7691c0945eebad40a8ab670bd0fd683` |
| `smasterindex_format.pdf` | `e90ac6df08343405e5d4f71fc486876adbe74e018eebafa8b162156968e96400` |
| `surface_discon_format.pdf` | `85588315a0e2b4bfdc5520ada1fee5dc0b2fb47f0627b49ffba25a1fd222712d` |

### 8.2. Inspection tools

| Tool | Responsibility |
|---|---|
| `scripts/research/inspect_jma_reference.py` | Reference resource identity and physical inspection |
| `scripts/research/profile_jma_amedas_history.py` | Historical AMeDAS metadata and capability profiling |
| `scripts/research/profile_jma_surface_history.py` | Historical surface observatory profiling |
| `scripts/research/profile_jma_surface_discontinuities.py` | Surface observation discontinuity profiling |
| `scripts/research/reconcile_jma_references.py` | Reconciliation of institutional station identifier sets |

The generated inspection reports remain alongside the original reference resources.

| Report |
|---|
| `physical-inspection-report.json` |
| `amedas-history-profile.json` |
| `surface-history-profile.json` |
| `surface-discontinuity-profile.json` |
| `network-reconciliation-report.json` |

The scripts establish properties of the inspected institutional resources. They do not constitute a complete production meteorological ingestion pipeline.

## 9. Conditions of use

Institutional reference resources remain subject to the applicable source usage conditions.

Their acquisition for local investigation does not establish authorization for unrestricted redistribution.

The repository therefore preserves inspection tools, resource fingerprints and documented findings rather than redistributing the original institutional resources.

The applicable usage and redistribution conditions must be established before external distribution of derived data products.

## 10. What remains to be established?

The reference investigation establishes that historical station identity, location, instrumentation and documented discontinuities can be examined independently of the meteorological observations.

This supports the distinction between station identity and metadata versions introduced in DC-004.

It does not yet establish the existence of a complete meteorological dataset compatible with the FDMA observation domain.

The next investigation must establish the actual availability of daily temperature and humidity measurements, their quality indicators and their observation conventions.

The geographical mapping of stations to prefectures, the construction of representative prefectural indicators and the historical availability of predictive information also remain open.

These questions must be resolved before statistical modelling can begin.

See the [JMA source anomaly register](jma-source-anomalies.md) for the documented reference irregularities and their treatment.
