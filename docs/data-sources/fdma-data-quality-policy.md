# FDMA Data Quality and Reconstruction Policy

## 1. Purpose

The historical FDMA archive contains 122,153 theoretically expected daily prefecture-level observations. Of these, 120,262 have a valid reported transport count and satisfy the identity and uniqueness checks performed during the historical audit.

The remaining observations do not constitute a homogeneous class of missing data.

Some are absent from the source workbooks. Others are identifiable but lack a reported total. A small number contain numerical contradictions between the reported total and its supplementary classifications.

Treating these situations identically would discard information in some cases and introduce unsupported information in others.

This document defines the conditions under which source observations may be retained, reconstructed or excluded from an analytical dataset.

The empirical findings supporting these policies are documented in the [FDMA source anomaly register](fdma-source-anomalies.md).

## 2. Statistical admissibility

Let the expected observation domain be:

$$
\Omega = \bigcup_y (\mathcal G \times \mathcal T_y)
$$

where $\mathcal G$ represents the 47 prefectures and $\mathcal T_y$ represents the collection calendar for year $y$.

For a source record $r$, let $k(r)$ denote its observation key and $n(k)$ the multiplicity of that key.

A reported target satisfies the elementary admissibility conditions when:

$$
k(r)\in\Omega,\qquad
Y(r)\in\mathbb N_0,\qquad
n(k(r))=1
$$

These conditions establish structural and numerical admissibility. They do not establish the accuracy of the measurement or its suitability for every scientific analysis.

An additional eligibility predicate must account for unresolved quality findings, the intended analytical scope and, where applicable, the information cutoff.

## 3. Preservation of original information

Original institutional resources must remain unchanged.

A normalized value may differ from its source representation only when an explicit transformation policy authorizes that difference.

The following information must remain recoverable:

- The original source resource and its fingerprint.
- The geographical and temporal identity of the observation.
- The original value or its absence.
- The normalized value.
- The transformation or reconstruction rule applied.
- The associated validation results and quality flags.

An observation must not lose its provenance when it is included in an analytical dataset.

## 4. Missing observation keys: FDMA-005

The historical audit identified 1,503 absent prefecture-day keys between 2010 and 2013.

The missingness mechanism has not been established. In particular, the absence of a record does not establish that no emergency transport occurred.

These observations must remain missing unless additional institutional evidence establishes their values.

No zero filling, temporal interpolation or model-based target imputation is authorized.

An analytical panel may contain explicitly represented missing keys. Such records must not contribute fabricated outcomes to model training or predictive scoring.

The consequences of incomplete historical coverage must be examined when defining the analytical sample.

## 5. Deterministic reconstruction: FDMA-009

### 5.1. Empirical basis

The June 2014 worksheet contains 388 identifiable observations for which the total transport count is absent.

Inspection in both cached-value and formula-reading modes established that the affected cells are represented by OpenPyXL as empty cells.

For every affected observation, all six age counts and all five severity counts are valid integers equal to zero.

Both classifications therefore produce the same total.

### 5.2. Mathematical justification

Let $Y$ denote the total number of transports, $A_i$ the counts by age and $S_j$ the counts by severity.

Provided that both classifications are exhaustive and disjoint within their respective dimensions:

$$
Y=\sum_{i=1}^{6}A_i
=\sum_{j=1}^{5}S_j
$$

For the affected observations:

$$
\sum_{i=1}^{6}A_i
=
\sum_{j=1}^{5}S_j
=0
$$

The set of totals compatible with these constraints is:

$$
\mathcal Y_{\mathrm{compatible}}=\{0\}
$$

The reconstruction consequently introduces no estimated model parameter.

Its validity remains conditional on the reporting definitions and the correctness of the source classifications. Agreement between the classifications is not independent confirmation of the underlying events.

### 5.3. Authorized scope

Rule identifier: `FDMA-009`.

The proposed reconstruction applies only to the inspected version of `heatstroke003_data_h26.xlsx`, worksheet `2014_06`.

Resource SHA-256:

`43f1f4bdcbfa1a4e7053be579ae8dc9f76d8cec4613fc94fa2d2f09f90077f6e`

All of the following conditions must be satisfied:

1. The source resource fingerprint matches the documented version.
2. The worksheet and observation period correspond to June 2014.
3. The observation key is valid and unique.
4. The source total is physically absent, rather than a non-null invalid value or an unevaluated formula.
5. The expected age and severity classifications are present and established as exhaustive.
6. All eleven category counts are valid non-negative integers.
7. Both classification sums are equal to zero.
8. The affected observation belongs to the documented set of 388 eligible source records.

The implementation must reproduce the documented set of affected observations before applying the transformation. A discrepancy requires a new assessment.

