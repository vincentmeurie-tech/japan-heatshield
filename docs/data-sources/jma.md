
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

The questions below describe the uncertainties retained
at the conclusion of the institutional reference
investigation.

The subsequent pilot observation investigation,
presented in Section 11, addresses part of these
questions without establishing the feasibility of
national meteorological integration.

The reference investigation establishes that historical station identity, location, instrumentation and documented discontinuities can be examined independently of the meteorological observations.

This supports the distinction between station identity and metadata versions introduced in DC-004.

It does not yet establish the existence of a complete meteorological dataset compatible with the FDMA observation domain.

The next investigation must establish the actual availability of daily temperature and humidity measurements, their quality indicators and their observation conventions.

The geographical mapping of stations to prefectures, the construction of representative prefectural indicators and the historical availability of predictive information also remain open.

These questions must be resolved before statistical modelling can begin.

See the [JMA source anomaly register](jma-source-anomalies.md) for the documented reference irregularities and their treatment.

## 11. From station references to meteorological observations

Knowing that a weather station existed in July 2008
does not establish that its temperature measurements
are available for that month.

Knowing that it was equipped with a temperature
sensor does not establish that all the measurements
required to calculate daily statistics were obtained.

We consequently examined actual meteorological
observations before considering the acquisition of
the historical archive.

