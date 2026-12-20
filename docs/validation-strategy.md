
# Japan HeatShield: Scientific Validation Strategy

## 1. Purpose

This document defines the preliminary scientific
validation strategy of Japan HeatShield.

It establishes research questions, reference models,
evaluation protocols, predictive metrics, calibration
diagnostics and model acceptance principles.

No predictive performance has been established at
the current design stage.

Related documents:

- project-charter.md
- requirements.md
- mathematical-framework.md
- functional-decomposition.md
- domain-model.md
- architecture.md
- data-contracts.md

## 2. Validation scope

The project distinguishes three validation levels:

1. Software verification.
2. Scientific validation.
3. Operational validation.

Software verification establishes compliance with
implemented requirements and contracts.

Scientific validation investigates predictive
performance, calibration and methodological validity.

Operational validation requires additional evidence,
domain expertise and institutional assessment.

Japan HeatShield does not claim operational readiness
for emergency resource allocation or official warning
issuance.

## 3. Research questions

| ID | Research question |
| --- | --- |
| RQ-01 | Do meteorological features improve predictive performance over historical baselines? |
| RQ-02 | Do demographic characteristics improve predictive performance? |
| RQ-03 | Does cumulative heat exposure provide additional predictive information? |
| RQ-04 | Does negative binomial modelling improve predictive performance relative to Poisson modelling? |
| RQ-05 | Are predictive distributions adequately calibrated? |
| RQ-06 | How do models perform during extreme heat events? |
| RQ-07 | How does predictive performance vary across prefectures? |
| RQ-08 | How does predictive performance vary with forecast horizon? |

Research questions must not be interpreted as
pre-established empirical conclusions.

Negative or inconclusive findings must be reported.

## 4. Evaluation settings

### 4.1 Retrospective estimation

Retrospective estimation may use observed meteorological
conditions for the target period.

This setting investigates statistical relationships and
conditional predictive performance.

It does not establish operational forecast performance
when target-period information was unavailable at
the intended issuance time.

### 4.2 Operational forecast simulation

Operational forecast evaluation requires reconstruction
of information available at each simulated issuance.

All prediction inputs must satisfy the documented
point-in-time availability policy.

Archived meteorological forecasts should be used
where suitable historical products are available.

### 4.3 Scenario analysis

Scenario analysis investigates model behaviour under
explicit hypothetical input assumptions.

Scenario outputs must not be interpreted as validated
operational forecasts or causal intervention effects.

## 5. Data eligibility

Evaluation datasets must satisfy applicable data
contracts and scientific eligibility conditions.

Eligibility criteria include:

- Valid observation keys.
- Compatible outcome definitions.
- Established geographical coverage.
- Documented collection periods.
- Valid population denominators.
- Explicit missing-value treatment.
- Compatible feature schemas.
- Verified temporal information restrictions.

Unobserved or uncollected target counts must not
automatically become observed zero counts.

Evaluation eligibility must be defined before model
comparison.

Excluded observations and exclusion reasons must
be documented.

### 5.1 Target provenance and sensitivity analysis

The historical FDMA investigation establishes that structural admissibility does not necessarily imply suitability for statistical estimation.

An admissible reported count may be contradicted by supplementary classifications. Conversely, an absent total may be uniquely determined by the statistical information supplied alongside it.

These situations require distinct scientific eligibility decisions.

Let $\Omega$ denote the expected observation domain and let $E_c(g,t)$ denote the eligibility predicate associated with scientific context $c$.

The analytical sample is defined as:

$$
\Omega_c =
\{(g,t)\in\Omega : E_c(g,t)=1\}
$$

The eligibility predicate must account for the observation status, value origin, relevant quality findings and applicable temporal restrictions.

The primary evaluation sample should preferentially contain directly reported target counts without unresolved target-related contradictions.

Deterministically reconstructed targets may be included in explicitly documented alternative samples when their reconstruction policies have been satisfied.

The sensitivity analysis must distinguish two effects.

First, the effect of including reconstructed values during model estimation can be assessed by comparing models trained under different eligibility policies and evaluated on the same reference sample.

Second, the effect of including reconstructed values in the evaluation sample can be assessed using a fixed model configuration and explicitly identified alternative evaluation domains.

