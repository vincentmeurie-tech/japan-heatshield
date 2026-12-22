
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

## 12. Empirical follow-up: JMA meteorological observation pilot

Checkpoint: 21 December 2026

### 12.1. From station references to actual measurements

Knowing where a meteorological station is located is useful.
Knowing what it measured is rather more useful to a statistical
model intended to explain the consequences of heat.

The reference investigation established the existence of
historical station metadata. It did not establish the existence
of the corresponding meteorological observations.

Three original JMA daily observation exports were therefore
acquired and examined.

Two resources describe July 2008 and July 2024 for four
surface observatories located in Sapporo, Tokyo, Osaka and Naha.

The third covers November and December 2014 for Tokyo,
encompassing a documented station relocation.

The purpose of this additional resource was to examine whether
the historical metadata representation could accommodate
a change in measurement location without changing station
identity.

| Indicator | Result |
|---|---:|
| Original observation resources | 3 |
| Distinct stations | 4 |
| Historical station versions | 8 |
| Station-day observations | 309 |
| Meteorological measurement slots | 1,236 |
| Normal-quality measurements | 1,234 |
| Quasi-normal measurements | 2 |
| Missing measurements | 0 |
| Physical constraint violations | 0 |
| Unresolved historical station assignments | 0 |
| Ambiguous historical station assignments | 0 |
| Unresolved prefecture assignments | 0 |

All 309 station-day observations could be associated with an
applicable historical station metadata version.

Their geographical assignments were established against the
previously inspected FDMA prefecture reference.

The observation, historical identity and geographical
representations are therefore compatible within the examined
pilot domain.

### 12.2. What does measurement quality establish?

Of the 1,236 examined measurements, 1,234 carry the JMA
normal-quality classification.

The remaining two concern the maximum and minimum temperatures
reported for Naha on 14 July 2008.

Both values are physically admissible. Both carry a quasi-normal
quality classification.

The distinction matters because a numerical value can satisfy
all elementary physical constraints without having been
obtained under entirely satisfactory measurement conditions.

The examination also establishes a change in the statistical
homogeneity identifiers of all four selected meteorological
elements in Tokyo on 2 December 2014.

This date corresponds to the transition between two historical
station metadata versions.

All 244 measurements in the corresponding pilot resource
nevertheless carry the normal-quality classification.

A measurement series may consequently contain individually
valid observations without constituting a statistically
homogeneous historical series.

The production representation must preserve both properties.

### 12.3. Design refinements

| Identifier | Refinement |
|---|---|
| DR-022 | Preserve source measurement quality independently for each meteorological element |
| DR-023 | Distinguish measurement preservation from analytical eligibility |
| DR-024 | Preserve statistical homogeneity information within its established source scope |
| DR-025 | Prevent unsupported normalisation of geographical metadata |
| DR-026 | Preserve the evidence supporting historical station-to-prefecture assignments |

These refinements are reflected in the domain model and the
revised DC-004 and DC-005 data contracts.

The findings confirm the value of the existing separation
between source-specific interpretation, canonical representation
and analytical dataset construction.

No replacement of the initial software architecture is required.

### 12.4. Feasibility assessment

| Design question | Empirical status |
|---|---|
| Acquisition of historical daily temperature and humidity observations | Established for the pilot resources |
| Interpretation of daily observation CSV structure | Established for the inspected exports |
| Preservation of element-specific quality information | Established for the inspected exports |
| Historical station version assignment | Established for all pilot observations |
| Geographic assignment to the prefectural domain | Established for the four pilot stations |
| Interpretation of geographical coordinates | Established for the inspected surface records |
| Normalisation of surface reference elevation values | Unresolved |
| Historical discontinuity representation | Demonstrated for the Tokyo relocation |
| Nationwide historical measurement coverage | Not established |
| Prefectural meteorological representativeness | Not established |
| Historical availability of meteorological predictive information | Not established |

The pilot investigation establishes that historical daily
temperature and humidity measurements can be interpreted and
associated with the required geographical and temporal
references within the examined observation domain.

It does not establish that the same coverage exists for all
47 prefectures throughout the intended study period.

Nor does the geographical assignment of a station establish
that its measurements describe the exposure of the population
living in the corresponding prefecture.

A prefecture code attached to a thermometer does not increase
the territory that the thermometer observes.

FQ-004 therefore remains open.

### 12.5. Implementation consequences

The research tools demonstrate the feasibility of preserving
original measurement values, source quality information,
historical station identity and geographical correspondence.

