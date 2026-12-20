
# Japan HeatShield: System Requirements

## 1. Purpose

This document defines the functional requirements,
non-functional requirements, business rules and constraints
of Japan HeatShield.

Requirements are provisional until validated against actual
data availability and scientific feasibility.

## 2. Requirement conventions

Each requirement has a unique identifier.

Requirement categories:

- FR: Functional Requirement
- NFR: Non-Functional Requirement
- BR: Business Rule
- C: Constraint

Priority follows the MoSCoW method:

- M: Must have
- S: Should have
- C: Could have
- W: Won't have within the current scope

Delivery milestones:

- MVP 1: Research Foundation
- MVP 2: Probabilistic Forecasting
- MVP 3: Decision Support Application

## 3. Functional requirements

### 3.1 Data acquisition

| ID | Requirement | Priority | Milestone |
| --- | --- | --- | --- |
| FR-DAQ-001 | Acquire historical heat-related emergency transport data from FDMA. | M | MVP 1 |
| FR-DAQ-002 | Acquire historical meteorological observations from JMA. | M | MVP 1 |
| FR-DAQ-003 | Acquire population and demographic statistics from e-Stat. | M | MVP 1 |
| FR-DAQ-004 | Acquire historical WBGT observations where available. | S | MVP 1 |
| FR-DAQ-005 | Record source URLs, acquisition dates and dataset metadata. | M | MVP 1 |
| FR-DAQ-006 | Preserve unmodified source files locally. | M | MVP 1 |
| FR-DAQ-007 | Acquire meteorological forecasts with documented issuance times. | M | MVP 2 |
| FR-DAQ-008 | Support incremental dataset updates. | S | MVP 2 |

### 3.2 Data processing

| ID | Requirement | Priority | Milestone |
| --- | --- | --- | --- |
| FR-DPR-001 | Parse supported Japanese source file formats. | M | MVP 1 |
| FR-DPR-002 | Normalise geographical identifiers. | M | MVP 1 |
| FR-DPR-003 | Normalise dates, timestamps and measurement units. | M | MVP 1 |
| FR-DPR-004 | Validate input data against explicit data contracts. | M | MVP 1 |
| FR-DPR-005 | Detect missing, invalid and duplicate observations. | M | MVP 1 |
| FR-DPR-006 | Integrate datasets at a validated common spatial and temporal resolution. | M | MVP 1 |
| FR-DPR-007 | Generate documented meteorological and demographic features. | M | MVP 1 |
| FR-DPR-008 | Persist processed datasets in a locally queryable format. | M | MVP 1 |
| FR-DPR-009 | Prevent the use of information unavailable at prediction time. | M | MVP 1 |
| FR-DPR-010 | Record transformation provenance and dataset versions. | M | MVP 1 |
| FR-DPR-011 | Support explicitly authorized deterministic target reconstruction while preserving original values, reconstruction provenance and quality findings. | M | MVP 1 |

### 3.3 Exploratory data analysis

| ID | Requirement | Priority | Milestone |
| --- | --- | --- | --- |
| FR-EDA-001 | Describe the distribution of emergency transport counts. | M | MVP 1 |
| FR-EDA-002 | Analyse seasonal and temporal patterns. | M | MVP 1 |
| FR-EDA-003 | Analyse geographical differences in observed incidence. | M | MVP 1 |
| FR-EDA-004 | Investigate associations with meteorological variables. | M | MVP 1 |
| FR-EDA-005 | Investigate demographic heterogeneity. | M | MVP 1 |
| FR-EDA-006 | Assess missingness and potential data quality biases. | M | MVP 1 |
| FR-EDA-007 | Produce reproducible analytical reports. | M | MVP 1 |

### 3.4 Statistical modelling