Where evaluation domains differ, their composition, sample sizes and outcome distributions must be reported. Differences in aggregate scores must not be attributed solely to differences in predictive performance.

Observations affected by unresolved daily reconciliation failures must remain identifiable. Their inclusion or exclusion must be determined before final model evaluation.

Missing observation keys must not contribute fabricated outcomes to model estimation or predictive scoring.

All eligibility policies must be established before examination of the final held-out test results.

For operational forecast simulation, reconstructed values used as historical inputs must additionally satisfy the relevant information availability constraints.

The empirical findings and authorized reconstruction conditions are documented in the [FDMA data quality policy](data-sources/fdma-data-quality-policy.md).

### 5.2 Statistical versions and historical availability

The FDMA publication investigation establishes that preliminary
weekly transport counts and their subsequently archived equivalents
are not generally identical.

Operational forecast evaluation must not benefit from statistical
revisions that were unavailable at the simulated issuance time.

The eligibility of outcome-derived predictive information must
therefore be established for the specific statistical version and
observation resolution used.

The initial operational evaluation excludes daily autoregressive
transport variables and recent transport moving averages derived
from the retrospectively available FDMA archive.

Published weekly or monthly surveillance statistics may be considered
in subsequent evaluation protocols if their historical availability
can be established.

Reference outcomes used for predictive scoring may originate from a
later consolidated dataset version.

The reference outcome version and eligibility policy must remain
fixed throughout a comparative evaluation.

Where a model using historically available surveillance statistics
is compared with a model without such information, both models must
be evaluated against the same reference outcomes and evaluation
domain.

See the [FDMA historical information availability investigation](data-sources/fdma-information-availability.md).

## 6. Reference models

### 6.1 Baseline registry

| ID | Baseline |
| --- | --- |
| B01 | Historical mean by prefecture |
| B02 | Seasonal historical mean by prefecture |
| B03 | Persistence using the latest available outcome |
| B04 | Seasonal Poisson predictive distribution |

Baseline eligibility depends on source availability
and evaluation context.

Persistence requires evidence that recent outcome
observations are available at prediction time.

The FDMA historical investigation has not established the
point-in-time availability of recent daily prefecture-level outcome
counts.

B03 is therefore excluded from the initial operational evaluation
unless sufficient historical availability evidence is established.

Its definition is retained in the baseline registry for compatible
retrospective evaluations or subsequent operational extensions.

### 6.2 Baseline construction

Baselines must:

- Use admissible historical information only.
- Follow the same evaluation periods as candidate models.
- Respect the same geographical and temporal resolution.
- Provide documented fallback behaviour.
- Avoid information leakage.
- Be reproducible from versioned data and configuration.

Seasonal window definitions must be selected using
training and validation data only.

At least one probabilistic baseline must be available
before comparative probabilistic evaluation.

## 7. Temporal evaluation protocol

### 7.1 Dataset separation

The project distinguishes:

- Training datasets.
- Validation datasets.
- Final held-out test datasets.

Training datasets support parameter estimation.

Validation datasets support feature selection,
hyperparameter tuning and model comparison.

The final held-out test dataset supports independent
assessment of frozen model configurations.

Final test results must not influence the selection
of the model being evaluated.

### 7.2 Expanding-window validation

Expanding-window validation is the initial candidate
model selection protocol.

For fold j:

$$
\mathcal{D}_{\mathrm{train}}^{(j)}
=
\{(x_i,y_i):t_i<a_j\}
$$

$$
\mathcal{D}_{\mathrm{val}}^{(j)}
=
\{(x_i,y_i):a_j\leq t_i<b_j\}
$$

Additional availability restrictions apply to
historical training targets and explanatory variables.

The fold construction must respect reporting delays,
overlapping target periods and forecast issuance times.

Let $c_j$ denote the simulated model training information cutoff
for fold $j$.

A training target associated with statistical version $v$ is
eligible only if its availability is established and:

$$
a(g,t,v)\leq c_j
$$

The observation date alone is insufficient to establish this
condition.

Reference targets used for subsequent evaluation may originate from
a later statistical version, provided that they do not influence
model estimation, feature selection or prediction construction.

The training and evaluation datasets must preserve the lineage
required to distinguish these statistical versions.

### 7.3 Rolling-window sensitivity analysis

