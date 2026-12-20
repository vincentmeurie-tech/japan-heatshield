# FDMA Historical Information Availability

## 1. Purpose

The existence of a historical observation does not establish that its value was known when the corresponding event occurred.

This distinction is particularly important for statistical forecasting. A dataset constructed retrospectively may contain information that was unavailable at the time at which a historical forecast would have been issued.

The FDMA historical archive provides daily emergency transport counts at prefecture level. The purpose of this investigation is to determine whether these counts, or earlier versions of them, can also be used as historically available predictive inputs.

## 2. Institutional publication process

The Fire and Disaster Management Agency distinguishes between preliminary weekly statistics and final monthly statistics.

The reporting procedures examined for 2022 and 2026 indicate a weekly aggregation process followed by publication of preliminary results, normally on Tuesday.

The intended publication schedule for final monthly statistics differs between the two procedures examined. The 2022 procedure refers to publication around the middle of the following month, whereas the 2026 procedure refers to publication around its end.

A constant reporting delay must therefore not be assumed across the historical archive.

Furthermore, an institutional publication schedule does not establish the actual availability timestamp of an individual resource.

## 3. Publication granularity

The weekly publication covering July 13 to July 19, 2026, contains two statistical representations of emergency transport activity:

- Daily national transport counts.
- Weekly prefectural transport counts.

Neither representation directly provides daily prefectural transport counts.

Let $\mathcal G$ denote the set of 47 prefectures and let $\mathcal T_w$ denote the seven dates belonging to week $w$.

The underlying daily prefectural observations form a matrix:

$$
Y_w \in \mathbb N_0^{47 \times 7}
$$

The weekly publication provides the marginal quantities:

$$
R_g=\sum_{t\in\mathcal T_w}Y_{g,t}
$$

and:

$$
C_t=\sum_{g\in\mathcal G}Y_{g,t}
$$

The corresponding linear system contains 329 unknowns and 54 marginal constraints, one of which is redundant.

Its rank is 53. Consequently:

$$
\dim(\ker A)=329-53=276
$$

Non-negativity and integrality restrict the feasible solution set but do not generally establish its uniqueness.

The published marginal quantities therefore do not generally permit deterministic reconstruction of the daily prefectural observations.

Any statistical disaggregation would constitute an estimation problem rather than recovery of the original observations.

## 4. Statistical versions

Let:

$$
Y_{g,t}^{(v)}
$$

denote the value associated with geographical unit $g$, observation date $t$ and statistical version $v$.

Two versions may refer to the same underlying event period while containing different numerical values.

For comparable weekly observations, define:

$$
P_{g,w}
$$

as the preliminary published count and:

$$
A_{g,w}=\sum_{t\in\mathcal T_w}Y_{g,t}^{(\mathrm{archive})}
$$

as the corresponding archived count.

The observed revision is:

$$
\Delta_{g,w}=A_{g,w}-P_{g,w}
$$

The archived value is used here as a comparison reference. It is not assumed to be an independently verified measurement of the underlying number of events.

## 5. Empirical comparison

### 5.1. Sample construction

Four weeks of the 2026 collection season were selected to cover substantially different levels of emergency transport demand.

The selection is purposive rather than random. It is intended to characterize the existence and order of magnitude of publication revisions, not to estimate their general population distribution.

Each comparison requires complete coverage of the expected domain:

$$
\Omega_w=\mathcal G\times\mathcal T_w
$$

with:

$$
|\Omega_w|=47\times7=329
$$

The comparison therefore involves 1,316 archived daily observations, aggregated into 188 prefecture-week observations.

All expected geographical and temporal keys were present.

### 5.2. Revision indicators

For each week, the net revision is defined as:

$$
B_w=\sum_{g\in\mathcal G}\Delta_{g,w}
$$

The cumulative absolute revision is:

$$
A_w=\sum_{g\in\mathcal G}|\Delta_{g,w}|
$$

The relative absolute revision is:

$$
R_w=\frac{A_w}{\sum_{g\in\mathcal G}P_{g,w}}
$$

The proportion of revised prefectures is:

$$
Q_w=\frac{1}{47}
\sum_{g\in\mathcal G}
\mathbf 1_{\{\Delta_{g,w}\neq0\}}
$$

The distinction between net and absolute revisions is necessary because corrections of opposite signs may compensate at national level.

### 5.3. Results

