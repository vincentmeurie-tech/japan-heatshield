
# Japan HeatShield: Domain Model

## 1. Purpose

This document defines the principal domain concepts,
identities, relationships and invariants of Japan
HeatShield.

It translates the mathematical framework and functional
decomposition into a preliminary domain model.

The domain model is independent of specific storage,
web application and visualisation technologies.

Related documents:

- project-charter.md
- requirements.md
- mathematical-framework.md
- functional-decomposition.md

## 2. Modelling principles

The domain model distinguishes:

- Entities identified by stable domain identities.
- Value objects defined by their values.
- Immutable scientific and data artifacts.
- Domain behaviours expressed through explicit contracts.
- Tabular representations for analytical datasets.
- Persistence and application-specific representations.

Not every domain concept requires a dedicated Python class.

Object-oriented abstractions must not unnecessarily replace
efficient vectorised or relational data processing.

Domain-driven design patterns will be adopted selectively
where they improve correctness and maintainability.

## 3. Mathematical foundations

### 3.1 Valid domain objects

Let A_i denote the admissible domain of attribute i.

The initial object space is:

$$
\mathcal{O}_0 = \prod_{i=1}^{n} A_i
$$

Let V denote a validity predicate.

The valid domain object space is:

$$
\mathcal{O} =
\{o \in \mathcal{O}_0 \mid V(o)=1\}
$$

Domain invariants restrict the admissible object space.

Operations must preserve relevant invariants whenever
their documented preconditions are satisfied.

### 3.2 Entity identity

Let id denote an entity identification function.

Domain identity equivalence is defined as:

$$
e_1 \sim e_2
\iff
\operatorname{id}(e_1)=\operatorname{id}(e_2)
$$

Identity equivalence does not imply equality of every
attribute or historical representation.

### 3.3 Value equality

Value objects are defined by their meaningful attributes.

Two value objects are equivalent when their canonical
attribute values are equivalent.

Value objects should generally be immutable.

## 4. Logical domain areas

| Area | Responsibility |
| --- | --- |
| Geography and Time | Spatial and temporal identification |
| Data and Provenance | Source resources, observations and lineage |
| Feature Engineering | Explanatory variable definitions and values |
| Statistical Modelling | Model specifications, training and artifacts |
| Predictive Inference | Prediction requests and distributions |
| Scientific Evaluation | Evaluation protocols, metrics and reports |

These areas represent logical domain groupings.

They do not necessarily correspond to independent
deployable services or formal DDD bounded contexts.

## 5. Geography and Time

### 5.1 PrefectureCode

Classification: Value Object.

Represents a canonical Japanese prefecture identifier.

Candidate representation: a two-character administrative
code.

Invariants:

- The code must conform to the adopted reference scheme.
- Leading zeros must be preserved.
- The referenced prefecture must exist for the relevant
  observation period.

The definitive coding scheme must be validated during
data investigation.

### 5.2 Prefecture

Classification: Entity.

Candidate attributes:

- prefecture_code
- name_en
- name_ja
- geographical reference metadata

Identity:

    prefecture_code

Population and demographic characteristics are represented
separately because they vary over time.

Historical changes in geographical boundaries must be
considered if relevant to the available datasets.

### 5.3 ObservationPeriod

Classification: Value Object.

Represents a half-open calendar interval:

$$
I=[t_{\mathrm{start}},t_{\mathrm{end}})
$$

Invariant:

$$
t_{\mathrm{start}} < t_{\mathrm{end}}
$$

Adjacent periods can be represented without overlap.

Japanese calendar dates must be interpreted using Japan
Standard Time where applicable.

Technical timestamps must be timezone-aware.

Daily observation periods remain the preferred resolution,
subject to source data feasibility.

### 5.4 ObservationKey

Classification: Value Object.

Candidate attributes:

- prefecture_code
- observation_period

This key identifies a canonical prefecture-level analytical
observation period.

It does not necessarily identify raw source records,
which may contain additional dimensions, geographical
identifiers or reporting categories.

### 5.5 InformationCutoff

Classification: Value Object.

Represents the latest permissible information availability
time for a prediction or historical simulation.

An information item is admissible only when its verified
availability time satisfies:

$$
t_{\mathrm{available}} \leq t_{\mathrm{cutoff}}
$$

