# FDMA Heat-Related Emergency Transport Data

## 1. What are we trying to measure?

Between May and September 2025, 100,510 people were transported by Japanese emergency services for heat-related illness. Over the same period in 2024, the number was 97,578.

These figures give an indication of the scale of the problem: approximately one hundred thousand people required emergency transport during each of these two summers.

A national total, however, tells us relatively little about the conditions under which emergency demand arises. Emergency services operate within geographical boundaries, and the people they assist are not uniformly distributed across either space or time. A hundred thousand transports spread evenly over five months would represent a substantially different operational problem from the same number concentrated within a few weeks.

For Japan HeatShield, the first question is therefore whether these national figures can be broken down into observations at a spatial and temporal resolution suitable for statistical modelling.

The Fire and Disaster Management Agency (FDMA, 総務省消防庁) publishes such data under the designation 熱中症による救急搬送人員に関するデータ.

The variable measured is the number of persons transported by emergency services for heat-related illness. People experiencing heat-related illness without being transported are not represented in these figures. The dataset measures a component of emergency medical demand, not the total incidence of heat-related illness in Japan.

Institutional source: [FDMA historical data archive](https://www.fdma.go.jp/disaster/heatstroke/post4.html).

## 2. How much historical information is available?

The FDMA archive extends back to 2008. As of December 2026, nineteen summer seasons are available and have been acquired for this investigation.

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

Filling unobserved winter days with zeros would introduce information that the source does not contain.

All nineteen annual workbooks have now been acquired and their 85 monthly worksheets examined at both schema and observation levels.

Of the 122,153 theoretically expected observations, 120,262 contain admissible reported transport counts. The remaining difference consists of 1,503 absent observation keys and 388 identifiable observations without a reported total.

The historical depth of the archive is therefore established, although the admissibility of individual observations still depends on the applicable data quality policy.

## 3. From an institutional publication to a statistical observation

The nineteen annual workbooks contain 85 monthly worksheets.

The three fields required to construct the primary outcome variable are common to all identified schema families.

| Original field | Proposed normalized field |
|---|---|
| 日付 | `observation_date` |
| 都道府県コード | `prefecture_code` |
| 搬送人員（計） | `transport_count` |

The physical representation is already close to the relational structure required by the project. Each observation is intended to describe a geographical territory over a single day.

There is consequently no need to reconstruct daily observations from monthly or national aggregates.

For a prefecture $g$ and a date $t$, the outcome can be represented as:

$$
Y_{g,t} \in \mathbb{N}_0
$$

where $Y_{g,t}$ denotes the reported number of persons transported.

The proposed observation key is:

$$
K=(g,t)
$$

For a complete month of 31 days, the expected number of observations is:

$$
47 \times 31 = 1457
$$

A month of 30 days should contain 1,410 observations.

These figures provide a reference against which the physical dimensions of the workbooks can be compared. They do not establish completeness on their own.

A worksheet containing one missing observation and one duplicate would have the expected number of rows while providing an incomplete representation of the territory.

The validation process must therefore examine the observation keys themselves.

## 4. How has the statistical representation evolved?

The historical archive does not follow a single physical schema.

After normalization of peripheral header whitespace and investigation of unnamed columns, all 85 monthly worksheets could be classified into three families.

| Period | Significant columns | Monthly worksheets |
|---|---:|---:|
| 2008-2016 | 14 | 36 |
| 2017-2023 and 2025-2026 | 22 | 44 |
| 2024 | 21 | 5 |
| Total | | 85 |

The differences concern the statistical classifications supplied alongside the transport totals, rather than the three fields required to identify and measure the primary outcome.

### 4.1. A common statistical foundation

The three schema families share thirteen fields.

| Field group | Family A | Family B | Family C |
|---|---:|---:|---:|
| Observation identity | 2 | 2 | 2 |
| Total transport count | 1 | 1 | 1 |
| Known age categories | 5 | 5 | 5 |
| Unknown age category | 1 | 1 | 0 |
| Severity categories | 5 | 5 | 5 |
| Place-of-occurrence categories | 0 | 8 | 8 |
| Total | 14 | 22 | 21 |

Let $C_A$, $C_B$ and $C_C$ denote the corresponding sets of normalized column names.

The observed schemas satisfy:

$$
C_A \subset C_B
$$

$$
C_C \subset C_B
$$

$$
|C_A \cap C_C|=13
$$

$$
C_A \cup C_C=C_B
$$

The relationship between these schemas has a practical consequence for software design.

Three entirely independent parsers would reproduce much of the same processing logic. A common parser, supplied with explicit source schema definitions, should instead be able to handle the shared fields and the extensions associated with each family.

This remains an implementation proposal. Compatibility of the observation values themselves must still be verified across the complete archive.

### 4.2. The age classification did not change monotonically

An initial comparison of the 2024 and 2025 workbooks suggested that the unknown-age category had been introduced in 2025.

The historical investigation establishes that this interpretation was incomplete.

The field `年齢区分：不明` is present in the workbooks dating back to 2008. It is also present in the 2017-2023 workbooks, absent from the 2024 workbook and present again in 2025 and 2026.

The reason for its absence in 2024 has not been established.

A schema must therefore be identified from its actual contents rather than inferred solely from its position in a chronological sequence.

The absence of a category also cannot be interpreted as a zero count. Absence of a field and presence of a field containing zero are different statements.

### 4.3. The introduction of place-of-occurrence data

The workbooks inspected for 2008-2016 contain age and severity classifications but no place-of-occurrence breakdown.

From 2017 onwards, eight additional fields describe the location associated with each reported transport.

This extends the range of possible statistical investigations, but also establishes a limitation on their historical depth.

An analysis of residential transports, for example, cannot draw on the entire nineteen-season archive using these workbooks alone.

The primary transport count remains available as a common field across all identified schema families.

## 5. What else do the records tell us?

In addition to the total number of persons transported, the FDMA provides separate breakdowns by age, severity and, for the more recent workbooks, place of occurrence.

These dimensions describe the circumstances and characteristics of the reported transports. Their statistical interpretation requires some care.

### 5.1. Age

The reference workbook distinguishes five known age categories.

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

A count of residential transports does not establish the conditions inside the corresponding buildings. The records contain no direct information about indoor temperature, building insulation, ventilation or air-conditioning equipment.

Such interpretations would require additional observations.

### 5.4. The limits of aggregate classifications

The age, severity and location distributions are separate descriptions of the same population.

On 1 August 2024, the prefecture of Hokkaido reported 15 transports. Ten concerned people aged 65 or over, and six occurred at residential locations.

These figures do not reveal how many of the six residential transports concerned elderly people.

The source provides marginal distributions, not the joint distribution across all three dimensions.

No processing operation can recover information that was not recorded in the supplied dataset without introducing additional assumptions.

For the initial modelling scope, the total daily transport count remains the primary outcome. The additional breakdowns will be preserved for possible subsequent analysis.

## 6. Do the data describe all expected observations?

The historical inspection covers all nineteen annual workbooks and their 85 monthly worksheets.

The expected set of observations for a collection period is defined as:

$$
\Omega_{\mathrm{expected}}=\mathcal G\times\mathcal T
$$

where $\mathcal G$ contains the 47 prefectures and $\mathcal T$ contains the dates within the corresponding collection period.

Coverage is established by examining the observed geographical and temporal keys, rather than counting spreadsheet rows.

The inspection also distinguishes observations with valid identities from observations containing admissible target counts.

### 6.1. Historical observation coverage

| Year | Expected | Admissible reported counts | Missing keys | Missing totals | Transport sum |
|---|---:|---:|---:|---:|---:|
| 2008 | 4,324 | 4,324 | 0 | 0 | 23,071 |
| 2009 | 4,324 | 4,324 | 0 | 0 | 12,971 |
| 2010 | 5,734 | 4,880 | 854 | 0 | 56,119 |
| 2011 | 5,734 | 5,580 | 154 | 0 | 46,469 |
| 2012 | 5,734 | 5,472 | 262 | 0 | 45,701 |
| 2013 | 5,734 | 5,501 | 233 | 0 | 58,729 |
| 2014 | 5,734 | 5,346 | 0 | 388 | 40,048 |
| 2015 | 7,191 | 7,191 | 0 | 0 | 55,852 |
| 2016 | 7,191 | 7,191 | 0 | 0 | 50,412 |
| 2017 | 7,191 | 7,191 | 0 | 0 | 52,984 |
| 2018 | 7,191 | 7,191 | 0 | 0 | 95,137 |
| 2019 | 7,191 | 7,191 | 0 | 0 | 71,317 |
| 2020 | 5,734 | 5,734 | 0 | 0 | 64,869 |
| 2021 | 7,191 | 7,191 | 0 | 0 | 47,877 |
| 2022 | 7,191 | 7,191 | 0 | 0 | 71,029 |
| 2023 | 7,191 | 7,191 | 0 | 0 | 91,467 |
| 2024 | 7,191 | 7,191 | 0 | 0 | 97,578 |
| 2025 | 7,191 | 7,191 | 0 | 0 | 100,510 |
| 2026 | 7,191 | 7,191 | 0 | 0 | 77,638 |
| Total | 122,153 | 120,262 | 1,503 | 388 | 1,159,778 |

The transport sums describe the observations retained by the elementary target validation rules. They must not be interpreted as independently verified national annual totals for every season.

No unexpected or duplicate observation keys were detected.

The difference between expected and admissible reported counts can therefore be expressed as:

$$
122153-1503-388=120262
$$

Approximately 98.45% of the expected observations contain a structurally admissible reported target.

### 6.2. Missing observation keys

The 1,503 absent observation keys are concentrated between 2010 and 2013.

| Year | Missing keys | Proportion of expected observations |
|---|---:|---:|
| 2010 | 854 | 14.89% |
| 2011 | 154 | 2.69% |
| 2012 | 262 | 4.57% |
| 2013 | 233 | 4.06% |

More than half of the missing observations occur in September across the four affected seasons.

The distribution of missingness varies across both prefectures and dates. The absence of an observation cannot therefore be assumed to result from a uniform sampling mechanism.

If days with no transport were preferentially omitted, training a model on the available observations alone could distort the estimated distribution of emergency demand.

The cause of the omissions has not been established. No missing key will be assigned a zero count without further evidence.

### 6.3. Identifiable observations without reported totals

The 2014 workbook contains every expected geographical and temporal key.

However, 388 observations from June lack the total transport count.

Inspection of their supplementary classifications established that all six age counts and all five severity counts are equal to zero.

Under the assumption that these classifications are exhaustive and correctly reported, zero is the only total compatible with the supplied information.

A deterministic reconstruction policy has therefore been specified for these observations.

The original values remain absent from the source. Reconstruction must not be represented as direct observation of the published total.

### 6.4. Physical rows without statistical observations

The archive contains 120,700 physical rows outside the headers.

Fifty of these rows, located in the 2015 and 2023 workbooks, contain no statistical values in the named fields.

Their exclusion does not remove any identified observation.

The previously observed excess worksheet dimensions are therefore explained without deduplication.

### 6.5. Candidate historical sample

The period 2015-2026 contains 84,835 admissible reported transport counts.

Every expected observation within the corresponding collection calendars is represented by a valid reported target.

This twelve-season period provides a candidate primary sample for the subsequent research.

The earlier seasons may extend the analysis or provide material for sensitivity studies, subject to the applicable data quality policy.

The final sample cannot be established until the meteorological and demographic sources have also been investigated.

See the [FDMA data quality policy](fdma-data-quality-policy.md) for the conditions governing reconstruction and analytical eligibility.

## 7. Physical representation and source anomalies

The structure of a spreadsheet is not necessarily identical to the structure of the statistical dataset it contains.

The FDMA reference workbook illustrates this distinction. Some prefecture identifiers are stored as integers, while others are stored as strings containing fullwidth Unicode digits.

For example, `42`, `"42"` and `"４２"` can refer to the same prefecture while remaining distinct Python objects.

A relational join that does not account for these differences may fail to associate otherwise corresponding observations.

The investigation applies Unicode NFKC normalization to string-valued identifiers before validating their numerical representation and geographical domain.

The normalized reference contains exactly 47 unique identifiers, covering the integer range from 1 to 47.

Normalization is restricted to the fields for which compatibility conversion is required. The canonical geographical representation remains a two-character string.

### 7.1. Spreadsheet dimensions and unnamed columns

Five historical worksheets contain trailing columns without source headers.

In four cases, inspection established that the unnamed columns contain no values under the examination performed by the profiling script.

The fifth case, concerning August 2008, is different.

Sixteen cells in the unnamed fifteenth column contain the integer zero. They concern a single prefecture over sixteen consecutive days. No statistical definition is associated with these values.

Rejecting the worksheet entirely would discard up to 1,457 potentially usable observations. Ignoring all unnamed columns without examination would, on the other hand, create a mechanism through which meaningful information could disappear without detection.

A narrowly defined exception was therefore introduced for this particular resource version, worksheet, cell range and set of values.

The exception is recorded as FDMA-008. It allows schema classification to proceed but does not establish the validity of the corresponding observations.

The original workbook remains unchanged.

### 7.2. Other physical conventions

Worksheet names do not follow a completely uniform naming convention. Some worksheets from 2013 use a period rather than an underscore as the separator between year and month.

Peripheral whitespace is also present in certain source headers.

Neither characteristic changes the statistical meaning of an observation, but both must be handled explicitly by the parser.

The distinction between physical representation and statistical content allows these variations to be accommodated without weakening the validation of the data themselves.

The detailed findings and documented exceptions are maintained in the [FDMA source anomaly register](fdma-source-anomalies.md).

### 7.3. Results of historical observation inspection

The historical validator reproduced the documented August 2008 exception and identified no duplicate or unexpected observation keys across the archive.

The additional physical rows observed in 2015 and 2023 contain no statistical observations in the named fields.

These findings establish the distinction between spreadsheet dimensions and the actual observation domain.

They also demonstrate why source normalization must precede the construction of analytical datasets.

## 8. Are the transport counts internally consistent?

The existence of a reported total alongside separate statistical breakdowns makes it possible to establish additional numerical constraints.

For a given prefecture and date, the sum of the age categories should reconcile with the total number of transports. The same applies independently to the severity and place-of-occurrence classifications where they are available.

For a record containing all three breakdowns with valid category counts:

$$
Y_{g,t}
=
\sum_{a \in \mathcal A_y}Y_{g,t}^{(a)}
=
\sum_{s \in \mathcal S}Y_{g,t}^{(s)}
=
\sum_{\ell \in \mathcal L}Y_{g,t}^{(\ell)}
$$

The age classification is indexed by year because the supplied categories are not identical throughout the archive.

Every observation in the 2024 and 2025 workbooks was checked against these constraints using the corresponding source schema.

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

No violations were reported.

Internal consistency does not establish that every observation accurately describes the underlying event. It does establish that the inspected records satisfy the tested structural and arithmetic properties.

A further control consists in comparing the aggregate counts with the figures published in the corresponding FDMA Fire Service White Papers.

| Year | Calculated total | Published total | Difference |
|---|---:|---:|---:|
| 2024 | 97,578 | 97,578 | 0 |
| 2025 | 100,510 | 100,510 | 0 |

The two validated workbooks contain 14,382 daily prefecture-level observations, representing 198,088 reported transports.

Reference publications:

- [2024 Fire Service White Paper](https://www.fdma.go.jp/publication/hakusho/r6/chapter2/section5/68144.html)
- [2025 Fire Service White Paper](https://www.fdma.go.jp/publication/hakusho/r7/chapter2/section5/69383.html)

### 8.1. Missing values in secondary classifications

The exhaustive inspection of the 2026 workbook established that all 7,191 values in the unknown-age column are missing.

The distinction between three successive workbooks is particularly informative.

| Year | Unknown-age field | Values |
|---|---|---|
| 2024 | Absent | Not supplied |
| 2025 | Present | Reported zeros |
| 2026 | Present | Missing values |

These are three different representations. They must not be reduced to the same numerical value during normalization.

In 2026, the total transport counts remain admissible, and both severity and place-of-occurrence classifications reconcile with the reported totals.

The complete age classification, however, cannot be validated.

This finding establishes the need to distinguish primary outcome validation from supplementary classification validation.

### 8.2. Contradictions between totals and classifications

Seventeen observations from 2008 and 2009 exhibit discrepancies between their reported totals and the sums of their supplementary categories.

| Worksheet | Affected observations | Failed reconciliation checks |
|---|---:|---:|
| 2008_07 | 6 | 12 |
| 2009_08 | 8 | 14 |
| 2009_09 | 3 | 6 |
| Total | 17 | 32 |

The discrepancies compensate over eight groups of consecutive days within the same prefecture.

Across the affected intervals, the reported totals, age counts and severity counts each sum to 158 transports.

This suggests a possible difference in the temporal assignment of the reported values.

However, the evidence does not establish which representation is correct at daily resolution.

No automatic redistribution or replacement of the reported totals is justified.

The affected observations must retain their reported values and appropriate quality flags.

### 8.3. Missing totals and deterministic reconstruction

The June 2014 observations illustrate a different situation.

Here, no contradictory total is present. The total is absent, while two complete classifications provide a concordant arithmetic result.

The possibility of reconstructing these 388 counts must therefore be distinguished from the unresolved contradictions observed in 2008 and 2009.

After application of the proposed reconstruction policy, the 2014 sample would contain 5,734 observations instead of 5,346.

The total number of transports would remain unchanged at 40,048.

The proportion of zero counts would increase from 20.63% to approximately 26.00%.

Removing the incomplete records would therefore alter the statistical distribution even though it would not alter the aggregate transport count.

The reconstruction remains subject to the conditions defined in the [FDMA data quality policy](fdma-data-quality-policy.md).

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

A relatively small change in the seasonal total may therefore conceal a substantial redistribution of demand within the season.

This is one reason to investigate whether calendar-based statistical baselines can be improved by incorporating meteorological observations.

No such improvement has yet been demonstrated. The corresponding weather data have not been integrated at this stage, and the table above does not establish the causes of the observed differences.

### 9.1. The interpretation of zero counts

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
P(Y=0 \mid \lambda)=e^{-\lambda}
$$

A mixture of observations with substantially different conditional expectations may therefore contain many zeros without requiring a distinct zero-generating mechanism.

The observed frequency of zeros does not, by itself, justify the introduction of a zero-inflated model. Such a decision will require an assessment of conditional model performance once the explanatory variables have been integrated.

## 10. Knowing what happened is not the same as knowing it in advance

The annual FDMA workbooks describe past events. They do not establish when the corresponding observations first became available to someone attempting to produce a forecast.

Suppose that a forecast is issued on a Monday morning. Sunday's transport count may be present in the annual workbook downloaded several months later, but that does not establish that the count was available when the forecast would have been issued.

Similarly, the final annual values may differ from preliminary figures published during the collection period.

Using information that only became available after the forecast issuance time would produce an evaluation that could not have been reproduced under actual operating conditions.

The publication calendar and the relationship between preliminary and final observations must therefore be investigated separately.

Until historical availability can be established, the annual workbooks support retrospective analysis but do not, on their own, establish the feasibility of operational forecasting based on recent transport counts.

The same restriction applies to the contemporaneous age, severity and location breakdowns. These variables describe outcomes that have already occurred. They must not be treated as information available before the event being predicted.

## 11. Provenance and reproducibility

The historical acquisition includes nineteen annual workbooks and a separate reference workbook.

The acquisition script discovers the annual resource URLs from the institutional archive rather than constructing them from an assumed filename pattern.

This distinction is necessary because both the filenames and the directory structure used by the institution vary across the archive.

The original resources are preserved outside the software repository.

### 11.1. Reference resources

| Resource | Size (bytes) | Worksheets |
|---|---:|---:|
| `heatstroke003_data_r6.xlsx` | 578,270 | 5 |
| `heatstroke003_data_r7.xlsx` | 606,835 | 5 |
| `heatstroke003_code.xlsx` | 13,408 | 1 |

Original acquisition URLs:

- [2024 annual workbook](https://www.fdma.go.jp/disaster/heatstroke/items/heatstroke003_data_r6.xlsx)
- [2025 annual workbook](https://www.fdma.go.jp/disaster/heatstroke/items/heatstroke003_data_r7.xlsx)
- [Classification and prefecture reference workbook](https://www.fdma.go.jp/disaster/heatstroke/items/heatstroke003_code.xlsx)

### 11.2. Resource fingerprints

The following SHA-256 digests identify resources associated with completed validation or documented source exceptions.

**2024 workbook**

`d61357c11ae0c1824b5b85431d8acf131d69d341794766ba5416abc49e1b3d60`

**2025 workbook**

`d7e0c764f0b1f83fbfdb62afcdd105701811bb9b5f96f0ba8ab673edddf49316`

**Reference workbook**

`ce39927260fc760f331f4da74dc08d599db31dfa921faaabc696eec5b4e25bb1`

**2008 workbook associated with FDMA-008**

`713af5a019e6a3b4bc32a65692331da7ed0936a8d91202fbe5614d94b0403644`

**2014 workbook associated with FDMA-009**

`43f1f4bdcbfa1a4e7053be579ae8dc9f76d8cec4613fc94fa2d2f09f90077f6e`

If the institution replaces a workbook at its original URL, its fingerprint may change even though the filename remains identical.

The resource URL alone is consequently insufficient to identify a specific dataset version.

The fingerprints establish the identity of the inspected files. They do not establish their original publication dates, revision histories or authenticity independently of their acquisition provenance.

### 11.3. Acquisition and inspection

Install the declared research dependencies from the repository root:

```bash
python -m pip install -e ".[research]"
```

Discover the annual resources:

```bash
python scripts/research/acquire_fdma.py
```

Download the missing annual resources:

```bash
python scripts/research/acquire_fdma.py --download
```

The reference workbook must be obtained separately and placed under `data/raw/fdma/reference/`.

Profile the historical schemas:

```bash
python scripts/research/profile_fdma_schemas.py
```

Inspect the complete historical archive:

```bash
python scripts/research/inspect_fdma.py
```

Investigate the unresolved numerical anomalies:

```bash
python scripts/research/investigate_fdma_anomalies.py
```

The historical validator generates a structured report at:

`data/raw/fdma/historical-validation-report.json`

A baseline failure is published separately as
`data/raw/fdma/historical-validation-report.failed.json`. Existing reports are
reused without rewriting only if the parsed content matches; a differing existing
report causes the command to fail. The original successful audit is never replaced
by a failed run.

The report contains annual and monthly validation results, source fingerprints, missing observation keys, reconciliation findings and non-regression controls.

Successful execution of the validator does not constitute dataset acceptance.

The scripts operate on the original workbooks without modifying their contents.

The acquisition inventory is stored locally under `data/raw/fdma/acquisition-inventory.json`. It records the resource URLs, fingerprints, sizes and acquisition information available to the investigation.

This inventory is not yet a complete implementation of the canonical provenance contract. In particular, it does not reconstruct historical publication times or preserve a complete history of successive acquisition events.

### 11.4. Historical schema profiling result

The completed profiling run reported:

```text
Workbooks: 19
Worksheets: 85
Classified worksheets: 85
Rejected worksheets: 0
Schema families: 3
Documented exceptions: 1
```

This result establishes that the physical schemas of all inspected worksheets could be classified.

It does not establish that every record within those worksheets is valid or that the historical panel is complete.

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

The initial objective of the FDMA investigation was to determine whether Japanese institutional data could provide a daily prefecture-level measure of heat-related emergency medical demand.

The historical archive establishes that this representation is feasible.

Nineteen collection seasons contain 120,262 admissible reported target counts, representing approximately 1.16 million recorded transports.

Twelve consecutive seasons, from 2015 to 2026, provide complete target coverage within their respective collection calendars.

The earlier seasons contain a limited number of structural and numerical anomalies. Their consequences have been characterized, and explicit policies have been established for their treatment.

These policies preserve the distinction between reported, reconstructed, missing and contradictory information.

The proposed geographical and temporal resolution can therefore be retained.

However, the existence of an adequate historical outcome dataset does not establish the availability of corresponding explanatory variables.

The meteorological and demographic investigations must determine whether those quantities can be represented over compatible observation domains.

A separate question concerns the information available before each prediction would have been issued.

The historical information availability investigation has been completed within the scope required for the initial forecasting model.

The remaining uncertainties concern the completeness of preliminary publication archives and the historical availability of daily prefectural transport counts.

The initial operational model will not depend on information whose availability cannot be established.

Predictive performance and operational usefulness remain empirical questions.

## 14. Historical information availability

The availability of daily prefectural transport counts in the historical archive does not establish their availability at earlier forecast issuance times.

Four preliminary weekly publications from the 2026 collection season were compared with their corresponding archived observations.

Across the 188 prefecture-week comparisons, 134 counts differ between the preliminary and archived versions.

The preliminary national total across the four weeks is 34,895, compared with an archived total of 35,356. The cumulative absolute revision across prefectures is 729.

A separate comparison with the final monthly publication for July 2026 establishes exact agreement for all 31 national daily totals.

These results confirm the importance of distinguishing statistical versions, geographical resolution, temporal resolution and information availability.

Daily autoregressive variables derived from the historical archive are excluded from the initial operational forecasting scope unless their historical availability can be established.

The complete investigation, empirical results and modelling implications are documented in the [FDMA historical information availability investigation](fdma-information-availability.md).
