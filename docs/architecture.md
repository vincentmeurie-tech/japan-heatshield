
# Japan HeatShield: Software Architecture

## 1. Purpose

This document defines the preliminary software architecture
of Japan HeatShield.

It translates the functional requirements, mathematical
framework, functional decomposition and domain model into
software boundaries, dependency rules and interaction
contracts.

Related documents:

- project-charter.md
- requirements.md
- mathematical-framework.md
- functional-decomposition.md
- domain-model.md
- data-contracts.md
- validation-strategy.md

The architecture must evolve when empirical evidence
invalidates its underlying assumptions.

## 2. Architectural drivers

The principal architectural drivers are:

- Scientific correctness.
- Reproducibility.
- Explicit data provenance.
- Temporal information integrity.
- Maintainability and testability.
- Local execution on consumer-grade hardware.
- Cross-platform compatibility.
- Interchangeable statistical models.
- No mandatory paid infrastructure.
- Separation of scientific and presentation concerns.

The architecture must remain proportional to the
project's actual complexity and data volumes.

## 3. Architectural style

Japan HeatShield adopts a modular monolithic backend
inspired by hexagonal architecture.

The backend is organised into logical modules with
explicit responsibility and dependency boundaries.

External technologies are accessed through adapters
where abstraction provides a demonstrated benefit.

A separate web frontend is planned for MVP 3.

Microservices, distributed processing and external
workflow engines are not required for the initial scope.

## 4. Architectural layers

### 4.1 Domain

The domain layer contains fundamental domain concepts,
value types, invariants and domain-specific errors.

Examples include:

- Prefecture identifiers.
- Observation periods.
- Observation keys.
- Information cutoffs.
- Prediction intervals.
- Provenance concepts.

The domain layer must not depend on other internal
architectural layers.

It should remain independent of database engines,
HTTP frameworks and user interface technologies.

### 4.2 Scientific Core

The scientific core implements data transformations,
statistical algorithms and scientific evaluation.

Responsibilities include:

- Source parsing and normalisation.
- Dataset validation and integration.
- Feature engineering.
- Exploratory data analysis.
- Statistical model training.
- Probabilistic inference.
- Model evaluation.

Scientific libraries may be used directly where they
provide appropriate numerical or analytical capabilities.

External dependencies must not be abstracted merely
for architectural uniformity.

The scientific core must not depend on infrastructure,
presentation or application orchestration.

Large analytical datasets should use efficient
tabular and vectorised representations.

### 4.3 Application

The application layer coordinates system use cases
and scientific workflows.

Responsibilities include:

- Dataset acquisition coordination.
- Analytical dataset construction.
- Training workflow execution.
- Evaluation workflow execution.
- Prediction request coordination.
- Historical data retrieval.
- Scenario execution.
- Information availability enforcement.

The application layer defines outbound ports required
by its use cases.

It delegates scientific transformations to the
scientific core and external operations to injected
adapter implementations.

### 4.4 Infrastructure

The infrastructure layer implements interactions
with external resources and persistent storage.

Responsibilities include:

- Institutional source retrieval.
- Local filesystem access.
- Dataset persistence and querying.
- Model artifact persistence.
- Report persistence.
- Technical configuration.

Infrastructure adapters implement contracts owned by
the consuming application or scientific components.

Infrastructure must not introduce source-specific
details into domain objects.

### 4.5 Presentation

The presentation layer provides external entry points.

Candidate interfaces include:

- Command-line interface.
- REST API.
- API request and response representations.

Presentation components translate external requests
into application use cases.

They must not directly implement statistical algorithms
or depend on concrete persistence adapters.

The web frontend consumes documented API contracts.

### 4.6 Composition root

The composition root constructs concrete implementations
and assembles application services.

The candidate Python entry point for composition is:

    japan_heatshield/bootstrap.py

Dependency construction must remain separate from
domain and scientific operations.

## 5. Dependency rules

### 5.1 Convention

An edge A -> B means that component A depends on
component B.

This differs from the information-flow convention used
in the functional decomposition document.

### 5.2 Allowed dependencies