Unknown availability must not silently be interpreted as
confirmed availability.

Explicit conservative assumptions may be used when justified
and documented.

### 5.6 ForecastHorizon

Classification: Value Object.

Represents the temporal distance between a forecast
reference date and its target period.

Horizon conventions must specify the issuance reference,
calendar interpretation and target period.

Supported horizons depend on meteorological data
availability and scientific evaluation feasibility.

### 5.7 Conceptual relationships

```mermaid
classDiagram
    class PrefectureCode
    class Prefecture
    class ObservationPeriod
    class ObservationKey
    class InformationCutoff

    Prefecture --> PrefectureCode
    ObservationKey --> PrefectureCode
    ObservationKey *-- ObservationPeriod
```

## 6. Data and Provenance

### 6.1 DataSource

Classification: Entity or immutable source definition.

Represents an identifiable institutional data source.

Candidate attributes:

- source_id
- institution
- resource category
- reference URL
- usage conditions
- attribution requirements

Candidate institutions include FDMA, JMA, e-Stat and
the Ministry of the Environment.

### 6.2 RawResource

Classification: Immutable resource record.

Represents acquired original content.

Candidate attributes:

- resource_id
- source_id
- source URL or source reference
- original filename
- content checksum
- content size
- media or file format

Original content must not be silently modified.

SHA-256 is the candidate integrity checksum algorithm.

Resource identity and content equality must remain
distinguishable.

### 6.3 AcquisitionRecord

Classification: Entity.

Represents an individual acquisition operation.

Candidate attributes:

- acquisition_id
- source_id
- resource reference
- started_at
- completed_at
- acquisition status
- error information where applicable

Separate acquisition operations may retrieve identical
content.

### 6.4 DatasetVersion

Classification: Immutable scientific data artifact.

Candidate attributes:

- dataset_id
- version_id
- schema version
- source resource references
- creation timestamp
- temporal coverage
- geographical coverage
- integrity metadata
- transformation references

Identity is determined by the dataset and version
identifiers.

A published dataset version must not be modified in place.

Corrections must produce a distinguishable version.

### 6.5 TransformationRecord

Classification: Immutable execution record.

Candidate attributes:

- transformation_id
- input resource or dataset versions
- output dataset versions
- transformation configuration
- software revision
- execution timestamp
- validation status

Transformation records support reproducibility and data
lineage.

### 6.6 AvailabilityMetadata

Classification: Value Object.

Candidate attributes:

- event or reference time
- available_at
- ingested_at
- availability evidence
- availability assumption, where applicable

Publication time, observation time and ingestion time
must remain distinguishable.

Historical revisions must be represented explicitly
where relevant to point-in-time evaluation.

### 6.7 EmergencyTransportObservation

Classification: Analytical observation concept.

Represents the reported or explicitly reconstructed count of people transported by emergency services for heat-related conditions.

Candidate attributes:

- observation key
- source transport count
- canonical transport count
- observation status
- value origin
- reconstruction rule reference
- source record reference
- quality flags
- availability metadata
- dataset version reference

For an available and admissible canonical count:

$$
y\in\mathbb N_0
$$

The observation status describes the availability and derivation of the canonical value.

The value origin describes its relationship with the original source information.

A directly reported observation preserves equality between its source and canonical counts.

A reconstructed observation requires an authorized transformation and explicit provenance.

Missing or uncollected observations must not automatically be converted into zero-count observations.

The target represents emergency transports, not all heat-related illnesses.

Supplementary age, severity and location classifications may require separate normalized relations.

A contradiction in a supplementary classification must remain identifiable without necessarily invalidating the primary outcome.

#### Mathematical representation of reconstruction

Let $\mathcal C(r)$ denote the set of canonical values compatible with the documented reconstruction constraints for source record $r$.

A deterministic reconstruction is admissible only when:

$$
|\mathcal C(r)|=1
$$

and the conditions of an authorized reconstruction policy are satisfied.

The reconstructed value is the unique element of $\mathcal C(r)$.

Existence and uniqueness under the constraints do not establish that the source measurements themselves are free from error.

#### Analytical eligibility

Observation validity and analytical eligibility are distinct.

Let $V(r)$ denote the elementary validity predicate and $E(r,c)$ the eligibility predicate for scientific context $c$.

