
# Japan HeatShield: Data Contracts

## 1. Purpose

This document defines the preliminary canonical data
contracts of Japan HeatShield.

Data contracts establish structural, semantic, temporal
and scientific guarantees between data producers and
consumers.

They translate system requirements and domain invariants
into verifiable dataset constraints.

These contracts are provisional until validated against
actual institutional source data.

Related documents:

- project-charter.md
- requirements.md
- mathematical-framework.md
- functional-decomposition.md
- domain-model.md
- architecture.md

## 2. Contract principles

Each data contract must document:

- Contract identifier and schema version.
- Dataset purpose and semantic definition.
- Observation granularity.
- Field definitions and logical data types.
- Measurement units.
- Nullability.
- Primary and foreign keys.
- Field-level and dataset-level constraints.
- Temporal availability requirements.
- Provenance requirements.
- Validation and failure handling policies.

Canonical schemas must remain distinguishable from
source-specific file structures.

Physical storage types will be selected after source
inspection and implementation benchmarking.

## 3. Logical type conventions

| Logical type | Meaning |
| --- | --- |
| String | Unicode text |
| Identifier | Non-empty canonical identifier |
| Integer | Integer numerical value |
| Float | Finite real numerical value |
| Boolean | True or false |
| Date | Calendar date |
| Timestamp | Timezone-aware instant |
| Enum | Value from a defined enumeration |
| List[T] | Ordered collection of values of type T |
| Object | Structured value with an explicit sub-schema |

Nullability conventions:

- Required: a non-null value must be present.
- Nullable: an explicit null value is permitted.
- Conditional: required under documented conditions.

NaN and infinite numerical values must not silently
be treated as valid finite observations.

Boolean values must not be accepted as integer counts.

Canonical text encoding is UTF-8.

Source encodings must be detected or established
explicitly during acquisition and parsing.

## 4. Common temporal conventions

Calendar observation periods use half-open intervals:

$$
I = [t_{\mathrm{start}}, t_{\mathrm{end}})
$$

With:

$$
t_{\mathrm{start}} < t_{\mathrm{end}}
$$

Japanese calendar dates are interpreted in Japan
Standard Time where applicable.

Technical timestamps must be timezone-aware and
should be normalised to UTC.

The following concepts remain distinct:

| Field | Meaning |
| --- | --- |
| period_start | Start of observation or target period |
| period_end_exclusive | Exclusive end of period |
| reference_date | Statistical reference date |
| available_at | Earliest established availability time |
| ingested_at | Actual system acquisition time |
| issued_at | Forecast issuance time |
| generated_at | Actual result generation time |

Unknown historical publication timestamps must not
be silently replaced by statistical reference dates.

Historical acquisition performed today does not
establish historical information availability.

Availability assumptions must be explicit, conservative
and traceable to supporting evidence.

## 5. Common observation status

| Status | Meaning |
|---|---|
| `OBSERVED` | Valid directly reported value |
| `RECONSTRUCTED` | Valid value derived under an authorized deterministic reconstruction policy |
| `MISSING` | Expected observation unavailable |
| `NOT_COLLECTED` | Outside established collection coverage |

Invalid source records are handled through validation failure or quarantine rather than admitted as valid analytical observations.

For a count observation:

- `OBSERVED` requires a non-negative integer.
- `RECONSTRUCTED` requires a non-negative integer and documented reconstruction provenance.
- `MISSING` requires a null canonical count.
- `NOT_COLLECTED` requires a null canonical count.

Reconstruction must not erase the absence of the original source value.

A quality flag describing a supplementary classification failure does not necessarily invalidate the primary outcome.

Observation status, value origin, validation findings and analytical eligibility represent distinct concepts.

Consumers must explicitly identify which observation statuses are eligible for their intended use.

The introduction of `RECONSTRUCTED` does not authorize reconstruction for every observation contract. Each applicable reconstruction policy must be separately established.

## 6. Contract registry

| ID | Contract |
| --- | --- |
| DC-001 | Raw Resource Manifest |
| DC-002 | Prefecture Reference |
| DC-003 | Emergency Transport Observation |
| DC-004 | Weather Station Reference |
| DC-005 | Weather Observation |
| DC-006 | Demographic Profile |
| DC-007 | WBGT Observation |
| DC-008 | Weather Forecast |
| DC-009 | Analytical Dataset |
| DC-010 | Dataset Version Manifest |
| DC-011 | Prediction Result |
| DC-012 | Evaluation Result |

DC-004 and DC-005 have draft version 0.3.0.

DC-003 and DC-009 have draft version 0.2.0.

All other contracts retain draft version 0.1.0.

Unless otherwise specified, observation keys are
defined within an immutable dataset version.

Physical storage combining multiple versions must
include the dataset version identifier in its keys.

## 7. DC-001: Raw Resource Manifest

### Purpose

Document acquired original source resources and
their integrity, availability and provenance.

### Granularity

One record per successfully registered acquisition
of an original source resource.

### Schema

| Field | Type | Nullability |
| --- | --- | --- |
| acquisition_id | Identifier | Required |
| resource_id | Identifier | Required |
| source_id | Identifier | Required |
| institution | String | Required |
| source_url | String | Required |
| original_filename | String | Required |
| media_type | String | Nullable |
| content_size_bytes | Integer | Required |
| sha256 | String | Required |
| ingested_at | Timestamp | Required |
| available_at | Timestamp | Nullable |
| availability_evidence | String | Nullable |
| local_resource_path | String | Required |
| usage_terms_reference | String | Nullable |

### Primary key

    acquisition_id

### Constraints