| Period | Preliminary | Archived | Net revision | Absolute revision | Revised prefectures |
|---|---:|---:|---:|---:|---:|
| 2026-06-01 to 2026-06-07 | 867 | 880 | +13 | 39 | 19 |
| 2026-07-06 to 2026-07-12 | 4,580 | 4,668 | +88 | 140 | 36 |
| 2026-07-13 to 2026-07-19 | 10,857 | 11,028 | +171 | 257 | 37 |
| 2026-07-20 to 2026-07-26 | 18,591 | 18,780 | +189 | 293 | 42 |
| Total | 34,895 | 35,356 | +461 | 729 | 134 prefecture-week observations |

The archived total exceeds the preliminary total by 1.32%.

The cumulative absolute revision represents 2.09% of the preliminary volume.

Of the 188 prefecture-week comparisons, 108 exhibit positive revisions, 26 exhibit negative revisions and 54 remain unchanged.

### 5.4. Relative magnitude of revisions

| Period start | Relative net revision | Relative absolute revision | Revised prefectures |
|---|---:|---:|---:|
| 2026-06-01 | +1.50% | 4.50% | 40.43% |
| 2026-07-06 | +1.92% | 3.06% | 76.60% |
| 2026-07-13 | +1.58% | 2.37% | 78.72% |
| 2026-07-20 | +1.02% | 1.58% | 89.36% |

Between the first and fourth weeks, the preliminary transport volume increases by a factor of 21.44, whereas the absolute revision increases by a factor of 7.51.

Within this sample, revisions become more geographically widespread as transport demand increases, while their relative aggregate magnitude decreases.

The sample is insufficient to establish whether this relationship persists across other weeks or collection seasons.

### 5.5. Geographical heterogeneity

Fourteen prefectures exhibit non-zero revisions in all four comparisons. Tokyo is the only prefecture with unchanged weekly totals throughout the sample.

Okayama and Oita exhibit cumulative net revisions of -75 and +75 respectively.

Their combined net revision is zero, whereas their combined absolute revision is 150, representing 20.58% of the cumulative absolute revision across the sample.

The largest individual absolute revision is observed in Okayama during the week starting July 20, 2026. Its preliminary count of 395 is reduced to an archived count of 360.

The national revision therefore conceals substantial differences between prefectures.

The available evidence does not establish the institutional or operational causes of these differences.

## 6. Reconciliation with the final monthly publication

The final monthly publication for July 2026 is dated August 25, 2026.

Its national daily counts were compared with the corresponding daily aggregates calculated from the historical workbook.

The comparison covers 1,457 archived prefecture-day observations.

| Indicator | Result |
|---|---:|
| Published monthly total | 41,174 |
| Archived monthly total | 41,174 |
| Matching daily national totals | 31/31 |
| Cumulative absolute difference | 0 |

The agreement establishes consistency between the two resources at national daily resolution.

It does not establish that each individual prefectural observation was identical or publicly accessible on August 25.

Equality of aggregated observations does not imply equality of their constituent values.

## 7. Historical information availability

Let $a(x^{(v)})$ denote the earliest established availability time of statistical information $x$ in version $v$.

For a forecast issued at time $s$, the admissible information set is restricted to:

$$
\mathcal I_s=
\{x^{(v)}:a(x^{(v)})\leq s\}
$$

The corresponding information filtration is:

$$
\mathcal F_s=\sigma(\mathcal I_s)
$$

An availability timestamp belongs to a specific representation and statistical version.

A weekly prefectural total cannot establish the availability of its constituent daily observations.

Similarly, the availability of a preliminary version cannot be attributed automatically to a subsequently revised value.

Where historical availability cannot be established, the information must not be used as an operational predictive input.

This restriction does not prevent the use of subsequently consolidated observations as retrospective evaluation labels.

For historical model training simulations, however, label availability must also respect the simulated training cutoff.

## 8. Historical archive limitations

The annual statistical workbooks provide historical observations from 2008 to 2026.

Institutional publications establish the existence of weekly preliminary and monthly final reporting practices.

However, this investigation has not established:

- Exhaustive accessibility of original weekly publications across the historical period.
- Complete publication timestamps for successive statistical versions.
- Historical availability of daily prefectural transport counts.
- A complete revision history for the annual workbooks.

Further investigation could reduce these uncertainties. It is not a prerequisite for developing a forecasting model that does not depend on recent transport counts.

## 9. Implications for predictive modelling

### 9.1. Initial operational model

The initial operational model must not depend on recent prefectural transport counts whose historical availability has not been established.

This excludes daily autoregressive terms and moving averages derived from the retrospectively available FDMA workbook.

Meteorological, demographic and calendar variables remain candidate predictive inputs, subject to their own availability and quality investigations.

### 9.2. Extended surveillance model

