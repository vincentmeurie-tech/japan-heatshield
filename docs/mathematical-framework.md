
# Japan HeatShield: Mathematical Framework

## 1. Purpose

This document establishes the mathematical foundations of
Japan HeatShield before statistical model implementation.

It defines the observation space, target variable,
explanatory variables, information availability constraints,
candidate statistical models and predictive uncertainty.

All empirical assumptions remain subject to data investigation
and scientific validation.

Related requirements:

- FR-DPR-006 to FR-DPR-009
- FR-MOD-001 to FR-MOD-009
- FR-PRD-001 to FR-PRD-008
- FR-EVL-001 to FR-EVL-009
- NFR-SCI-001 to NFR-SCI-005
- BR-001 to BR-014

## 2. Spatial and temporal observation space

### 2.1 Spatial domain

Let $\mathcal{G}$ denote the set of supported Japanese
prefectures.

$$
\mathcal{G} = \{g_1, g_2, \ldots, g_{47}\}
$$

The initial geographic resolution is prefectural, subject
to outcome data availability.

### 2.2 Temporal domain

Let $\mathcal{T}$ denote an ordered set of observation dates.

$$
\mathcal{T} = \{t_1, t_2, \ldots, t_n\}
$$

Daily resolution is preferred but remains provisional.

### 2.3 Observation space

The theoretical observation space is:

$$
\Omega = \mathcal{G} \times \mathcal{T}
$$

Each observation is indexed by a geographic and temporal
identifier $(g,t)$.

The actual observed support may be incomplete:

$$
\Omega_{\mathrm{obs}} \subseteq \Omega
$$

Unobserved records must not automatically be interpreted
as zero-count observations.

The candidate analytical primary key is:

    (prefecture_code, date)

This key must be validated against source data granularity.

## 3. Target variable

Let $Y_{g,t}$ denote the random variable representing
the number of heat-related emergency medical transports
recorded for prefecture $g$ during period $t$.

$$
Y_{g,t} \in \mathbb{N}_0
$$

The target represents recorded emergency transports,
not the total number of heat-related illnesses.

Source-specific case definitions, reporting periods and
geographical attribution rules must be verified.

### 3.1 Mathematical invariants

- Observed counts are non-negative integers.
- Missing observations are distinct from zero counts.
- Expected counts are non-negative real numbers.
- Predictive probabilities belong to the interval [0, 1].
- Predictive distributions are supported on non-negative
  integer counts.

## 4. Explanatory variables

Define the candidate feature vector:

$$
X_{g,t} =
\begin{pmatrix}
W_{g,t} \\
H_{g,t} \\
D_{g,t} \\
U_{g,t} \\
C_t \\
L_{g,t}
\end{pmatrix}
$$

Where:

| Symbol | Feature family |
| --- | --- |
| W | Meteorological conditions |
| H | Cumulative heat exposure |
| D | Demographic characteristics |
| U | Urban and geographical characteristics |
| C | Calendar effects |
| L | Available lagged observations |

Feature availability, relevance and potential collinearity
must be investigated during exploratory analysis.

### 4.1 Meteorological features

Candidate features include:

- Daily minimum temperature.
- Daily maximum temperature.
- Daily mean temperature.
- Relative humidity.
- Night-time temperature indicators.
- Wet Bulb Globe Temperature (WBGT).

Daily minimum temperature may serve as a proxy for
night-time heat exposure, subject to validation.

### 4.2 Cumulative heat exposure

For a candidate temperature threshold $\tau$, define
daily excess temperature:

$$
E_{g,t}(\tau) =
\max(0, T^{\max}_{g,t} - \tau)
$$

For a window of $k$ days, define cumulative exposure:

$$
H_{g,t}^{(k)}(\tau) =
\sum_{i=0}^{k-1} E_{g,t-i}(\tau)
$$

Thresholds and window lengths must be scientifically
justified or selected using training data only.

For operational forecasting, future exposure components
must be derived from meteorological forecasts available
at issuance time rather than future observed weather.

### 4.3 Demographic features

Candidate demographic features include:

- Total population.
- Population age distribution.
- Proportion of residents aged 65 and over.
- Population density.
- Other available vulnerability indicators.

Population characteristics must be aligned with the
relevant geographic boundaries and reference periods.