Fixed-length rolling training windows may be evaluated
when sufficient historical coverage exists.

This analysis may investigate sensitivity to temporal
changes in the underlying data-generating process.

Window lengths must be selected without using the
final held-out evaluation dataset.

### 7.4 Evaluation chronology

The evaluation protocol must document:

- Training periods.
- Validation periods.
- Final test periods.
- Simulated issuance times.
- Forecast horizons.
- Model retraining frequency.
- Information availability cutoffs.
- Required temporal gaps where applicable.

Definitive periods depend on verified historical
data availability.

## 8. Leakage prevention

Potential leakage mechanisms include:

- Future observed weather used for operational forecasts.
- Outcome data published after simulated issuance.
- Demographic statistics published after simulated issuance.
- Revised historical data unavailable at simulated issuance.
- Preprocessing fitted on evaluation data.
- Feature selection informed by final test results.
- Overlapping target windows across incompatible splits.
- Imputation parameters estimated from future data.

Learned preprocessing must be fitted on admissible
training data only.

The evaluation workflow must record the input
dataset versions and information cutoffs.

## 9. Candidate model comparison

Candidate model families include:

- Historical baselines.
- Poisson regression.
- Negative binomial regression.
- Nonlinear statistical models.
- Models incorporating territorial effects.
- Machine learning benchmarks where justified.

Model complexity must be justified by measurable
scientific or predictive benefits.

Models must be compared on common eligible
observations wherever possible.

Coverage differences and unavailable predictions
must be reported separately.

### Prediction availability

Model evaluation must report the proportion of eligible
prediction requests producing valid predictions.

Failed or unavailable predictions must not be silently
excluded in a manner that favours a candidate model.

Comparative metrics must be calculated on explicitly
identified common evaluation observations.

Performance on the common subset must be reported
alongside prediction availability and failure patterns.

## 10. Point prediction metrics

### 10.1 Mean Absolute Error

$$
\operatorname{MAE}
=
\frac{1}{n}\sum_{i=1}^{n}
|y_i-\widehat{y}_i|
$$

The predictive median is the preferred point
functional for absolute-error evaluation.

### 10.2 Root Mean Squared Error

$$
\operatorname{RMSE}
=
\sqrt{
\frac{1}{n}\sum_{i=1}^{n}
(y_i-\widehat{y}_i)^2
}
$$

The predictive mean is the preferred point
functional for squared-error evaluation.

### 10.3 Mean Error

$$
\operatorname{ME}
=
\frac{1}{n}\sum_{i=1}^{n}
(\widehat{y}_i-y_i)
$$

Positive values indicate average overprediction.

Negative values indicate average underprediction.

### 10.4 Metric interpretation

Prediction functionals, measurement units and
aggregation conventions must be explicit.

Percentage errors that are undefined for zero counts
are not primary evaluation metrics.

## 11. Probabilistic scoring rules

### 11.1 Negative Logarithmic Score

For predictive probability mass function p:

$$
S_{\log}(p,y)=-\log p(y)
$$

Lower values indicate better predictive performance.

Zero probability assigned to a realised outcome
produces an infinite score.

Numerical underflow must be distinguished from
genuine zero predictive probability.

Numerically stable log-probability calculations
should be used where available.

### 11.2 Ranked Probability Score

For a predictive cumulative distribution function F:

$$
\operatorname{RPS}(F,y)
=
\sum_{k=0}^{\infty}
\left(
F(k)-\mathbf{1}_{\{y\leq k\}}
\right)^2
$$

Lower values indicate better predictive performance.

RPS is the initial primary metric for probabilistic
model selection.

Numerical truncation, tail handling and approximation
tolerances must be documented.

### 11.3 Threshold probability evaluation

For an exploratory event defined by:

$$
Y \geq c
$$

The Brier Score may be used:

$$
\operatorname{BS}
=
\frac{1}{n}
\sum_{i=1}^{n}(p_i-o_i)^2
$$

Where p_i is the predicted event probability and:

$$
o_i=\mathbf{1}_{\{y_i\geq c\}}
$$

Threshold definitions must be established before
final evaluation.

Exploratory thresholds must not be presented as
verified emergency service capacity limits.

## 12. Relative predictive performance