Published weekly prefectural counts and monthly aggregates may constitute additional predictive information if their historical versions, geographical definitions and availability evidence can be established.

Their incremental predictive contribution could subsequently be assessed against a model that does not depend on recent emergency transport statistics.

Such an extension remains outside the initial operational modelling scope.

### 9.3. Evaluation labels

Archived counts remain candidate reference labels for retrospective evaluation, subject to the quality and eligibility conditions established in the FDMA data quality policy.

The use of an archived value as an evaluation label does not authorize its use as a historical predictive input.

## 10. Publication uncertainty

The observed differences between preliminary and archived counts establish the existence of statistical revision uncertainty.

This uncertainty is distinct from predictive uncertainty concerning future emergency transport demand.

The four-week comparison does not provide sufficient evidence to estimate a general probability distribution of publication revisions.

No statistical correction of preliminary observations is therefore introduced at this stage.

## 11. Reproducibility

The investigation is implemented in:

`scripts/research/compare_fdma_publications.py`

The associated tests are located in:

`tests/test_fdma_publications.py`

The comparison report is generated at:

`data/raw/fdma/publication-comparison-report.json`

The raw publications, historical workbooks and generated report remain outside the version-controlled repository.

The inspected resources are identified by their SHA-256 fingerprints.

| Resource | SHA-256 |
|---|---|
| heatstroke003_data_r8.xlsx | `6360e478b7d315934052692cfb573a1d135486538545fa0f2b6d1426d331e5b4` |
| heatstroke_chousa_kyu119.pdf | `9b6b639b71c61fe73f06d58bae02e8c9e80ba454552ae493a110e836ab294832` |
| heatstroke_geppou_202607.pdf | `ca885a054f8e665419404180baf6e8a7350c2913eb0b669c447d2f6a2df48cc9` |
| heatstroke_sokuhouti_20260601.pdf | `65694f31eb625a1a867a0563abea62f36dba602b97eb0036f0cbbeefa6a100a4` |
| heatstroke_sokuhouti_20260706.pdf | `d89e90a647e06086e44a35e9e9c0a7929b74061187a271d9cc3bc2e7dda6fe0b` |
| heatstroke_sokuhouti_20260713.pdf | `ef81ee2c22463e622938a82c1916e80f0e9d20f1177a7bbaeeb4042deef51f25` |
| heatstroke_sokuhouti_20260720.pdf | `0e6e3b361976a058c8fd158bae36694a50e9b7b1e66f0cfea6dc8a558d0eac80` |

The four-week comparison was completed without baseline regression failures.

## 12. Institutional references

- [FDMA current heatstroke publications](https://www.fdma.go.jp/disaster/heatstroke/post3.html)
- [FDMA historical press releases](https://www.fdma.go.jp/disaster/heatstroke/post1.html)
- [FDMA historical statistical archive](https://www.fdma.go.jp/disaster/heatstroke/post4.html)
- [2026 reporting procedure](https://www.fdma.go.jp/disaster/heatstroke/items/r8/heatstroke_chousa_kyu119.pdf)
- [Preliminary weekly report: June 1 to June 7, 2026](https://www.fdma.go.jp/disaster/heatstroke/items/r8/heatstroke_sokuhouti_20260601.pdf)
- [Preliminary weekly report: July 6 to July 12, 2026](https://www.fdma.go.jp/disaster/heatstroke/items/r8/heatstroke_sokuhouti_20260706.pdf)
- [Preliminary weekly report: July 13 to July 19, 2026](https://www.fdma.go.jp/disaster/heatstroke/items/r8/heatstroke_sokuhouti_20260713.pdf)
- [Preliminary weekly report: July 20 to July 26, 2026](https://www.fdma.go.jp/disaster/heatstroke/items/r8/heatstroke_sokuhouti_20260720.pdf)
- [Final monthly report: July 2026](https://www.fdma.go.jp/disaster/heatstroke/items/heatstroke_geppou_202607.pdf)

## 13. Conclusion

The FDMA historical archive provides a substantial basis for retrospective statistical analysis of heat-related emergency transport demand.

The comparison of preliminary publications with archived observations establishes that statistical versions are not generally interchangeable.

The principal limitation for operational forecasting is not the absence of historical outcome data, but the absence of sufficiently established historical availability for recent daily prefectural counts.

The initial forecasting architecture can accommodate this limitation by separating reference outcomes from information admissible at forecast issuance time.

The subsequent meteorological and demographic investigations must apply the same distinction.

See also the [FDMA source investigation](fdma.md) and the [FDMA data quality policy](fdma-data-quality-policy.md).