### 4.4 Lagged features

Lagged outcomes and meteorological observations may be used if their
availability at prediction time is established.

A positive lag does not automatically guarantee that the underlying
information has already been published.

The FDMA publication investigation establishes that preliminary weekly
counts and subsequently archived counts are not generally identical.

Furthermore, the historical availability of daily prefecture-level
transport counts has not been established.

Daily autoregressive outcome variables and recent outcome moving
averages are therefore excluded from the initial operational modelling
scope.

Published surveillance statistics may be considered subsequently if
their historical availability and statistical versions can be
established.

## 5. Information availability and temporal causality

### 5.1 Information filtration

Let $(\mathcal{F}_s)_s$ denote the information filtration
associated with successive prediction issuance times.

$$
s_1 \leq s_2
\implies
\mathcal{F}_{s_1} \subseteq \mathcal{F}_{s_2}
$$

This assumes that previously available information
is retained, including relevant historical data versions.

Operational model inputs must be measurable with respect
to the information available at issuance time.

### 5.2 Temporal metadata

The system must distinguish:

- event_time: occurrence or observation time.
- available_at: information availability time.
- ingested_at: system acquisition time.
- issued_at: forecast issuance time.
- valid_time: forecast target time or period.

Unknown publication times must be documented.
Availability assumptions must be conservative and explicit.

Timestamp-based joins must respect the prediction
information cutoff.

### 5.3 Forecasting objective

For an issuance time $s$ and forecast horizon $h$:

$$
p_{g,s,h}(k) =
\mathbb{P}(Y_{g,s+h}=k \mid \mathcal{F}_s)
$$

Candidate forecast horizons are one, three and seven days.

Supported horizons depend on the availability of
meteorological forecasts and other required inputs.

### 5.4 Retrospective estimation

A model conditioned on observed meteorological conditions
for the target period estimates:

$$
\mathbb{P}(Y_{g,t}=k \mid X_{g,t}^{\mathrm{obs}})
$$

This may be scientifically informative but must not be
presented as a validated operational forecast when the
inputs were unavailable at the required issuance time.

### 5.5 Scenario analysis

Hypothetical meteorological inputs may be used to explore
conditional model behaviour.

Scenario outputs must remain distinguishable from
operational forecasts and causal intervention estimates.

### 5.6 Statistical versions and availability

Institutional reporting processes may produce successive statistical
representations of observations associated with the same geographical
and temporal coordinates.

Let $Y_{g,t}^{(v)}$ denote the target count associated with
prefecture $g$, observation date $t$ and statistical version $v$.

Let $a(g,t,v)$ denote its established information availability time.

For a forecast issued at time $s$, define the set of admissible
statistical versions:

$$
\mathcal{V}_{g,t}(s)
=
\{v : a(g,t,v)\text{ is established and }a(g,t,v)\leq s\}
$$

Only versions belonging to this set may contribute to operational
predictive information.

When this set is empty, the corresponding outcome-derived information
must not be treated as available at issuance time.

For two comparable statistical versions, define the revision:

$$
\Delta_{g,t}^{(v_1,v_2)}
=
Y_{g,t}^{(v_2)}-Y_{g,t}^{(v_1)}
$$

This quantity measures the difference between statistical
representations rather than a prediction error.

For a historical model training cutoff $c$, a training target
associated with version $v$ must satisfy:

$$
a(g,t,v)\leq c
$$

Reference outcomes used for subsequent predictive evaluation may
originate from a later statistical version.

The construction of predictive inputs, the estimation of model
parameters and the evaluation of predictions must therefore preserve
their respective information contexts.

The empirical basis of these restrictions is documented in the
[FDMA historical information availability investigation](data-sources/fdma-information-availability.md).

## 6. Predictive model abstraction

Let $\mathcal{X}$ denote the feature space and $\Theta$
the model parameter space.

Define a training procedure:

$$
L: \mathcal{D}_{\mathrm{train}} \longrightarrow \Theta
$$

Define a probabilistic prediction procedure:

$$
P: \Theta \times \mathcal{X}
\longrightarrow \mathcal{P}(\mathbb{N}_0)
$$

A valid predictive distribution satisfies:

$$
p_{\theta}(k \mid x) \geq 0
$$