Three pilot resources were downloaded from the
[JMA historical meteorological data service](https://www.data.jma.go.jp/risk/obsdl/index.php).

| Observation period | Stations | Station-days |
| --- | ---: | ---: |
| July 2008 | 4 | 124 |
| November-December 2014 | 1 | 61 |
| July 2024 | 4 | 124 |
| Total | 4 distinct stations | 309 |

The stations selected for the July exports were
Sapporo, Tokyo, Osaka and Naha.

These stations provide geographically distinct
examples of meteorological observation conditions.
They do not constitute a representative sample of
the Japanese population or territory.

The November and December 2014 observations concern
Tokyo alone.

Their purpose is to examine the consequences of
a documented station relocation, rather than to
increase the number of summer observations available
for the statistical analysis.

### 11.1. What information is actually contained in a meteorological CSV?

The original exports contain four meteorological
variables per station and day.

| Source element | Variable | Unit |
| --- | --- | --- |
| 平均気温 | Daily mean temperature | °C |
| 最高気温 | Daily maximum temperature | °C |
| 最低気温 | Daily minimum temperature | °C |
| 平均湿度 | Daily mean relative humidity | % |

Each measurement is accompanied by a quality code
and a statistical homogeneity number.

The three exports consequently contain 1,236
meteorological measurement slots.

All 1,236 contain numerical values. However, two
measurements carry a quasi-normal quality code.

These describe the minimum and maximum temperatures
recorded in Naha on 14 July 2008.

A procedure that retained only the numerical columns
would produce a smaller and rather convenient table.
It would also remove the information that allows us
to distinguish these two measurements from the
remaining 1,234.

The normalization procedure therefore retains the
measurement, its original numerical representation,
its quality code, its homogeneity number and its
location within the source resource.

No missing values or violations of the tested
physical constraints were identified.

The proposed analytical treatment of the quality
categories is described in the
[JMA data quality policy](jma-data-quality-policy.md).

For the four-variable representation, the proposed
primary and sensitivity policies respectively retain
308 and 309 station-day observations.

This difference says something about the three pilot
resources. It does not yet tell us how much of the
national historical archive would remain eligible.

### 11.2. Can historical observations be associated with the conditions under which they were measured?

The pilot CSV exports identify stations through their
Japanese names and regional designations.

The historical surface observatory reference uses
a different representation, based on institutional
station identifiers and successive metadata records.

The connection between the two representations was
investigated for every pilot station and observation
date.

All 309 station-day observations were associated
with a unique historical station configuration under
the candidate interpretation of inclusive source
validity intervals.

| Station | Surface identifier | Versions used | Station-days |
| --- | --- | ---: | ---: |
| Sapporo | 412 | 2 | 62 |
| Tokyo | 662 | 2 | 123 |
| Osaka | 772 | 2 | 62 |
| Naha | 936 | 2 | 62 |
| Total | 4 identifiers | 8 | 309 |

Station identity and historical station configuration
remain distinct in the normalized representation.

Coordinates were converted from degrees and decimal
minutes into decimal degrees. The original source
representations remain recoverable.

Finite source validity periods were transformed into
half-open intervals under the tested candidate
interpretation of inclusive end dates.

The source altitude representations were preserved
without numerical conversion because their scale
has not yet been established with sufficient certainty.

The Tokyo observations demonstrate the importance
of the distinction between identity and configuration.

On 2 December 2014, the station moved from Otemachi
to Kitanomaru Park.

The pilot observations exhibit a change in all four
homogeneity numbers on that date.

The change also coincides with the transition between
the two corresponding historical station configurations.

A station identifier can therefore establish the
identity of an observation series without establishing
that the conditions under which its measurements were
obtained remained unchanged.

### 11.3. Can the observations be associated with the prefectural domain?

The emergency transport observations describe
prefectures, whereas the meteorological measurements
describe stations.

The FDMA geographical reference was reused to verify
the prefectural identifiers associated with the
four pilot stations.

| Station | Prefecture | Prefecture code | Station-days |
| --- | --- | --- | ---: |
| Sapporo | Hokkaido | 01 | 62 |
| Tokyo | Tokyo | 13 | 123 |
| Osaka | Osaka | 27 | 62 |
| Naha | Okinawa | 47 | 62 |

The mapping covers all eight historical station
configurations and all 309 station-day observations.

The Sapporo example illustrates a difficulty that
would not be resolved by comparing administrative
names alone.

Its historical regional designation is 石狩支庁 in
the 2008 configuration and 石狩振興 in the 2024
configuration.

Both correspond to the Ishikari administrative
territory within Hokkaido.

The administrative designation changed. The prefecture
did not.

The correspondence is documented by the
[Hokkaido historical administrative information](https://www.pref.hokkaido.lg.jp/ss/scs/shichou/sichoutowa.html)
and the
[Ishikari regional administration](https://www.ishikari.pref.hokkaido.lg.jp/gaiyo/).

The initial mapping retains the source regional
designation, the historical station version, the
prefectural identifier and the fingerprints of the
supporting institutional references.

It is restricted to the investigated pilot stations.

There is, however, a considerable difference between
knowing that Sapporo is located in Hokkaido and knowing
the thermal exposure of the population of Hokkaido.

The first question has an administrative answer.
The second requires a meteorological and demographic
investigation.

### 11.4. What do the pilot resources establish?

Of the 309 normalized station-day observations,
248 describe days within the corresponding FDMA
seasonal collection periods.

The other 61 describe November and December 2014
and serve the investigation of statistical continuity.

The existence of a common seasonal domain does not
establish that every corresponding emergency transport
observation is available and analytically eligible.

Nor does a station's prefectural association establish
that its measurements represent the meteorological
exposure of that prefecture.

The pilot investigation establishes that the selected
meteorological observations can be inspected,
normalized, associated with historical station
configurations and reconciled with the prefectural
identifier system.

The national availability of historical measurements,
the consequences of quality-based selection and the
construction of representative territorial indicators
remain to be established.

The next investigation concerns the estimation of
prefectural meteorological exposure from measurements
obtained at individual stations.

### 11.5. Reproduction

The original pilot resources are maintained under
`data/raw/jma/observations/daily/pilot/`.

| Relative resource path | SHA256 |
| --- | --- |
| `2008-07/data.csv` | `22bd47503f7a834c286d87b2a1caaea800a7a6814b309ac9a1bd609f8445cc0c` |
| `2014-tokyo-relocation/data.csv` | `68c0c29fcde2b8b12b0470c6c3bb72f08d9472c12def778ae37edc64c0426596` |
| `2024-07/data.csv` | `96e364fb30bc84185f414d92bf43d348ffbf1a4b9e5ceb15db89bca0afcca5fa` |

The pilot inspection and normalization reports can
be reproduced by executing the following modules
from the repository root.

```text
python -m scripts.research.inspect_jma_observations
python -m scripts.research.resolve_jma_pilot_stations
python -m scripts.research.normalize_jma_pilot_reference
python -m scripts.research.normalize_jma_pilot_observations
python -m scripts.research.map_jma_pilot_prefectures
python -m scripts.research.assess_jma_pilot_quality
```

## 12. How much of Japan does the historical surface network cover?

The geographical investigation of the pilot resources established
that meteorological station observations could be associated with
the prefectural domain used by the FDMA.

Four stations are sufficient to test a geographical correspondence
mechanism. They are rather less useful for establishing whether
the remaining territory is covered.

The investigation was therefore extended to the complete historical
surface observatory reference and the 47 prefectures identified in
the verified FDMA geographical reference.

### 12.1. When missing information becomes irrelevant to the study

The complete historical surface reference contains 3,054 station
configurations and 76 distinct representations of geographical
designations, including an empty representation.

Of these configurations, 1,128 contain no regional designation.

Taken in isolation, this result suggests that geographical information
is unavailable for approximately 37% of the historical reference.

However, all affected configurations terminate no later than
31 December 1989.

None intersects the study period beginning on 1 January 2008.

The apparent geographical completeness problem therefore disappears
when the reference is examined over the temporal domain actually
required by the project.

This does not make the missing historical information reappear.
It establishes that the missing information does not prevent
geographical assignment within the investigated period.

### 12.2. From meteorological regions to prefectures

The geographical designations used by the JMA do not all correspond
directly to prefecture names.

Hokkaido is the principal example. Its historical station metadata
contain regional designations associated with its fourteen administrative
subdivisions rather than the prefecture name alone.

The administrative reform of April 2010 introduced changes in these
regional designations, including the transition from Abashiri to
Okhotsk.

These changes do not require a change in the corresponding FDMA
prefecture identifier.

Twenty-eight distinct historical representations of Hokkaido
subdivision names were identified in the inspected JMA resource.

Their prefectural correspondence is established using institutional
administrative references.

Other Japanese prefecture designations are reconciled directly
against the verified FDMA geographical reference.

Three historical configurations of the Antarctic observatory intersect
the study period.

Their exclusion from the prefectural domain follows from their
established geographical location, not from an inability to interpret
their regional designation.

The investigation distinguishes the following geographical assignment
statuses:

| Status | Meaning |
|---|---|
| MAPPED | An applicable prefectural correspondence is established |
| OUTSIDE_DOMAIN | The station lies outside the supported prefectural domain |
| UNRESOLVED | The corresponding geographical assignment cannot be established |

The complete correspondence result is:

| Indicator | Result |
|---|---:|
| Historical configurations intersecting the study period | 768 |
| Mapped configurations | 765 |
| Configurations outside the Japanese prefectural domain | 3 |
| Unresolved configurations | 0 |

Institutional geographical references:

- [Hokkaido Government: Administrative subdivisions](https://www.pref.hokkaido.lg.jp/gyosei/shicho/)
- [Hokkaido Government: Historical subprefectural administration](https://www.pref.hokkaido.lg.jp/ss/scs/shichou/sichoutowa.html)
- [Hokkaido Government: Population census and administrative changes](https://www.pref.hokkaido.lg.jp/fs/4/9/9/8/2/6/8/_/27kekkanogaiyou.pdf)

### 12.3. Does every prefecture have a historically referenced observatory?

The investigation examines two distinct temporal domains.

The first extends from 1 January 2008 to 17 December 2026,
encompassing 6,926 calendar days.

The second comprises the 2,599 days belonging to the historically
established FDMA collection calendar.

For both domains, the number of applicable surface observatory
identifiers is calculated independently for every prefecture and
calendar day.

| Indicator | Complete calendar | FDMA collection calendar |
|---|---:|---:|
| Days | 6,926 | 2,599 |
| Prefectures | 47 | 47 |
| Prefecture-day combinations | 325,522 | 122,153 |
| Combinations with at least one referenced station | 325,522 | 122,153 |
| Uncovered combinations | 0 | 0 |
| Geographical reference coverage | 100% | 100% |

An independent calculation of applicable station identifiers
at 470 historical transition dates establishes agreement with
the calculated network totals.

The existence of a geographically continuous reference network
is therefore established over the complete examined domain.

This result concerns station references.

Neither the presence of a station identifier nor the applicability
of its historical metadata establishes that every required
meteorological element was measured on the corresponding day.

### 12.4. How stable is the composition of the network?

The geographical investigation identifies 156 Japanese surface
observatory identifiers within the study period.

Of these, 155 remain continuously referenced within their respective
prefectures.

The remaining station is Asosan, identified by source identifier
821, whose last documented configuration terminates on
11 December 2017.

Its disappearance from the applicable reference reduces the
number of candidate surface observatories in Kumamoto from
four to three.

All other prefectures retain constant station counts and
station identities over the examined period.

The historically stable network contains:

| Stations per prefecture | Number of prefectures |
|---:|---:|
| 1 | 8 |
| 2 | 17 |
| 3 | 8 |
| 4 | 7 |
| 5 | 1 |
| 6 | 2 |
| 7 | 2 |
| 8 | 1 |
| 22 | 1 |
| Total | 47 |

The median prefecture contains two continuously referenced
surface observatories.

Eight prefectures contain only one.

The availability of a geographically sophisticated aggregation
method will not necessarily make its application equally
sophisticated throughout Japan: where only one station contributes,
a weighted arithmetic mean has remarkably little mathematics
left to perform.

### 12.5. Geographical membership is not geographical representativeness

Tokyo provides a particularly useful illustration of the distinction
between administrative membership and population exposure.

Its six continuously referenced observatories are Tokyo, Oshima,
Miyakejima, Hachijojima, Chichijima and Minamitorishima.

All six belong to the same prefectural domain.

This establishes that their observations can be associated with
the same administrative identifier. It does not establish that
an arithmetic mean of their measurements describes the conditions
experienced by Tokyo's inhabitants.

The investigation also identifies Mount Fuji among the seven
continuously referenced observatories assigned to Shizuoka.

Its inclusion in the prefectural reference is geographically
consistent. Its inclusion with an equal statistical weight in
a population exposure indicator would require an entirely
different justification.

An administrative boundary is not a meteorological sampling
design.

The network must consequently be assessed against the scientific
meaning of the explanatory quantities that Japan HeatShield
seeks to construct.

### 12.6. Consequences for historical measurement acquisition

The reference investigation establishes two candidate observation
networks:

- A stable network of 155 surface observatory identifiers.
- A historical network of 156 identifiers, including Asosan.

The stable network is a candidate for the initial analysis because
it limits changes in station identity and geographical membership.

The complete historical network may support subsequent sensitivity
analyses.

These selections concern candidate observation locations.
They do not yet establish measurement completeness, statistical
homogeneity or population representativeness.

Within the FDMA collection calendar, the stable network represents
402,845 theoretical station-day combinations and 1,611,380 possible
measurement slots for the four initially selected meteorological
elements.

Additional observation dates preceding the FDMA collection periods
will be necessary to construct cumulative exposure and lagged
meteorological variables.

Actual observation coverage will be established through acquisition
and validation rather than inferred from the reference inventory.

### 12.7. Reproduction

The geographical investigation introduces two research modules:

| Module | Responsibility |
|---|---|
| `scripts/research/jma_geographical_rules.py` | Deterministic geographical correspondence rules |
| `scripts/research/profile_jma_prefecture_coverage.py` | Historical daily station reference coverage and network stability |

The investigation is reproduced from the previously verified
JMA and FDMA reference resources:

```bash
python -m scripts.research.profile_jma_prefecture_coverage
```

The resulting report is stored locally at:

`data/raw/jma/reference/prefecture-coverage-profile.json`

It preserves resource fingerprints, historical geographical
assignments, daily coverage counts and prefecture-level
coverage summaries.

The investigation does not modify the original institutional
resources.

## 13. From reference coverage to actual meteorological observations

Knowing where a meteorological station is supposed to operate
is useful. Knowing what it has actually measured is considerably
more useful.

The historical reference investigation established the existence
of a stable network of 155 surface observatories covering all
47 Japanese prefectures throughout the study period.

The subsequent observation acquisition concerns the daily minimum,
maximum and mean temperatures, together with daily mean relative
humidity, between 1 April and 30 September of each year from
2008 to 2026.

The inclusion of April provides an initial historical window for
the construction of cumulative heat exposure variables preceding
the earliest FDMA collection periods.

### 13.1. Acquisition and reproducibility

Manually downloading observations for 155 stations would provide
a rather effective demonstration of human perseverance, although
not necessarily of scientific reproducibility.

The HTTP requests generated by the institutional download interface
were therefore examined and reproduced programmatically.

Two calibration experiments established equivalence with previously
inspected meteorological resources and confirmed the possibility
of requesting multiple stations and recurring annual periods.

The historical acquisition was subsequently divided into 26 batches,
each containing at most six stations.

Acquisition was performed sequentially, with a waiting interval
between successive requests within an execution. No automatic
retry mechanism was introduced.

The acquisition tools preserve the original response bytes,
request parameters, resource fingerprints and validation findings.

A resource that fails validation remains available for examination.
Where the failure concerns a documented source representation,
local recovery can be performed without repeating the HTTP request.

The institutional download endpoint is an observed implementation
interface, not a formally established public API contract.
Its behaviour must therefore be reassessed if the source changes.

### 13.2. Actual observation coverage

| Indicator | Result |
|---|---:|
| Verified acquisition batches | 26 |
| Prefectures | 47 |
| Distinct stations | 155 |
| Distinct observation dates | 3,477 |
| Station-days | 538,935 |
| Expected measurement slots | 2,155,740 |
| Available numerical measurements | 2,154,767 |
| Missing measurements | 973 |
| Original CSV resource bytes | 19,233,043 |

Numerical availability reaches approximately 99.9549% of the
examined measurement domain.

The distinction between an available observation and an admissible
analytical observation nevertheless remains necessary.

### 13.3. What is the quality of the acquired measurements?

| JMA quality code | Tmean | Tmax | Tmin | RHmean | Total |
|---|---:|---:|---:|---:|---:|
| 0 | 8 | 8 | 8 | 8 | 32 |
| 1 | 149 | 152 | 153 | 487 | 941 |
| 4 | 258 | 299 | 280 | 1,144 | 1,981 |
| 5 | 1,228 | 2,056 | 1,476 | 1,738 | 6,498 |
| 8 | 537,292 | 536,420 | 537,018 | 535,558 | 2,146,288 |

Approximately 99.5615% of the measurement slots contain observations
classified as normal by the source.

The quality policy established during the pilot investigation
produces the following complete station-day quality profiles.

| Quality policy | Station-days | Domain coverage |
|---|---:|---:|
| Primary: all four elements normal | 534,181 | 99.1179% |
| Sensitivity: all four elements normal or quasi-normal | 537,204 | 99.6788% |

These results concern measurement quality eligibility only.
Historical metadata applicability, statistical continuity and
territorial representativeness require separate assessment.

### 13.4. Are missing measurements uniformly distributed?

| Meteorological element | Missing measurements |
|---|---:|
| Mean temperature | 157 |
| Maximum temperature | 160 |
| Minimum temperature | 161 |
| Mean relative humidity | 495 |
| Total | 973 |

Mean relative humidity accounts for approximately 50.9% of all
missing measurements, despite representing only one quarter of
the requested measurement slots.

Missingness is also unevenly distributed across stations and years.

The year 2019 accounts for 314 missing measurements.
The Mount Fuji observatory, identified by surface station
identifier `639`, accounts for 394.

These concentrations have been established independently.
Their overlap and underlying causes remain to be examined.

A national missingness proportion of 0.045% is reassuring if the
question concerns the national volume of available observations.
It is less informative if the question concerns a particular
station during a particular period.

Consequently, observation availability must also be assessed at
the geographical, temporal and meteorological resolutions
required by the subsequent analytical transformations.

### 13.5. Physical consistency and statistical continuity

The initial numerical inspection returned the following results.

| Diagnostic | Findings |
|---|---:|
| Contradictions between value presence and source quality code | 0 |
| Non-numeric supplied measurements | 0 |
| Non-finite numerical measurements | 0 |
| Minimum temperature greater than maximum temperature | 0 |
| Mean temperature outside the reported temperature bounds | 0 |
| Relative humidity outside the interval [0, 100] | 0 |
| Missing homogeneity fields | 0 |

These elementary consistency checks provide useful evidence
concerning the structure and numerical content of the resources.

They do not establish that the measurement series are statistically
homogeneous.

A station may provide entirely plausible meteorological values
before and after a relocation while exhibiting a discontinuity
in its statistical relationship with the surrounding territory.

The presence of homogeneity information makes this question
investigable. It does not answer it.

### 13.6. Does prefectural membership establish meteorological representativeness?

The acquired network includes mountain observatories, coastal
locations, remote islands and urban measurement sites.

Their inclusion in the same administrative territory does not
make them interchangeable descriptions of human heat exposure.

A temperature measured at the summit of Mount Fuji may be
entirely correct. It would nevertheless require rather inventive
reasoning to treat it as the temperature experienced by the
population of Shizuoka.

The construction of prefectural weather indicators must therefore
be preceded by an examination of station geography, elevation,
measurement continuity and the intended statistical interpretation
of the derived quantities.

The stable acquisition network constitutes an observation inventory,
not a definitive aggregation network.

### 13.7. Reproduction

The following tools implement acquisition planning, HTTP acquisition
and local recovery.

- `scripts/research/jma_acquisition_rules.py`
- `scripts/research/acquire_jma_observations.py`

The acquisition plan can be reproduced without performing a
network request:

```bash
python -m scripts.research.acquire_jma_observations

## 14. From acquired resources to normalised observations

The national acquisition provides 26 original CSV resources
containing approximately 19.2 MB of meteorological information.

These resources establish the availability of the requested
observation domain. They do not yet provide a representation
in which individual observations can be associated with other
statistical sources without an explicit interpretation of
their physical structure.

The normalisation process converts the acquired resources
into individual station-day records while preserving the
original numerical representations, measurement quality codes,
homogeneity numbers and source cell coordinates.

Station identity is resolved from the validated CSV headers
rather than inferred from the order of the requested stations.

A permutation of station columns would preserve both the
dimensions of a spreadsheet and the distribution of its
temperatures. It would also be quite sufficient to attribute
the climate of one part of Japan to another.

### 14.1. National normalisation results

The completed normalisation reproduces the empirical results
of the initial national observation investigation.

| Indicator | Result |
|---|---:|
| Verified source resources | 26 |
| Distinct station identifiers | 155 |
| Distinct observation dates | 3,477 |
| Unique normalised station-days | 538,935 |
| Measurement slots | 2,155,740 |
| Numerically absent measurements | 973 |
| Missing homogeneity fields | 0 |
| Elementary numerical validation violations | 0 |
| Primary quality-eligible station-days | 534,181 |
| Sensitivity quality-eligible station-days | 537,204 |

The normalisation process verifies the uniqueness of the
national station-day keys and reproduces the independently
established measurement quality distributions.

No new HTTP requests are required.

The original institutional resources remain unchanged.

### 14.2. How is missingness distributed?

The distribution of numerically absent measurements differs
substantially across meteorological elements.

| Meteorological element | Missing measurements |
|---|---:|
| Daily mean temperature | 157 |
| Daily maximum temperature | 160 |
| Daily minimum temperature | 161 |
| Daily mean relative humidity | 495 |
| Total | 973 |

Mean relative humidity alone accounts for slightly more than
half of the missing numerical values.

Missingness is also concentrated geographically and temporally.
The Mount Fuji observatory accounts for 394 missing measurement
slots, while the year 2019 accounts for 314 across the complete
network.

These marginal distributions do not establish whether the same
observations account for both concentrations.

Their joint distribution must be examined before conclusions
are drawn about the underlying measurement availability
mechanisms.

### 14.3. Physical representation and reproducibility

The normalised observations are represented as compressed
JSON Lines, with one record per station and observation date.

The research implementation processes the original resources
sequentially and does not retain the complete collection of
normalised records in memory.

The output resources are:

- `normalization/station-days.jsonl.gz`
- `normalization/normalization-report.json`

These paths are relative to the historical daily observation
acquisition directory.

The completed compressed observation resource contains
19,167,031 bytes.

The initial national execution completed in approximately
68.4 seconds on the development machine.

The compressed normalised resource is slightly smaller than
the combined original CSV resources, despite preserving
substantially more explicit provenance information.

Resource SHA-256:

`5707121c1245321e471c1cacf821db60ce80e5ba8cbe1cd438538b644f8392e7`

Uncompressed content SHA-256:

`749e2dc5bafe3251a23183b8ddae79ce00129e6233f4e4f28fe2ac4351c3ef81`

The normalisation report retains the acquisition plan fingerprint,
the original resource fingerprints and the complete numerical
availability and measurement quality profiles.

The publication procedure prevents an existing normalised
resource from being overwritten by a different reproduced result.

This intermediate physical representation serves the historical
investigation. It does not establish a definitive production
storage format.

### 14.4. What remains unresolved?

The normalised records identify the source station associated
with each measurement.

They do not yet identify the applicable historical station
metadata version.

Similarly, the geographical assignment retained from the
acquisition plan remains distinguishable from a geographical
assignment validated for the applicable historical version.

The records preserve element-specific homogeneity numbers
without presuming statistical continuity between successive
measurement periods.

Historical information availability also remains unresolved.

The next investigation must establish the temporal association
between measurements and station metadata, examine the
statistical consequences of documented discontinuities and
determine the conditions under which station observations
may contribute to territorial meteorological indicators.

### 14.5. Reproduction

The national normalisation can be reproduced locally from the
previously acquired and verified historical CSV resources.

    python -m scripts.research.normalize_jma_historical_observations

No network access is required.

## 15. What does the historical association establish?

The national observation dataset contains 538,935 station-day records.
Each record has been associated with one of 699 historical configurations
belonging to 155 surface observatories distributed across the 47
prefectures.

The distinction between an observatory and its successive configurations
is not merely administrative. A thermometer may remain associated with
the same institutional identifier while its location, instrumentation
or measurement conditions change. Treating the identifier as an
invariant description of the measurement process would therefore
discard information that the source has made available to us.

### 15.1. Association integrity

All expected observations were associated without loss or duplication.
The observation cardinality, measurement quality distributions and
eligibility counts established during normalization were preserved.

| Indicator | Result |
|---|---:|
| Station-day observations | 538,935 |
| Distinct station identities | 155 |
| Distinct historical configurations | 699 |
| Distinct prefectures | 47 |
| Measurement slots | 2,155,740 |
| Primary-policy eligible station-days | 534,181 |
| Sensitivity-policy eligible station-days | 537,204 |

The association preserves the candidate inclusive interpretation of
historical source validity periods. Source elevation representations
remain available, but their conversion into canonical elevation
measurements is unresolved.

The availability dates of historical observations and reference
records have not been independently established.

### 15.2. Configuration changes and statistical continuity

The acquisition calendar provides 538,780 comparisons between
successive acquired observations of the same station. Of these,
535,990 concern consecutive calendar days and 2,790 cross seasonal
acquisition gaps.

| Comparison domain | Comparisons | Configuration changes | Homogeneity changes across the four elements |
|---|---:|---:|---:|
| Consecutive calendar days | 535,990 | 216 | 4 |
| Seasonal acquisition gaps | 2,790 | 328 | 32 |
| Total | 538,780 | 544 | 36 |

The 36 element-specific changes occur within nine distinct observation
windows, each concerning a different station and affecting all four
investigated meteorological elements.

Every such window also contains a change of historical configuration.
The remaining 535 observed configuration transitions do not coincide
with a change in the homogeneity numbers of the selected elements.

Configuration history and statistical continuity consequently provide
different information. Replacing either with the other would make
the representation simpler, but not more faithful to its source.

### 15.3. Reconciliation with institutional events

The institutional discontinuity reference contains 413 event records
within the selected station network and the interval bounded by the
first and last acquired dates. Among these records, ten contain
nonzero codes for at least one of the four selected elements.

Nine records correspond to the nine observed homogeneity transition
windows.

| Surface identifier | Institutional event date | First acquired observation at or after the event | Source line |
|---|---|---|---:|
| 778 | 2011-11-17 | 2012-04-01 | 1938 |
| 604 | 2012-06-28 | 2012-06-28 | 756 |
| 784 | 2012-10-04 | 2013-04-01 | 1955 |
| 654 | 2012-11-15 | 2013-04-01 | 1281 |
| 662 | 2014-12-02 | 2015-04-01 | 1344 |
| 768 | 2015-03-05 | 2015-04-01 | 1818 |
| 780 | 2017-03-09 | 2017-04-01 | 1946 |
| 776 | 2017-11-30 | 2018-04-01 | 1900 |
| 897 | 2025-11-20 | 2026-04-01 | 2480 |

A tenth event, recorded for station 909 on 2024-11-27 at source
line 2531, has code 2 for all four selected elements but does not
correspond to an observed change of their homogeneity numbers.

This finding is retained without reinterpretation. The absence of
an observed change does not establish that the documented event is
erroneous, nor does the presence of a nonzero event code establish
that an observation must be rejected.

For eight of the nine reconciled windows, the observations bracket
a seasonal acquisition gap. The institutional event date must
therefore remain distinct from the first subsequently acquired
observation date.

### 15.4. Analytical consequences

No homogenization, interpolation or numerical correction has been
performed as part of this association.

The resulting dataset preserves the information required to identify
whether an analytical operation crosses an observed homogeneity
boundary. Decisions concerning the statistical treatment of these
boundaries remain specific to the intended transformation.

The association establishes that observations can be located in the
prefectural and historical station domains. It does not establish
that an aggregation of those observations describes the thermal
exposure of the corresponding population.

This distinction is particularly important where an administrative
territory contains observatories distributed across islands,
mountainous terrain and densely populated urban areas.

### 15.5. Reproduction

The investigation can be reproduced locally using:

```shell
python -m scripts.research.associate_jma_historical_observations
```

The generated research resources are located under:

`data/raw/jma/observations/daily/historical/association/`

They comprise the associated station-day dataset, the historical
station configuration reference and the association report.

The compressed dataset, its uncompressed representation and the
configuration reference have been independently verified against
their recorded SHA-256 fingerprints. No further HTTP acquisition
is required for this investigation.

## 16. What can prefectural station averages actually describe?

The preceding investigation establishes that historical observations can
be associated with a station configuration and a prefecture. It does
not establish which quantity should be calculated from the stations
belonging to that prefecture.

An equal-weight mean provides a useful starting point precisely because
its assumptions can be stated explicitly. Each eligible station receives
the same weight, irrespective of the area surrounding it, the number
of people living nearby or the geographical conditions under which it
measures the weather.

The resulting quantity describes a selected network of observatories.
Calling it population exposure would not make it so.

### 16.1. Observation domain and quality support

The investigation retains the 538,935 station-day observations acquired
for the 155 selected surface stations. Their geographical aggregation
defines 163,419 prefecture-days, of which 122,153 belong to the FDMA
collection calendar.

For a prefecture $g$, let $S_g$ denote the selected station network.
The subset eligible for element $k$ under quality policy $p$ on date
$t$ is denoted by $S_{g,t,k}^{(p)}$. The joint support is defined by

$$
J_{g,t}^{(p)} = \bigcap_{k=1}^{4} S_{g,t,k}^{(p)}.
$$

Individual and joint coverage are their respective cardinalities
divided by $|S_g|$. In particular, joint coverage cannot exceed the
coverage of any individual element.

Two established quality policies are considered: normal observations
only, and normal or quasi-normal observations. Each is evaluated on
individual element support and on common four-element support.

| Joint station support on the FDMA collection calendar | Primary | Sensitivity |
|---|---:|---:|
| Expected prefecture-days | 122,153 | 122,153 |
| No eligible station | 94 | 22 |
| At least one eligible station | 122,059 | 122,131 |
| All selected stations eligible | 118,628 | 120,786 |
| Nonzero but incomplete support | 3,431 | 1,345 |
| Exactly one eligible station | 21,367 | 21,022 |

The singleton counts overlap the full and partial support categories.
Eight prefectures contain only one station in the selected network;
a full observation vector is consequently not evidence of spatial
redundancy in those prefectures.

The primary policy supplies at least one complete station vector for
99.923% of the prefecture-days on the FDMA collection calendar. The
sensitivity policy increases this proportion to 99.982%. The 72
additional supported prefecture-days represent 76.6% of the 94
prefecture-days without primary joint support.

These are calendar-based counts, not counts of successfully joined
meteorological and emergency transport observations.

### 16.2. Geographical dispersion

The geographical diameter of a prefectural network on date $t$ is
the largest pairwise spherical distance among its applicable station
configurations. Distances use a spherical Earth radius of 6,371 km.
Elevation is not used.

The investigation encountered 369 distinct tuples of historical
station configuration identities. A change of configuration identity
does not necessarily imply a change of geographical coordinates.

| Prefecture | Selected stations | Maximum observed diameter (km) |
|---|---:|---:|
| Tokyo | 6 | 1,863.32 |
| Okinawa | 8 | 840.81 |
| Kagoshima | 7 | 530.92 |
| Hokkaido | 22 | 475.63 |
| Shizuoka | 7 | 130.75 |
| Osaka | 1 | 0.00 |

The eight singleton networks are Akita, Gunma, Kanagawa, Shiga,
Osaka, Nara, Tokushima and Saga.

A network diameter describes the dispersion of its stations, not
the fraction of prefectural territory observed, their proximity to
population centres or their capacity to represent local weather.
A singleton has zero diameter by definition; this is not evidence
of geographical representativeness.

### 16.3. Sensitivity to the removal of one station

For $n$ eligible station values, let $\bar{x}$ be their equal-weight
mean. If $n \geq 2$, the mean after removing station $j$ satisfies

$$
\bar{x}_{-j}-\bar{x} = \frac{\bar{x}-x_j}{n-1}.
$$

Consequently,

$$
\max_j |\bar{x}_{-j}-\bar{x}|
= \frac{\max(\bar{x}-x_{\min},x_{\max}-\bar{x})}{n-1}.
$$

The estimator therefore requires only the sample mean and its extrema.
It is undefined for a singleton because removing the sole observation
leaves an empty support.

The largest observed deletion effects under the primary joint policy
on the FDMA collection calendar are:

| Element | Prefecture | Maximum absolute effect |
|---|---|---:|
| Mean daily temperature | Shizuoka | 6.9167 C |
| Maximum daily temperature | Shizuoka | 6.7333 C |
| Minimum daily temperature | Shizuoka | 7.1667 C |
| Mean daily relative humidity | Yamanashi | 22.50 percentage points |

These are counterfactual changes in an arithmetic mean, not measured
forecast errors or estimates of the contribution of any particular
observatory. No cause or responsible station is inferred from these
maxima.

### 16.4. Comparison of the four descriptive estimators

The following comparisons concern the joint-support estimators under
the primary and sensitivity policies, restricted to the common defined
support of 122,059 prefecture-days on the FDMA collection calendar.

| Element | Mean absolute difference | Maximum absolute difference |
|---|---:|---:|
| Mean daily temperature (C) | 0.009289 | 4.60 |
| Maximum daily temperature (C) | 0.011549 | 5.45 |
| Minimum daily temperature (C) | 0.009717 | 5.75 |
| Mean daily relative humidity (percentage points) | 0.029835 | 14.00 |

A small mean absolute difference does not establish that the choice
of eligibility policy is immaterial for every date. The intended
application concerns heat-related emergency demand, which makes the
behaviour of the estimators under extreme conditions particularly
relevant. The relationship between their largest discrepancies and
observed thermal conditions or emergency demand remains to be examined.

Changing from individual to common four-element support also produces
differences: under the primary quality policy, the largest absolute
differences on the same calendar reach 4.50 C for mean temperature,
5.90 C for maximum temperature, 4.45 C for minimum temperature and
14.00 percentage points for relative humidity.

These comparisons justify retaining the eligibility counts and
estimator definitions alongside the numerical results.

### 16.5. Engineering and reproduction

The investigation uses temporary local SQLite storage to order the
associated observations by prefecture, date and station identity.
The mathematical estimators are independent of this persistence
mechanism. The temporary resource is removed rather than adopted as
a production data store.

The 352-test suite, including 15 new test cases, passed. Static type
checking of the two new source modules, dependency verification,
linting and formatting checks also passed.

The investigation can be reproduced locally using:

```shell
python -m scripts.research.profile_jma_prefecture_indicators
```

The generated resources are located under:

`data/raw/jma/observations/daily/historical/prefecture-indicators/`

They comprise the compressed prefecture-day dataset and the
investigation report. The outputs retain the association resource
fingerprints and the explicit definition of the equal-weight
descriptive estimators. Undefined numerical indicators are not
imputed. No HTTP acquisition is required.

### 16.6. Remaining scientific question

This investigation establishes the feasibility of constructing
descriptive prefectural weather indicators, but it does not select
an exposure estimator.

A population-weighted approach would require a verified geographical
population distribution, historically applicable station positions
and a justified method of assigning population locations to
meteorological observations. These additional requirements are
scientific, not simply computational.

In particular, the availability of a contemporary population map
would not alone establish the validity of its use throughout the
historical study period or at a historical forecast decision time.


## 17. Population-informed indicators: the Tokyo pilot

The [population-weighted investigation](estat.md#12-how-many-inhabitants-does-a-thermometer-represent)
uses the selected six-station Tokyo network and the 2020 population
grid to examine an alternative to equal station weights. Under the
primary joint quality policy, the two candidate indicators differ
by as much as 8.9021 C for daily maximum temperature on dates with
full assigned-population coverage.

The investigation also identifies a distinction between station
coverage and assigned-population coverage. On 27 May 2020, the
primary policy leaves 0.1741% of the assigned population represented;
the sensitivity policy restores full assigned-population support
without changing the geographical assignment.

The implementation retains conditional and full-support indicators
separately. This is a retrospective pilot, under an unverified
coordinate compatibility assumption. It establishes neither the
optimality of the selected network nor the predictive performance
of either aggregation procedure.