| ID | Requirement | Priority | Milestone |
| --- | --- | --- | --- |
| FR-MOD-001 | Implement at least one transparent historical baseline. | M | MVP 1 |
| FR-MOD-002 | Support statistical models appropriate for count data. | M | MVP 1 |
| FR-MOD-003 | Account for differences in population exposure. | M | MVP 1 |
| FR-MOD-004 | Investigate overdispersion in emergency transport counts. | M | MVP 1 |
| FR-MOD-005 | Investigate nonlinear meteorological relationships. | S | MVP 2 |
| FR-MOD-006 | Investigate temporal and geographical heterogeneity. | S | MVP 2 |
| FR-MOD-007 | Compare statistical and machine learning models. | S | MVP 2 |
| FR-MOD-008 | Persist trained model parameters and metadata. | M | MVP 2 |
| FR-MOD-009 | Reproduce training runs using documented configurations. | M | MVP 1 |

### 3.5 Forecasting

| ID | Requirement | Priority | Milestone |
| --- | --- | --- | --- |
| FR-PRD-001 | Estimate heat-related emergency transport counts for a supported territory and period. | M | MVP 1 |
| FR-PRD-002 | Produce a predictive distribution over non-negative counts. | M | MVP 2 |
| FR-PRD-003 | Produce prediction intervals at documented nominal coverage levels. | M | MVP 2 |
| FR-PRD-004 | Support forecast horizons justified by available meteorological inputs. | M | MVP 2 |
| FR-PRD-005 | Record forecast issuance time, target period and model version. | M | MVP 2 |
| FR-PRD-006 | Distinguish retrospective estimates, forecasts and hypothetical scenarios. | M | MVP 2 |
| FR-PRD-007 | Identify unsupported or invalid prediction requests. | M | MVP 2 |
| FR-PRD-008 | Estimate uncertainty arising from meteorological inputs where feasible. | S | MVP 2 |

### 3.6 Model evaluation

| ID | Requirement | Priority | Milestone |
| --- | --- | --- | --- |
| FR-EVL-001 | Evaluate models against documented baselines. | M | MVP 1 |
| FR-EVL-002 | Use temporally ordered training and evaluation datasets. | M | MVP 1 |
| FR-EVL-003 | Evaluate count prediction accuracy using appropriate metrics. | M | MVP 1 |
| FR-EVL-004 | Evaluate predictive distributions using proper scoring rules. | M | MVP 2 |
| FR-EVL-005 | Evaluate prediction interval calibration and sharpness. | M | MVP 2 |
| FR-EVL-006 | Analyse performance across geographical territories. | M | MVP 2 |
| FR-EVL-007 | Analyse performance during extreme heat events. | M | MVP 2 |
| FR-EVL-008 | Document model limitations and failure cases. | M | MVP 1 |
| FR-EVL-009 | Evaluate geographical generalisation where applicable. | S | MVP 2 |

### 3.7 User application

| ID | Requirement | Priority | Milestone |
| --- | --- | --- | --- |
| FR-APP-001 | Expose validated model outputs through a documented REST API. | M | MVP 3 |
| FR-APP-002 | Allow users to select a supported geographical territory. | M | MVP 3 |
| FR-APP-003 | Display historical heat-related emergency transport counts. | M | MVP 3 |
| FR-APP-004 | Display available forecasts and prediction intervals. | M | MVP 3 |
| FR-APP-005 | Provide interactive geographical visualisations. | M | MVP 3 |
| FR-APP-006 | Display relevant meteorological and demographic indicators. | M | MVP 3 |
| FR-APP-007 | Support English and Japanese user interfaces. | M | MVP 3 |
| FR-APP-008 | Display data provenance and model limitations. | M | MVP 3 |
| FR-APP-009 | Display forecast issuance time and data freshness. | M | MVP 3 |
| FR-APP-010 | Support hypothetical meteorological scenarios. | S | MVP 3 |
| FR-APP-011 | Export selected analytical results. | C | MVP 3 |

## 4. Non-functional requirements

### 4.1 Reproducibility