Then:

$$
E(r,c)=1\Rightarrow V(r)=1
$$

The converse does not necessarily hold.

Eligibility may depend on quality findings, value origin, evaluation scope and information availability.

The canonical domain representation must preserve the information required to evaluate these conditions.

### 6.8 WeatherValues

Classification: Value Object or tabular value structure.

Candidate attributes:

- minimum temperature
- maximum temperature
- mean temperature
- relative humidity
- WBGT
- night-time temperature indicators

Units must be explicit.

For complete and comparable temperature measurements:

$$
T_{\min} \leq T_{\max}
$$

For relative humidity expressed as a percentage:

$$
0 \leq RH \leq 100
$$

Missing values must follow explicit data contracts.

Additional physical and source-specific constraints
will be defined after data investigation.


### 6.9 WeatherObservation

Classification: Analytical observation concept.

Represents meteorological conditions observed at an
identified measurement location during a defined period.

Candidate attributes:

- station identifier
- station metadata version reference
- observation period
- weather values
- measurement quality information
- availability metadata
- source resource reference
- dataset version reference

The interpretation of a meteorological observation
depends on the location, instrumentation and measurement
conditions under which it was obtained.

These properties may change without a corresponding
change in station identity.

Raw station observations must remain distinguishable
from derived prefectural weather indicators.

The quality of a meteorological observation is not necessarily
a property of the observation record as a whole.

A station may provide a temperature measurement of normal quality
and a measurement of another element requiring caution during
the same observation period.

Measurement quality must therefore remain associated with the
meteorological element it describes.

The quality attributed to a measurement by its producer and
its eligibility for a particular scientific analysis are
distinct concepts.

An observation may be admissible for an analysis requiring mean
temperature alone while being unsuitable for another analysis
requiring a complete vector of temperature and humidity
measurements.

Analytical eligibility consequently depends on the required
variables, the applicable quality policy and the scientific
purpose of the analysis.

An eligibility decision must not alter the original measurement
or its source quality information.

#### WeatherStation

Classification: Reference identity concept.

Represents the identity of a meteorological station
within an identified measurement network.

Candidate attributes:

- station identifier
- measurement network identifier
- source station identifier

A station identifier establishes identity within a
network. It does not establish a permanent location,
unchanged instrumentation or statistical continuity.

Correspondences between identifiers belonging to
different source systems require documented evidence.

Physical proximity or similarity of station names
does not establish identity equivalence.

#### WeatherStationVersion

Classification: Versioned reference concept.

Represents the properties of a meteorological station
during an established validity period.

Candidate attributes:

- station identifier
- station version identifier
- station name
- geographical coordinates
- elevation
- original regional designation
- prefecture reference
- measurement capabilities
- validity period
- availability metadata
- source resource reference

A station may be associated with successive metadata
versions reflecting changes in location, elevation,
instrumentation or measurement capability.

Successive versions must remain distinguishable.

Historical gaps and ambiguous validity intervals
must not be concealed through arbitrary extension
or selection of reference records.

The physical presence of a metadata value does not establish
that its canonical interpretation is known.

Geographical measurements whose units or source representations
cannot be established must remain distinguishable from
successfully normalised quantities.

A station version may therefore have an established location
and validity period while some of its geographical properties
remain unresolved.

Similarly, administrative geographical membership establishes
where a station is located, not the population or territory
for which its measurements are representative.

#### Temporal association

Let $V(s)$ denote the metadata versions associated
with station $s$.

For a version $v$ whose validity bounds are established,
let its validity interval be:

$$
I_v = [a_v,b_v)
$$

For an observation period $P$, the compatible versions
are:

$$
\mathcal{V}(s,P) =
\{v \in V(s) : P \subseteq I_v\}
$$

A direct temporal association is unambiguous when:

$$
|\mathcal{V}(s,P)| = 1
$$

An empty set indicates that no compatible version
has been established.

A set containing several versions indicates an
ambiguous association.

Missing validity bounds require supporting temporal
evidence rather than an assumption of unlimited
validity.

#### Measurement capability

For a station metadata version $v$ and a meteorological
element $e$, measurement capability is represented by:

$$
C(v,e) \in \{1,0,\bot\}
$$

A value of $1$ denotes an established measurement
capability.

