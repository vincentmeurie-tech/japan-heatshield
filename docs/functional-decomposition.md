
# Japan HeatShield: Functional Decomposition

## 1. Purpose

This document defines the hierarchical functional
decomposition of Japan HeatShield.

It bridges the project requirements and mathematical
framework with the future domain model and software
architecture.

The decomposition describes responsibilities rather than
final implementation units.

A functional module does not necessarily correspond to
a Python class, package, process or deployable service.

Related documents:

- project-charter.md
- requirements.md
- mathematical-framework.md

## 2. System abstraction

The system transforms institutional datasets into
scientifically documented analytical and predictive
outputs.

The initial abstraction is:

$$
S: \mathcal{I} \longrightarrow \mathcal{O}
$$

Where:

- I represents admissible system inputs.
- O represents possible system outputs.

A stateful abstraction is:

$$
S:
\mathcal{I} \times \mathcal{E} \times \mathcal{C}
\longrightarrow
\mathcal{O} \times \mathcal{E}
$$

Where:

- E represents system states.
- C represents admissible configurations.

System states may include acquired resources,
processed datasets, trained models and analytical reports.

These mappings describe successful operations.
Failure conditions and error contracts will be defined
during interface design.

## 3. Decomposition principles

The functional decomposition follows:

- High cohesion.
- Low coupling.
- Separation of concerns.
- Explicit responsibility boundaries.
- Encapsulation of implementation details.
- Testability.
- Traceability to system requirements.

Let R_F denote the functional requirement set and
M the set of functional modules.

Each module contributes to a subset of requirements:

$$
R(M_i) \subseteq \mathcal{R}_F
$$

The decomposition must cover all functional requirements:

$$
\bigcup_{i=1}^{n} R(M_i) = \mathcal{R}_F
$$

Multiple modules may contribute to the same requirement.

A primary implementation responsibility must be
identified where applicable.

## 4. Level-one functional decomposition

| ID | Module | Primary requirement coverage |
| --- | --- | --- |
| M01 | Data Acquisition | FR-DAQ |
| M02 | Data Processing | FR-DPR |
| M03 | Data Persistence | FR-DPR-008, FR-MOD-008 |
| M04 | Exploratory Data Analysis | FR-EDA |
| M05 | Statistical Modelling | FR-MOD |
| M06 | Probabilistic Forecasting | FR-PRD |
| M07 | Scientific Evaluation | FR-EVL |
| M08 | Application and Presentation | FR-APP |
| M09 | Workflow Orchestration | Cross-module coordination |

## 5. M01: Data Acquisition

### Responsibility

Acquire external institutional resources, preserve
their original contents and record acquisition metadata.

### Inputs

- Source definitions.
- Resource identifiers.
- Acquisition configuration.
- Previously acquired resource metadata.

### Outputs

- Original source files.
- Acquisition manifests.
- Integrity checksums.
- Acquisition status.

### Functional decomposition

| ID | Function |
| --- | --- |
| M01.1 | Source discovery |
| M01.2 | Source retrieval |
| M01.3 | Integrity verification |
| M01.4 | Metadata collection |
| M01.5 | Raw data registration |

### Source-specific adapters

Candidate adapters include:

- FDMA adapter.
- JMA adapter.
- e-Stat adapter.
- Ministry of the Environment WBGT adapter.

Source access mechanisms will be determined during
the data investigation phase.

Manual acquisition may be supported when automated
retrieval is unavailable or inappropriate.

### Boundaries

Data acquisition must not perform statistical modelling
or silently modify original source contents.

Source-specific retrieval details must not propagate
into statistical or presentation components.

## 6. M02: Data Processing

### Responsibility

Transform external datasets into validated, integrated
and scientifically interpretable analytical datasets.

### Inputs

- Original source resources.
- Source metadata.
- Geographical reference data.
- Transformation configuration.
- Data contracts.

### Outputs

- Normalised datasets.
- Integrated analytical datasets.
- Feature datasets.
- Data quality reports.
- Transformation provenance.

### Functional decomposition

| ID | Function |
| --- | --- |
| M02.1 | Source parsing |
| M02.2 | Schema and value normalisation |
| M02.3 | Data validation |
| M02.4 | Spatial and temporal integration |
| M02.5 | Feature engineering |
| M02.6 | Transformation provenance |

The nominal transformation sequence is:

$$
T = F \circ J \circ V \circ N \circ P
$$

Where:

- P: parsing.
- N: normalisation.
- V: validation.
- J: integration.
- F: feature computation.

Validation may also occur before and after individual
transformations.

### Information availability

Operational forecast features must respect the
prediction issuance cutoff.

Historical observations and meteorological forecasts
must remain distinguishable.

Missing observations must not automatically become
zero counts.

### Boundaries

Data processing must not depend on frontend components
or select statistical models.

## 7. M03: Data Persistence

### Responsibility

Provide controlled access to persistent datasets,
metadata and scientific artifacts.

### Inputs

- Raw resources.
- Normalised datasets.
- Analytical datasets.
- Model artifacts.
- Evaluation reports.
- Resource identifiers.

### Outputs