- content_size_bytes must be non-negative.
- sha256 must contain exactly 64 hexadecimal characters.
- Original resource bytes must remain unchanged.
- The recorded checksum must match the stored content.
- Resource paths must resolve within approved storage.
- Source URLs must not contain embedded credentials.

Distinct acquisitions may retrieve identical content.

Content equality must remain distinguishable from
acquisition identity.

Failed acquisition attempts are recorded separately
as execution or error records.

Related requirements:

- FR-DAQ-005
- FR-DAQ-006
- NFR-REP-003
- NFR-SEC-001

## 8. DC-002: Prefecture Reference

### Purpose

Provide canonical geographical identifiers for
supported Japanese prefectures.

### Granularity

One record per prefecture in a reference version.

### Schema

| Field | Type | Nullability |
| --- | --- | --- |
| prefecture_code | Identifier | Required |
| name_en | String | Required |
| name_ja | String | Required |
| area_km2 | Float | Nullable |
| valid_from | Date | Nullable |
| valid_to_exclusive | Date | Nullable |
| reference_version | Identifier | Required |

### Primary key

    prefecture_code

### Constraints

- Prefecture codes must be unique within a version.
- Leading zeros must be preserved.
- Available area values must be strictly positive.
- Known validity periods must be ordered.
- Names and codes must correspond to the adopted
  geographical reference scheme.

The complete initial reference is expected to contain
47 prefectures.

The definitive coding scheme and historical boundary
compatibility must be verified.

National totals must not be represented as additional
prefectures.

Related invariants:

- DI-003
- DI-011

## 9. DC-003: Emergency Transport Observation

### Purpose

Represent canonical FDMA heat-related emergency
medical transport counts.

### Granularity

One total count per prefecture and observation period
within an immutable dataset version.

### Schema

| Field | Type | Nullability |
| --- | --- | --- |
| prefecture_code | Identifier | Required |
| period_start | Date | Required |
| period_end_exclusive | Date | Required |
| source_transport_count | Integer | Nullable |
| transport_count | Integer | Conditional |
| observation_status | Enum | Required |
| value_origin | Enum | Required |
| reconstruction_rule_id | Identifier | Conditional |
| quality_flags | List[Identifier] | Required |
| source_record_reference | String | Conditional |
| available_at | Timestamp | Nullable |
| source_resource_id | Identifier | Required |
| dataset_version_id | Identifier | Required |

### Primary key

    prefecture_code
    period_start
    period_end_exclusive

### Foreign key

    prefecture_code -> DC-002.prefecture_code

### Constraints

- Observation periods must have positive duration.
- Reported and deterministically reconstructed counts must be non-negative integers.
- Missing and uncollected counts must be null.
- Duplicate canonical observation keys are invalid.
- Reporting definitions must remain traceable.
- Overlapping count periods must not be summed
  without an established aggregation policy.

Age categories, severity categories and other source
reporting dimensions may require separate normalised
relations before constructing canonical total counts.

Published totals and component categories must not
be double-counted.

Daily observations remain the preferred resolution.

Related invariants:

- DI-001
- DI-003
- DI-004
- DI-011
- DI-020

### Source schema variability and supplementary classifications

The physical representation of emergency transport observations may vary across source versions and collection periods.

Historical FDMA workbooks exhibit three identified schema families containing 14, 21 or 22 statistical fields. The primary outcome fields are common to all three families.

Source-specific parsers must identify the applicable schema from its normalized column names. Physical column positions and observation years must not be used as the sole basis for field identification.

The canonical emergency transport contract describes the primary outcome independently of supplementary age, severity and place-of-occurrence classifications.

An incomplete supplementary classification must not automatically invalidate an otherwise valid primary outcome.

However, invalid or incomplete supplementary values must remain identifiable and must not be presented as validated counts.

The normalized representation must distinguish the following situations:

| Source condition | Normalized interpretation |
|---|---|
| Category absent from the source schema | Category not supplied |
| Category present with a valid zero count | Observed zero |
| Category present with an empty value | Missing category value |
| Category present with an invalid value | Validation violation |
| Category present with a positive integer count | Observed positive count |

These distinctions apply to supplementary fields independently of the observation status assigned to the primary outcome.

Category reconciliation is applicable when the classification is known to be exhaustive and all required component counts are available and valid.

A reconciliation check that cannot be performed must be reported as unevaluated rather than successful.

Source-specific exceptions must be explicitly identified in the validation report and must not weaken the canonical constraints applied to unrelated observations.

See the [FDMA source investigation](data-sources/fdma.md) and its [source anomaly register](data-sources/fdma-source-anomalies.md) for the empirical basis of these requirements.

### Value origin and deterministic reconstruction

The source transport count and canonical transport count must remain distinguishable.

The value origin enumeration contains:

- `REPORTED`
- `DETERMINISTICALLY_RECONSTRUCTED`
- `UNAVAILABLE`

For a directly reported observation:

$$
Y_{\mathrm{canonical}}=Y_{\mathrm{source}}
$$

For a deterministically reconstructed observation, the canonical value must satisfy the constraints established by an authorized reconstruction policy.

| Observation status | Source count | Canonical count | Value origin |
|---|---|---|---|
| `OBSERVED` | Valid count | Same count | `REPORTED` |
| `RECONSTRUCTED` | Null | Valid count | `DETERMINISTICALLY_RECONSTRUCTED` |
| `MISSING` | Null | Null | `UNAVAILABLE` |
| `NOT_COLLECTED` | Null | Null | `UNAVAILABLE` |

A reconstructed observation requires a reconstruction rule identifier and a source record reference.

A directly reported or unavailable observation must not carry a reconstruction rule identifier.

The source resource and its original contents must remain accessible through the recorded lineage.

