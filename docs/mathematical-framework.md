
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

The initial geographic resolution is prefectural.

The historical FDMA investigation establishes the existence
of emergency transport observations indexed at this resolution
across the 47 Japanese prefectures.

The geographical resolution of an observed outcome does not,
however, establish that its explanatory variables are observed
at the same resolution.

### 2.2 Temporal domain

Let $\mathcal{T}$ denote an ordered set of observation dates.

$$
\mathcal{T} = \{t_1, t_2, \ldots, t_n\}
$$

The initial temporal resolution is daily.

This resolution is supported by the historical FDMA investigation,
which establishes the existence of daily prefecture-level
emergency transport counts.

The observation calendar must nevertheless distinguish collection
periods from periods for which no observations were collected.

Consecutive available observations need not correspond to
consecutive calendar days.

### 2.3 Observation space

The theoretical observation space is:

$$
\Omega = \mathcal{G} \times \mathcal{T}
$$

Each observation is indexed by a geographic and temporal
identifier $(g,t)$.

The theoretical observation space does not establish that
observations exist for every geographical and temporal
combination.

Let $\Omega_Y$ denote the support of admissible target
observations:

$$
\Omega_Y \subseteq \Omega
$$

The distinction between the theoretical observation space
and the actual observation support is necessary because
the FDMA collection calendar does not cover every day
of every year.

Furthermore, the historical audit establishes the existence
of missing observation keys and missing reported counts
within documented collection periods.

Unobserved records must not automatically be interpreted
as zero-count observations.

The historical FDMA investigation supports the following
daily observation key within an immutable dataset version:

    (prefecture_code, date)

Establishing the identity of an observation does not
establish the availability or admissibility of its value.

The geographical and temporal support of the explanatory
variables must be established independently of the target
observation support.

### 2.4 Meteorological observation space

The geographical support of meteorological observations
differs from that of emergency transport observations.

Let $\mathcal{S}$ denote the set of identified meteorological
stations.

The theoretical station-level observation space is:

$$
\Omega_S = \mathcal{S} \times \mathcal{T}
$$

The existence of a station identifier does not establish
that the station was operating throughout the considered
temporal domain.

Let $\mathcal{S}_t$ denote the stations whose historical
reference applicability is established for observation
date $t$.

For a station $s$, let $\mathcal{V}(s)$ denote its
historical metadata versions.

The applicable station version is denoted by:

$$
v(s,t) \in \mathcal{V}(s)
$$

This association is defined only when the corresponding
historical metadata version can be established unambiguously.

Station location is consequently a property of the
applicable historical station version, rather than a
constant property of station identity.

Let $\pi$ denote the documented geographical assignment
of an applicable station version to a prefecture:

$$
\pi(s,v(s,t)) = g
$$

This mapping is partial.

Some stations may lie outside the supported geographical
domain, while others may lack a sufficiently established
geographical assignment.

A prefecture assignment establishes the administrative
location of a station. It does not establish the
meteorological conditions experienced throughout that
prefecture.

The historical JMA reference investigation and subsequent
observation pilot establish the practical necessity of
these distinctions.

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

#### 4.1.1 Station-level meteorological measurements

Let $\mathcal{M}$ denote the set of selected meteorological
elements.

For each station $s$, date $t$ and meteorological element
$m \in \mathcal{M}$, let $w_{s,t}^{(m)}$ denote the
corresponding normalised measurement, where available.

The initial temperature and humidity measurement vector is:

$$
W_{s,t} =
\begin{pmatrix}
T^{\min}_{s,t} \\
T^{\max}_{s,t} \\
T^{\mathrm{mean}}_{s,t} \\
RH_{s,t}
\end{pmatrix}
$$

The existence of one component does not establish the
availability or validity of the remaining components.

Let $q_{s,t}^{(m)}$ denote the source quality information
associated with meteorological element $m$.

Measurement quality is therefore defined at element level
rather than exclusively at station-day level.

For an analytical quality policy $\mathcal{P}$, define
the eligibility indicator:

$$
a_{\mathcal{P}}(s,t,m)
\in \{0,1\}
$$

An indicator value of one establishes that the corresponding
measurement satisfies the measurement-level eligibility
conditions of policy $\mathcal{P}$.

It does not establish geographical representativeness or
historical information availability.

For an analysis requiring a subset of meteorological
elements $\mathcal{M}^{*}$, complete-vector quality
eligibility is established by:

$$
a_{\mathcal{P}}^{\mathrm{vector}}
(s,t,\mathcal{M}^{*})
=
\prod_{m \in \mathcal{M}^{*}}
a_{\mathcal{P}}(s,t,m)
$$