| ID | Requirement | Priority | Milestone |
| --- | --- | --- | --- |
| NFR-REP-001 | Support installation from a clean repository clone. | M | MVP 1 |
| NFR-REP-002 | Document and lock supported software dependencies. | M | MVP 1 |
| NFR-REP-003 | Record dataset versions and acquisition metadata. | M | MVP 1 |
| NFR-REP-004 | Record model configurations and random seeds where applicable. | M | MVP 1 |
| NFR-REP-005 | Reproduce analytical results within documented numerical tolerances. | M | MVP 1 |

### 4.2 Maintainability

| ID | Requirement | Priority | Milestone |
| --- | --- | --- | --- |
| NFR-MNT-001 | Separate data acquisition, transformation, modelling and presentation responsibilities. | M | MVP 1 |
| NFR-MNT-002 | Provide automated tests for critical system behaviour. | M | MVP 1 |
| NFR-MNT-003 | Enforce documented code quality checks through continuous integration. | M | MVP 1 |
| NFR-MNT-004 | Document public interfaces and non-obvious design decisions. | M | MVP 1 |
| NFR-MNT-005 | Record significant architecture decisions in ADRs. | M | MVP 1 |

### 4.3 Performance

| ID | Requirement | Priority | Milestone |
| --- | --- | --- | --- |
| NFR-PRF-001 | Support local execution on consumer-grade CPU hardware. | M | MVP 1 |
| NFR-PRF-002 | Remain within documented memory and storage budgets. | M | MVP 1 |
| NFR-PRF-003 | Measure data processing and model training execution times. | M | MVP 1 |
| NFR-PRF-004 | Provide responsive interactions for standard dashboard requests. | M | MVP 3 |

Quantitative performance thresholds will be established
after the data investigation phase and initial benchmarks.

### 4.4 Portability

| ID | Requirement | Priority | Milestone |
| --- | --- | --- | --- |
| NFR-PRT-001 | Support Windows and Linux execution. | M | MVP 1 |
| NFR-PRT-002 | Avoid mandatory proprietary execution environments. | M | MVP 1 |
| NFR-PRT-003 | Provide documented container-based execution. | S | MVP 3 |

### 4.5 Reliability and observability

| ID | Requirement | Priority | Milestone |
| --- | --- | --- | --- |
| NFR-REL-001 | Report failed acquisition and transformation operations explicitly. | M | MVP 1 |
| NFR-REL-002 | Prevent silent acceptance of invalid data. | M | MVP 1 |
| NFR-REL-003 | Support repeatable ingestion without unintended duplicates. | M | MVP 1 |
| NFR-REL-004 | Provide structured application and pipeline logs. | M | MVP 1 |
| NFR-REL-005 | Preserve previously validated data when an update fails. | S | MVP 2 |

### 4.6 Security and privacy

| ID | Requirement | Priority | Milestone |
| --- | --- | --- | --- |
| NFR-SEC-001 | Exclude credentials and secrets from version control. | M | MVP 1 |
| NFR-SEC-002 | Avoid collection of patient-level personal information. | M | MVP 1 |
| NFR-SEC-003 | Validate externally supplied input. | M | MVP 1 |
| NFR-SEC-004 | Restrict application permissions to necessary operations. | M | MVP 3 |

### 4.7 Scientific transparency and responsible use

| ID | Requirement | Priority | Milestone |
| --- | --- | --- | --- |
| NFR-SCI-001 | Document statistical assumptions. | M | MVP 1 |
| NFR-SCI-002 | Distinguish statistical association from causal inference. | M | MVP 1 |
| NFR-SCI-003 | Communicate predictive uncertainty explicitly. | M | MVP 2 |
| NFR-SCI-004 | Document known sources of bias and uncertainty. | M | MVP 1 |
| NFR-SCI-005 | Avoid unsupported operational or medical claims. | M | MVP 1 |

### 4.8 Accessibility and usability