A value of $0$ denotes an established absence of
measurement capability.

The symbol $\bot$ denotes an unknown capability.

Measurement capability and observation availability
are distinct properties.

The former describes what the station can measure.
The latter concerns the existence, validity and
availability of an actual measurement.

#### Statistical continuity

Continuity of station identity does not establish
continuity of the corresponding measurement series.

Changes in location, instrumentation and observation
methods may affect meteorological elements differently.

Documented discontinuities must remain associated
with the affected station, period and meteorological
element.

Their consequences for statistical analysis must be
assessed before affected observations are excluded,
combined or corrected.

#### Geographical representation

A station's geographical location and its administrative
membership are distinct from its capacity to represent
meteorological conditions across a prefecture.

A prefecture-level weather indicator is a derived
quantity requiring an explicit geographical mapping
and aggregation procedure.

The properties of that procedure belong to the
analytical dataset construction process.

#### Information availability

A historical metadata version describes the properties
of a station during its validity period.

It does not necessarily establish when those properties
became available to an external information user.

Operational forecasting experiments must preserve
this distinction.

The canonical representations of these concepts
are defined by DC-004 and DC-005.


### 6.10 WeatherForecast

Classification: Versioned prediction record.

Represents meteorological conditions predicted for a
future target period.

Candidate attributes:

- geographical or station identifier
- issued_at
- target period
- weather values
- availability metadata
- source forecast reference

Weather forecasts must remain distinguishable from
observed weather.

Multiple forecast issuances may target the same location
and period.

Operational use requires established availability at
the relevant prediction cutoff.

### 6.11 DemographicProfile

Classification: Versioned analytical observation.

Candidate attributes:

- prefecture_code
- reference period
- total population
- population by age category
- population density, where available
- availability metadata
- dataset version reference

Population denominators must be positive when used
for incidence calculations or model offsets.

Age group counts must be non-negative.

Where age groups form a complete and disjoint population
partition under a consistent definition, their sum
must reconcile with the total population within any
documented source-specific tolerances.

### 6.12 Observation status

Candidate statuses include:

- OBSERVED
- RECONSTRUCTED
- MISSING
- NOT_COLLECTED
- INVALID

`RECONSTRUCTED` identifies a canonical value derived under an explicitly authorized deterministic reconstruction policy.

`INVALID` identifies a source validation state. Invalid source records must not be admitted into canonical datasets as valid observations.

The reconstruction status is applicable only to observation types for which a corresponding policy has been established.

These statuses must be refined against actual source
reporting conventions.

Invalid values must be rejected or quarantined rather
than silently admitted into validated datasets.

### 6.13 Data lineage

Versioned resources and transformation relationships
form a directed lineage graph.

An edge from resource u to resource v indicates that
u contributed to the construction of v.

Lineage between immutable resource versions must be
acyclic.

The system must support tracing scientific outputs
back to their relevant source resources and software
configurations.

## 7. Feature Engineering

### 7.1 FeatureDefinition

Classification: Value Object or immutable schema element.

Candidate attributes:

- feature name
- data type
- measurement unit
- admissible value domain
- transformation description
- missing-value policy
- temporal availability requirements

### 7.2 FeatureSchema

Classification: Immutable versioned definition.

Represents the ordered set of explanatory variables
expected by a model or processing operation.

Candidate attributes:

- schema identifier
- schema version
- ordered feature definitions

Feature names must be unique within a schema.

Feature ordering, units and transformation semantics
must be explicit.

### 7.3 FeatureVector

Classification: Mathematical value structure.

Represents feature values associated with a defined
feature schema.

For a schema containing d features:

$$
x \in \prod_{i=1}^{d} A_i
$$

The feature vector must conform to its associated schema.

Missing values are admissible only when explicitly
supported by the schema and consuming operation.

### 7.4 FeatureDataset

Classification: Versioned analytical dataset.

Represents a collection of feature observations,
potentially associated with observed outcomes.

Candidate attributes:

- dataset version reference
- feature schema reference
- observation keys
- feature values
- target values where applicable
- availability metadata

Analytical feature datasets should use efficient
tabular representations.

A dedicated Python object is not required for every row.

## 8. Statistical Modelling

### 8.1 ModelSpecification

Classification: Immutable model definition.

Candidate attributes:

