
# JMA Source Anomaly Register

## 1. Purpose

This register documents irregularities, historical changes and unresolved interpretation questions identified during the examination of JMA reference resources and meteorological observations.

Not every finding represents an error in the original data.

A change in measurement capability, for example, may accurately describe the historical development of an observation network while limiting the statistical comparability of successive periods.

The purpose of this register is to make such conditions explicit before they affect the construction of analytical datasets.

## 2. Register overview

| Identifier | Finding | Status |
|---|---|---|
| JMA-001 | Historical station metadata interruptions | Identified |
| JMA-002 | Overlapping historical AMeDAS metadata intervals | Identified |
| JMA-003 | Historical evolution of documented measurement capabilities | Quantified |
| JMA-004 | Repeated identifiers in the contemporary AMeDAS reference | Interpretation pending |
| JMA-005 | Distinct surface observatory identifier representations | Candidate correspondence established |
| JMA-006 | Meteorological regional designations and the prefectural domain | Historical surface network mapping established within the study period; representativeness unresolved |
| JMA-007 | Element-specific meteorological discontinuities | Pilot transition verified; adjustment policy unresolved |
| JMA-008 | Unresolved altitude encoding scale | Characterized; numerical conversion deferred |
| JMA-009 | Quasi-normal meteorological measurements | Quantified; analytical eligibility policy proposed |
| JMA-010 | Alternative institutional station-name representations | Resolved |
| JMA-011 | Concentration of historical meteorological missingness | Quantified; mechanism unresolved |
| JMA-012 | Incomplete transport metadata for one recovered acquisition | Documented |

## 3. Individual findings

### JMA-001: Historical station metadata interruptions

The historical AMeDAS reference contains twelve interrupted metadata transitions.

The historical surface observatory reference contains one such transition.

These interruptions concern the validity intervals established by the reference records. They do not necessarily establish an interruption of the corresponding meteorological measurements.

An observation may therefore exist for a period whose applicable metadata version cannot be established from the inspected reference alone.

**Treatment:** preserve the historical intervals. Do not extend preceding or subsequent metadata versions across an undocumented interruption.

**Status:** identified; consequences for measurement integration remain to be examined.

### JMA-002: Overlapping historical AMeDAS metadata intervals

Three overlapping transitions have been identified in the complete historical AMeDAS reference.

No overlapping transition was identified in the inspected surface observatory reference.

An overlapping validity period may provide several candidate metadata versions for the same station and observation date.

The existence of a station identifier does not resolve this ambiguity.

**Treatment:** retain the conflicting intervals and establish their applicability before assigning a canonical metadata version. Arbitrary selection of the first or last physical record is not authorized.

**Status:** identified; canonical resolution policy remains to be implemented.

### JMA-003: Historical evolution of documented measurement capabilities

The historical AMeDAS reference contains 2,546 transitions involving changes in measurement capability.

The annual reference dates examined between 2008 and 2020 do not establish AMeDAS humidity capability in the inspected metadata.

By July 2021, 209 active station identifiers exhibit documented temperature and humidity capabilities.

By July 2026, the corresponding number is 843.

This finding establishes a substantial change in the documented measurement network.

It does not establish that historical humidity observations were unavailable throughout the wider JMA observation system.

**Treatment:** preserve element-specific measurement capabilities by station metadata version. Unknown capability, established absence of capability and missing observations must remain distinguishable.

**Status:** quantified; historical measurement availability remains to be examined.

### JMA-004: Repeated identifiers in the contemporary AMeDAS reference

The contemporary AMeDAS reference contains 1,316 records associated with 1,286 distinct identifiers.

Thirty identifiers occur twice.

The distinct contemporary identifier set corresponds exactly to the active historical identifier set on 17 December 2026.

The additional physical records do not represent additional distinct identifiers.

The reason for the repeated representations has not yet been established.

**Treatment:** retain all original records. Do not deduplicate on station identifier alone until the distinguishing properties and meanings of the repeated records are understood.

**Status:** identifier-set reconciliation completed; record multiplicity remains to be interpreted.

### JMA-005: Distinct surface observatory identifier representations

The historical surface observatory reference and the discontinuity reference use identifiers with different lengths.

A candidate correspondence based on the last three digits establishes a complete bijection between the 168 identifiers of each inspected reference.

No suffix collision or unmatched identifier was detected.