Quality flags must preserve relevant source anomalies, including contradictory supplementary classifications.

The earliest established availability time of a reconstructed value cannot precede the availability of any information required to derive that value.

The initial authorized reconstruction scope is defined by FDMA-009 in the [FDMA data quality policy](data-sources/fdma-data-quality-policy.md).

Related additional invariants:

- DI-022
- DI-023
- DI-024

### Statistical versions and information availability

The same geographical and temporal observation key may occur in
successive statistical dataset versions.

Uniqueness constraints apply within the relevant dataset version.

The `available_at` field must refer to the specific statistical
representation retained by that version.

Availability must not be inherited automatically from an earlier
statistical version or from the corresponding observation date.

Similarly, the availability of an aggregated observation does not
establish the availability of its constituent observations.

In particular, the publication of a weekly prefectural count or a
daily national count does not establish the availability of daily
prefectural counts.

Where historical availability cannot be established, `available_at`
must remain null unless a documented conservative availability bound
can be established.

Such observations must not contribute to operational predictive
inputs before their established availability time.

Successive statistical representations must remain distinguishable
through their source resource references and immutable dataset
versions.


## 10. DC-004: Weather Station Reference

### Purpose

Identify meteorological measurement locations,
their historical metadata and their documented
measurement capabilities.

### Granularity

One record per station metadata version.

### Schema

| Field | Type | Nullability |
| --- | --- | --- |
| station_id | Identifier | Required |
| station_version_id | Identifier | Required |
| station_network | Identifier | Required |
| source_station_id | Identifier | Required |
| station_name | String | Required |
| latitude | Float | Required |
| longitude | Float | Required |
| elevation_m | Float | Nullable |
| source_region_label | String | Nullable |
| prefecture_code | Identifier | Nullable |
| measurement_capabilities | Object | Required |
| valid_from | Date | Nullable |
| valid_to_exclusive | Date | Nullable |
| available_at | Timestamp | Nullable |
| source_resource_id | Identifier | Required |

### Primary key

    station_id
    station_version_id

### Foreign key

    prefecture_code -> DC-002.prefecture_code

### Constraints

$$
-90 \leq latitude \leq 90
$$

$$
-180 \leq longitude \leq 180
$$

When both temporal bounds are established:

$$
valid\_from < valid\_to\_exclusive
$$

Station identity must remain distinguishable from
historical station metadata.

Station identity is defined within an explicitly
identified measurement network.

The original station identifier must be preserved,
including significant leading zeros.

Identifiers belonging to different networks must
not be considered equivalent without documented
evidence of correspondence.

A correspondence established between two source
identifier systems is restricted to the reference
versions for which it has been validated.

Station metadata changes must not overwrite
previously established historical versions.

Historical gaps and overlapping validity intervals
must remain identifiable.

Missing temporal bounds must not be interpreted
as evidence of unrestricted historical validity.

An observation may be associated with a station
version only when the available evidence establishes
that the version applies to its observation period.

Ambiguous temporal assignments must not be resolved
by arbitrary record selection.

Station relocation, metadata changes and measurement
coverage must be considered where relevant.

Station-to-prefecture mapping must be documented
and valid for the observation period.

The original geographical designation must remain
recoverable independently of the assigned prefecture.

A meteorological region label must not be assumed
to identify a prefecture.

Administrative membership does not establish
meteorological representativeness.

### Interpretation of geographical metadata

Source coordinates and elevations may require conversion before
they can be represented in canonical geographical units.

The conversion must be supported by an established interpretation
of the source representation.

A numerical value does not establish its own unit of measurement.
An elevation whose source scale cannot be established must therefore
remain null in the canonical metre-based representation.

The original value and the reason why its conversion could not
be established must remain recoverable through source provenance
and validation findings.

A station-to-prefecture assignment must retain the evidence
supporting the geographical correspondence and its historical
applicability.

An unresolved prefecture assignment must remain distinguishable
from a station whose location is established to lie outside
the supported geographical domain.

### Measurement capabilities

Measurement capabilities are represented separately
for each meteorological element.

The following states are distinguished:

| State | Meaning |
| --- | --- |
| `SUPPORTED` | Measurement capability established by source evidence |
| `NOT_SUPPORTED` | Absence of capability established by source evidence |
| `UNKNOWN` | Measurement capability not established |

An element absent from the capability description
must be treated as unknown.

A documented measurement capability establishes
that a station can measure a meteorological element.
It does not establish that a valid measurement
exists for every observation period.

Conversely, an incomplete capability description
does not establish the absence of historical
meteorological observations.

Changes in measurement capability must remain
associated with the applicable station metadata
version.

### Information availability

The validity of station metadata and the
availability of that information are distinct.

A historical reference acquired after an observation
period may document conditions that applied during
that period without establishing when those
conditions became known to an external user.

The acquisition date of a reference resource must
not be substituted for an unknown historical
availability date.

Station metadata used in operational forecast
experiments must satisfy the applicable
point-in-time integrity requirements.

### Source provenance

The original station identifier, reference resource
and applicable metadata version must remain
recoverable.

Where identifier reconciliation, geographical
assignment or capability interpretation requires
additional reference resources, those resources
and transformation rules must remain recoverable
through dataset lineage.

Related invariants:

- DI-008
- DI-013
- DI-025
- DI-026
- DI-027


## 11. DC-005: Weather Observation

### Purpose

Represent normalised meteorological observations.

### Granularity

One station and observation period within a dataset
version.

The initial schema targets daily weather summaries.

Higher-frequency source measurements may require
a separate contract.

### Schema