For a non-negative loss with a positive baseline
value, define:

$$
SS=1-\frac{L_M}{L_B}
$$

Where:

- L_M is the candidate model loss.
- L_B is the corresponding baseline loss.

Interpretation:

- Positive skill indicates improvement.
- Zero skill indicates equivalent loss.
- Negative skill indicates deterioration.

Skill scores are undefined when baseline loss is
zero or when the required score conditions fail.

The baseline and candidate model must be evaluated
on compatible observations and prediction functionals.

## 13. Calibration and sharpness

### 13.1 Prediction interval coverage

For prediction intervals with nominal coverage c:

$$
\widehat{C}_c=
\frac{1}{n}
\sum_{i=1}^{n}
\mathbf{1}_{\{L_i\leq y_i\leq U_i\}}
$$

Initial candidate coverage levels:

- 80 percent.
- 90 percent.
- 95 percent.

The discreteness of count distributions may produce
theoretical coverage above nominal coverage.

### 13.2 Interval width

$$
\widehat{W}
=
\frac{1}{n}\sum_{i=1}^{n}(U_i-L_i)
$$

Coverage and interval width must be interpreted
jointly.

High coverage alone does not establish useful
predictive uncertainty.

### 13.3 Randomized probability integral transform

For a discrete predictive distribution:

$$
U_i =
F_i(y_i-1)
+
V_i
\left[
F_i(y_i)-F_i(y_i-1)
\right]
$$

Where:

$$
V_i \sim \mathcal{U}(0,1)
$$

Independent randomization must use a documented
reproducible procedure.

Correct conditional predictive distributions imply
marginally uniform randomized PIT values.

PIT diagnostics must be interpreted alongside
temporal, geographical and conditional calibration
analyses.

Marginal uniformity alone is insufficient to establish
complete model validity.

## 14. Count model diagnostics

Candidate diagnostics include:

- Conditional overdispersion.
- Residual distributions.
- Temporal residual dependence.
- Geographical residual dependence.
- Observed and predicted zero frequencies.
- Extreme-count prediction behaviour.
- Parameter stability.
- Sensitivity to model specification.

Poisson assumptions must be assessed conditionally
rather than through unconditional count variance alone.

Negative binomial models must not be assumed superior
without empirical evaluation.

## 15. Geographical evaluation

Performance must be examined across supported
prefectures.

Candidate reporting dimensions include:

- Prefecture-level metrics.
- Observation-weighted aggregate metrics.
- Equal-prefecture-weighted aggregate metrics.
- Population-normalised errors where justified.
- Performance across demographic characteristics.

Aggregation definitions must account for the
mathematical properties of each metric.

Geographical generalisation to unseen prefectures
may be investigated through territory-based
holdout experiments.

Such experiments must respect temporal information
restrictions and model compatibility.

## 16. Extreme-event evaluation

Models must be evaluated during scientifically
defined extreme heat or high-demand periods.

Candidate evaluation dimensions include:

- Temperature quantiles.
- WBGT levels.
- Cumulative heat exposure.
- High observed transport counts.
- Seasonal periods.
- Forecast horizons.

Extreme-event definitions must be established using
external scientific criteria or admissible training data.

Performance must include both predictive accuracy
and systematic underprediction diagnostics.

Small evaluation sample sizes must be reported.

Conditional evaluation on realised high counts is
a retrospective diagnostic and must not be confused
with information available at forecast issuance.

## 17. Feature ablation

Feature ablation may investigate the incremental
predictive contribution of:

- Calendar features.
- Meteorological features.
- Demographic features.
- Cumulative heat exposure.
- Urban and territorial characteristics.
- Admissible lagged observations.

Compared models must use compatible evaluation
protocols and exposure definitions.

Ablation results describe predictive contribution,
not causal effects.

Feature selection must not use final test results.

## 18. Forecast horizon evaluation

Candidate horizons include:

- One day ahead.
- Three days ahead.
- Seven days ahead.

Performance must be reported separately for each
supported horizon.

Forecast issuance and target-period conventions
must be explicit.

Operational horizon claims require meteorological
inputs available at the corresponding issuance time.

Unsupported horizons must remain explicitly unavailable.

## 19. Uncertainty of evaluation metrics