Of the international identifiers, 167 begin with `47` and one begins with `89`.

The Antarctic observatory constitutes the exception to the predominant prefix.

**Treatment:** preserve both source identifier representations. Restrict the candidate correspondence to the examined reference versions until its semantic applicability has been confirmed.

**Status:** structural correspondence established; unconditional identifier conversion is not authorized.

### JMA-006: Meteorological regional designations and the prefectural domain

The historical surface reference contains 61 distinct regional designations among active stations at the examined dates.

Japan HeatShield uses a geographical outcome domain consisting of 47 prefectures.

The difference reflects the fact that the source regional designations and the analytical administrative domain do not share the same geographical definition.

It would be rather surprising if a meteorological observation network had been organized specifically to facilitate our subsequent database joins.

The surface reference also includes an Antarctic observatory, which lies outside the Japanese prefectural domain.

The pilot observation investigation establishes a documented correspondence between four surface observatories and four prefectures.

| Station | Source identifier | Historical regional designation | Prefecture code |
|---|---|---|---|
| Sapporo | 412 | 石狩支庁 / 石狩振興 | 01 |
| Tokyo | 662 | 東京都 | 13 |
| Osaka | 772 | 大阪府 | 27 |
| Naha | 936 | 沖縄県 | 47 |

The Sapporo observations provide a particularly useful example.

The historical regional designation changes between the 2008 and 2024 configurations, reflecting the administrative reorganization of Hokkaido in 2010.

Neither designation is identical to the prefecture name, 北海道.

A direct comparison of regional names would therefore fail to establish a correspondence that is geographically correct.

The documented mapping covers eight historical station configurations and 309 station-day observations.

All corresponding prefectural identifiers were verified against the original FDMA geographical reference.

| Indicator | Result |
|---|---:|
| Historical station configurations | 8 |
| Station-day observations | 309 |
| Distinct prefectures | 4 |
| Observations without a geographical association | 0 |

The geographical correspondence establishes where the observations were obtained.

It does not establish that the measurements describe the meteorological exposure of everyone living within the corresponding prefecture.

**Treatment:** preserve the original regional designations and associate historical station configurations with independently documented prefectural identifiers. Restrict the established correspondence to the investigated pilot stations. Stations outside the analytical domain must remain distinguishable from unresolved geographical assignments.

**Status:** pilot geographical mapping validated; national mapping, historical boundary compatibility and meteorological representativeness remain to be established.

#### Extension to the complete historical surface network

The geographical investigation was subsequently extended to
the complete surface observatory reference.

Of the 3,054 historical station configurations, 1,128 lack a
regional designation.

All affected configurations terminate no later than
31 December 1989.

None intersects the study period beginning on 1 January 2008.

The missing historical designations therefore do not prevent
geographical assignment within the examined observation domain.

Twenty-eight historical representations of Hokkaido administrative
subdivision names were identified and reconciled with the
corresponding prefectural identifier.

Of the 768 configurations intersecting the study period,
765 are associated with Japanese prefectures and three concern
the Antarctic observatory.

No unresolved geographical assignment remains within the
examined domain.

All 47 prefectures are represented on every one of the
6,926 examined calendar dates.

The corresponding coverage is also complete for the
2,599 days of the historical FDMA collection calendar.

**Treatment:** preserve the original regional designations and
their documented correspondences. Keep missing geographical
information distinguishable from established membership outside
the supported domain.

**Updated status:** historical surface network geographical
mapping established for the examined reference versions and
study period. Meteorological representativeness remains
unresolved.

### JMA-007: Element-specific meteorological discontinuities

The surface discontinuity reference contains 423 event records within the study period.

Of these records, 227 contain non-zero findings for at least one selected meteorological element.

Eleven records contain non-zero codes for each of the selected daily temperature elements, relative humidity and vapour pressure.

The presence of a documented discontinuity does not establish that every measurement associated with the station is invalid.

Its statistical consequences depend on the affected meteorological element and observation period.

The meteorological observations obtained for Tokyo in November and December 2014 provide an opportunity to examine such a discontinuity directly.

On 2 December 2014, the meteorological observation site was moved from Otemachi to Kitanomaru Park.

The station retained its institutional identifier, 662.

The historical reference establishes two successive configurations.