| Field | Type | Nullability |
| --- | --- | --- |
| station_id | Identifier | Required |
| station_version_id | Identifier | Required |
| period_start | Date | Required |
| period_end_exclusive | Date | Required |
| temperature_min_c | Float | Nullable |
| temperature_max_c | Float | Nullable |
| temperature_mean_c | Float | Nullable |
| relative_humidity_pct | Float | Nullable |
| quality_flags | Object | Required |
| available_at | Timestamp | Nullable |
| source_resource_id | Identifier | Required |
| dataset_version_id | Identifier | Required |

### Primary key

    station_id
    period_start
    period_end_exclusive

### Foreign key

    station_id, station_version_id -> DC-004

### Constraints

Where comparable temperature measurements exist:

$$
T_{\min} \leq T_{\max}
$$

For mean temperature calculated over a compatible
period and measurement population:

$$
T_{\min} \leq T_{\mathrm{mean}} \leq T_{\max}
$$

Relative humidity must satisfy:

$$
0 \leq RH \leq 100
$$

Units, measurement conventions, aggregation methods
and source quality flags must be explicit.

Missing meteorological values must not become zeros.

Station-level measurements must not be treated as
prefecture-level observations without an explicit
aggregation procedure.

The referenced station metadata version must be
applicable to the observation period.

A station identifier alone is insufficient to
establish the historical location, instrumentation
or measurement conditions of an observation.

Where an observation period intersects multiple
station metadata versions, a canonical observation
must not be assigned to an arbitrary version.

The observation requires a documented resolution,
a compatible subdivision of the observation period
or exclusion from the applicable canonical dataset.

Derived aggregates combining multiple station
versions require an explicit aggregation policy
and supporting lineage.

A documented measurement capability must not be
used as a substitute for an actual measurement.

An unknown measurement capability must remain
distinguishable from an established absence of
capability.

Contradictions between reported measurements and
documented station capabilities must remain
identifiable through validation findings.

A change in station metadata does not necessarily
imply a statistical discontinuity in every
meteorological element.

Conversely, an unchanged station identifier does
not establish the statistical continuity of its
measurement series.

Documented discontinuities must be assessed for
the affected meteorological elements and retained
through observation quality information or
dataset lineage.

### Element-specific measurement quality

Measurement quality must be represented independently for each
meteorological element.

A daily observation may contain measurements with different
source quality classifications.

The quality information associated with a measurement must
preserve its original source classification and the applicable
interpretation rules.

Where the source provides statistical homogeneity information,
its original representation and applicable scope must also
remain recoverable.

Homogeneity identifiers must not be interpreted independently
of the source resource, station and meteorological element
to which they refer.

### Measurement preservation and analytical eligibility

The preservation of a reported measurement and its selection
for scientific analysis are distinct operations.

A numerical measurement may be retained in the normalised
representation while remaining ineligible for a particular
analytical purpose.

Conversely, an unavailable measurement must not acquire a
numerical value merely to satisfy the expected feature schema.

Analytical eligibility must be established through an explicit
and reproducible quality policy.

Different analytical policies may produce different observation
subsets from the same preserved source measurements.

Where an analysis requires several meteorological elements
simultaneously, eligibility must be assessed for the complete
required feature vector.

The exclusion of one measurement from such a vector does not
establish the invalidity of the remaining measurements.

Source quality classifications must not be replaced by the
resulting analytical eligibility decisions.

### Historical information availability

The timestamp associated with the download of a historical
observation resource does not establish the original
publication time of the measurements it contains.

Where historical observation availability cannot be established,
the corresponding available_at value must remain null.

Retrospective observation availability does not establish
eligibility for an operational forecasting experiment.


Related invariants:

- DI-005
- DI-015
- DI-016
- DI-020
- DI-024
- DI-026
- DI-027
- DI-028
- DI-029
- DI-030

## 12. DC-006: Demographic Profile

### Purpose

Represent demographic characteristics and population
exposure for supported territories.

### Granularity

One prefecture, statistical reference date and
harmonised population definition within a version.

### Schema

| Field | Type | Nullability |
| --- | --- | --- |
| prefecture_code | Identifier | Required |
| reference_date | Date | Required |
| population_definition_id | Identifier | Required |
| population_total | Integer | Required |
| population_65_plus | Integer | Nullable |
| population_density_km2 | Float | Nullable |
| available_at | Timestamp | Nullable |
| source_resource_id | Identifier | Required |
| dataset_version_id | Identifier | Required |

### Primary key

    prefecture_code
    reference_date
    population_definition_id

### Foreign key

    prefecture_code -> DC-002.prefecture_code

### Constraints

$$
N > 0
$$

Where the age category is compatible with the total:

$$
0 \leq N_{65+} \leq N
$$

The derived proportion is:

$$
s_{65+} = \frac{N_{65+}}{N}
$$

Consequently:

$$
0 \leq s_{65+} \leq 1
$$

Population density, when available, must be
non-negative and expressed in persons per square
kilometre.

Population estimates and census observations must
remain distinguishable where definitions differ.

Reference dates must not substitute for publication
or information availability timestamps.

Historical revisions must remain identifiable.

Related invariants:

- DI-002
- DI-003
- DI-013

## 13. DC-007: WBGT Observation

### Purpose

Represent available observed heat stress indicators.

### Granularity

One WBGT measurement location and observation period
within a dataset version.

### Schema

| Field | Type | Nullability |
| --- | --- | --- |
| location_id | Identifier | Required |
| location_reference_version | Identifier | Required |
| period_start | Date | Required |
| period_end_exclusive | Date | Required |
| wbgt_max_c | Float | Nullable |
| wbgt_mean_c | Float | Nullable |
| measurement_method | String | Required |
| quality_flags | Object | Required |
| available_at | Timestamp | Nullable |
| source_resource_id | Identifier | Required |
| dataset_version_id | Identifier | Required |