The pilot normalisation reports remain research artifacts.
Their successful generation does not establish acceptance of
a production meteorological dataset.

The production pipeline must preserve these distinctions
and enforce the applicable canonical contracts.

At this checkpoint, the repository test suite contains
204 passing tests.

These tests provide evidence concerning the behaviour of
the implemented validation and investigation tools.

They do not establish the geographical representativeness
of the observation network or the predictive value of the
meteorological variables.

### 12.6. Next scientific investigation

The outcome investigated by Japan HeatShield is defined at
prefecture level. The meteorological observations examined
so far are defined at station level.

These quantities cannot be combined meaningfully without
establishing what the resulting meteorological indicators
are intended to represent.

The next investigation will therefore examine the geographical
distribution of candidate surface observatories, the construction
of prefectural meteorological indicators and the conditions
under which their historical coverage can be considered
sufficient.

The large-scale acquisition strategy will be determined
by this assessment.

See the [JMA source investigation](data-sources/jma.md),
the [JMA source anomaly register](data-sources/jma-source-anomalies.md)
and the [JMA data quality policy](data-sources/jma-data-quality-policy.md).

## 13. Empirical follow-up: Historical meteorological network coverage

Checkpoint: 21 December 2026

### 13.1. Feasibility assessment

The geographical investigation establishes the existence of
a continuously referenced surface observatory network covering
the complete Japanese prefectural domain.

All 325,522 prefecture-day combinations in the examined
calendar have at least one applicable station reference.

This result also holds for all 122,153 combinations belonging
to the historical FDMA collection calendar.

The investigation identifies 155 station identifiers that remain
continuously referenced within their respective prefectures.

Of the 768 historical station configurations intersecting the
study period, 765 are associated with Japanese prefectures
and three are located outside the supported geographical domain.

No unresolved geographical assignment was identified.

The independently calculated network totals agree at all
470 examined historical transition dates.

| Design question | Empirical status |
|---|---|
| Historical surface network geographical mapping | Established |
| Daily prefectural reference coverage | Complete over the examined domain |
| Stable historical station identity support | Established for 155 identifiers |
| Historical measurement completeness | Not established |
| Population exposure representativeness | Not established |
| Final geographical aggregation procedure | Not established |
| Historical availability of predictive meteorological information | Not established |

FQ-004 is therefore partially resolved.

### 13.2. Implementation consequences

The existing canonical contracts accommodate the established
geographical correspondences and historical station versions.

No additional contract or architectural change is required
at this checkpoint.

The implemented research tools separate deterministic
geographical interpretation, temporal coverage calculation
and external resource access.

At this checkpoint, 243 repository tests pass.

The next development stage will examine the actual temperature
and humidity measurements associated with the candidate network.

The geographical investigation supports their acquisition.
It does not establish their scientific suitability in advance.

## 14. Empirical follow-up: National JMA historical acquisition

Checkpoint: 21 December 2026

### 14.1. From reference coverage to actual observations

The geographical investigation established that the historical
surface observatory reference provides complete coverage of the
47 Japanese prefectures throughout the study period.

It remained to establish whether the corresponding meteorological
observations could actually be acquired.

The distinction is not entirely academic. A station appearing
in an institutional reference is of limited assistance to a
statistical model if its measurements cannot be obtained.

The national acquisition examined the recurring period from
1 April to 30 September for each year between 2008 and 2026.

The acquisition domain comprises:

| Indicator | Result |
|---|---:|
| Prefectures | 47 |
| Stable station identifiers | 155 |
| Distinct observation dates | 3,477 |
| Station-days | 538,935 |
| Meteorological measurement slots | 2,155,740 |
| Original CSV resources | 26 |
| Original resource bytes | 19,233,043 |

All twenty-six resources were acquired and subsequently verified.

The completeness of the acquisition domain establishes that the
requested observation keys and measurement slots are represented
in the acquired resources. It does not imply that every slot
contains an available and scientifically admissible measurement.

### 14.2. Numerical availability and measurement quality

The initial national numerical examination establishes the
following measurement quality distribution.

| Source quality code | Measurement slots |
|---|---:|
| 0 | 32 |
| 1 | 941 |
| 4 | 1,981 |
| 5 | 6,498 |
| 8 | 2,146,288 |
| Total | 2,155,740 |

A total of 973 measurement slots contain no numerical value.

Numerical availability reaches 99.9549%, while measurements
classified as normal represent 99.5615% of the requested domain.

