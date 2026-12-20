
# Japan HeatShield: Initial Design Review

## 1. Purpose

This review assesses the internal consistency and
implementation readiness of the initial scientific
and software design.

It does not establish empirical data feasibility,
predictive performance or operational readiness.

## 2. Review scope

- Project charter.
- System requirements.
- Mathematical framework.
- Functional decomposition.
- Domain model.
- Software architecture.
- Data contracts.
- Scientific validation strategy.
- Architecture decision records.

## 3. Review findings

| ID | Finding | Resolution |
| --- | --- | --- |
| DR-001 | Architectural dependency consistency | Preserve application-mediated access to external resources |
| DR-002 | Historical revision identity | Explicit version-aware identities and availability metadata |
| DR-003 | Feature and target isolation | Explicit inference input restrictions |
| DR-004 | Model comparison eligibility | Report prediction availability and common evaluation subsets |
| DR-005 | Zero-rate Poisson baselines | Define the degenerate boundary distribution |
| DR-006 | Documentation diagram syntax | Use standard GitHub-compatible Mermaid blocks |
| DR-007 | Documentation discoverability | Provide a technical documentation index in the README |

## 4. Outstanding feasibility questions

| ID | Question |
| --- | --- |
| FQ-001 | Historical FDMA outcome coverage |
| FQ-002 | Actual geographical and temporal resolution |
| FQ-003 | Historical reporting definition consistency |
| FQ-004 | Meteorological station coverage and representativeness |
| FQ-005 | Demographic dataset compatibility |
| FQ-006 | Historical publication and revision availability |
| FQ-007 | Archived meteorological forecast availability |
| FQ-008 | Source usage and redistribution conditions |
| FQ-009 | Storage and computational resource requirements |
| FQ-010 | Sufficient independent scientific evaluation periods |

These questions must be investigated during the next
development phase.

## 5. Implementation restrictions

- Candidate schemas must not be treated as verified
  institutional source schemas.
- Forecast horizons remain conditional on information
  availability.
- Statistical model superiority remains unestablished.
- Scientific assumptions require empirical assessment.
- No operational readiness claim is supported.

## 6. Exit criteria

Phase 1 may be closed when:

- The design documents are present and internally
  consistent.
- The principal architectural decisions are recorded.
- Identified design corrections are incorporated.
- Documentation is accessible from the repository.
- Automated software quality checks succeed.
- Outstanding empirical feasibility questions are
  explicitly documented.

## 7. Conclusion

The initial design establishes a provisional foundation
for institutional data investigation and incremental
implementation.

Proceed to Phase 2 after completing the exit criteria.

Implementation decisions may be revised in response
to empirical evidence.

## 8. Empirical follow-up: FDMA historical investigation

**Checkpoint: 19 December 2026**

The initial design review retained several open questions concerning the availability of the primary outcome, its geographical and temporal resolution, and the consistency of historical reporting.

The FDMA investigation provides the first empirical evidence against which these design assumptions can be assessed.

Nineteen annual workbooks have been acquired, covering collection seasons from 2008 to 2026. Their 85 monthly worksheets have been classified into three source schema families.

The primary outcome fields are common to the identified families.

Exhaustive validation of the 2024 and 2025 seasons establishes complete daily coverage of the 47 prefectures over their respective collection periods. Both datasets satisfy the tested observation identity, count validity and classification reconciliation constraints.

Their combined 14,382 observations represent 198,088 reported transports.

This evidence supports retaining the proposed daily prefecture-level outcome representation.

It does not establish the completeness of the remaining historical seasons. Preliminary examination has revealed discrepancies between expected observation counts and physical worksheet dimensions, particularly in the 2010-2013 workbooks.

The historical archive also demonstrates that source schemas are not immutable. Statistical classifications change, geographical identifiers may have heterogeneous physical representations, and a spreadsheet may contain values that are not associated with identified statistical fields.

These findings support the architectural separation between source-specific parsing, canonical domain representations and independent validation.

No architectural replacement is justified by the evidence obtained so far.