- Persisted resources.
- Resource metadata.
- Query results.
- Retrieval and persistence status.

### Functional decomposition

| ID | Function |
| --- | --- |
| M03.1 | Raw resource storage |
| M03.2 | Normalised dataset storage |
| M03.3 | Analytical dataset storage |
| M03.4 | Model artifact persistence |
| M03.5 | Report persistence |
| M03.6 | Metadata and version management |
| M03.7 | Resource retrieval and querying |

### Candidate logical data layers

1. Raw layer.
2. Normalised layer.
3. Analytical layer.

Scientific artifacts are managed separately from
source and analytical datasets.

The physical storage technology remains an
architecture decision.

### Boundaries

Persistence must not implement statistical training
or source-specific scientific transformations.

Storage implementation details should be hidden
behind stable interfaces where justified.

## 8. M04: Exploratory Data Analysis

### Responsibility

Produce reproducible descriptive and exploratory
analyses of validated datasets.

### Inputs

- Analytical datasets.
- Data quality metadata.
- Exploration configuration.

### Outputs

- Descriptive statistics.
- Temporal and geographical analyses.
- Exploratory visualisations.
- Association diagnostics.
- Analytical reports.

### Functional decomposition

| ID | Function |
| --- | --- |
| M04.1 | Descriptive statistics |
| M04.2 | Temporal analysis |
| M04.3 | Spatial analysis |
| M04.4 | Association analysis |
| M04.5 | Data quality analysis |
| M04.6 | Report generation |

### Boundaries

Exploratory findings must not be interpreted as
causal effects without an appropriate methodology.

Exploratory access to final evaluation outcomes
must not influence model selection.

## 9. M05: Statistical Modelling

### Responsibility

Train and diagnose candidate statistical or machine
learning models using admissible training datasets.

### Inputs

- Training datasets.
- Model specifications.
- Training configurations.
- Model selection protocols.
- Random seeds where applicable.

### Outputs

- Fitted models.
- Estimated parameters.
- Training diagnostics.
- Model metadata.
- Training run records.

### Functional decomposition

| ID | Function |
| --- | --- |
| M05.1 | Training dataset preparation |
| M05.2 | Baseline model construction |
| M05.3 | Parameter estimation |
| M05.4 | Model diagnostics |
| M05.5 | Configuration selection |
| M05.6 | Model artifact construction |

### Mathematical abstraction

$$
L:
\mathcal{D}_{\mathrm{train}}
\longrightarrow
\Theta
$$

Model-specific configurations and fitted preprocessing
parameters must also be retained.

### Boundaries

Model training must be independent of frontend
interactions and HTTP request handling.

The final held-out evaluation dataset must not
influence model selection.

## 10. M06: Probabilistic Forecasting

### Responsibility

Produce predictive distributions and derived summaries
using fitted models and admissible prediction inputs.

### Inputs

- Fitted model artifacts.
- Prediction requests.
- Available explanatory variables.
- Information cutoff.
- Forecast configuration.

### Outputs

- Predictive distributions.
- Expected counts.
- Predictive quantiles.
- Prediction intervals.
- Threshold exceedance probabilities.
- Prediction metadata.

### Functional decomposition

| ID | Function |
| --- | --- |
| M06.1 | Prediction request validation |
| M06.2 | Fitted model retrieval |
| M06.3 | Prediction feature preparation |
| M06.4 | Predictive inference |
| M06.5 | Predictive distribution construction |
| M06.6 | Uncertainty summarisation |
| M06.7 | Prediction metadata construction |

### Mathematical abstraction

$$
P:
\Theta \times \mathcal{X}
\longrightarrow
\mathcal{P}(\mathbb{N}_0)
$$

### Boundaries

Forecasting must not implicitly retrain models.

Retrospective estimates, operational forecasts and
hypothetical scenarios must remain distinguishable.

The prediction process must not access future outcomes
or unavailable meteorological observations.

## 11. M07: Scientific Evaluation

### Responsibility

Evaluate models and predictive outputs under
scientifically defensible protocols.

### Inputs

- Observed outcomes.
- Candidate predictions.
- Evaluation configurations.
- Model and dataset metadata.

### Outputs

- Accuracy metrics.
- Probabilistic scores.
- Calibration diagnostics.
- Model comparisons.
- Scientific validation reports.

### Functional decomposition

| ID | Function |
| --- | --- |
| M07.1 | Evaluation protocol construction |
| M07.2 | Point prediction evaluation |
| M07.3 | Probabilistic evaluation |
| M07.4 | Calibration assessment |
| M07.5 | Temporal and geographical evaluation |
| M07.6 | Model comparison |
| M07.7 | Evaluation report generation |

### Boundaries

Evaluation metrics must not depend on frontend
representations.

Evaluation protocols must distinguish model selection
from final held-out performance assessment.

## 12. M08: Application and Presentation

### Responsibility

Expose validated analytical and predictive results
through documented application interfaces.

### Inputs

- User requests.
- Analytical datasets.
- Available forecasts.
- Model limitations.
- Provenance metadata.

### Outputs