When eligibility is assessed jointly for all four meteorological
elements, the resulting station-day coverage is slightly lower.

| Quality policy | Complete station-days | Proportion |
|---|---:|---:|
| Normal measurements only | 534,181 | 99.1179% |
| Normal and quasi-normal measurements | 537,204 | 99.6788% |

The inclusion of quasi-normal measurements consequently makes
3,023 additional complete station-day vectors eligible under
the sensitivity policy.

No violations were identified in the examined elementary
numerical constraints. Temperature bounds, relative humidity
bounds and the correspondence between numerical availability
and source quality information were consistent throughout
the inspected resources.

Missingness is nevertheless unevenly distributed.

The Mount Fuji observatory alone accounts for 394 of the
973 missing measurement slots. Mean relative humidity accounts
for 495 missing values across the complete network.

A national availability rate approaching 100% is therefore
rather reassuring until one attempts to use a particular
meteorological element at a particular location.

The analytical consequences of this concentration must be
examined before adopting a territorial aggregation procedure.

The initial numerical examination was conducted as an exploratory
research operation.

The subsequent national normalisation has reproduced its
numerical availability, measurement quality and station-day
eligibility results through a version-controlled implementation.

The corresponding normalised resource and validation report
preserve the observations and their supporting provenance.

### 14.3. Engineering findings

The acquisition investigation demonstrates the importance
of distinguishing resource acquisition from resource validation.

Three acquired resources initially failed station-name
resolution because the meteorological export interface and
historical reference resources used different documented
representations of the same station names.

The original response bytes were preserved.

All three resources were subsequently validated through offline
recovery without repeating their HTTP requests.

The investigation also exposed a weakness in the initial
persistence strategy. HTTP response metadata was not fully
persisted independently of the structural validation outcome.

For one recovered resource, the exact retrieval timestamp
and complete content disposition header could not subsequently
be recovered.

These properties remain explicitly identified as unavailable
or incomplete rather than being reconstructed without evidence.

The acquisition implementation now preserves response metadata
before structural CSV validation and distinguishes these
records from completed validation manifests.

A failed interpretation of an institutional resource should
not require the institutional server to provide the same
resource a second time.

The resulting refinements remain consistent with the existing
architectural decisions concerning immutable source resources,
explicit provenance and reproducible transformations.

No replacement of the initial software architecture is required.

### 14.4. Feasibility assessment

| Design question | Empirical status |
|---|---|
| National historical reference coverage | Established |
| Historical observation acquisition | Established for the selected network |
| Acquisition domain completeness | Established |
| National observation normalisation | Established |
| Reproduction of exploratory numerical findings | Established through the national normalisation run |
| Normalised station-day uniqueness | Established |
| Numerical measurement availability | 99.9549% |
| Normal-quality measurement proportion | 99.5615% |
| Complete normal-quality station-day proportion | 99.1179% |
| Presence of element-specific homogeneity information | Established for all acquired measurement slots |
| Historical metadata association | Established for the pilot; national application pending |
| Statistical continuity of measurement series | Requires further investigation |
| Prefectural meteorological representativeness | Not established |
| Historical availability of operational predictive information | Not established |

The national acquisition provides a substantial empirical
basis for retrospective meteorological analysis.

It does not establish that the acquired historical observations
were available in their present statistical form at the time
when a historical operational forecast would have been issued.

Nor does it establish that averaging the measurements associated
with a prefecture would produce a meaningful estimate of the
heat exposure experienced by its population.

Consequently, FQ-004 remains open.

### 14.5. Next scientific investigation

The national observation normalisation is complete.

The next stage concerns the temporal association of the
538,935 normalised station-day records with the applicable
historical station metadata versions.

Element-specific measurement quality and statistical
homogeneity must remain recoverable throughout this process.

The subsequent construction of prefectural weather indicators
must address the geographical distribution, statistical
continuity and representativeness of the contributing
meteorological observations.

The administrative location of an observatory is a property
of the observatory. The representativeness of its measurements
is a property of the relationship between those measurements
and the phenomenon under investigation.

The two properties should not be confused merely because
their respective identifiers can be joined in a database.

See the [JMA source investigation](data-sources/jma.md),
the [JMA source anomaly register](data-sources/jma-source-anomalies.md)
and the [JMA data quality policy](data-sources/jma-data-quality-policy.md).

## 15. Empirical follow-up: National historical station association

### 15.1. Association feasibility