| Configuration | Latitude | Longitude | Applicable pilot period |
|---|---:|---:|---|
| Otemachi | 35.690000 | 139.760000 | 2014-11-01 to 2014-12-01 |
| Kitanomaru | 35.691667 | 139.750000 | 2014-12-02 to 2014-12-31 |

The coordinates are expressed in decimal degrees and rounded here for presentation.

All four selected meteorological variables exhibit a transition in their source homogeneity number on the relocation date.

| Meteorological element | Previous number | Subsequent number |
|---|---:|---:|
| Daily mean temperature | 1 | 2 |
| Daily maximum temperature | 1 | 2 |
| Daily minimum temperature | 1 | 2 |
| Daily mean relative humidity | 1 | 2 |

The transition was identified independently for each meteorological element.

The observations before and after the relocation all carry normal quality codes.

This is precisely why measurement quality and statistical continuity must remain separate concepts.

According to the [JMA 2015 institutional report](https://www.jma.go.jp/jma/kishou/books/hakusho/2015/01-1.html), the change in observation environment was associated with a decrease of approximately 1.4°C in the annual average of daily minimum temperatures.

The thermometer did not necessarily become less reliable. It was simply measuring a somewhat different environment.

An apparent change in the statistical properties of the observation series may therefore result from changes in the conditions of measurement rather than changes in the underlying regional climate.

A further difficulty concerns the representation of homogeneity itself.

The JMA assigns homogeneity numbers independently for each CSV acquisition.

Both July exports, covering 2008 and 2024, contain homogeneity number 1 for every selected measurement.

This numerical equality does not establish statistical continuity between the two periods.

The homogeneity numbers must consequently remain associated with their source resource, station and meteorological element.

**Treatment:** retain the institutional discontinuity codes, historical station configurations and source homogeneity numbers. Do not infer statistical continuity from identical segment numbers appearing in separate exports. No automatic adjustment of historical meteorological values is authorized.

**Status:** pilot relocation and corresponding homogeneity transitions verified; national discontinuity reconciliation and statistical adjustment policy remain unresolved.

**National observation follow-up**

National association identified nine distinct homogeneity transition
windows across nine stations. All four selected meteorological
elements change homogeneity number within each window, and each
window corresponds to one documented institutional event.

A further event at station 909 on 2024-11-27, with code 2 for all
four selected elements, does not correspond to an observed change
of homogeneity number.

These findings establish the need to retain institutional event
records independently of observation homogeneity identifiers.
They do not justify automatic rejection or numerical correction
of the affected measurements.

The documentary association is complete for the selected acquisition
domain. Statistical treatment remains an analytical design question.

### JMA-008: Unresolved altitude encoding scale

The historical surface observatory reference contains an altitude field alongside the geographical coordinates of each station configuration.

The eight configurations associated with the pilot observations contain the following source representations.

| Station | Configuration used in | Raw altitude value |
|---|---|---:|
| Sapporo | 2008 | 172 |
| Sapporo | 2024 | 174 |
| Tokyo | Before relocation | 61 |
| Tokyo | After relocation | 252 |
| Osaka | 2008 | 230 |
| Osaka | 2024 | 230 |
| Naha | 2008 | 281 |
| Naha | 2024 | 281 |

Unlike the coordinate representation, whose conversion is established by the institutional format specification, the numerical scale of the altitude field has not been established with sufficient certainty.

Interpreting the values as tenths of a metre appears plausible.

Under this interpretation, the altitude associated with the relocated Tokyo station would be 25.2 metres, which is consistent with the rounded altitude of 25 metres indicated in the contemporary JMA station directory.

Plausibility is useful when formulating a hypothesis. It is rather less useful when deciding where to place a decimal point in several thousand historical records.

An incorrect interpretation could introduce a systematic error by a factor of ten without violating any elementary numerical type constraint.

Such an error would be particularly troublesome if station altitude were subsequently used to estimate spatial temperature variations.

The original altitude representations have consequently been preserved without conversion.

The normalized altitude field remains null.

**Treatment:** preserve the raw altitude field and its source reference. Do not populate `elevation_m` until the numerical scale and applicable measurement definition have been established. Coordinates and historical validity intervals may be normalized independently.

**Status:** characterized; altitude conversion remains deferred pending additional institutional evidence.

### JMA-009: Quasi-normal meteorological measurements

The three pilot resources contain 1,236 numerical meteorological measurements associated with 309 station-day observations.

Of these measurements, 1,234 carry quality code 8 and two carry quality code 5.

Both quasi-normal measurements describe Naha on 14 July 2008.

| Meteorological element | Reported value | Quality code |
|---|---:|---:|
| Daily maximum temperature | 32.4°C | 5 |
| Daily minimum temperature | 26.4°C | 5 |

According to the JMA quality definitions, code 5 indicates that some of the source measurements required to calculate the statistic are absent, within the permitted limits.

The reported values satisfy the physical constraints tested during the pilot inspection.

The finding does not therefore establish a contradiction in the meteorological observations.

Nor does it constitute an error in the original resource. On the contrary, the source provides precisely the information required to identify the limitation.

The proposed initial quality policy distinguishes an analysis restricted to normal measurements from a sensitivity analysis admitting quasi-normal measurements.

| Policy | Eligible measurements | Eligible complete station-days |
|---|---:|---:|
| Primary | 1,234 | 308 |
| Sensitivity | 1,236 | 309 |

The difference concerns one station-day, representing approximately 0.32% of the pilot observations.

This result does not establish that quasi-normal observations occur with the same frequency throughout the Japanese meteorological archive.

It also provides no evidence that their inclusion or exclusion has a negligible effect on predictive performance.

**Treatment:** preserve the numerical values, quality codes and associated source metadata. Distinguish their institutional interpretation from their analytical eligibility under the proposed quality policies. No reconstruction or numerical correction is authorized solely on the basis of quality code 5.

**Status:** quantified; primary and sensitivity eligibility policies proposed, with national coverage and scientific consequences remaining to be assessed.

See the [JMA data quality policy](jma-data-quality-policy.md) for the applicable analytical conditions.

### JMA-010: Alternative institutional station-name representations

During historical observation acquisition, three station names
returned by the JMA download service differed from those contained
in the historical surface observatory reference.

| Surface identifier | International identifier | Historical name | CSV name |
|---|---|---|---|
| 646 | 47646 | 館野 | つくば（館野） |
| 690 | 47690 | 日光 | 奥日光（日光） |
| 945 | 47945 | 南大東島 | 南大東（南大東島） |

The correspondences were independently confirmed using
institutional station identifiers and observation services.

Supporting references:

- [JMA institutional station identifier table](https://www.data.jma.go.jp/suishin/jyouhou/pdf/499.pdf)
- [Tateno observation service](https://www.data.jma.go.jp/stats/etrn/index.php?block_no=47646&prec_no=40)
- [Nikko observation service](https://www.data.jma.go.jp/stats/etrn/view/annually_s.php?block_no=47690&prec_no=41)
- [Minamidaito observation service](https://www.data.jma.go.jp/stats/etrn/index.php?block_no=47945&prec_no=91)

The discrepancy concerns the representation of station identity.
It does not establish a geographical relocation or a change
in measurement conditions.

**Treatment:** authorize the three documented correspondences
explicitly. Require the historical reference to confirm the
expected station identity and reject conflicting candidates.

The original station names remain recoverable.

Generalized removal of parenthetical expressions, approximate
string matching and unsupported name substitution are not authorized.

**Status:** resolved for the acquired resources.

### JMA-011: Concentration of historical meteorological missingness

The acquired resources contain 973 absent numerical measurements
across 2,155,740 expected measurement slots.

| Characteristic | Missing measurements |
|---|---:|
| Mean temperature | 157 |
| Maximum temperature | 160 |
| Minimum temperature | 161 |
| Mean relative humidity | 495 |
| Station 639 (Mount Fuji) | 394 |
| Year 2019 | 314 |

The station-specific and year-specific counts describe different
dimensions of missingness and must not be added together.

The absence of these measurements is compatible with the supplied
source quality information.

Their underlying causes have not yet been established.

**Treatment:** preserve missing values, associated source quality
codes and geographical and temporal identities. Assess the
consequences separately for each proposed analytical transformation.

Automatic interpolation is not authorized by the observed
national availability proportion.

**Status:** quantified; missingness mechanisms and consequences
for territorial indicators remain under investigation.

### JMA-012: Incomplete transport metadata for one recovered acquisition

The original acquisition of `batch-0008` completed its HTTP and
response-type checks but failed during station-name validation.

The response bytes and request body were preserved. However, the
initial acquisition implementation had not yet persisted all
HTTP response metadata independently of the validation outcome.

The exact UTC retrieval timestamp and complete Content-Disposition
header could not subsequently be recovered.

The resource was validated locally after the station-name
correspondence documented under JMA-010 had been established.

Resource SHA-256:

`faf6b51ae89b06d8d3cb31d27bde94488be0c6297821c9b234784294a3e3738a`

| Property | Result |
|---|---|
| Batch identifier | batch-0008 |
| Resource size | 744,717 bytes |
| HTTP status established by the original execution | 200 |
| Exact UTC retrieval timestamp | Unavailable |
| Complete Content-Disposition header | Unavailable |
| Resource validation after recovery | Successful |
| Additional HTTP requests during recovery | 0 |

The original JMA download timestamp remains present in the
CSV resource.

It must not be substituted for an unavailable local HTTP
retrieval timestamp.

**Treatment:** preserve the incomplete transport provenance
explicitly. Subsequent acquisitions persist HTTP response
metadata before structural validation.

**Status:** documented; exact missing transport metadata
cannot be reconstructed from the preserved resource alone.

## 4. General treatment principles

Original reference records must remain recoverable.

Historical station metadata must not be replaced by contemporary metadata solely because the station identifier remains unchanged.

Structural inconsistencies must not be resolved through undocumented record selection.

An unknown measurement capability must not be converted into an established absence of capability.

Documented discontinuities must not be treated as automatic evidence of invalid observations.

Geographical, temporal and statistical eligibility must be assessed separately.

The numerical presence of a measurement does not establish the completeness of the information from which it was calculated.

Institutional quality information must remain distinguishable from the analytical eligibility policy applied by Japan HeatShield.

An unresolved physical unit or numerical scale must not be replaced by an apparently plausible interpretation.

The ability of a value to satisfy a numerical validation rule does not establish the correctness of its physical meaning.

Finally, administrative membership does not establish meteorological representativeness.

A station may be correctly identified, geographically located and statistically admissible while remaining unsuitable for the estimation of population exposure across an entire prefecture.

## 5. Reproduction

The documented findings were established through the reference inspection, observation normalization and geographical reconciliation tools maintained under `scripts/research/`.

The institutional reference investigation produces the following reports:

- `physical-inspection-report.json`
- `amedas-history-profile.json`
- `surface-history-profile.json`
- `surface-discontinuity-profile.json`
- `network-reconciliation-report.json`
- `prefecture-coverage-profile.json`

The pilot observation investigation can be reproduced by executing the following modules from the repository root:

```bash
python -m scripts.research.inspect_jma_observations
python -m scripts.research.resolve_jma_pilot_stations
python -m scripts.research.normalize_jma_pilot_reference
python -m scripts.research.normalize_jma_pilot_observations
python -m scripts.research.map_jma_pilot_prefectures
python -m scripts.research.assess_jma_pilot_quality
python -m scripts.research.profile_jma_prefecture_coverage
```

The corresponding report paths within `data/raw/jma/observations/daily/pilot/` are:

- `pilot-observation-inspection-report.json`
- `pilot-station-resolution-report.json`
- `pilot-reference-normalization-report.json`
- `pilot-observation-normalization-report.json`
- `pilot-prefecture-mapping-report.json`
- `pilot-quality-assessment-report.json`

The reference and observation normalization results establish the following pilot baseline.

| Indicator | Result |
|---|---:|
| Original meteorological exports | 3 |
| Distinct station identifiers | 4 |
| Historical configurations used | 8 |
| Station-day observations | 309 |
| Meteorological measurement slots | 1,236 |
| Normal measurements | 1,234 |
| Quasi-normal measurements | 2 |
| Missing measurements | 0 |
| Detected physical constraint violations | 0 |
| Unresolved pilot station assignments | 0 |
| Ambiguous pilot station assignments | 0 |
| Geographically mapped station-days | 309 |
| Distinct mapped prefectures | 4 |
| Element-specific homogeneity transitions | 4 |

The reports are based on the institutional resource versions identified in the [JMA source investigation](jma.md).

The proposed analytical treatment of the measurement quality findings is described in the [JMA data quality policy](jma-data-quality-policy.md).

These results establish the feasibility of the investigated transformations within the pilot scope.

They do not establish national meteorological coverage, the representativeness of territorial indicators or the admissibility of a production analytical dataset.

The findings must be reassessed when the corresponding institutional resources change.