- API responses.
- Historical visualisations.
- Geographical visualisations.
- Forecast summaries.
- Uncertainty indicators.
- Responsible-use information.

### Functional decomposition

| ID | Function |
| --- | --- |
| M08.1 | Application use cases |
| M08.2 | API request and response handling |
| M08.3 | Historical data presentation |
| M08.4 | Forecast presentation |
| M08.5 | Geographical presentation |
| M08.6 | English and Japanese localisation |
| M08.7 | Provenance and limitation presentation |
| M08.8 | Scenario interaction and result export |

### Boundaries

Presentation components must not implement statistical
model estimation.

API endpoints should delegate domain operations
to application services.

User-facing results must communicate their scientific
limitations and availability status.

## 13. M09: Workflow Orchestration

### Responsibility

Coordinate multi-step operations across functional
modules.

### Inputs

- Workflow definitions.
- Execution configuration.
- Resource references.
- Execution context.

### Outputs

- Workflow execution status.
- Run metadata.
- Generated resource references.
- Failure information.

### Functional decomposition

| ID | Function |
| --- | --- |
| M09.1 | Acquisition workflow |
| M09.2 | Processing workflow |
| M09.3 | Exploration workflow |
| M09.4 | Training workflow |
| M09.5 | Evaluation and backtesting workflow |
| M09.6 | Forecast generation workflow |
| M09.7 | Execution status management |

### Boundaries

Orchestration must coordinate domain operations
rather than duplicate their implementation.

A dedicated external workflow engine is not required
for the initial project scope.

## 14. Functional data flows

```mermaid
flowchart TD
    S[External Sources] --> A[M01 Acquisition]
    A --> B[M02 Processing]
    A --> C[(M03 Persistence)]
    B --> C
    C --> D[M04 Exploration]
    C --> E[M05 Modelling]
    E --> C
    C --> F[M06 Forecasting]
    C --> G[M07 Evaluation]
    F --> G
    G --> C
    F --> H[M08 Application]
    C --> H
```

This diagram represents logical data flows rather than
source-code dependencies.

Persistence is a stateful resource boundary.

Cycles through persistence do not imply circular
software dependencies.

Individual workflow executions must have an explicit
ordering and resource versioning strategy.

M09 coordinates these workflows without owning their
domain-specific transformations.

## 15. Dependency modelling

Functional dependencies may be represented as a
directed graph:

$$
G = (V,E)
$$

Where V is the set of functional modules.

An edge from M_i to M_j indicates that M_i provides
information or a service required by M_j.

The corresponding adjacency matrix is:

$$
A = (a_{ij}) \in \{0,1\}^{n \times n}
$$

The incoming and outgoing degrees of each vertex
can support coupling analysis.

Functional dependencies, runtime data flows and
source-code dependencies must be distinguished.

Source-code dependency rules will be established
during software architecture design.

## 16. Cross-cutting concerns

| ID | Concern |
| --- | --- |
| CC01 | Configuration management |
| CC02 | Logging and observability |
| CC03 | Error handling |
| CC04 | Data provenance |
| CC05 | Security and privacy |
| CC06 | Testing and quality assurance |
| CC07 | Reproducibility |
| CC08 | Scientific transparency |

Cross-cutting concerns may be implemented through
shared infrastructure, explicit contracts, development
procedures or automated verification.

They do not necessarily correspond to standalone
software packages.

## 17. Candidate design patterns

| Pattern | Candidate application |
| --- | --- |
| Adapter | Source-specific retrieval and parsing |
| Repository | Controlled access to persistent resources |
| Strategy | Interchangeable statistical models |
| Pipeline | Composable data transformations |
| Dependency Injection | Explicit implementation dependencies |

These patterns are candidates rather than mandatory
implementation decisions.

Patterns must address demonstrated design needs
and must not introduce unnecessary complexity.

## 18. Architectural direction

A modular monolithic backend is the initial candidate
architecture.

The application may use a separate frontend when
the user-facing milestone is implemented.

Microservices and distributed processing are not
required for the initial project scope.

Physical package structure, dependency inversion,
deployment boundaries and concrete technologies
will be defined in subsequent architecture documents.

## 19. Traceability

| Requirement family | Primary module |
| --- | --- |
| FR-DAQ | M01 |
| FR-DPR | M02 |
| FR-EDA | M04 |
| FR-MOD | M05 |
| FR-PRD | M06 |
| FR-EVL | M07 |
| FR-APP | M08 |

M03 provides persistence capabilities across relevant
requirement families.

M09 provides workflow coordination.

Non-functional requirements and business rules apply
across the relevant functional modules.

Requirement-level implementation and verification
traceability will be refined during interface design
and implementation.

## 20. Open design questions

- Which acquisition mechanisms are supported by each source?
- Which source formats require dedicated parsers?
- What is the definitive analytical observation granularity?
- Which operations require persistent intermediate datasets?
- Which workflow operations must support incremental updates?
- Which predictive distribution interfaces are required?
- Which model serialization formats are appropriate?
- Which operations require synchronous or batch execution?
- Which domain objects require dedicated value types?

These questions will be resolved through subsequent
design work and empirical data investigation.