| Importing layer | Allowed internal dependencies |
| --- | --- |
| Domain | None |
| Scientific Core | Domain |
| Application | Domain, Scientific Core |
| Infrastructure | Domain, Scientific Core, Application |
| Presentation | Domain, Application |
| Composition Root | All architectural layers |

Dependencies within the same layer require separate
consideration and must avoid unnecessary cycles.

External libraries are not represented in this table.

### 5.3 Dependency graph

```mermaid
flowchart TD
    B[Composition Root]
    P[Presentation]
    A[Application]
    I[Infrastructure]
    S[Scientific Core]
    D[Domain]

    B --> P
    B --> A
    B --> I
    B --> S
    B --> D

    P --> A
    P --> D

    A --> S
    A --> D

    I --> A
    I --> S
    I --> D

    S --> D
```

### 5.4 Acyclic layer dependency property

Assign the following layer ranks:

| Layer | Rank |
| --- | --- |
| Domain | 0 |
| Scientific Core | 1 |
| Application | 2 |
| Infrastructure | 3 |
| Presentation | 3 |
| Composition Root | 4 |

For every allowed inter-layer dependency:

$$
A \rightarrow B \implies r(A) > r(B)
$$

A directed cycle would imply:

$$
r(A) > r(A)
$$

which is impossible.

Therefore, the permitted inter-layer dependency graph
is acyclic.

This property does not establish acyclicity within
individual layers.

Architecture tests should enforce these dependency
boundaries once the relevant packages are implemented.

## 6. Functional responsibility mapping

| Functional module | Principal architectural location |
| --- | --- |
| M01 Data Acquisition | Application and Infrastructure |
| M02 Data Processing | Scientific Core |
| M03 Data Persistence | Infrastructure |
| M04 Exploratory Data Analysis | Scientific Core |
| M05 Statistical Modelling | Scientific Core |
| M06 Probabilistic Forecasting | Scientific Core and Application |
| M07 Scientific Evaluation | Scientific Core |
| M08 Application and Presentation | Application and Presentation |
| M09 Workflow Orchestration | Application |

Functional modules and architectural layers represent
different organisational dimensions.

A functional capability may require multiple layers.

## 7. Application use cases

| ID | Use case |
| --- | --- |
| UC-001 | Acquire Dataset |
| UC-002 | Build Analytical Dataset |
| UC-003 | Run Exploratory Analysis |
| UC-004 | Train Model |
| UC-005 | Evaluate Model |
| UC-006 | Generate Prediction |
| UC-007 | Query Historical Data |
| UC-008 | Run Scenario |

Use cases define application-level operations.

Their implementation must remain independent of
specific user interface technologies.

Not all use cases are required for MVP 1.

## 8. Ports and adapters

### 8.1 Inbound interfaces

Inbound interfaces expose application capabilities
to external callers.

Candidate callers include command-line commands,
HTTP controllers and automated tests.

A dedicated interface type is not required for every
use case when a concrete callable provides an
adequate contract.

### 8.2 Outbound ports

Candidate outbound ports include:

| Port | Responsibility |
| --- | --- |
| SourceGateway | External resource retrieval |
| RawResourceStore | Original content persistence |
| DatasetRepository | Versioned dataset access |
| ModelRepository | Fitted artifact persistence |
| ReportStore | Scientific report persistence |

Candidate implementations include local filesystem,
Parquet and DuckDB adapters.

Port ownership belongs to the consuming layer.

### 8.3 Scientific contracts

Candidate scientific contracts include:

- SourceParser
- FeatureTransformer
- ModelTrainer
- FittedPredictor
- PredictiveDistribution
- EvaluationMetric

These contracts describe scientific behaviours rather
than necessarily representing infrastructure ports.

Concrete interfaces must be introduced when justified
by substitution, testing or dependency boundaries.

### 8.4 Dependency injection

Application components receive their required external
dependencies through explicit construction or function
arguments.

Infrastructure dependencies must not be created
implicitly inside domain operations.

A dedicated dependency injection framework is not
required for the initial scope.

## 9. Runtime interaction scenarios