The national JMA dataset has been associated with 699 historical
station configurations covering 155 surface observatories and all
47 prefectures.

All 538,935 expected station-day observations were retained.
The measurement quality baseline established by the normalization
investigation was preserved without modification.

Historical station identity, configuration identity and geographical
correspondence can consequently be represented as distinct components
of the observation domain.

### 15.2. Statistical continuity

Among 544 observed changes of historical configuration, nine coincide
with changes in the homogeneity numbers of the four selected
meteorological elements. All nine windows are reconciled with
documented institutional events.

The remaining 535 configuration changes do not coincide with an
observed change of these homogeneity numbers. A further documented
event presents nonzero selected element codes without a corresponding
observed homogeneity change.

These results demonstrate the practical importance of retaining
configuration validity, measurement quality, homogeneity identifiers
and institutional events independently.

They do not establish the absence of undocumented statistical
discontinuities.

### 15.3. Engineering assessment

The association has been implemented without additional external
dependencies. Historical configuration resolution, geographical
association and continuity comparison are separated from resource
loading and persistence.

The engineering validation comprises:

- Successful execution of the complete 337-test suite.
- Successful static type checking of eight related source modules.
- Successful dependency, linting and formatting checks.
- Independent verification of observation and reference cardinalities.
- Independent verification of compressed and uncompressed dataset
  fingerprints and of the configuration reference fingerprint.

The association outputs remain local research artifacts. Their
generation does not constitute implementation of the production
data pipeline.

### 15.4. Outstanding scientific question

The presence of meteorological stations within every prefecture
does not determine the relationship between station measurements
and population exposure.

A prefecture containing a single observatory and another containing
twenty-two observatories cannot be assumed to provide equally
representative meteorological information merely because both
satisfy an administrative coverage requirement.

The next investigation must therefore examine the effective
availability of eligible observations and the sensitivity of
prefectural indicators to station selection and aggregation.

No production aggregation policy is accepted on the sole basis
of geographical association.

## 16. Empirical follow-up: Descriptive prefectural meteorological indicators

### 16.1. Feasibility and observed support

The 538,935 associated station-days yield the expected 163,419
prefecture-day groups, including 122,153 on the FDMA collection
calendar. Primary joint eligibility is established for 122,059
of these calendar groups, while sensitivity joint eligibility is
established for 122,131.

The distinction between the individual support of an element and
the common support of the meteorological vector is operational.
Both kinds of aggregation are retained for comparison without
accepting either as the definitive model input.

### 16.2. Representativeness and estimator sensitivity

Eight of the 47 prefectural networks contain only one selected
station. The maximum historical geographical diameter of the
Tokyo network reaches approximately 1,863 km.

Under the primary joint policy, removal of a single eligible station
can alter the daily minimum temperature mean by 7.17 C in Shizuoka
and the daily relative humidity mean by 22.50 percentage points
in Yamanashi.

These observations are sufficient to reject the assumption that
administrative coverage alone establishes spatial representativeness.
They are not sufficient to determine an optimal weighting procedure.

The largest primary versus sensitivity joint-estimator differences
on the FDMA collection calendar reach 5.75 C for minimum temperature
and 14.00 percentage points for relative humidity, despite small
mean absolute differences over their common defined support.

The behaviour of these estimators during high-exposure and
high-demand periods remains unverified.

### 16.3. Engineering assessment

The investigation preserves the expected station-day domain and
both national joint quality counts. The descriptive rules are
separated from ordering and persistence, with no additional
external dependency.

All 352 tests passed, including 15 new cases. Static typing of
the two new modules, dependency checks, linting and formatting
also passed. Generated local research resources remain excluded
from version control.

### 16.4. Design consequences

No population exposure policy has yet been accepted. Equal-weight
network means remain experimental baselines; station removal
diagnostics and explicit eligible-station counts will support
subsequent comparative evaluation.

The next investigation must establish the availability, historical
validity and spatial resolution of demographic resources before
a population-informed estimator can be designed. Any future
weighting method must state its spatial assignment rule, treatment
of unavailable station measurements and historical information
availability assumptions.

The final feature policy will also need to define how continuity
boundaries and unavailable prefecture-day vectors are treated.
No production feature generation or model validation is implied
by the completion of descriptive aggregation.

## 17. Empirical follow-up: e-Stat population mesh pilot

### 17.1. What has the demographic pilot established?

The acquired T001100 dictionary identifies the 2020 Population Census
reference date and the nominal 1 km JGD2000 grid. The pilot interprets
1,611 mesh records in the Tokyo prefectural resource and 4,691 in
primary grid square 5339.

