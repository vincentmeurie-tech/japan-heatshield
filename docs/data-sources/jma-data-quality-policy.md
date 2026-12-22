# JMA Data Quality Policy

## 1. What does a daily maximum temperature actually tell us?

Suppose a weather station reports a daily maximum
temperature of 34°C. If the observations required to
calculate this statistic are complete, we have a
reasonable basis for describing the maximum temperature
recorded at that location during the day.

If some observations are missing, the published value
may still be 34°C. What we no longer know is whether
the highest temperature occurred during the period
for which observations are unavailable.

The number has not changed. The information it carries
has.

This distinction matters for Japan HeatShield because
heat-related emergency demand may depend on the very
episodes during which the highest temperatures occur.

A dataset containing a numerical value for every day
may look reassuringly complete. Unfortunately,
completeness of a spreadsheet and completeness of
meteorological observations are two rather different
things.

The Japan Meteorological Agency provides information
that allows us to distinguish these situations.

## 2. What does the JMA tell us about the quality of its observations?

The historical data download service associates quality
information with each meteorological statistic.

For the variables and export options selected in this
investigation, six categories are defined.

| Code | Japanese designation | Interpretation |
| --- | --- | --- |
| 8 | 正常値 | Normal value |
| 5 | 準正常値 | Missing source data within permitted limits |
| 4 | 資料不足値 | Missing source data exceeding permitted limits |
| 2 | 疑問値 | Suspect value |
| 1 | 欠測 | Missing statistical value |
| 0 | 非該当 | Observation or statistical element not applicable |

The JMA refers to a completeness threshold of 80% for
certain statistical calculations, although the precise
requirements depend on the meteorological element
and calculation method.

This does not mean that a value carrying quality
code 5 is 80% accurate.

Nor does a value carrying code 4 become more reliable
because it happens to contain several decimal places.

These categories describe the conditions under which
the statistical information was produced. They do not
provide a probability distribution for measurement
error.

Treating them as numerical uncertainty coefficients
would introduce a statistical interpretation that
the source does not establish.

