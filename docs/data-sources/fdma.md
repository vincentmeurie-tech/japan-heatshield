# FDMA Heat-Related Emergency Transport Data

## 1. What are we trying to measure?

Between May and September 2025, 100,510 people were transported by Japanese emergency services for heat-related illness. Over the same period in 2024, the number was 97,578.

These figures give an indication of the scale of the problem: approximately one hundred thousand people required emergency transport during each of these two summers.

However, a national total tells us relatively little about the conditions under which emergency demand arises. Emergency services operate within geographical boundaries, and the people they assist are not uniformly distributed across either space or time. A hundred thousand transports spread evenly over five months would represent a substantially different operational problem from the same number concentrated within a few weeks.

For Japan HeatShield, the first question is therefore whether these national figures can be broken down into observations at a spatial and temporal resolution suitable for statistical modelling.

The Fire and Disaster Management Agency (FDMA, 総務省消防庁) publishes such data under the designation 熱中症による救急搬送人員に関するデータ.

The variable measured is the number of persons transported by emergency services for heat-related illness. This distinction matters. People experiencing heat-related illness without requiring emergency transport are not represented in these figures. The dataset measures a component of emergency medical demand, not the total incidence of heat-related illness in Japan.

**Institutional source:** [FDMA historical data archive](https://www.fdma.go.jp/disaster/heatstroke/post4.html)

**Investigation date:** 18 December 2026.

## 2. How much historical information is available?

The FDMA archive extends back to 2008. As of December 2026, nineteen summer seasons are listed.

The period covered by the collection has nevertheless changed over time.

| Years | Collection period | Days per season |
|---|---|---:|
| 2008-2009 | July to September | 92 |
| 2010-2014 | June to September | 122 |
| 2015-2019 | May to September | 153 |
| 2020 | June to September | 122 |
| 2021-2026 | May to September | 153 |

Assuming that observations are available for each of the 47 Japanese prefectures on every day within these collection periods, the archive would contain:

$$
47 \times (2 \times 92 + 6 \times 122 + 11 \times 153)
= 122153
$$

The potential dataset is therefore of the order of one hundred thousand daily prefecture-level observations.

From a computational perspective, this is a modest volume. There is no apparent reason to introduce distributed processing infrastructure for the outcome dataset alone.

From a statistical perspective, however, nineteen summer seasons do not necessarily provide nineteen interchangeable samples. The duration of the collection varies, the population evolves, and observations within the same heat episode may be strongly dependent.

The number of records must not be confused with the amount of independent statistical information they contain.

The changing collection period also has a direct consequence for data interpretation. A day outside the collection calendar is not a day on which no transport occurred. It is a day for which the archive does not provide an observation.

This distinction must be preserved throughout the processing pipeline. Filling unobserved winter days with zeros would introduce information that the source does not contain.

The present investigation examines the 2024 and 2025 seasons. The completeness of the remaining seventeen seasons has not yet been established.

## 3. From an institutional publication to a statistical observation

The first two annual workbooks inspected contain one worksheet per month, from May to September. Each worksheet begins with a header row, followed by records organised by date and prefecture.

The three fields required to construct the primary outcome variable are present in both files.

| Original field | Proposed normalized field |
|---|---|
| 日付 | `observation_date` |
| 都道府県コード | `prefecture_code` |
| 搬送人員（計） | `transport_count` |

The physical representation is already close to the relational structure required by the project. Each row describes a geographical territory over a single day, rather than a monthly aggregate or a cell within a statistical cross-tabulation.

There is consequently no need to reconstruct daily observations from aggregated data.

For a prefecture $g$ and a date $t$, the outcome can be represented as:

$$
Y_{g,t} \in \mathbb{N}_0
$$

where $Y_{g,t}$ denotes the number of reported heat-related emergency transports.

The proposed observation key is:

$$
K = (g,t)
$$

For a complete month of 31 days, the expected number of observations is:

$$
47 \times 31 = 1457
$$

A month of 30 days should contain 1,410 observations.

The dimensions of all ten inspected worksheets correspond to these expectations. Nevertheless, counting rows is not sufficient to establish completeness. A worksheet containing one missing observation and one duplicate would have the expected number of rows while providing an incomplete representation of the territory.

The investigation therefore verifies the actual combinations of dates and prefecture identifiers, rather than relying solely on worksheet dimensions.

## 4. Do the data describe all expected observations?

An inspection script was developed to examine every record in the two annual workbooks.

The expected set of observations for a collection period is defined as:

$$
\Omega_{\mathrm{expected}}
=
\mathcal{G} \times \mathcal{T}
$$

where $\mathcal{G}$ contains the 47 prefectures and $\mathcal{T}$ contains the dates within the corresponding collection period.

The observed keys are compared with this set. Missing keys, unexpected keys and repeated keys are reported separately.

For both seasons, the results are as follows.

| Month | Expected observations | 2024 | 2025 |
|---|---:|---:|---:|
| May | 1,457 | 1,457 | 1,457 |
| June | 1,410 | 1,410 | 1,410 |
| July | 1,457 | 1,457 | 1,457 |
| August | 1,457 | 1,457 | 1,457 |
| September | 1,410 | 1,410 | 1,410 |
| Total | 7,191 | 7,191 | 7,191 |

No missing, unexpected or duplicate observation keys were detected.

For the two inspected seasons, it is therefore possible to establish that:

$$
\Omega_{\mathrm{observed}}
=
\Omega_{\mathrm{expected}}
$$

Both datasets constitute complete, balanced daily prefecture-level panels over their respective collection periods.

This result supports the spatial and temporal resolution initially proposed for Japan HeatShield. It also removes, within the inspected scope, the need to reconstruct missing outcome observations.

Whether the same property holds for earlier seasons remains an empirical question.

## 5. What else do the records tell us?

In addition to the total number of persons transported, the FDMA provides separate breakdowns by age, severity and place of occurrence.

These dimensions describe the circumstances and characteristics of the reported transports. Their statistical interpretation requires some care.

### 5.1. Age

The age classification distinguishes five known age categories, with an additional unknown-age category present in the 2025 workbook.

| Original field | Proposed normalized field | Age range |
|---|---|---|
| 年齢区分：新生児 | `age_neonate_count` | Under 28 days |
| 年齢区分：乳幼児 | `age_infant_count` | 28 days to under 7 years |
| 年齢区分：少年 | `age_juvenile_count` | 7 to under 18 years |
| 年齢区分：成人 | `age_adult_count` | 18 to under 65 years |
| 年齢区分：高齢者 | `age_elderly_count` | 65 years and over |
| 年齢区分：不明 | `age_unknown_count` | Unknown age |

These definitions are particularly relevant to the demographic component of the project.

Suppose that an ageing prefecture reports more transports among people aged 65 and over than another prefecture. Without knowing the size of the corresponding populations, it is not possible to determine whether this reflects a greater individual risk or simply a larger number of elderly residents.

An analysis of age-specific transport rates would therefore require population denominators defined over compatible age ranges.

The investigation of demographic sources must take these boundaries into account.

### 5.2. Severity

The severity classification describes the medical condition associated with the reported transport at the time of the initial medical assessment.

| Original field | Proposed normalized field | Definition |
|---|---|---|
| 傷病程度：死亡 | `severity_death_count` | Death confirmed at initial examination |
| 傷病程度：重症 | `severity_severe_count` | Condition requiring three weeks of inpatient treatment, according to the reference definition |
| 傷病程度：中等症 | `severity_moderate_count` | Neither severe nor mild |
| 傷病程度：軽症 | `severity_mild_count` | Hospital admission not required |
| 傷病程度：その他 | `severity_other_count` | Other or undetermined cases |

The death category must not be interpreted as a complete measure of heat-related mortality. The records do not establish the subsequent medical outcomes of transported persons.

Nevertheless, the severity breakdown provides a possible basis for future investigations into the composition of emergency demand, rather than its volume alone.

### 5.3. Place of occurrence

The place-of-occurrence classification distinguishes eight categories.

| Original field | Proposed normalized field | Description |
|---|---|---|
| 発生場所：住居 | `location_residence_count` | Residence and associated premises |
| 発生場所：仕事場① | `location_workplace_1_count` | Construction sites, factories and other workplaces |
| 発生場所：仕事場② | `location_workplace_2_count` | Agricultural, forestry and fisheries workplaces |
| 発生場所：教育機関 | `location_education_count` | Educational institutions |
| 発生場所：公衆(屋内) | `location_public_indoor_count` | Indoor spaces accessible to the public |
| 発生場所：公衆(屋外) | `location_public_outdoor_count` | Outdoor spaces accessible to the public |
| 発生場所：道路 | `location_road_count` | Roads and pedestrian routes |
| 発生場所：その他 | `location_other_count` | Other locations |

These categories may help characterize the circumstances in which heat-related emergency transports arise.

A count of residential transports does not, however, establish the conditions inside the corresponding buildings. The records contain no direct information about indoor temperature, building insulation, ventilation or air-conditioning equipment.

Such interpretations would require additional observations.

### 5.4. The limits of aggregate classifications

The age, severity and location distributions are separate descriptions of the same population.

For example, on 1 August 2024, the prefecture of Hokkaido reported 15 transports. Ten concerned people aged 65 or over, and six occurred at residential locations.

These figures do not reveal how many of the six residential transports concerned elderly people.

The source provides marginal distributions, not the joint distribution across all three dimensions.

No processing operation can recover information that was not recorded in the supplied dataset without introducing additional assumptions.

For the initial modelling scope, the total daily transport count remains the primary outcome. The additional breakdowns will be preserved for possible subsequent analysis.

## 6. What happens when the source changes?

The 2024 workbook contains 21 columns. The 2025 workbook contains 22.

The additional field is:

`年齢区分：不明`

It records transports for which the age is unknown.

Although the change consists of a single column, it has an important consequence for automated processing. The field is inserted between the existing age and severity classifications, shifting the physical positions of the subsequent columns.

A parser that identifies severity by column position could therefore assign an age count to a severity field without producing a type error. The resulting dataset might contain valid integers while being statistically incorrect.

Column names, rather than physical positions, will consequently define the mapping between the source and normalized representations.

A second difficulty concerns the distinction between an absent category and a reported zero. In 2025, the unknown-age category is explicitly present and its aggregate count is zero. In 2024, the category is absent.

The normalized representation must preserve this distinction. An absent field will remain null unless a separately documented derivation establishes a value.

The 2024 age categories reconcile with the total transport count, so their numerical residual is zero. This does not make the residual an explicitly published unknown-age count.

Finally, one of the source headers contains trailing whitespace. Header normalization must remove peripheral whitespace while detecting any duplicate names introduced by this operation.

These observations illustrate why a source-specific parser cannot be reduced to a sequence of positional column assignments.

## 7. Geographical identifiers and Unicode normalization

Integrating FDMA observations with meteorological and demographic data requires a common representation of geographical identity.

The FDMA reference workbook contains 47 prefecture identifiers. Their physical representations are not homogeneous. Some identifiers are stored as integers, while others are stored as strings containing fullwidth Unicode digits.

For example:

```python
42
"42"
"４２"
```

These values can identify the same prefecture while remaining distinct Python objects.

A direct relational join that does not account for these differences may fail to associate otherwise corresponding observations.

The investigation script applies Unicode NFKC normalization to string-valued identifiers before validating their numerical representation and geographical domain.

The normalized reference contains exactly 47 unique identifiers, covering the integer range from 1 to 47.

Normalization is restricted to the fields for which compatibility conversion is required. Applying it indiscriminately to all source text could alter characters whose original representation needs to be preserved.

The investigation uses integers internally. The proposed canonical representation remains a two-character string, preserving identifiers such as `"01"` and `"42"` consistently across future source integrations.

## 8. Are the transport counts internally consistent?

The existence of a reported total alongside three separate statistical breakdowns makes it possible to establish additional numerical constraints.

For a given prefecture and date, the sum of the age categories should reconcile with the total number of transports. The same applies independently to the severity and place-of-occurrence classifications.

Expressed mathematically:

$$
Y_{g,t}
=
\sum_{a \in \mathcal{A}_y} Y_{g,t}^{(a)}
=
\sum_{s \in \mathcal{S}} Y_{g,t}^{(s)}
=
\sum_{\ell \in \mathcal{L}} Y_{g,t}^{(\ell)}
$$

The age classification is indexed by year because its structure differs between 2024 and 2025.

Every observation in the two annual workbooks was checked against these constraints. The inspection also verified date validity, prefecture identifiers and the non-negative integer nature of the reported counts.

| Validation indicator | 2024 | 2025 |
|---|---:|---:|
| Missing observation keys | 0 | 0 |
| Unexpected observation keys | 0 | 0 |
| Duplicate observation keys | 0 | 0 |
| Invalid dates | 0 | 0 |
| Invalid prefecture identifiers | 0 | 0 |
| Invalid counts | 0 | 0 |
| Age reconciliation violations | 0 | 0 |
| Severity reconciliation violations | 0 | 0 |
| Location reconciliation violations | 0 | 0 |

No violations were reported by the investigation script.

Internal consistency does not establish that every observation accurately describes the underlying event. It does establish that the inspected records satisfy the tested structural and arithmetic properties.

A further control consists in comparing the aggregate counts with the figures published in the corresponding FDMA Fire Service White Papers.

| Year | Calculated total | Published total | Difference |
|---|---:|---:|---:|
| 2024 | 97,578 | 97,578 | 0 |
| 2025 | 100,510 | 100,510 | 0 |

The two workbooks together contain 14,382 daily prefecture-level observations, representing 198,088 reported transports.

Reference publications:

- [2024 Fire Service White Paper](https://www.fdma.go.jp/publication/hakusho/r6/chapter2/section5/68144.html)
- [2025 Fire Service White Paper](https://www.fdma.go.jp/publication/hakusho/r7/chapter2/section5/69383.html)

## 9. What can already be learned from two summers?

Between 2024 and 2025, the total number of reported transports increased by approximately 3%.

Looking at the monthly distribution reveals a rather different picture.

| Month | 2024 | 2025 | Difference |
|---|---:|---:|---:|
| May | 2,799 | 2,614 | -185 |
| June | 7,275 | 17,229 | +9,954 |
| July | 43,195 | 39,375 | -3,820 |
| August | 32,806 | 31,526 | -1,280 |
| September | 11,503 | 9,766 | -1,737 |
| Total | 97,578 | 100,510 | +2,932 |

The increase recorded in June alone was more than three times the increase observed over the entire season.

In every other month, the number of transports was lower in 2025 than in 2024.

This is one reason why an annual aggregate is of limited use for anticipating emergency demand. A relatively small change in the seasonal total may conceal a substantial redistribution of demand within the season.

It is also a reason to investigate whether calendar-based statistical baselines can be improved by incorporating meteorological observations.

No such improvement has yet been demonstrated. The corresponding weather data have not been integrated at this stage, and the table above does not establish the causes of the observed differences.

### 9.1. The interpretation of zero counts

Of the 7,191 observations available for 2024, 1,130 contain a transport count of zero. For 2025, the corresponding figure is 1,156.

| Month | 2024 zero counts | 2025 zero counts |
|---|---:|---:|
| May | 577 | 639 |
| June | 251 | 202 |
| July | 43 | 6 |
| August | 34 | 19 |
| September | 225 | 290 |
| Total | 1,130 | 1,156 |
| Proportion | 15.71% | 16.08% |

Approximately one observation in six contains a zero count, but these observations are far from uniformly distributed throughout the collection period.

In May 2025, 639 out of 1,457 prefecture-day observations contain no reported transport. In July of the same year, only six do.

For a Poisson-distributed outcome with conditional expectation $\lambda$, the probability of observing a zero is:

$$
P(Y=0 \mid \lambda) = e^{-\lambda}
$$

A mixture of observations with substantially different conditional expectations may therefore contain many zeros without requiring a distinct zero-generating mechanism.

The observed frequency of zeros does not, by itself, justify the introduction of a zero-inflated model. Such a decision will require an assessment of conditional model performance once the explanatory variables have been integrated.

## 10. Knowing what happened is not the same as knowing it in advance

The annual FDMA workbooks describe past events. They do not establish when the corresponding observations first became available to someone attempting to produce a forecast.

This distinction becomes important if previous transport counts are used as explanatory variables.

Suppose that a forecast is issued on a Monday morning. Sunday's transport count may be present in the annual workbook downloaded several months later, but that does not establish that the count was available when the forecast would have been issued.

Similarly, the final annual values may differ from preliminary figures published during the collection period.

Using information that only became available after the forecast issuance time would produce an evaluation that could not have been reproduced under actual operating conditions.

The publication calendar and the relationship between preliminary and final observations must therefore be investigated separately.

Until historical availability can be established, the annual workbooks support retrospective analysis but do not, on their own, establish the feasibility of operational forecasting based on recent transport counts.

The same restriction applies to the contemporaneous age, severity and location breakdowns. These variables describe outcomes that have already occurred. They must not be treated as information available before the event being predicted.

## 11. Provenance and reproducibility

The investigation uses three original institutional resources.

| Resource | Size (bytes) | Worksheets |
|---|---:|---:|
| `heatstroke003_data_r6.xlsx` | 578,270 | 5 |
| `heatstroke003_data_r7.xlsx` | 606,835 | 5 |
| `heatstroke003_code.xlsx` | 13,408 | 1 |

### 11.1. Original acquisition URLs

- [2024 annual workbook](https://www.fdma.go.jp/disaster/heatstroke/items/heatstroke003_data_r6.xlsx)
- [2025 annual workbook](https://www.fdma.go.jp/disaster/heatstroke/items/heatstroke003_data_r7.xlsx)
- [Classification and prefecture reference workbook](https://www.fdma.go.jp/disaster/heatstroke/items/heatstroke003_code.xlsx)

### 11.2. Resource fingerprints

The following SHA-256 digests identify the exact binary resources inspected.

**2024 workbook**

`d61357c11ae0c1824b5b85431d8acf131d69d341794766ba5416abc49e1b3d60`

**2025 workbook**

`d7e0c764f0b1f83fbfdb62afcdd105701811bb9b5f96f0ba8ab673edddf49316`

**Reference workbook**

`ce39927260fc760f331f4da74dc08d599db31dfa921faaabc696eec5b4e25bb1`

If the institution replaces a workbook at its original URL, its fingerprint may change even though the filename remains identical.

The resource URL alone is consequently insufficient to identify a specific dataset version.

The fingerprints establish the identity of the inspected files. They do not establish their original publication dates, revision histories or authenticity independently of their acquisition provenance.

### 11.3. Reproducing the investigation

The original workbooks must be placed under `data/raw/fdma/`, with the reference workbook under `data/raw/fdma/reference/`.

From the repository root, install the declared research dependencies:

```bash
python -m pip install -e ".[research]"
```

Execute the inspection script:

```bash
python scripts/research/inspect_fdma.py
```

The script examines the workbooks without modifying them. The original resources are excluded from Git.

Its outputs include resource fingerprints, observation coverage, category reconciliation results, monthly transport counts and annual totals.

A different resource fingerprint indicates that the reproduced investigation may concern a different version of the institutional data.

## 12. Conditions of use

The FDMA website states that its content is generally subject to the Public Data License 1.0, unless otherwise specified.

The project must preserve attribution, identify modifications and respect third-party rights and resource-specific exceptions.

The original institutional data must remain distinguishable from the datasets produced by Japan HeatShield.

Processed outputs should therefore carry an attribution such as:

> Source: Fire and Disaster Management Agency (FDMA), Japan. Data processed by Japan HeatShield.

The project's MIT licence applies to its software, not to the underlying institutional resources.

The decision not to include the original workbooks in the Git repository is maintained independently of their general reuse conditions. Preserving source resources outside the software repository allows acquisition, provenance and dataset versioning to be handled explicitly.

Official terms: [FDMA copyright and usage conditions](https://www.fdma.go.jp/about/others/post3.html).

## 13. What remains to be established?

The initial objective of this investigation was to determine whether Japanese institutional data could provide a daily prefecture-level measure of heat-related emergency medical demand.

For the 2024 and 2025 seasons, the answer is affirmative.

Both workbooks provide complete daily observations across the 47 prefectures. The reported counts satisfy the tested structural and numerical constraints, and their aggregates reconcile with the annual reference publications.

There is therefore no empirical reason, within the inspected scope, to abandon the spatial and temporal resolution proposed in the mathematical framework.

Two summer seasons are nevertheless a limited basis for estimating a statistical relationship between weather conditions and emergency demand, particularly if part of the available history must be reserved for out-of-sample evaluation.

The next step is to determine how much of the earlier FDMA archive can be incorporated without introducing inconsistencies in observation coverage, geographical identity or statistical definitions.

The availability of suitable meteorological and demographic observations must then be established. A well-structured outcome dataset is necessary for the proposed research, but it does not establish that the corresponding explanatory information exists at a compatible resolution.

Finally, the ability to describe historical emergency demand must remain distinct from the ability to anticipate future demand.

The present investigation establishes the former dataset's structural and numerical consistency for two seasons. Predictive performance, causal interpretation, historical information availability and operational usefulness remain to be investigated.