| ID | Requirement | Priority | Milestone |
| --- | --- | --- | --- |
| NFR-UX-001 | Provide consistent English and Japanese terminology. | M | MVP 3 |
| NFR-UX-002 | Avoid relying exclusively on colour to communicate risk. | M | MVP 3 |
| NFR-UX-003 | Provide accessible labels, units and chart descriptions. | M | MVP 3 |
| NFR-UX-004 | Communicate unavailable or stale results explicitly. | M | MVP 3 |
| NFR-UX-005 | Support keyboard navigation for core interactions. | S | MVP 3 |

## 5. Business rules

| ID | Rule |
| --- | --- |
| BR-001 | Reported and deterministically reconstructed emergency transport counts must be non-negative integers. |
| BR-002 | Population denominators must be strictly positive when computing incidence. |
| BR-003 | Geographical identifiers must reference valid territories for the relevant period. |
| BR-004 | Original missing values must not be interpreted as zero counts without explicit justification. |
| BR-005 | All measurement units must be explicit. |
| BR-006 | Predictive distributions must assign probability only to non-negative integer counts. |
| BR-007 | Prediction interval bounds must be ordered and non-negative. |
| BR-008 | Operational forecasts must use only information available at issuance time. |
| BR-009 | Training and evaluation targets must not overlap in a way that invalidates temporal evaluation. |
| BR-010 | Retrospective estimates using observed future weather must not be labelled as operational forecasts. |
| BR-011 | Territorial aggregation must account for incompatible geographical boundaries and overlapping observations. |
| BR-012 | Dataset redistribution must comply with source-specific usage conditions. |
| BR-013 | Event time, reporting time and acquisition time must remain distinguishable. |
| BR-014 | Predicted expected counts may be fractional, although realised counts are integers. |

## 6. Project constraints

| ID | Constraint |
| --- | --- |
| C-001 | No mandatory paid infrastructure or commercial software licence. |
| C-002 | No mandatory GPU or distributed computing environment. |
| C-003 | Publicly accessible Japanese data sources. |
| C-004 | Initial target resolution: Japanese prefectures. |
| C-005 | Preferred temporal resolution: daily observations, subject to feasibility. |
| C-006 | Python 3.13 as the reference backend environment. |
| C-007 | English technical documentation and source code. |
| C-008 | MIT licence for original project code. |
| C-009 | No official emergency warning or individual medical diagnosis. |

## 7. Feasibility gates

### FG-001: Outcome data availability

Validate historical coverage, geographical resolution,
temporal resolution and FDMA reporting definitions.

Failure requires a documented revision of the target
variable or analysis resolution.

### FG-002: Data integration feasibility

Validate geographical mappings, temporal alignment,
population denominators and meteorological coverage.

Failure requires a documented revision of the integration
strategy or supported territories.

### FG-003: Operational forecast feasibility

Validate the availability of meteorological inputs with
documented issuance times and sufficient evaluation coverage.

If historical forecast inputs are unavailable, distinguish
retrospective risk estimation from operational forecasting.

MVP 2 must not be declared operationally validated without
appropriate out-of-sample forecast evaluation.

### FG-004: Data usage conditions

Validate acquisition, processing, attribution and
redistribution conditions for each source.

Restricted source files must not be distributed through
the public repository.

## 8. Verification strategy

Requirements will be verified through one or more of:

- Unit tests
- Integration tests
- End-to-end tests
- Data quality checks
- Statistical evaluation
- Performance benchmarks
- Documentation reviews
- Manual usability assessments

A requirement traceability matrix will link mandatory
requirements to their implementation and verification
procedures.

## 9. Change management

Requirement changes must document:

- The affected requirement identifiers.
- The reason for the change.
- The impact on system architecture.
- The impact on data contracts and validation.
- The affected delivery milestones.

Requirements must be revised when empirical evidence
invalidates their underlying assumptions.