### Primary key

    location_id
    period_start
    period_end_exclusive

### Constraints

- WBGT measurement and estimation methods must be
  documented.
- Observed and forecast WBGT must remain distinct.
- Location identifiers must reference a validated
  geographical or measurement-site definition.
- Missing values must remain explicit.
- Temporal aggregation semantics must be documented.

WBGT location identifiers must not be assumed to
match JMA station identifiers.

A dedicated measurement-site reference may be
required.

Historical availability and measurement definitions
remain subject to source investigation.

## 14. DC-008: Weather Forecast

### Purpose

Represent meteorological information available for
future target periods.

### Granularity

One source forecast, location, issuance, target
period and ensemble member where applicable.

### Schema

| Field | Type | Nullability |
| --- | --- | --- |
| forecast_record_id | Identifier | Required |
| source_id | Identifier | Required |
| forecast_model_id | Identifier | Required |
| forecast_cycle_id | Identifier | Required |
| location_id | Identifier | Required |
| ensemble_member_id | Identifier | Nullable |
| issued_at | Timestamp | Required |
| available_at | Timestamp | Nullable |
| target_period_start | Timestamp | Required |
| target_period_end_exclusive | Timestamp | Required |
| temperature_min_c | Float | Nullable |
| temperature_max_c | Float | Nullable |
| temperature_mean_c | Float | Nullable |
| relative_humidity_pct | Float | Nullable |
| source_resource_id | Identifier | Required |
| dataset_version_id | Identifier | Required |

### Primary key

    forecast_record_id

### Candidate uniqueness dimensions

    source_id
    forecast_model_id
    forecast_cycle_id
    location_id
    issued_at
    target_period_start
    target_period_end_exclusive
    ensemble_member_id

Null ensemble identifiers must have explicit
deterministic forecast semantics.

### Constraints

- Target periods must have positive duration.
- Issuance must precede the relevant future target
  period for operational forecasting.
- Known availability must not precede issuance.
- Temperature and humidity constraints from DC-005
  apply where measurements are comparable.
- Forecast revisions must remain distinguishable.
- Forecast products must not be confused with
  realised meteorological observations.

For a prediction cutoff s:

$$
t_{\mathrm{issued}} \leq s
$$

$$
t_{\mathrm{available}} \leq s
$$

Unknown availability must be handled under an
explicit scientific policy.

The availability of suitable historical forecast
archives remains an unresolved feasibility question.

Related invariants:

- DI-008
- DI-010
- DI-013

## 15. DC-009: Analytical Dataset

### Purpose

Provide validated model-ready datasets for
exploration, training and predictive inference.

### Granularity

One canonical territorial target period within a
dataset version and information context.

### Core schema

| Field | Type | Nullability |
| --- | --- | --- |
| prefecture_code | Identifier | Required |
| period_start | Date | Required |
| period_end_exclusive | Date | Required |
| population_total | Integer | Required |
| transport_count | Integer | Conditional |
| target_status | Enum | Conditional |
| target_value_origin | Enum | Conditional |
| target_quality_flags | List[Identifier] | Conditional |
| information_cutoff | Timestamp | Conditional |
| dataset_version_id | Identifier | Required |

### Candidate feature columns

| Field | Type | Unit |
| --- | --- | --- |
| temperature_min_c | Float | Celsius |
| temperature_max_c | Float | Celsius |
| temperature_mean_c | Float | Celsius |
| relative_humidity_pct | Float | Percent |
| heat_exposure_degree_days | Float | Celsius-days |
| population_65_plus_share | Float | Ratio |
| population_density_km2 | Float | Persons/km2 |
| wbgt_max_c | Float | Celsius |

Candidate features are not mandatory until their
availability and scientific relevance are established.

### Primary key

For a fixed information context:

    prefecture_code
    period_start
    period_end_exclusive

Datasets containing multiple simulated forecast
issuances must also identify the issuance context.

### Feature schema

Each dataset must reference a versioned feature schema.

Every feature definition must establish:

- Unique name.
- Logical type.
- Measurement unit.
- Admissible domain.
- Transformation semantics.
- Missing-value policy.
- Temporal availability policy.

### Dataset roles

Candidate roles:

- EXPLORATORY
- TRAINING
- VALIDATION
- TEST
- INFERENCE

Training and evaluation datasets require eligible
canonical target counts.

Eligibility must account for observation status,
value origin and applicable quality findings.

Inference datasets must not require future
target values.

Outcome labels used for evaluation must remain
separate from prediction input construction.

Retrospective and operational feature contexts must
remain distinguishable.

### Constraints

- Canonical observation keys must be unique within
  their dataset and information context.
- Geographic references must be valid.
- Population denominators must be positive.
- Features must conform to the declared schema.
- Target missingness must remain explicit.
- Point-in-time restrictions must be enforced for
  operational prediction contexts.
- Integration must not duplicate target counts.

Related requirements:

- FR-DPR-006 to FR-DPR-010
- FR-MOD-003
- FR-PRD-007
- FR-EVL-002

### Feature and target isolation

Model input schemas must explicitly exclude the target column and
any inadmissible target-derived information.

Inference interfaces must receive feature representations without
access to future observed outcomes.

Evaluation targets must be associated with generated predictions
only within the evaluation workflow.

Admissible lagged outcome features require separate point-in-time
availability verification.

For a feature derived from multiple observations, sufficient lineage
must be retained to identify every contributing statistical version.

Let $E_f$ denote the set of information items required to compute
feature $f$.