### 9.1 Data acquisition and processing

```mermaid
sequenceDiagram
    actor User
    participant Entry as CLI
    participant UC as Application Use Cases
    participant Source as Source Gateway
    participant Raw as Raw Resource Store
    participant Core as Scientific Core
    participant Repo as Dataset Repository

    User->>Entry: Acquire dataset
    Entry->>UC: Acquisition request
    UC->>Source: Retrieve resource
    Source-->>UC: Original resource
    UC->>Raw: Persist resource and checksum
    Raw-->>UC: Resource reference
    UC-->>Entry: Acquisition manifest

    User->>Entry: Build analytical dataset
    Entry->>UC: Processing request
    UC->>Raw: Read source resources
    Raw-->>UC: Resource contents
    UC->>Core: Parse, validate and transform
    Core-->>UC: Validated dataset
    UC->>Repo: Persist dataset version
    Repo-->>UC: Dataset reference
    UC-->>Entry: Processing result
```

Original content must be preserved.

Invalid datasets must not replace previously
validated resources.

### 9.2 Model training

```mermaid
sequenceDiagram
    actor User
    participant Entry as CLI
    participant UC as Train Model Use Case
    participant Data as Dataset Repository
    participant Core as Model Trainer
    participant Models as Model Repository

    User->>Entry: Train model
    Entry->>UC: Training configuration
    UC->>Data: Retrieve training dataset
    Data-->>UC: Versioned dataset
    UC->>UC: Validate training information
    UC->>Core: Fit candidate model
    Core-->>UC: Fitted artifact and diagnostics
    UC->>Models: Persist fitted artifact
    Models-->>UC: Model identifier
    UC-->>Entry: Training result
```

Training must preserve the information necessary
to reproduce the fitted model.

Preprocessing must be fitted using admissible
training data only.

### 9.3 Predictive inference

```mermaid
sequenceDiagram
    actor User
    participant API
    participant UC as Prediction Use Case
    participant Repo as Model Repository
    participant Features as Feature Preparation
    participant Model as Fitted Predictor

    User->>API: Prediction request
    API->>UC: Validated request
    UC->>Repo: Retrieve model artifact
    Repo-->>UC: Fitted model
    UC->>Features: Prepare admissible inputs
    Features-->>UC: Feature values
    UC->>UC: Verify schema and information cutoff
    UC->>Model: Predict
    Model-->>UC: Predictive distribution
    UC->>UC: Compute prediction summaries
    UC-->>API: Prediction result
    API-->>User: Response
```

Inference must not implicitly retrain a model.

Prediction metadata must distinguish retrospective
estimation, operational forecasting and scenario analysis.

## 10. Candidate physical package structure

The intended Python package organisation is:

    japan_heatshield/
        domain/
        scientific/
            processing/
            features/
            exploration/
            modelling/
            forecasting/
            evaluation/
        application/
            ports/
            use_cases/
            workflows/
        infrastructure/
            sources/
                fdma/
                jma/
                estat/
                wbgt/
            persistence/
            configuration/
        presentation/
            cli/
            api/
        bootstrap.py

This structure is a target rather than a requirement
to create every package immediately.

Packages must be introduced incrementally as real
implementation requirements arise.

## 11. Data architecture

### 11.1 Logical data layers

The system distinguishes:

- Raw resources.
- Normalised datasets.
- Analytical datasets.
- Scientific artifacts.

Raw resources preserve original source content.

Normalised datasets use consistent identifiers,
measurement units and validated schemas.

Analytical datasets support integration, exploration,
training and inference.

Scientific artifacts include fitted models, evaluation
reports and prediction records.

### 11.2 Candidate local storage structure

    data/
        raw/
            fdma/
            jma/
            estat/
            wbgt/
        normalized/
        analytical/
        metadata/

    artifacts/
        models/
        evaluations/
        predictions/
        reports/

Local source data and generated artifacts must remain
excluded from Git unless an explicit redistribution
and versioning decision permits otherwise.

Synthetic test fixtures may be versioned separately.

### 11.3 Persistence technologies

Candidate technologies include:

- Local filesystem for original resources.
- Parquet for columnar analytical datasets.
- DuckDB for local analytical querying.
- JSON for structured manifests and metadata.

The final physical data design depends on the
results of the data investigation phase.

A database server is not required for the initial
analytical workload.

### 11.4 Versioning and provenance

Persisted scientific resources must retain relevant:

- Resource identifiers.
- Dataset and schema versions.
- Source references.
- Content checksums.
- Transformation configurations.
- Software revisions.
- Availability metadata.

Previously published resource versions must not be
silently modified.

## 12. Failure handling

Expected failure categories include:

- Source retrieval failure.
- Unsupported source format.
- Data contract violation.
- Missing resource.
- Incompatible feature schema.
- Model fitting failure.
- Invalid prediction request.
- Unavailable prediction inputs.
- Persistence failure.

Expected failures must be represented explicitly.

Invalid or missing values must not silently become
valid analytical observations.

Failed updates should preserve previously validated
resources.

Technical error details should be recorded in logs
without exposing secrets or sensitive information.

Presentation adapters translate application failures
into appropriate user-facing error representations.

## 13. Testing architecture

The project distinguishes:

### 13.1 Unit tests

Verify domain invariants, pure transformations and
individual scientific operations.

### 13.2 Contract tests

Verify observable behaviour shared by interchangeable
implementations.

Examples include repository behaviour and predictive
distribution properties.

### 13.3 Integration tests

Verify interactions between application components,
source parsers and persistence adapters.

Tests should use isolated local resources and small,
controlled datasets.

### 13.4 Architecture tests

Verify internal package dependency restrictions and
other structural rules.

### 13.5 Scientific validation

Evaluate predictive performance, calibration,
generalisation and methodological assumptions.

Scientific validation is distinct from ordinary
software correctness testing.

### 13.6 End-to-end tests

Verify complete user workflows once application
interfaces become available.

## 14. Deployment architecture

### MVP 1: Research Foundation

- Local Python environment.
- Command-line workflows.
- Local data storage.
- Reproducible analytical reports.

### MVP 2: Probabilistic Forecasting

- Fitted model artifacts.
- Local inference workflows.
- Backtesting and evaluation reports.
- Prediction uncertainty summaries.

### MVP 3: Decision Support Application

- Local Python REST API.
- Browser-based user interface.
- Interactive visualisations.
- English and Japanese localisation.

No mandatory cloud infrastructure is required.

Container-based execution may be introduced when
it improves reproducibility and deployment.

## 15. Candidate technology decisions

| Responsibility | Candidate technology |
| --- | --- |
| Backend language | Python 3.13 |
| Tabular processing | Pandas, PyArrow |
| Analytical querying | DuckDB |
| Columnar persistence | Parquet |
| Excel parsing | OpenPyXL or format-specific alternatives |
| Statistical modelling | SciPy, Statsmodels |
| Machine learning | Scikit-learn |
| REST API | FastAPI |
| Frontend | React, TypeScript |
| Testing | Pytest |
| Static analysis | Ruff, mypy |
| Continuous integration | GitHub Actions |

Technology adoption must follow demonstrated
implementation needs.

Candidate libraries must be validated for compatibility,
licensing and resource requirements before adoption.

## 16. Architectural evolution

Architectural decisions must be documented through ADRs.

Initial decisions concern:

- Modular monolithic architecture.
- Internal dependency boundaries.
- Local analytical persistence.
- Separation of training and inference.
- Immutable scientific artifact versioning.
- Explicit point-in-time information restrictions.

Decisions may be revised when data investigation,
benchmarking or implementation demonstrates that
an alternative is more appropriate.

## 17. Open architectural questions

- Which source formats require specialised parsers?
- Which source access mechanisms can be automated?
- Which historical forecast archives are available?
- Which analytical dataset granularity is feasible?
- Which model serialization format is appropriate?
- Which operations require intermediate persistence?
- Which workloads benefit from batch execution?
- Which quantitative resource budgets are appropriate?

These questions must be resolved through empirical
investigation rather than speculative implementation.