If these conditions are not satisfied, the original missing status must remain unchanged.

### 5.4. Representation

The reconstructed total is a derived value, not a directly reported total.

The source total must remain null. The canonical total is zero, its observation status is `RECONSTRUCTED`, and its value origin is `DETERMINISTICALLY_RECONSTRUCTED`.

The transformation must retain the rule identifier, source cell location and supporting classification values.

No other missing outcome may be reconstructed on the basis of this rule.

### 5.5. Statistical consequences

Applying the rule would increase the number of usable 2014 observations from 5,346 to 5,734.

The transport total would remain 40,048, while the number of zero-count observations would increase from 1,103 to 1,491.

The proportion of zero counts would consequently increase from approximately 20.63% to 26.00%.

This illustrates why excluding missing values can alter the outcome distribution even when the aggregate number of transports remains unchanged.

The effect of including reconstructed values must be assessed through sensitivity analysis.

## 6. Contradictory daily classifications: FDMA-010

Seventeen observations from 2008 and 2009 exhibit discrepancies between their reported totals and supplementary classifications.

The discrepancies compensate over eight groups of consecutive days within the same prefecture.

For each identified group $I$:

$$
\sum_{t\in I}Y_{g,t}
=
\sum_{t\in I}\sum_i A_{g,t}^{(i)}
=
\sum_{t\in I}\sum_j S_{g,t}^{(j)}
$$

This establishes arithmetic agreement over the identified intervals, but it does not determine the correct distribution across individual days.

No redistribution, temporal shift or replacement of the reported daily totals is authorized.

The normalized representation must preserve the reported values and identify the affected records with a reconciliation quality flag.

Analyses requiring strictly reconciled daily outcomes may exclude the seventeen records. Sensitivity analyses may compare this result with an analysis retaining the reported totals.

Aggregation over the affected intervals is admissible only for a separately defined analytical task whose temporal resolution and statistical interpretation are compatible with those intervals.

Aggregated values must not subsequently be disaggregated into invented daily observations.

## 7. Incomplete supplementary classifications

The absence of a supplementary category does not necessarily invalidate the primary transport count.

In 2026, the unknown-age field is present but its values are missing for all 7,191 observations.

The supplied total, severity counts and location counts satisfy the tested numerical constraints.

The total may therefore remain eligible for analyses of overall transport demand.

The incomplete age classification must remain identifiable. A missing category value must not be transformed into a reported zero, even when a residual can be calculated from the other categories.

Analyses requiring a complete age distribution must apply their own eligibility criteria.

## 8. Structural source exceptions

Non-statistical spreadsheet content may be excluded only after its nature has been established.

This policy applies to the fifty additional rows identified in 2015 and 2023 and to the documented unnamed numerical cells in the August 2008 worksheet.

FDMA-008 remains restricted to its documented resource fingerprint, worksheet, cell coordinates and values.

These exceptions do not authorize a general policy of ignoring unexpected spreadsheet content.

## 9. Information availability

A reconstructed value cannot be available before the information from which it is derived.

Let $E_r$ represent the set of information items required for reconstruction.

Where their availability times are established:

$$
t_{\mathrm{available}}^{(r)}
\geq
\max_{e\in E_r}t_{\mathrm{available}}^{(e)}
$$

A reconstruction performed today does not establish that the same information was available at a historical forecast issuance time.

If historical availability remains unknown, the reconstructed value cannot be treated as an established operational input.

The use of final outcome values as retrospective evaluation labels remains distinct from their use as predictors.

## 10. Candidate analytical samples

The historical audit provides the following candidate observation domains.

| Sample | Potential observations |
|---|---:|
| Valid reported target counts | 120,262 |
| Reported counts and FDMA-009 reconstruction | 120,650 |
| Reconstructed archive excluding FDMA-010 | 120,633 |
| Complete target coverage, 2015-2026 | 84,835 |

The period 2015-2026 provides a candidate primary sample with complete reported target coverage over twelve consecutive collection seasons.

Earlier observations may extend the research scope or support sensitivity analyses.

No sample is accepted solely on the basis of these counts. Compatibility with meteorological and demographic data, reporting definitions and temporal availability must first be established.

Sample selection and sensitivity policies must be finalized before evaluation on the held-out test period.

## 11. Implementation and acceptance

The historical audit establishes the empirical basis of this policy.

The reconstruction mechanism, canonical provenance fields and analytical eligibility rules have not yet been implemented in the production data pipeline.

Implementation must include tests demonstrating that authorized transformations are applied reproducibly, that unsupported transformations are rejected and that original source values remain recoverable.

Dataset acceptance remains a separate decision from successful execution of the historical audit.