- model family
- specification version
- mathematical assumptions
- required feature schema
- supported configuration parameters

Candidate model families include historical baselines,
Poisson regression and negative binomial regression.

### 8.2 TrainingConfiguration

Classification: Value Object or versioned configuration.

Candidate attributes:

- configuration identifier
- model specification reference
- feature selection
- hyperparameters
- preprocessing configuration
- random seed where applicable

The configuration must contain the information necessary
to reproduce the intended training procedure.

### 8.3 TrainingRun

Classification: Entity.

Represents an individual training execution.

Candidate attributes:

- run_id
- model specification reference
- training configuration reference
- training dataset version
- software revision
- started_at
- completed_at
- execution status
- diagnostic results

A failed training run must not be treated as a successful
model artifact.

### 8.4 FittedModelArtifact

Classification: Immutable scientific artifact.

Represents a fitted model and the information required
for compatible predictive inference.

Candidate attributes:

- model_id
- training run reference
- model specification reference
- feature schema version
- fitted parameters or serialized model
- fitted preprocessing parameters
- artifact checksum
- software compatibility metadata

Model artifacts must not be modified in place.

Loading an artifact must establish compatibility with
the intended prediction implementation.

Untrusted serialized artifacts must not be loaded
without an appropriate security policy.

### 8.5 Conceptual relationships

```mermaid
classDiagram
    class ModelSpecification
    class TrainingConfiguration
    class DatasetVersion
    class TrainingRun
    class FittedModelArtifact

    TrainingRun --> ModelSpecification
    TrainingRun --> TrainingConfiguration
    TrainingRun --> DatasetVersion
    TrainingRun "1" --> "0..*" FittedModelArtifact : produces
```

## 9. Predictive Inference

### 9.1 PredictiveDistribution

Classification: Behavioural contract.

Represents a probability distribution supported on
non-negative integer counts.

Required mathematical properties:

$$
p(k) \geq 0
$$

$$
\sum_{k=0}^{\infty} p(k)=1
$$

Candidate operations:

- pmf(count)
- cdf(count)
- mean()
- variance()
- quantile(probability)

Supported distributions must provide finite moments
when these operations are required.

Numerical accuracy and tail-handling policies must be
documented.

### 9.2 Candidate distribution implementations

Candidate implementations include:

- PoissonDistribution
- NegativeBinomialDistribution
- EmpiricalCountDistribution

These are candidate implementation concepts rather
than mandatory class definitions.

```mermaid
classDiagram
    class PredictiveDistribution {
        <<interface>>
        +pmf(count) float
        +cdf(count) float
        +mean() float
        +variance() float
        +quantile(probability) int
    }

    PoissonDistribution ..|> PredictiveDistribution
    NegativeBinomialDistribution ..|> PredictiveDistribution
    EmpiricalCountDistribution ..|> PredictiveDistribution
```

### 9.3 PredictionInterval

Classification: Value Object.

Candidate attributes:

- lower
- upper
- nominal_coverage

Invariants:

$$
l,u \in \mathbb{N}_0
$$

$$
l \leq u
$$

$$
0 < c < 1
$$

Central prediction intervals constructed from the same
distribution must be nested as nominal coverage increases.

Nominal coverage must remain distinguishable from
empirical evaluation coverage.

### 9.4 ThresholdExceedanceProbability

Classification: Value Object.

Candidate attributes:

- threshold
- probability

For an integer threshold c:

$$
P(Y \geq c)=1-F(c-1)
$$

Probabilities must belong to [0, 1].

Thresholds must not be presented as operational emergency
capacity limits without supporting evidence.

### 9.5 PredictionMode

Classification: Enumeration.

Candidate values:

- RETROSPECTIVE
- FORECAST
- SCENARIO

The mode describes the information assumptions and
scientific interpretation of the prediction.

### 9.6 PredictionRequest

Classification: Value Object or application request.

Candidate attributes:

- target observation key
- prediction mode
- information cutoff where applicable
- requested model reference or selection policy
- hypothetical input references where applicable

Operational forecast requests must define a valid
issuance context and target period.

Scenario requests must identify their hypothetical
assumptions explicitly.

### 9.7 PredictionResult

Classification: Immutable prediction record.

Candidate attributes:

- prediction_id
- prediction request reference
- fitted model artifact reference
- feature dataset or input reference
- generated_at
- forecast issuance metadata where applicable
- predictive distribution representation
- expected count
- prediction intervals
- threshold exceedance probabilities
- uncertainty and limitation metadata

The expected count may be fractional but must be
non-negative.

A prediction result must remain traceable to its fitted
model and relevant inputs.

Retrospective results must not be labelled as validated
operational forecasts.

### 9.8 Conceptual relationships

```mermaid
classDiagram
    class PredictionRequest
    class PredictionMode
    class PredictionResult
    class FittedModelArtifact
    class PredictiveDistribution
    class PredictionInterval

    PredictionRequest --> PredictionMode
    PredictionResult --> PredictionRequest
    PredictionResult --> PredictiveDistribution
    FittedModelArtifact "1" <-- "0..*" PredictionResult
    PredictionResult "1" *-- "0..*" PredictionInterval
```

## 10. Scientific Evaluation

### 10.1 EvaluationProtocol

Classification: Immutable versioned definition.

Candidate attributes:

- protocol_id
- protocol version
- evaluation objectives
- dataset versions
- temporal split strategy
- model selection policy
- metric definitions
- final evaluation restrictions

The protocol must distinguish model selection from
final held-out evaluation.

### 10.2 TemporalSplit

Classification: Value Object.

Represents temporally ordered training and evaluation
periods.

For a simple split:

$$
I_{\mathrm{train}}=[a,b)
$$

$$
I_{\mathrm{evaluation}}=[c,d)
$$

with:

$$
a < b \leq c < d
$$

Information availability and overlapping target windows
must also be considered.

Temporal separation alone is not sufficient to prevent
data leakage.

### 10.3 BacktestFold

Classification: Immutable evaluation specification.

Candidate attributes:

- fold identifier
- temporal split
- simulated issuance context
- supported forecast horizons
- admissible dataset references

Each fold must reproduce the information restrictions
of the intended prediction setting.

### 10.4 MetricDefinition

Classification: Immutable metric definition.

Candidate attributes:

- metric identifier
- mathematical definition
- expected prediction representation
- optimisation direction
- aggregation rules
- numerical handling policy

Candidate metrics include MAE, RMSE, negative logarithmic
score, Ranked Probability Score, interval coverage and
interval width.

### 10.5 MetricResult

Classification: Scientific value or result record.

Candidate attributes:

- metric definition reference
- metric value
- model reference
- evaluation scope
- sample size
- forecast horizon where applicable
- validity status

Non-finite or undefined metric results must be handled
explicitly and must not silently become zero.

Metrics must remain associated with their evaluation
population and aggregation conventions.

### 10.6 EvaluationRun

Classification: Entity.

Candidate attributes:

- evaluation_run_id
- evaluation protocol reference
- evaluated model references
- execution configuration
- execution timestamps
- execution status

### 10.7 EvaluationReport

Classification: Immutable scientific artifact.

Candidate attributes:

- report identifier
- evaluation run reference
- metric results
- calibration diagnostics
- geographical and temporal performance breakdowns
- documented limitations

Evaluation reports must distinguish retrospective
estimation performance from operational forecast
performance.

## 11. Domain invariants

