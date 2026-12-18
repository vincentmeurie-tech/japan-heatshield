
# Japan HeatShield: Project Charter

## 1. Project overview

| Attribute | Value |
| --- | --- |
| Project name | Japan HeatShield |
| Project type | Open-source research and engineering |
| Domain | Public health, climate and data science |
| Geographic scope | Japan |
| Development model | Iterative and test-driven |
| License | MIT |
| Status | Initial design |

## 2. Background

Extreme heat represents a public health challenge in Japan.
Demographic ageing, meteorological conditions and territorial
differences may contribute to heterogeneous patterns of
heat-related emergency medical demand.

Anticipating this demand could support preventive actions
and emergency resource planning.

## 3. Research question

Can publicly available Japanese weather and demographic data
help local authorities anticipate heat-related emergency
medical demand?

## 4. Project mission

Develop a transparent, reproducible and scientifically
documented platform for investigating and forecasting
heat-related emergency medical transport demand in Japan.

The project seeks to contribute technical knowledge and
accessible analytical tools to Japanese public health
challenges.

## 5. Candidate stakeholders

- Emergency medical services
- Prefectural administrations
- Municipal administrations
- Public health researchers
- Japanese residents
- Open-source developers and data scientists

These stakeholders represent potential beneficiaries.
No institutional partnership or endorsement is claimed.

## 6. Project objectives

### 6.1 Scientific objectives

- Investigate associations between meteorological conditions
  and heat-related emergency medical transports.
- Assess demographic and territorial heterogeneity.
- Compare statistical and machine learning approaches.
- Quantify predictive uncertainty.
- Evaluate temporal and geographical generalisation.

### 6.2 Engineering objectives

- Implement reproducible data ingestion pipelines.
- Establish explicit data contracts and provenance.
- Develop maintainable and tested software components.
- Provide a documented application programming interface.
- Build an accessible bilingual user interface.
- Ensure local reproducibility without paid infrastructure.

## 7. Proposed scope

### 7.1 Geographic resolution

The initial target is the 47 Japanese prefectures.

Municipal-level forecasting remains a potential extension,
subject to the availability of suitable outcome data.

### 7.2 Temporal resolution

Daily observations are the preferred target.

The definitive temporal resolution will be determined
after auditing historical data sources.

### 7.3 Forecast horizons

Candidate forecast horizons are:

- One day ahead
- Three days ahead
- Seven days ahead

Operational forecasting claims require meteorological
inputs available at the corresponding prediction time.

### 7.4 Candidate data sources

- Fire and Disaster Management Agency (FDMA)
- Japan Meteorological Agency (JMA)
- e-Stat
- Ministry of the Environment

Data availability, coverage, definitions and redistribution
rights must be validated before implementation.

## 8. Delivery milestones

### MVP 1: Research Foundation

- Validated historical datasets
- Reproducible data pipelines
- Exploratory data analysis
- Baseline statistical models
- Retrospective evaluation

### MVP 2: Probabilistic Forecasting

- Comparative model evaluation
- Predictive distributions
- Prediction intervals
- Calibration assessment
- Forecast reproducibility

### MVP 3: Decision Support Application

- REST API
- Interactive dashboard
- Geographical visualisations
- English and Japanese localisation
- Documented experimental planning scenarios

## 9. Constraints

- No mandatory paid infrastructure.
- No mandatory GPU.
- Local execution on consumer-grade hardware.
- Publicly accessible data sources.
- Explicit compliance with source-specific data usage terms.
- Reproducible software and analytical workflows.

## 10. Out-of-scope activities

- Individual medical diagnosis.
- Patient-level risk prediction.
- Collection of personal medical information.
- Official heatstroke warning issuance.
- Automated emergency resource allocation.
- Replacement of official emergency response procedures.

## 11. Success criteria

The project will be considered successful if it provides:

1. Reproducible and documented data processing.
2. Transparent statistical modelling assumptions.
3. Scientifically defensible evaluation procedures.
4. Quantified and communicated predictive uncertainty.
5. A locally executable demonstration.
6. Maintainable, tested and documented source code.

Quantitative model acceptance criteria will be defined
in the scientific validation strategy.

## 12. Assumptions and open questions

- Availability of daily prefecture-level outcome data.
- Historical consistency of FDMA reporting definitions.
- Availability of archived meteorological forecasts.
- Representativeness of weather station observations.
- Temporal alignment of demographic and weather data.
- Data redistribution and attribution requirements.
- Geographical and temporal generalisation of models.

These assumptions must be investigated before being treated
as established facts.

## 13. Responsible use

Japan HeatShield is an independent experimental research
project.

Its outputs are intended for research and exploratory
decision support. They must not be interpreted as official
medical advice, government warnings or emergency response
instructions.
