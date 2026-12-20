
# JMA Source Anomaly Register

## 1. Purpose

This register documents irregularities, historical changes and unresolved interpretation questions identified during the examination of JMA reference resources.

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
| JMA-006 | Meteorological regional designations and the prefectural domain | Geographical mapping pending |
| JMA-007 | Element-specific meteorological discontinuities | Profiled; treatment pending |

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

The surface reference also includes an Antarctic observatory, which lies outside the Japanese prefectural domain.

**Treatment:** preserve the original regional designations and establish an independently documented station-to-prefecture mapping. Stations outside the analytical domain must remain distinguishable from unresolved geographical assignments.

**Status:** identified; canonical geographical mapping remains to be established.

### JMA-007: Element-specific meteorological discontinuities

The surface discontinuity reference contains 423 event records within the study period.

Of these records, 227 contain non-zero findings for at least one selected meteorological element.

Eleven records contain non-zero codes for each of the selected daily temperature elements, relative humidity and vapour pressure.

The presence of a documented discontinuity does not establish that every measurement associated with the station is invalid.

Its statistical consequences depend on the affected meteorological element and observation period.

**Treatment:** retain source event codes and associate them with the relevant station, period and meteorological element. Establish the analytical consequences before applying corrections or exclusions.

**Status:** profiled; measurement-level treatment remains to be established.

## 4. General treatment principles

Original reference records must remain recoverable.

Historical station metadata must not be replaced by contemporary metadata solely because the station identifier remains unchanged.

Structural inconsistencies must not be resolved through undocumented record selection.

An unknown measurement capability must not be converted into an established absence of capability.

Documented discontinuities must not be treated as automatic evidence of invalid observations.

Geographical, temporal and statistical eligibility must be assessed separately.

## 5. Reproduction

The findings are established through the reference inspection and reconciliation tools maintained under `scripts/research/`.

The corresponding reports are:

- `physical-inspection-report.json`
- `amedas-history-profile.json`
- `surface-history-profile.json`
- `surface-discontinuity-profile.json`
- `network-reconciliation-report.json`

The reports are generated from the resource versions identified in the [JMA source investigation](jma.md).

The findings must be reassessed when the corresponding institutional resources change.