The information availability of that feature must satisfy:

$$
a(f)\geq\max_{x\in E_f}a(x)
$$

Any additional processing or publication delay must also be
considered where relevant.

If the availability of a contributing information item cannot be
established, the resulting feature must not be treated as
historically available without further evidence.

The initial operational analytical dataset excludes daily
autoregressive FDMA variables and recent transport moving averages
whose historical availability has not been demonstrated.

### Target provenance and eligibility

Analytical datasets containing outcome labels must preserve the observation status, value origin and relevant quality flags established by DC-003.

The source observation and any applicable reconstruction rule must remain recoverable through dataset lineage.

The scientific evaluation protocol must explicitly establish whether reconstructed observations and observations carrying reconciliation warnings are eligible for training or evaluation.

For inference records without an available target, target provenance fields must remain absent or null according to the declared dataset schema.

Outcome provenance and contemporaneous outcome classifications must not be used as predictors of the same future outcome.

The statistical version associated with each reference target must
remain recoverable through dataset lineage.

When historical model training is simulated, training targets must
satisfy the applicable training information cutoff.

Reference targets used for subsequent predictive evaluation may
originate from a statistical version published after forecast
issuance.

The use of an observation as an evaluation target does not establish
its eligibility as a historical predictive input.

The selected reference target version must remain fixed within a
comparative evaluation.

## 16. DC-010: Dataset Version Manifest

### Purpose

Provide reproducible metadata for normalised and
analytical datasets.

### Schema

| Field | Type | Nullability |
| --- | --- | --- |
| dataset_id | Identifier | Required |
| version_id | Identifier | Required |
| contract_id | Identifier | Required |
| schema_version | String | Required |
| generated_at | Timestamp | Required |
| source_resource_ids | List[Identifier] | Required |
| parent_dataset_versions | List[Identifier] | Required |
| transformation_config_hash | String | Required |
| software_revision | String | Required |
| content_sha256 | String | Required |
| record_count | Integer | Required |
| temporal_coverage | Object | Required |
| geographic_coverage | Object | Required |
| validation_report_id | Identifier | Required |
| feature_schema_version | String | Conditional |

### Primary key

    dataset_id
    version_id

### Constraints

- Record count must be non-negative.
- Resource references must be resolvable.
- Published dataset versions must be immutable.
- Content checksums must match persisted artifacts.
- Versioned lineage must be acyclic.
- Transformation configuration must be recoverable.
- Software revision must identify reproducible code.

Multi-file datasets may use a canonical file manifest
with an aggregate content digest.

A checksum identifies content integrity rather than
scientific correctness.

Related invariants:

- DI-018
- DI-019

## 17. DC-011: Prediction Result

### Purpose

Represent traceable probabilistic predictions and
their uncertainty summaries.

### Schema

| Field | Type | Nullability |
| --- | --- | --- |
| prediction_id | Identifier | Required |
| prefecture_code | Identifier | Required |
| target_period_start | Date | Required |
| target_period_end_exclusive | Date | Required |
| prediction_mode | Enum | Required |
| model_id | Identifier | Required |
| feature_dataset_version | Identifier | Required |
| information_cutoff | Timestamp | Conditional |
| generated_at | Timestamp | Required |
| distribution_family | String | Required |
| distribution_parameters | Object | Required |
| expected_count | Float | Required |
| prediction_intervals | List[Object] | Required |
| threshold_probabilities | List[Object] | Required |
| uncertainty_metadata | Object | Required |
| limitations | List[String] | Required |

### Primary key

    prediction_id

### Prediction modes

- RETROSPECTIVE
- FORECAST
- SCENARIO

### Prediction interval structure

| Field | Type |
| --- | --- |
| nominal_coverage | Float |
| lower | Integer |
| upper | Integer |

### Mathematical constraints

$$
0 \leq l \leq u
$$

$$
0 < c < 1
$$

$$
\mathbb{E}[Y] \geq 0
$$

The predictive distribution must be valid and
supported on non-negative integer counts.

Distribution parameters must conform to their
family-specific mathematical contract.

The persisted distribution representation must
contain enough information to reconstruct the
supported probability operations.

Derived summaries must be consistent with the
underlying predictive distribution.

Central prediction intervals must be nested for
increasing nominal coverage.

FORECAST mode requires an established information
cutoff and admissible prediction inputs.

SCENARIO mode requires documented hypothetical
input assumptions.

Related invariants:

- DI-006 to DI-008
- DI-010
- DI-014
- DI-021

## 18. DC-012: Evaluation Result

### Purpose

Represent individual scientific performance metrics
and their evaluation context.

### Schema

| Field | Type | Nullability |
| --- | --- | --- |
| metric_result_id | Identifier | Required |
| evaluation_run_id | Identifier | Required |
| evaluation_protocol_version | Identifier | Required |
| model_id | Identifier | Required |
| dataset_version_id | Identifier | Required |
| metric_id | Identifier | Required |
| metric_value | Float | Conditional |
| metric_status | Enum | Required |
| sample_size | Integer | Required |
| evaluation_scope | Object | Required |
| prediction_mode | Enum | Required |
| forecast_horizon_days | Integer | Nullable |
| generated_at | Timestamp | Required |

### Primary key

    metric_result_id

### Candidate metric statuses

- VALID
- UNDEFINED
- NON_FINITE

### Constraints

- Sample size must be non-negative.
- Valid metrics must have an admissible finite value.
- Undefined and non-finite outcomes must be explicitly
  represented and must not silently become zero.
- Metric-specific value domains must be enforced.
- Evaluation populations and aggregation conventions
  must remain identifiable.