A measurement excluded under one analytical policy may
remain eligible under another.

Neither decision modifies the preserved source measurement
or its original quality information.

#### 4.1.2 Geographical and observational support

For a prefecture $g$ and observation date $t$, define
the set of geographically assigned stations:

$$
\mathcal{S}_{g,t}
=
\left\{
s \in \mathcal{S}_t
\mid
\pi(s,v(s,t)) = g
\right\}
$$

For a meteorological element $m$ and analytical quality
policy $\mathcal{P}$, define the eligible observation support:

$$
\mathcal{S}_{g,t,\mathcal{P}}^{(m)}
=
\left\{
s \in \mathcal{S}_{g,t}
\mid
a_{\mathcal{P}}(s,t,m)=1
\right\}
$$

The number of assigned stations and the number of stations
providing eligible measurements need not be equal.

Where several meteorological elements are required, their
individual observation supports may also differ.

A common support for the required meteorological vector
can be defined as:

$$
\mathcal{S}_{g,t,\mathcal{P}}^{*}
=
\bigcap_{m \in \mathcal{M}^{*}}
\mathcal{S}_{g,t,\mathcal{P}}^{(m)}
$$

The choice between element-specific and common observation
supports must be explicit.

A change in observation support may change a derived
meteorological indicator even when the underlying
meteorological conditions remain unchanged.

Consequently, the number, identity and historical
configuration of contributing stations form part of
the interpretation of the resulting indicator.

#### 4.1.3 Construction of prefectural meteorological indicators

The meteorological component of the prefecture-level
feature vector must be constructed from station-level
observations through an explicit spatial transformation.

For meteorological element $m$, let $\mathcal{A}^{(m)}$
denote a candidate aggregation operator.

The corresponding prefectural indicator is:

$$
W_{g,t}^{(m)}
=
\mathcal{A}^{(m)}
\left(
\left(
w_{s,t}^{(m)}
\right)_{s \in \mathcal{S}_{g,t,\mathcal{P}}^{(m)}}
\right)
$$

The operator is defined only where its required
observation and geographical support conditions
are satisfied.

One candidate family of operators consists of
weighted arithmetic means:

$$
W_{g,t}^{(m)}
=
\sum_{s \in \mathcal{S}_{g,t,\mathcal{P}}^{(m)}}
\lambda_{g,s,t}^{(m)}
w_{s,t}^{(m)}
$$

Subject to:

$$
\lambda_{g,s,t}^{(m)} \geq 0
$$

And:

$$
\sum_{s \in \mathcal{S}_{g,t,\mathcal{P}}^{(m)}}
\lambda_{g,s,t}^{(m)}
=1
$$

The weights determine the statistical meaning of
the resulting quantity.

Equal station weights describe the average of
the contributing station measurements.

Spatial weights may support the estimation of
conditions over a geographical territory.

Population-related weights may support the estimation
of meteorological conditions associated with the
geographical distribution of its inhabitants.

Neither spatial nor population representativeness
follows from station membership alone.

The aggregation of station-level daily maximum
temperatures must also remain distinguishable from
an estimate of the maximum temperature reached
anywhere within the prefecture.

A change in the contributing station set or in its
weights may affect the resulting indicator independently
of changes in meteorological conditions.

The aggregation procedure must therefore specify
its treatment of unavailable measurements, changing
station configurations and insufficient observation
support.

Where the required support conditions cannot be
satisfied, the corresponding indicator remains
unavailable.

The final aggregation operator and weighting scheme
remain subject to empirical investigation.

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

The temporal index $t-i$ refers to a calendar date,
not to the position of an observation in a stored table.

A cumulative exposure indicator over $k$ days requires
the corresponding calendar-day observation support.

Missing daily exposure components must not automatically
be replaced by zeros or by observations from earlier
available dates.

The order of spatial aggregation and nonlinear feature
construction must also be considered.

For the excess temperature function:

$$
f_{\tau}(x)=\max(0,x-\tau)
$$

And non-negative station weights satisfying:

$$
\sum_s \lambda_s = 1
$$

Convexity implies:

$$
f_{\tau}
\left(
\sum_s \lambda_s T_s
\right)
\leq
\sum_s \lambda_s f_{\tau}(T_s)
$$

The inequality follows from Jensen's inequality.

Excess temperature calculated from an aggregated
temperature indicator is therefore not generally
equivalent to aggregated local excess temperatures.

Both constructions may be mathematically valid while
describing different quantities.

Their respective scientific meanings and empirical
suitability must be examined before selecting the
initial exposure features.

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