for every non-negative integer $k$, and:

$$
\sum_{k=0}^{\infty} p_{\theta}(k \mid x) = 1
$$

Model-specific input domains and numerical constraints
must be documented.

## 7. Candidate statistical models

### 7.1 Historical baseline

At least one transparent historical baseline must be
implemented before evaluating more complex models.

Baseline predictions must be derived exclusively from
information available within the evaluation protocol.

### 7.2 Poisson regression

Assume:

$$
Y_{g,t} \mid X_{g,t}
\sim \operatorname{Poisson}(\lambda_{g,t})
$$

with:

$$
\mathbb{P}(Y=k) =
\frac{\lambda^k e^{-\lambda}}{k!}
$$

and:

$$
\mathbb{E}[Y \mid X] =
\operatorname{Var}(Y \mid X) =
\lambda
$$

A candidate log-link specification is:

$$
\log(\lambda_{g,t}) =
\beta_0 + \beta^\top X_{g,t}
$$

The Poisson distribution may be extended to the
boundary case lambda = 0, representing a degenerate
distribution concentrated at zero.

This case may arise in historical baseline models.

Log-link Poisson regression with a finite linear
predictor produces strictly positive rates.

Zero-rate baseline predictions must be handled
explicitly, including their implications for
logarithmic scoring.

### 7.3 Population exposure

Let $N_{g,t} > 0$ denote population exposure.

Define the expected incidence rate:

$$
r_{g,t} =
\exp(\beta_0 + \beta^\top X_{g,t})
$$

Then:

$$
\lambda_{g,t} = N_{g,t}r_{g,t}
$$

Consequently:

$$
\log(\lambda_{g,t}) =
\log(N_{g,t}) +
\beta_0 + \beta^\top X_{g,t}
$$

The logarithm of population is an offset with a fixed
coefficient of one.

This specification assumes proportional population
exposure conditional on the remaining covariates.

The suitability of this assumption must be assessed.

Population-based incidence is not equivalent to
individual-level heatstroke risk.

### 7.4 Negative binomial regression

The NB2 parameterisation is a candidate alternative
when conditional count overdispersion is present.

$$
\mathbb{E}[Y \mid X] = \mu
$$

$$
\operatorname{Var}(Y \mid X) =
\mu + \alpha\mu^2
$$

where $\alpha > 0$ is the dispersion parameter.

The Poisson distribution is recovered in the limit
as $\alpha$ approaches zero.

Model selection must be based on empirical diagnostics
and out-of-sample predictive performance.

### 7.5 Nonlinear and territorial extensions

Candidate extensions include:

- Nonlinear temperature-response relationships.
- Generalised additive models.
- Prefecture-specific effects.
- Hierarchical models.
- Meteorological and demographic interactions.
- Machine learning benchmarks.

No extension is mandatory without empirical justification.

## 8. Parameter estimation

Under conditional independence assumptions, the likelihood
of a training dataset is:

$$
\mathcal{L}(\theta) =
\prod_{i=1}^{n} p_\theta(y_i \mid x_i)
$$

The log-likelihood is:

$$
\ell(\theta) =
\sum_{i=1}^{n} \log p_\theta(y_i \mid x_i)
$$

The maximum likelihood estimator is:

$$
\widehat{\theta} =
\arg\max_{\theta \in \Theta} \ell(\theta)
$$

For Poisson regression:

$$
\ell(\beta) =
\sum_{i=1}^{n}
\left[
y_i\log(\lambda_i) -
\lambda_i -
\log(y_i!)
\right]
$$

Temporal and geographical dependencies must be examined.

Conditional independence must not be assumed to hold
merely because observations have distinct identifiers.

## 9. Predictive uncertainty

### 9.1 Predictive expectation

For a discrete predictive distribution:

$$
\widehat{y} =
\sum_{k=0}^{\infty} k p(k)
$$

provided that the expectation is finite.

The expected count may be fractional.

### 9.2 Predictive quantiles

Let $F$ denote the predictive cumulative distribution
function.

$$
Q(p) =
\inf \{k \in \mathbb{N}_0 : F(k) \geq p\}
$$

for $0 < p < 1$.

### 9.3 Prediction intervals

A central equal-tailed interval with nominal
coverage $1-\delta$ is:

$$
I_{1-\delta} =
\left[
Q(\delta/2),
Q(1-\delta/2)
\right]
$$

Candidate nominal coverage levels are 80%, 90% and 95%.

Discrete distributions may produce interval coverage
greater than the nominal level.

Prediction intervals must not be confused with confidence
intervals for model parameters or conditional means.

### 9.4 Threshold exceedance probabilities

For an integer threshold $c \geq 1$:

$$
\mathbb{P}(Y \geq c) = 1 - F(c-1)
$$

Threshold probabilities are exploratory indicators.

Operational capacity thresholds must not be inferred
without appropriate emergency resource data.

### 9.5 Sources of uncertainty

Relevant uncertainty sources include:

- Conditional outcome variability.
- Parameter estimation uncertainty.
- Meteorological forecast uncertainty.
- Model specification uncertainty.
- Data quality and reporting uncertainty.

A plug-in predictive distribution does not necessarily
capture all these sources.

The uncertainty components represented by each model
must be explicitly documented.

## 10. Scientific evaluation principles

### 10.1 Temporal separation

Model training, feature selection, hyperparameter tuning
and final evaluation must respect temporal ordering.

The final evaluation dataset must not influence model
selection or preprocessing parameter estimation.

Overlapping target windows and delayed outcome publication
must be considered when defining evaluation splits.

### 10.2 Predictive accuracy

Candidate point prediction metrics include:

$$
\operatorname{MAE} =
\frac{1}{n}\sum_{i=1}^{n}|y_i-\widehat{y}_i|
$$

$$
\operatorname{RMSE} =
\sqrt{\frac{1}{n}
\sum_{i=1}^{n}(y_i-\widehat{y}_i)^2}
$$

Metrics must be interpreted consistently with the point
functional being evaluated, such as the predictive mean
or median.

### 10.3 Probabilistic performance

Candidate proper scoring rules include:

- Negative logarithmic score.
- Ranked Probability Score (RPS).

The negative logarithmic score is:

$$
S_{\log}(p,y) = -\log p(y)
$$

The discrete Ranked Probability Score is:

$$
\operatorname{RPS}(F,y) =
\sum_{k=0}^{\infty}
\left(F(k)-\mathbf{1}_{\{y\leq k\}}\right)^2
$$

Numerical approximation and distribution-tail handling
must be documented.

### 10.4 Prediction interval evaluation

Empirical interval coverage:

$$
\widehat{C} =
\frac{1}{n}
\sum_{i=1}^{n}
\mathbf{1}_{\{y_i \in I_i\}}
$$

Mean interval width:

$$
\widehat{W} =
\frac{1}{n}
\sum_{i=1}^{n}(U_i-L_i)
$$

Coverage and sharpness must be evaluated jointly,
accounting for discreteness and sampling uncertainty.

### 10.5 Evaluation dimensions

Performance should be investigated across:

- Time periods.
- Prefectures.
- Forecast horizons.
- Heat exposure levels.
- Demographic characteristics.
- Extreme heat events.

Detailed protocols and acceptance criteria will be
established in the scientific validation strategy.

## 11. Statistical interpretation

Predictive associations do not establish causal effects.

Prefecture-level relationships must not automatically
be interpreted as individual-level relationships.

Potential confounding, ecological bias, reporting changes
and geographical heterogeneity must be documented.

## 12. Architectural implications

The mathematical framework implies distinct software
responsibilities for:

- Spatiotemporal observation representation.
- Information availability management.
- Feature computation.
- Model training.
- Model persistence.
- Predictive distribution construction.
- Uncertainty summarisation.
- Statistical evaluation.
- Result presentation.

Mathematical invariants must be translated into
data contracts, interface contracts and automated tests.

## 13. Open scientific questions

- Which historical periods provide sufficient eligible outcome coverage?
- Can the historical availability of daily prefecture-level outcomes
  be established?
- Are FDMA reporting definitions historically consistent?
- Are archived weather forecasts available?
- How should weather stations represent entire prefectures?
- Which population exposure definition is appropriate?
- How substantial is conditional overdispersion?
- Are temporal and geographical dependencies significant?
- Which nonlinear relationships improve generalisation?
- How should meteorological uncertainty be propagated?

These questions must remain open until supported by
empirical evidence.