| Design question | Empirical status |
|---|---|
| Existence of the primary outcome | Established |
| Daily prefecture-level representation | Established for the validated seasons |
| Historical schema identification | Completed for the acquired archive |
| Complete historical observation coverage | Partially established |
| Historical semantic consistency | Further investigation required |
| Meteorological integration | Not established |
| Demographic integration | Not established |
| Historical information availability | Not established |
| Operational forecasting feasibility | Not established |

The next investigation will extend observation-level validation to the remaining seasons before determining the usable historical sample.

See the [institutional data source investigation](data-sources/README.md), the [FDMA source assessment](data-sources/fdma.md) and the [FDMA anomaly register](data-sources/fdma-source-anomalies.md).

## 9. Empirical follow-up: Historical FDMA observation audit

The historical audit extends the initial assessment of the primary outcome to all nineteen acquired collection seasons.

Of the 122,153 expected observations, 120,262 contain admissible reported transport counts.

The remaining difference consists of 1,503 absent observation keys and 388 identifiable observations without a reported total.

The latter records contain complete and concordant supplementary classifications, establishing a candidate deterministic reconstruction under explicit assumptions.

The historical investigation also identified seventeen observations with contradictory daily classifications.

These findings do not require a replacement of the initial software architecture. They require a more precise representation of source information and normalized values.

### 9.1. Design refinements

| Identifier | Refinement |
|---|---|
| DR-008 | Distinguish reported and reconstructed observation values |
| DR-009 | Preserve supplementary classification findings independently of primary outcome validity |
| DR-010 | Distinguish structural admissibility from scientific sample eligibility |
| DR-011 | Require explicitly scoped reconstruction policies and supporting lineage |

These refinements are reflected in the domain model and canonical data contracts.

### 9.2. Feasibility assessment

Daily prefecture-level outcome representation is established across the historical archive.

Twelve consecutive collection seasons, from 2015 to 2026, provide complete reported target coverage.

The proposed initial modelling resolution can therefore be retained.

However, neither the final analytical period nor the operational forecasting scope can yet be established.

The remaining investigations concern meteorological and demographic compatibility, historical publication delays, revisions and information availability.

No statistical model has been fitted or evaluated.

### 9.3. Implementation consequences

The source-specific investigation tools establish the empirical basis of the forthcoming production components.

The data engineering implementation must preserve original resource versions, apply only authorized transformations and retain quality information throughout dataset construction.

The proposed reconstruction mechanism must be tested independently before being used to construct an accepted analytical dataset.

See the [FDMA investigation](data-sources/fdma.md), [anomaly register](data-sources/fdma-source-anomalies.md) and [data quality policy](data-sources/fdma-data-quality-policy.md).

## 10. Empirical follow-up: FDMA historical information availability

Checkpoint: 20 December 2026

The historical outcome audit establishes the existence of daily
prefecture-level transport observations.

The subsequent publication investigation examines whether these
observations can also be regarded as historically available
predictive information.

Four preliminary weekly publications from the 2026 collection
season were compared with the corresponding archived observations.

Of the 188 prefecture-week comparisons, 134 exhibit non-zero
statistical revisions.

The cumulative net revision is 461, whereas the cumulative
absolute revision is 729.

A separate comparison with the final monthly publication for
July 2026 establishes exact agreement for all 31 national daily
totals.

This agreement does not establish the historical availability of
individual daily prefectural observations.

### 10.1. Design refinements

| Identifier | Refinement |
|---|---|
| DR-012 | Preserve successive statistical representations of the same observation domain |
| DR-013 | Associate availability evidence with the corresponding statistical version and observation resolution |
| DR-014 | Restrict the initial operational model to historically admissible predictive information |
| DR-015 | Distinguish the availability requirements of predictive inputs, historical training targets and subsequent evaluation targets |

These refinements are reflected in the mathematical framework,
data contracts and scientific evaluation protocol.

### 10.2. Feasibility assessment

Daily prefecture-level outcomes remain suitable candidates for
retrospective statistical analysis and predictive evaluation,
subject to the established quality and eligibility policies.

However, their historical availability as recent predictive inputs
has not been established.