The demographic identity of an observation cannot be reduced to the
identity of its cell. The two resources share 1,446 mesh codes, of
which 160 have different published populations. Their totals differ
by more than half a million persons on the common codes.

A second distinction concerns the statistical support of age counts.
On a recipient mesh, the published age counts can refer to several
meshes while the published total concerns the recipient alone. The
validated confidentiality partition preserves the local population
totals exactly. It does not reveal the undisclosed age distribution
within each group.

### 17.2. Feasibility assessment

| Design question | Empirical status |
|---|---|
| Physical interpretation of the 2020 pilot archives | Established |
| Structural grid decoding | Established for the examined pilot codes |
| Confidentiality linkage and population conservation | Established within each pilot resource |
| Geographical population identity across dissemination scopes | Requires explicit boundary and scope reconciliation |
| Nationwide and historical population coverage | Not established |
| Historical publication and revision availability | Not established |
| Meteorological representativeness for the population | Not established |

FQ-005 is partially resolved within the examined pilot domain.
FQ-004 remains open with respect to representativeness, and FQ-006
remains open for demographic information availability.

### 17.3. Engineering and design consequences

The research rules distinguish the statistical meaning of an
observation from its physical representation. Archive interpretation
is deterministic and separated from provenance verification and
publication. The offline pilot report was reproduced byte for byte
in two execution environments, with the original resources preserved
and the generated report excluded from Git.

All 473 repository tests passed, including 121 e-Stat cases.
Dependency verification, linting, formatting and static type
checking also passed. The shared serialization and exclusive
creation utilities were relocated without changing their behaviour.
No additional external dependency was introduced.

DC-006 remains the prefectural demographic contract. The pilot
does not establish an accepted transformation from the source mesh
observations to that contract, nor does it call for a replacement
of the existing architecture.

### 17.4. Next scientific investigation

The existence of a population map permits the examination of
population-informed weather indicators. It does not establish
the validity of their construction.

Compatible historical statistical vintages, publication dates,
administrative boundary relationships and geodetic references
must be investigated before combining the population maps with
historical station locations. Any subsequent comparison of spatial
assignments must retain the distinction between distance and
representativeness, as well as the existing quality and temporal
support diagnostics.

No operational population selection policy, population weighting
method or production feature is accepted at this checkpoint.

See the [e-Stat demographic source investigation](data-sources/estat.md).


## 18. Empirical follow-up: Historical population mesh support

### 18.1. Feasibility and information availability

The four census tables for primary grid square 5339 establish
the feasibility of interpreting population totals from 2005,
2010, 2015 and 2020. The examined publications contain 18,815
observations associated with 4,790 distinct mesh codes. Of
these codes, 4,637 occur in all four vintages.

The reported population increases by approximately 9.45%
between 2005 and 2020. Neither the number of published cells
nor the persistence of their identifiers establishes that the
population distribution has remained constant. The selected
2005 and 2010 resources do not provide the age counts present
in the 2015 and 2020 tables.

Publication dates have been identified for the 2010, 2015
and 2020 grid results. Availability of the specific preserved
statistical versions at historical prediction cutoffs has not
been established. DC-006 and the point-in-time requirements
therefore remain unchanged.

FQ-005 is partially resolved for the examined grid; FQ-006
remains open for historical demographic information. FQ-004
remains open for the representativeness of population-informed
meteorological indicators.

### 18.2. Design consequences

The historical profiles retain the source-specific statistical
meaning of absent fields and validate the population totals
without reconstructing suppressed age counts. The historical
comparison is an offline research artifact separate from
the previously published 2020 profile.

The next investigation must reconcile the population grid,
administrative boundaries and historical meteorological
station positions. No station assignment or demographic
weighting rule has been accepted.