Predictive performance estimates are subject to
sampling variability and dependence.

Paired model comparisons should use the same
eligible observations.

Candidate uncertainty estimation methods include
temporal block bootstrap procedures preserving
contemporaneous geographical observations.

The resampling method and block length must account
for relevant dependence structures and data coverage.

Independent row-level resampling must not be used
without assessing its assumptions.

Confidence intervals for performance differences
must remain distinguishable from predictive intervals
for future transport counts.

## 20. Scientific acceptance criteria

| ID | Criterion |
| --- | --- |
| AC-001 | Evaluation data satisfies applicable contracts. |
| AC-002 | No identified violation of temporal information restrictions remains unresolved. |
| AC-003 | At least one reproducible baseline is evaluated. |
| AC-004 | Independent held-out evaluation is performed. |
| AC-005 | Predictive distributions satisfy their mathematical contracts. |
| AC-006 | Calibration and sharpness are evaluated. |
| AC-007 | Comparative probabilistic performance is established. |
| AC-008 | Extreme-event performance is investigated. |
| AC-009 | Geographical performance differences are investigated. |
| AC-010 | Limitations and failure cases are documented. |

Criteria AC-005 to AC-009 apply according to
the relevant delivery milestone and feasibility gates.

Model superiority requires evidence of improvement
over an established reference model.

Statistical superiority must not be equated with
operational usefulness.

Quantitative performance and calibration thresholds
must be defined before final held-out evaluation.

Failure to outperform a baseline must be reported.

A scientifically valid negative result remains
an acceptable research outcome.

## 21. Evaluation reproducibility

Each evaluation run must record:

- Evaluation run identifier.
- Evaluation protocol version.
- Dataset and feature schema versions.
- Model artifact identifiers.
- Temporal split definitions.
- Information availability assumptions.
- Software revision.
- Execution configuration.
- Random seeds where applicable.
- Metric definitions and aggregation rules.
- Prediction mode and forecast horizons.
- Observation exclusions and sample sizes.

Evaluation results must conform to DC-012.

## 22. Evaluation reporting

A scientific evaluation report should contain:

1. Research objectives.
2. Dataset coverage and eligibility.
3. Evaluation methodology.
4. Baseline definitions.
5. Candidate model configurations.
6. Point prediction performance.
7. Probabilistic performance.
8. Calibration and sharpness diagnostics.
9. Temporal and geographical performance.
10. Extreme-event performance.
11. Uncertainty estimates.
12. Limitations and negative findings.
13. Reproducibility instructions.

Results must distinguish:

- Retrospective estimation.
- Operational forecast simulation.
- Hypothetical scenario analysis.

No operational readiness claim may be based solely
on retrospective predictive performance.

## 23. Feasibility gates

Scientific validation depends on:

- Sufficient historical outcome coverage.
- Compatible spatial and temporal resolution.
- Defensible meteorological integration.
- Established information availability restrictions.
- Adequate independent evaluation periods.
- Sufficient observations for relevant diagnostics.

If these conditions cannot be satisfied, the evaluation
scope must be revised and its limitations documented.

## 24. References

Gneiting, T. and Raftery, A. E. (2007).
Strictly Proper Scoring Rules, Prediction, and Estimation.
Journal of the American Statistical Association,
102(477), 359-378.
https://doi.org/10.1198/016214506000001437

Czado, C., Gneiting, T. and Held, L. (2009).
Predictive Model Assessment for Count Data.
Biometrics, 65(4), 1254-1261.
https://doi.org/10.1111/j.1541-0420.2009.01191.x

Hyndman, R. J. and Athanasopoulos, G. (2021).
Forecasting: Principles and Practice, 3rd edition.
OTexts.
https://otexts.com/fpp3/

## 25. Open methodological questions

- What historical outcome coverage is available?
- Which forecast horizons can be evaluated operationally?
- Which temporal split lengths are scientifically justified?
- Which seasonal baseline definitions are appropriate?
- Which extreme-event thresholds are defensible?
- How substantial is conditional overdispersion?
- What temporal and geographical dependencies remain?
- Which metric aggregation policies are appropriate?
- Which uncertainty estimation methods are feasible?
- What constitutes practically meaningful improvement?

These questions must be resolved through data
investigation and methodological development before
final evaluation.