The initial operational model therefore excludes daily autoregressive
transport variables and recent outcome moving averages.

The introduction of historically available weekly or monthly
surveillance statistics remains a possible extension.

Its feasibility depends on the availability of sufficiently
documented historical publications and statistical versions.

The historical FDMA investigation is complete within the scope
required for the initial modelling approach.

### 10.3. Implementation consequences

The findings reinforce the existing architectural decisions
concerning immutable artifact versioning and point-in-time
information integrity.

No replacement of the initial software architecture is required.

The production data pipeline must preserve statistical versions,
source provenance and sufficient information availability metadata.

Feature construction must propagate the availability constraints
associated with contributing information items.

The remaining feasibility investigations concern meteorological
observations, demographic characteristics, heat stress indicators
and archived meteorological forecasts.

See the [FDMA historical information availability investigation](data-sources/fdma-information-availability.md).

## 11. Empirical follow-up: JMA meteorological reference investigation

Checkpoint: 20 December 2026

The FDMA investigation establishes the existence of a
daily prefecture-level statistical outcome.

The meteorological investigation must establish whether
weather measurements can support the construction of
explanatory quantities at the same geographical and
temporal resolution.

The reference investigation identifies a first difficulty:
the properties of meteorological stations are not constant
over time.

The historical AMeDAS reference contains 8,755 metadata
versions associated with 1,868 station identifiers.

The historical surface observatory reference contains
3,054 metadata versions associated with 168 identifiers.

Changes in location, instrumentation and documented
measurement capability occur without necessarily changing
station identity.

The historical AMeDAS reference also establishes a substantial
increase in documented humidity measurement capability
during the recent portion of the study period.

The surface discontinuity reference demonstrates that
changes affecting the statistical interpretation of
meteorological measurements must be considered separately
for each meteorological element.

The initial domain representation must therefore distinguish
properties that were previously grouped under station metadata.

### 11.1. Design refinements

| Identifier | Refinement |
|---|---|
| DR-016 | Distinguish station identity, source identifiers and historical station metadata versions |
| DR-017 | Require an established temporal association between station observations and applicable metadata versions |
| DR-018 | Represent measurement capability independently of actual observation availability |
| DR-019 | Preserve original meteorological geographical designations independently of canonical prefecture assignments |
| DR-020 | Preserve element-specific meteorological discontinuity information |
| DR-021 | Restrict source identifier correspondences to their established reference scope |

These refinements are reflected in the domain model and
the revised DC-004 and DC-005 data contracts.

They do not require a replacement of the initial software
architecture.

### 11.2. Feasibility assessment

| Design question | Empirical status |
|---|---|
| Availability of historical station references | Established |
| Historical station metadata representation | Established for the inspected resources |
| Historical and contemporary AMeDAS identifier consistency | Established for the examined reference date |
| Surface reference identifier correspondence | Structural bijection established; semantic confirmation pending |
| Historical measurement capabilities | Partially established |
| Actual historical meteorological observation coverage | Not established |
| Station-to-prefecture geographical mapping | Not established |
| Prefectural meteorological representativeness | Not established |
| Historical availability of meteorological predictive information | Not established |

The surface observatory network constitutes a candidate
for the initial acquisition of historical temperature
and humidity measurements.

Its suitability remains conditional on actual measurement
coverage, quality and geographical distribution.

The reference investigation does not establish a final
meteorological observation network or aggregation procedure.

Consequently, FQ-004 remains open.

### 11.3. Implementation consequences

The canonical meteorological reference must preserve
station identities independently of their historical
metadata versions.

Temporal association must be validated rather than inferred
solely from station identifiers.

Source identifier reconciliation, capability interpretation
and geographical mapping must retain their supporting
reference resources and transformation rules.

Documented measurement discontinuities must remain recoverable
during the construction and evaluation of analytical datasets.

The next investigation concerns actual meteorological
observations, their physical representation, quality
information and historical coverage.

See the [JMA source investigation](data-sources/jma.md)
and the [JMA source anomaly register](data-sources/jma-source-anomalies.md).