- Forecast horizons must be defined consistently.
- Retrospective and operational forecast performance
  must remain distinguishable.

## 19. Relational integrity

### 19.1 Primary keys

Primary keys must uniquely identify canonical records
at their declared granularity.

Raw source keys may differ from normalised keys.

Multiple dataset versions require version-aware
physical identities.

Historical revisions of the same logical observation
must remain distinguishable through version-aware
physical identities.

Point-in-time reconstruction requires retaining the
historical value and availability metadata associated
with each relevant revision.

A latest-version snapshot alone is insufficient for
historical information reconstruction.

### 19.2 Foreign keys

Foreign key validation must establish:

- Existence of the referenced record.
- Compatibility of reference versions.
- Compatibility of geographical boundaries.
- Validity for the relevant reference period.

### 19.3 Functional dependencies

Within a fixed geographical reference version:

    prefecture_code -> name_en, name_ja

Within a compatible demographic dataset version:

    prefecture_code, reference_date,
    population_definition_id -> population_total

Within a canonical outcome dataset version:

    prefecture_code, period_start,
    period_end_exclusive -> transport_count,
    observation_status

Functional dependencies must be verified against
actual source semantics.

## 20. Integration contracts

### 20.1 Join cardinalities

| Integration | Expected cardinality |
| --- | --- |
| Outcome to prefecture reference | Many-to-one |
| Weather observation to station reference | Many-to-one |
| Outcome to aggregated prefectural weather | One-to-one |
| Outcome to selected demographic profile | Many-to-one |

Cardinalities apply to the selected canonical
versions and information contexts.

Unexpected many-to-many joins must fail validation
unless explicitly justified by the transformation.

### 20.2 Spatial weather aggregation

Station-level meteorological observations must be
aggregated or mapped to the analytical geographic
resolution before outcome integration.

A candidate weighted aggregation is:

$$
W_{g,t} =
\sum_{j \in S_g} w_{g,j} W_{j,t}
$$

With:

$$
w_{g,j} \geq 0
$$

$$
\sum_{j \in S_g} w_{g,j} = 1
$$

The selected method must document:

- Station selection.
- Weight definitions.
- Missing-station policies.
- Historical station changes.
- Measurement aggregation semantics.
- Geographic representativeness limitations.

No definitive aggregation method is established
before data investigation.

### 20.3 Point-in-time integration

For prediction cutoff s, an information item is
admissible only under the documented availability
policy.

Known information availability must satisfy:

$$
t_{\mathrm{available}} \leq s
$$

Demographic selection must account for statistical
reference dates, publication dates and revisions.

Weather forecast selection must account for issuance,
availability and target validity.

Temporal joins must not introduce future information.

### 20.4 Row count preservation

When integrating a canonical outcome dataset through
many-to-one or one-to-one left joins, the number of
outcome rows must remain unchanged.

Target values must remain unchanged unless an
explicit target transformation is specified.

Dropped, unmatched or rejected observations must
be reported separately.

## 21. Validation architecture

### 21.1 Field-level validation

- Logical type.
- Nullability.
- Identifier format.
- Numerical domain.
- Measurement unit.
- Timestamp representation.

### 21.2 Row-level validation

- Temperature ordering.
- Observation period ordering.
- Population consistency.
- Observation status and value consistency.
- Forecast issuance and availability consistency.

### 21.3 Dataset-level validation

- Primary key uniqueness.
- Schema completeness.
- Temporal coverage.
- Geographical coverage.
- Duplicate detection.
- Missing-value profiles.
- Unexpected overlapping periods.

### 21.4 Cross-dataset validation

- Referential integrity.
- Join cardinalities.
- Version compatibility.
- Point-in-time correctness.
- Geographic compatibility.
- Provenance consistency.

### 21.5 Validation outcomes

Candidate validation severities:

- ERROR: contract violation preventing acceptance.
- WARNING: documented quality issue requiring review.
- INFO: diagnostic information.

Errors must prevent publication of affected validated
dataset versions.

Warnings must not be silently discarded.

The validation policy must distinguish full dataset
rejection from explicitly authorised row quarantine.

Quarantined observations must remain traceable to
their source resources and rejection reasons.

### 21.6 Independent validation dimensions

Source validation must distinguish the physical structure of a resource from the statistical validity of its observations.

The following validation dimensions are evaluated independently.

| Dimension | Responsibility |
|---|---|
| Physical structure | Resource readability, worksheets, headers and unnamed cells |
| Schema compatibility | Recognition of required and supplementary source fields |
| Observation identity | Valid geographical identifiers and observation periods |
| Primary outcome | Validity of the reported transport count |
| Supplementary classifications | Validity and reconciliation of available category counts |
| Coverage | Completeness and uniqueness within the expected observation domain |
| External reconciliation | Agreement with independently documented reference totals |
| Provenance | Resource identity, lineage and applicable exceptions |

Each applicable validation check must distinguish success, failure and non-evaluation.

Successful schema identification must not be interpreted as successful observation validation.

Likewise, equality between an expected observation count and the physical row count of a worksheet must not be interpreted as proof of coverage.

Coverage is established by comparing observed keys with the explicitly defined expected geographical and temporal domain.

Where this domain cannot be established, completeness must be reported as undetermined.

An exception recognized during schema profiling does not automatically authorize exclusion or transformation of data during subsequent processing. The relevant processing stage must enforce the same documented conditions or establish a separately justified treatment.

## 22. Validation report contract

Each validation report should record:

- Validation report identifier.
- Contract identifier and schema version.
- Dataset identifier and version.
- Validation execution timestamp.
- Number of examined records.
- Number of accepted records.
- Number of rejected or quarantined records.
- Rule identifiers.
- Violation counts and severity.
- Relevant diagnostic examples.
- Final acceptance status.