The institutional definitions are available in the
[JMA historical CSV format specification](https://www.data.jma.go.jp/risk/obsdl/top/help3.html).

## 3. What have we actually encountered in the pilot resources?

The three pilot exports contain 309 station-day
observations, each describing four meteorological
variables.

Of the resulting 1,236 measurements, 1,234 carry
quality code 8 and two carry quality code 5.

Both quasi-normal measurements concern the same
station and day: Naha, 14 July 2008.

| Meteorological element | Reported value | Quality code |
| --- | ---: | ---: |
| Maximum temperature | 32.4°C | 5 |
| Minimum temperature | 26.4°C | 5 |

The reported values satisfy the physical constraints
tested during observation inspection.

Nothing in these two values allows us to establish
that they should be discarded. Conversely, nothing
allows us to conclude that they contain the same
information as statistics calculated from complete
observations.

There is consequently little reason to alter the
original measurements.

A more useful question is whether including them in
the analytical sample changes the conclusions drawn
from that sample.

## 4. How should these observations enter the initial analysis?

Our proposed approach consists of constructing two
analytical eligibility policies from the same
normalized observations.

The primary analysis retains measurements carrying
quality code 8.

The sensitivity analysis additionally admits
measurements carrying quality code 5.

Measurements carrying quality code 4 remain preserved
in the normalized source representation but are not
eligible under either initial policy.

Suspect values, missing observations and observations
outside the applicable statistical domain must remain
distinguishable.

| Quality code | Primary analysis | Sensitivity analysis |
| --- | --- | --- |
| 8 | Eligible | Eligible |
| 5 | Not eligible | Eligible |
| 4 | Not eligible | Not eligible |
| 2 | Not eligible | Not eligible |
| 1 | Not eligible | Not eligible |
| 0 | Not eligible | Not eligible |

Let $q_{s,t,k}$ denote the institutional quality code
associated with meteorological variable $k$, measured
at station $s$ on day $t$.

Measurement eligibility under the primary policy is:

$$
a^{(P)}_{s,t,k}
=
\mathbf{1}_{\{q_{s,t,k}=8\}}
$$

Under the sensitivity policy:

$$
a^{(S)}_{s,t,k}
=
\mathbf{1}_{\{q_{s,t,k}\in\{5,8\}\}}
$$

For an analytical representation requiring a set of
meteorological variables $\mathcal K$, complete-vector
quality eligibility is defined by:

$$
A^{(P)}_{s,t}
=
\prod_{k\in\mathcal K}a^{(P)}_{s,t,k}
$$

$$
A^{(S)}_{s,t}
=
\prod_{k\in\mathcal K}a^{(S)}_{s,t,k}
$$

It follows directly that:

$$
A^{(P)}_{s,t}\leq A^{(S)}_{s,t}
$$

The primary sample is therefore a subset of the
sensitivity sample.

A station-day that is not eligible for a four-variable
representation may remain eligible for another
representation requiring fewer variables.

The same source observations can thus support different
analytical representations without modifying their
original values.

Applying these policies to the pilot observations
produces the following counts.

| Policy | Eligible measurements | Eligible complete station-days |
| --- | ---: | ---: |
| Primary | 1,234 | 308 |
| Sensitivity | 1,236 | 309 |

The difference concerns one station-day, representing
approximately 0.32% of the pilot observations.

This proportion is small. Whether it remains small
across the historical observation archive is another
question, for which we do not yet have an answer.

The two policies are proposed scientific choices,
not requirements imposed by the JMA. Their relevance
will be assessed against the historical observations
and the subsequent statistical evaluation.

## 5. A station can remain the same without remaining in the same place

Measurement completeness is only one dimension of
meteorological data quality.

On 2 December 2014, the meteorological observation
site for Tokyo was moved from Otemachi to Kitanomaru
Park.

The station retained its identifier.

The JMA reports that the change in observation
environment was associated with a decrease of
approximately 1.4°C in the annual average of daily
minimum temperatures.

A database join based solely on the station identifier
would have no particular difficulty combining these
observations. The meteorological interpretation of
the resulting time series would be rather less
straightforward.

See the
[JMA 2015 institutional report](https://www.jma.go.jp/jma/kishou/books/hakusho/2015/01-1.html).

The Tokyo pilot export covers November and December
2014, allowing the statistical representation of this
change to be examined.

All four selected variables exhibit a change in their
homogeneity number on 2 December 2014.

This transition coincides with the change in historical
station configuration established during the reference
investigation.

The JMA assigns homogeneity numbers independently
for each CSV acquisition, beginning with 1 for the
earliest selected period.

Consequently, a homogeneity number of 1 in an export
covering July 2008 and a homogeneity number of 1 in
another export covering July 2024 do not establish
statistical continuity between the two periods.

Source homogeneity numbers and historical station
version identifiers therefore describe different
properties.

Both must be preserved.

The identification of a discontinuity does not, by
itself, establish an appropriate statistical correction.

No automatic adjustment of historical meteorological
values is authorized by the initial quality policy.

## 6. What remains to be established?

The normalized observations must retain their original
values, institutional quality codes, homogeneity
numbers and source references.

Analytical eligibility is a separate property,
determined by the policy applied during the construction
of a particular dataset.

The initial quality assessment is implemented in:

- `scripts/research/jma_quality_rules.py`
- `scripts/research/assess_jma_pilot_quality.py`

These components establish candidate quality eligibility
within the inspected pilot scope. They do not establish
production dataset acceptance.

Furthermore, the proportion of incomplete observations
may differ between stations, meteorological variables
and historical periods.

Excluding such observations could therefore modify the
geographical or temporal distribution of the analytical
sample.

If missing measurements occur disproportionately
during particular weather conditions, selection based
on measurement completeness could also affect the
relationships that the model seeks to estimate.

We must quantify these effects before adopting the
proposed quality policy for the full historical archive.

Finally, a meteorological observation may be complete,
statistically admissible and correctly associated with
its historical station configuration without being
representative of the population exposed to heat within
the corresponding prefecture.

Measurement quality and geographical representativeness
are separate questions.

The next investigation concerns the latter.