| ID | Invariant | Related rule |
| --- | --- | --- |
| DI-001 | Reported and deterministically reconstructed transport counts must be non-negative integers. | BR-001 |
| DI-002 | Population denominators are positive when used for incidence. | BR-002 |
| DI-003 | Geographic identifiers reference valid territories. | BR-003 |
| DI-004 | Missing counts are distinct from observed zero counts. | BR-004 |
| DI-005 | Measurement units are explicit. | BR-005 |
| DI-006 | Predictive distributions have valid non-negative count support. | BR-006 |
| DI-007 | Prediction intervals have ordered non-negative bounds. | BR-007 |
| DI-008 | Operational inputs respect the information cutoff. | BR-008 |
| DI-009 | Evaluation windows respect temporal and information constraints. | BR-009 |
| DI-010 | Prediction modes remain distinguishable. | BR-010 |
| DI-011 | Aggregation respects geographic and reporting definitions. | BR-011 |
| DI-012 | Source usage conditions are respected. | BR-012 |
| DI-013 | Event, availability and ingestion times remain distinct. | BR-013 |
| DI-014 | Expected counts may be fractional and are non-negative. | BR-014 |
| DI-015 | Complete comparable temperature bounds are ordered. | FR-DPR-004 |
| DI-016 | Relative humidity percentages belong to [0, 100]. | FR-DPR-004 |
| DI-017 | Model inputs conform to the fitted feature schema. | FR-DPR-004, FR-PRD-007 |
| DI-018 | Published dataset and model versions are immutable. | NFR-REP-003, FR-MOD-008 |
| DI-019 | Versioned data lineage is acyclic. | FR-DPR-010 |
| DI-020 | Observation periods have positive duration. | FR-DPR-003 |
| DI-021 | Central intervals from one distribution are nested. | FR-PRD-003 |
| DI-022 | Reported and reconstructed values retain distinguishable origins and source representations. | BR-004, FR-DPR-010 |
| DI-023 | Deterministic reconstruction requires an authorized rule, supporting provenance and a uniquely determined admissible value. | BR-004, FR-DPR-004, FR-DPR-011 |
| DI-024 | Analytical eligibility preserves applicable quality, reconstruction and information availability constraints. | BR-008, BR-009, FR-DPR-009 |
| DI-025 | Station identity remains distinguishable from historical station metadata and source identifier representations. | FR-DPR-004, FR-DPR-010 |
| DI-026 | Station observations reference a metadata version whose applicability to the observation period is established. | FR-DPR-003, FR-DPR-004 |
| DI-027 | Established measurement capability, established absence of capability and unknown capability remain distinguishable. | FR-DPR-004 |
| DI-028 | Station-level observations and derived territorial weather indicators retain distinguishable geographical meanings. | BR-011, FR-DPR-010 |
| DI-029 | Documented meteorological discontinuities remain recoverable for the affected stations, periods and measurement elements. | FR-DPR-004, FR-DPR-010 |
| DI-030 | Source measurement quality remains identifiable for each meteorological element independently of subsequent analytical eligibility decisions. | FR-DPR-004, FR-DPR-010 |


Some invariants are enforced by domain objects.

Others require dataset validation, repository policies,
workflow checks or scientific evaluation.

## 12. Representation strategy

The project distinguishes:

- Domain concepts and invariants.
- Python behavioural objects and value types.
- Vectorised analytical datasets.
- Persistent storage records.
- API request and response representations.

Large collections of observations should use appropriate
tabular and columnar representations.

Value objects and domain interfaces should be introduced
where they provide useful validation, identity or
behavioural guarantees.

Persistence schemas and API DTOs must not define the
scientific domain implicitly.

## 13. Domain relationships

```mermaid
flowchart TD
    G[Geography and Time]
    D[Data and Provenance]
    F[Feature Engineering]
    M[Statistical Modelling]
    P[Predictive Inference]
    E[Scientific Evaluation]

    G --> D
    G --> F
    G --> P
    G --> E
    D --> F
    D --> E
    F --> M
    F --> P
    M --> P
    M --> E
    P --> E
```

Arrows represent conceptual information provision.

They do not prescribe Python import directions.

Concrete package dependencies will be defined in the
software architecture document.

## 14. Verification implications

Domain invariants will be translated into:

- Unit tests for value objects and pure domain operations.
- Contract tests for interchangeable implementations.
- Dataset validation tests.
- Property-based tests where mathematically useful.
- Integration tests for provenance and persistence.
- Scientific validation procedures.

Candidate predictive distribution contract tests include:

- Non-negative probability mass.
- Monotonic cumulative probabilities.
- Valid quantile outputs.
- Ordered and nested central prediction intervals.
- Consistency of threshold exceedance probabilities.
- Approximate probability normalization with documented
  numerical tolerances and tail treatment.

## 15. Open domain questions

- What is the definitive FDMA observation granularity?
- Which source reporting categories must be retained?
- Which historical dataset revisions are accessible?
- How should weather stations represent prefectures?
- Which demographic reference periods are available?
- Which source publication timestamps can be established?
- Which features require distinct observed and forecast
  representations?
- Which domain values require dedicated Python types?
- Which model serialization formats are appropriate?
- Which metadata must be retained for scientific audits?

The domain model must be revised when empirical data
investigation invalidates its assumptions.