A successful validation report establishes compliance
with the implemented contract rules.

It does not establish the absence of all possible
scientific or reporting biases.

### Validation dimension results

In addition to the overall acceptance status, validation reports must retain the results of individual validation dimensions.

Each evaluated rule must identify its scope and execution outcome.

| Outcome | Meaning |
|---|---|
| `PASS` | The applicable constraint was evaluated and satisfied |
| `FAIL` | The applicable constraint was evaluated and violated |
| `NOT_EVALUATED` | The constraint could not be evaluated or was not applicable |

A non-evaluated constraint must include the reason for its non-evaluation.

Rule outcomes remain distinct from validation severities. A rule result describes the outcome of an individual check, whereas its severity determines the consequences of a detected issue.

Recognized source exceptions must retain their documented identifiers, applicable resource fingerprints and affected source locations.

Acceptance of a primary outcome does not establish acceptance of its supplementary statistical classifications.

## 23. Missing-value and imputation policies

Missing values must remain distinguishable from:

- Observed zero values.
- Invalid source values.
- Uncollected periods.
- Unavailable forecast inputs.

Statistical imputation of target counts is not authorized by default.

Deterministic reconstruction is a distinct operation. It is permitted only when an explicit, source-specific policy establishes the constraints, supporting information, resource scope and resulting provenance.

A reconstructed target must not be presented as a directly reported observation.

Missing observation keys must not be assigned zero counts solely because the corresponding source records are absent.

The inclusion of reconstructed outcomes in analytical datasets must follow an explicit scientific eligibility policy.

Feature imputation requires:

- Explicit feature-specific policy.
- Documented scientific justification.
- Training-only estimation of learned parameters.
- Reproducible transformation metadata.
- Evaluation of the resulting limitations.

Source-specific sentinel values must be interpreted
only after verification of source documentation.

## 24. Schema evolution

Contracts use explicit schema versions.

Candidate versioning conventions:

- MAJOR: incompatible schema or semantic change.
- MINOR: backward-compatible extension.
- PATCH: clarification without incompatible behaviour.

Compatibility must be assessed against actual
consumers rather than inferred solely from the
version number.

Changes to units, granularity, meaning, identity or
availability rules may constitute breaking changes
even when physical field types remain unchanged.

Dataset version and schema version represent
different concepts and must remain distinguishable.

### FDMA historical investigation revision

The draft versions of DC-003 and DC-009 are advanced to 0.2.0
to introduce explicit target provenance and deterministic
reconstruction semantics.

These contracts remain preliminary and have not yet been
implemented in the production data pipeline.

All other contract versions remain unchanged.

### JMA historical reference investigation revision

The draft versions of DC-004 and DC-005 are advanced
from 0.1.0 to 0.2.0 following the historical
meteorological reference investigation.

The revised contracts distinguish station identity,
historical station metadata, documented measurement
capability and actual meteorological observations.

They also introduce explicit requirements concerning
temporal association, geographical correspondence
and the preservation of element-specific statistical
discontinuities.

The revision reflects the properties of the inspected
JMA reference resources rather than assumptions about
the final meteorological observation network.

### JMA meteorological observation pilot revision

The draft versions of DC-004 and DC-005 are advanced
from 0.2.0 to 0.3.0 following the examination of
three original daily meteorological observation exports.

The physical field definitions remain unchanged.

DC-004 introduces additional requirements concerning
the interpretation of geographical metadata and the
evidence supporting historical prefecture assignments.

DC-005 refines the representation of element-specific
measurement quality, statistical homogeneity and
analytical eligibility.

The preservation of a reported measurement and the
decision to use it in a scientific analysis are
explicitly distinguished.

These revisions concern draft contracts that have
not yet been implemented in the production data
pipeline.

Compatibility with future production consumers must
be assessed independently of the absence of physical
schema modifications.

All other contract versions remain unchanged.

## 25. Verification strategy

Contract verification will include:

- Unit tests for field and row constraints.
- Synthetic invalid input fixtures.
- Primary key and foreign key tests.
- Join cardinality tests.
- Dataset version compatibility tests.
- Point-in-time leakage tests.
- Source checksum verification.
- Integration tests for normalisation pipelines.
- Scientific validation of transformation assumptions.

Validation rules must be linked to relevant system
requirements and domain invariants.

## 26. Implementation strategy

Candidate implementation mechanisms include:

- Python value objects for small domain structures.
- Typed tabular schemas for analytical datasets.
- Database constraints and validation queries.
- Explicit vectorised validation functions.
- Structured metadata manifests.
- Application-level scientific integrity checks.

No dedicated data validation framework is mandatory
until its practical benefit has been established.

Canonical contracts define expected behaviour.

Specific libraries and physical storage schemas
are implementation decisions.

## 27. Open contract questions

- Which historical FDMA observations satisfy the identified source schemas
  and canonical observation constraints?
- Which collection periods provide complete daily prefecture-level coverage?
- Which supplementary reporting categories remain semantically comparable
  across historical source versions?
- Are the identified prefecture codes and administrative boundaries
  historically compatible with the other institutional sources?
- Which source-specific missing-value conventions can be established,
  particularly for the incomplete historical panels and the 2026 age counts?
- Which station metadata histories are accessible?
- How are WBGT measurement locations identified?
- Which demographic definitions are compatible?
- Which publication and revision timestamps are available?
- Which historical forecast products are accessible?
- Which spatial weather aggregation method is justified?
- Which physical schema and validation tools are suitable?

These questions must be investigated before the
candidate contracts are considered final.