See the [historical population investigation](data-sources/estat.md#9-historical-population-resources).


## 19. Empirical follow-up: Population grid reference systems

The paired 2020 census tables show that the statistical identity
of a reported mesh includes its geodetic reference. The primary
grid square 5339 exhibits different population values on 2,774
of its 4,691 common codes. In the Tokyo prefectural resource,
the total population is identical across both datums despite
differences on 1,002 common codes.

The inspected Tokyo administrative archive declares JGD2011.
The examined historical population resources use JGD2000.
Consequently, a shared numerical coordinate or grid identifier
cannot be taken as sufficient evidence of a shared geographical
position across these resources.

The research implementation distinguishes both datums without
changing the existing historical and pilot report formats.
The production demographic contract remains prefectural and
no geodetic transformation or population allocation rule is
accepted at this checkpoint.

FQ-004, FQ-005 and FQ-006 remain open where the evidence does not
establish meteorological representativeness, historical territorial
compatibility or information availability.

See the [geodetic population comparison](data-sources/estat.md#10-when-the-same-mesh-code-describes-a-different-place).


## 20. Empirical follow-up: Territorial support of population observations

The Tokyo pilot compares two 2020 census dissemination scopes
and an MLIT administrative geometry in the same declared datum.
All 6,173 source polygons passed the examined geometry checks.
The 1,205 common meshes fully covered by Tokyo reconcile exactly,
while the aggregate absolute difference on the 242 partially
intersecting common meshes is 576,972 persons.

The comparison supports the preservation of dissemination scope
and geographical support in population data lineage. It does not
establish that a mesh centroid represents the locations of its
residents or that residents are distributed in proportion to area.
The boundary and census reference dates also differ.

The research implementation adds an offline territorial profile
without altering the existing population reports or introducing
a geometry dependency into the production package. The absence
of the MLIT acquisition metadata remains explicit.

FQ-004 and FQ-005 remain open for population-informed meteorological
representativeness and historical geographical compatibility.
FQ-006 remains open for historically available demographic and
geographical data versions. DC-006 remains prefectural and
unchanged. No station assignment or weighting procedure is
accepted at this checkpoint.

See the [territorial population investigation](data-sources/estat.md#11-where-a-population-grid-meets-an-administrative-boundary).


## 21. Empirical follow-up: Population weighting and observation support

The Tokyo 2020 pilot assigns 14,047,594 reported residents to six
historical station locations under an explicit, unverified
coordinate compatibility assumption. The Tokyo observatory
receives 99.826% of the weight. On full-support dates, daily
maximum temperature differs by up to 8.9021 C between the
candidate weighted and equal-weight indicators.

Numerical availability of an indicator is not equivalent to
availability of observations representing its intended population.
The primary joint quality policy yields full assigned-population
support on 175 of 183 dates, with a minimum daily coverage of
0.1741%. The sensitivity policy yields full support on 180 dates,
without redistributing population in response to station availability.

The research implementation retains the geographical assignment
separately from daily quality eligibility and distinguishes
conditional statistics from full-support statistics. These are
candidate design constraints, not a production estimator selection.
The pilot uses census information with a reference date after the
observation season and is not an operational forecast experiment.

FQ-004 remains open for nationwide and historical representativeness.
FQ-005 remains open for the demographic profiles required across
the analytical domain, and FQ-006 for point-in-time eligibility.
No change to the production demographic contract is required by
this experiment. The next demographic investigation concerns
prefectural population denominators and age composition rather
than the national deployment of this experimental estimator.

See the [population-weighted pilot](data-sources/estat.md#12-how-many-inhabitants-does-a-thermometer-represent).


## 22. Empirical follow-up: Prefectural population and publication vintage

The prefectural investigation establishes complete annual
geographical support for the 47 prefectures over 2006-2025.
All 940 annual records satisfy the applicable compatibility
bound for independently rounded age counts. The largest observed
age residual is three thousand persons. The original source unit
therefore belongs to the demographic contract's interpretation;
conversion to persons cannot be understood as recovery of exact
individual counts.

The summed population aged 65 or above increased by approximately
35.8% between 2006 and 2025, while the total declined by approximately
3.8%. These quantities motivate the investigation of time-varying
demographic features, but do not establish their predictive utility.

The historical comparison retains the different table and sheet
vintages. For 2009 the sum of prefectural totals in historical
Table 5 exceeds that of Table 10 by 522,000 persons. For 2019,
Table 10 exceeds the annual publication by 388,000 persons,
with differences on 44 prefectural totals. These are differences
between statistical representations, not demographic events.

FQ-005 is partially resolved for retrospective prefectural
population and age composition. FQ-006 remains open for operational
eligibility of the exact historical versions. The reference date,
documented publication date and established availability timestamp
must remain distinct. No interpolation, within-year denominator
allocation or demographic feature selection is accepted here.
DC-006 remains prefectural and unchanged; FQ-004 remains open for
the representativeness of population-informed weather indicators.

See the [prefectural demographic investigation](data-sources/estat.md#13-a-prefectural-denominator-is-not-a-census-mesh).


## 23. Empirical follow-up: WBGT observations and historical information

The MOE pilot contains 6,696 hourly records at 37 distinct
station identifiers within eight selected three-day windows.
All reported station-hour slots are present and one WBGT value
is null. Nevertheless, 72 of the 73 records with quality code 0
contain a numerical WBGT. Eleven class-1 records have quality
code 3. Product class, input availability and numerical
availability must consequently remain distinct.

The contemporary station master disagrees with the historical API
support on 144 activity-period observations, and with the recorded
product class on 144 observations. The diagnostics overlap.
MOE notices acknowledge discrepancies in relocation dates for
historical locations. The pilot does not establish geographical
identity with the JMA network or historical station coordinates.

The institutional notices establish that archived WBGT values
are subject to retrospective replacement. In particular, the
20 September 2026 globe-data communication failure falls within
the selected pilot window; the currently retrieved values cannot
be presumed to be the values originally disseminated that day.
The archive is not, without further evidence, a point-in-time
forecast-information dataset.

FQ-004, FQ-006 and FQ-007 remain open. The pilot is insufficient
to accept national exposure indicators or operational forecast
features. No aggregation policy or production contract revision
is adopted. DC-007 remains a draft pending the establishment
of historical location references, coverage and aggregation rules.
The next forecast archive investigation must examine issue time,
valid time and the availability of the archived version separately.

See the [MOE WBGT investigation](data-sources/moe.md).


## 24. Empirical follow-up: Archived WBGT forecasts

Ten forecast requests yield 4,068 records and 4,046 distinct
station-origin-valid-time keys. The overlapping origin and range
requests agree on all 22 common keys. The single 2020 request
returns a successful empty response; the four selected origins
between 2021 and 2026 return all requested station-origin pairs.

All 198 returned pairs match the candidate three-hour valid-time
grid. The six absent Tokyo origins on 20 July 2026 correspond to
the institutional notice and account for 132 candidate slots.
Counting returned records alone would conceal the distinction
between a missing forecast origin and a missing valid time.

The source fields contain no confirmed availability of the exact
historical version. The institutional correction notices establish
that reference time cannot serve as a substitute for availability.
Moreover, the raw forecast-value scale and flag semantics remain
unestablished. The pilot retains the original quantities rather
than interpreting them as calibrated meteorological measurements.

FQ-007 is partially resolved for the existence and sampled structure
of the MOE forecast archive. FQ-006 remains open for operational
eligibility. FQ-004, FQ-008 and FQ-009 remain open for historical
territorial representativeness, conditions of reuse and acquisition
at the required scale. DC-008 remains unchanged: a WBGT forecast
cannot populate its temperature or humidity fields, and valid-time
instants do not establish target-period semantics.

The investigation accepts the resource for retrospective research
on the archive, not for operational backtesting. An alternative
forecast archive must be investigated before a historical
operational experiment can be deemed feasible.

See the [MOE forecast archive investigation](data-sources/moe-forecast.md).


## 25. Empirical follow-up: Numerical weather forecast products

The JMA public MSM example contains 742 fields in two physical
GRIB2 envelopes. The 190 surface fields account for 46,151,950
decoded values; none is missing or non-finite. The independent
binary field counts agree with the multi-field ecCodes decoder.
The pressure-level fields were inventoried without numerical
array decoding.

The exact fixed-surface metadata establish a height of 1.5 m
for air temperature and relative humidity, despite a simplified
decoder level of 2. Independent inspection also distinguishes
instantaneous lead times from fifteen consecutive one-hour
intervals for each of the two statistically processed groups.
Two parameter labels remain unresolved in the decoder and are
retained by numeric descriptor.

Of 3,886,480 decoded humidity values, 845 exceed 100 percent.
The maximum excess is 0.0156154633 percentage points, within
half the observed 0.03125 percentage-point quantization spacing.
This establishes compatibility with quantization, not proof of
the original unquantized values. No source clipping was applied.

The archive routes identified through JMA, RISH and DIAS require
further evidence of historical coverage, access and conditions
of use. A public December 2017 example is not a forecast archive
for the heat-related target periods. Its model reference time does
not establish dissemination time or the availability of a version.

FQ-007 remains partially resolved. FQ-006, FQ-004, FQ-008 and
FQ-009 remain open. No production decoder, source quality rule,
territorial aggregation or operational forecast eligibility is
adopted; DC-008 remains unchanged. The sample may support further
technical research but cannot support an operational backtest.

See the [JMA numerical weather forecast investigation](data-sources/jma-forecast.md).


## 26. Empirical follow-up: Cross-source support

The intersection audit establishes 120,170 common target and
primary-quality weather keys and 120,240 under the sensitivity
policy, out of 122,153 expected collection keys. The primary
policy excludes 92 admissible reported targets representing
455 of 1,159,778 reported transports; the sensitivity policy
excludes 22 representing 95 transports.

The consecutive seasons 2015-2025 provide a candidate
retrospective demographic modelling domain with 77,591 common
primary keys out of 77,644 expected. This is a candidate domain,
not a definitive split or an accepted analytical dataset.

The annual population reference date follows the summer
observation period. Earlier reference years with documented
publication dates before each season exist for all common
keys, yet the availability of the exact archived versions
remains unestablished. A publication date is not a licence
to reconstruct an operational information set.

FQ-001 and FQ-002 are resolved within the audited FDMA
collection domain; their limitations remain relevant outside
that domain. FQ-003 is partially resolved for reported totals,
with source-definition and classification caveats retained.
FQ-005 is partially resolved for prefectural population
support, not a daily denominator policy. FQ-004 remains
open for spatial representativeness and estimator selection.
FQ-006 and FQ-007 remain unresolved for operational historical
information eligibility. FQ-008 and FQ-009 remain open for
the intended conditions of source use and full-scale
operational resource requirements. FQ-010 is partially
resolved in terms of consecutive calendar seasons; independent
evaluation and the power of rare-event diagnostics still
require an explicit protocol.

A retrospective conditional modelling experiment is the
candidate next step, provided that dataset construction and
validation gates are explicitly addressed. Observed target-day
weather cannot serve as an operational forecast. The
operational path remains conditional; no production contract,
model performance or readiness claim is adopted.

See the [cross-source support investigation](data-sources/joint-support.md).


## 27. Phase 2 feasibility decision

The final local audit verifies the joint-support report and its
24 input fingerprints. General institutional usage policies have
been identified and nine terms references and their sidecars
preserved. Source-specific exceptions and distribution conditions
remain relevant, especially for third-party forecast archives.
The software licence does not apply to institutional data.

At commit 45c15f58fabbf21ca629f8eeda1d62658c6170fb,
the dependency, lint, formatting, static typing and test checks
passed on the development machine. Pytest reported 571 tests and
18 subtests. The raw, artifact and virtual environment directories
totalled 378,952,816 logical bytes. FQ-009 is partially resolved
for the existing local research workflow; future model training
and archive acquisition costs remain unmeasured.

The decision is to proceed conditionally to retrospective dataset
construction and conditional probabilistic modelling, rather
than to claim operational forecasting feasibility. The remaining
questions are carried forward as experiment-specific gates.
No predictive performance or operational readiness has been
established.

The full [Phase 2 feasibility decision](phase2-feasibility.md)
records the status of FQ-001 through FQ-010, the conditions of
Phase 3 and the scope of permissible interpretation. The phase
branch remains subject to final pull-request review and CI before
integration into main. Independent pre-publication assessment
remains a separate decision.


## 28. Phase 2 review remediation

The review distinguished the research evidence from the software that
generated it. Standalone acquisition and inspection probes were
version-controlled with replay instructions and synthetic checks.
Original C9-C11 report fingerprints were retained. Stricter MOE JSON
parsing and sidecar provenance checks reproduced both original MOE
pilot reports without changing their bytes.

The package no longer prints its version at import. The FDMA historical
audit preserves an existing matching report and publishes a failed
baseline audit separately rather than replacing successful evidence.
Development and CI coverage now include research scripts, and the
strict type-checking scope was extended with documented historical
exceptions. The observed Windows environment is recorded separately
from the portable dependency declarations.

The local C12c run passed 584 tests and 26 subtests and reported no
Mypy issues in 81 source files. The combined instruction and branch
coverage was 52%. The FDMA audit was reproduced and all 390 local raw
and artifact fingerprints were unchanged. Some historical executable
paths remain uninstrumented or lack automated tests; this is a
documented engineering limitation, not a change to the scientific
feasibility decision.

The original audit measurements in Section 27 remain historical
evidence. The updated [feasibility decision](phase2-feasibility.md)
distinguishes them from the subsequent remediation checks. Final
integration requires applicable remote CI and review. Pre-publication
assessment is separate and no result in this review establishes
predictive performance, operational readiness or a completed dataset.
