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

All nineteen annual workbooks have now been acquired and their physical schemas inspected. Exhaustive observation-level validation has been completed for 2024 and 2025 only.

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

An inspection script was developed to examine every record in the 2024 and 2025 workbooks.

The expected set of observations for a collection period is defined as:

$$
\Omega_{\mathrm{expected}}
=
\mathcal G \times \mathcal T
$$

where $\mathcal G$ contains the 47 prefectures and $\mathcal T$ contains the dates within the corresponding collection period.

The observed keys are compared with this set. Missing keys, unexpected keys and repeated keys are reported separately.

### 6.1. Validated coverage for 2024 and 2025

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

### 6.2. Historical discrepancies

The earlier workbooks do not all exhibit the same physical dimensions.

Between 2010 and 2013, several worksheets contain fewer rows than would be expected from complete daily coverage of all 47 prefectures.

Conversely, worksheets in 2015 and 2023 contain more physical rows than expected.

These discrepancies cannot yet be interpreted as counts of missing or duplicate observations. Worksheet dimensions may include empty but formatted rows, annotations or records falling outside the expected geographical or temporal domain.

The actual contents must be examined before a statistical interpretation can be assigned.

In particular, if an absent observation corresponds to a day with no transport, its statistical treatment would differ from that of an unreported observation.

The archive does not yet provide sufficient evidence to distinguish these possibilities for the affected periods.

No missing outcome will therefore be replaced with zero on the basis of worksheet dimensions alone.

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

The 2026 workbook contains an unknown-age column, but preliminary inspection revealed missing values in that column.

The presence of the field therefore does not guarantee the availability of its values.

Three situations must remain distinguishable:

- A category absent from the source schema.
- A category present with a reported count of zero.
- A category present with a missing value.

The last situation may prevent full reconciliation of a statistical breakdown without invalidating the primary transport count.

Outcome validation and supplementary classification validation must therefore produce separate results.

The prevalence of missing age counts in 2026 has not yet been established.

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

Reproduce the exhaustive validation of the two recent seasons:

```bash
python scripts/research/inspect_fdma.py
```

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

The initial objective of this investigation was to determine whether Japanese institutional data could provide a daily prefecture-level measure of heat-related emergency medical demand.

For the 2024 and 2025 seasons, the answer is affirmative.

Both workbooks provide complete daily observations across the 47 prefectures. The reported counts satisfy the tested structural and numerical constraints, and their aggregates reconcile with the annual reference publications.

The historical schema investigation also establishes that the fields required to construct the outcome are present across all nineteen acquired annual workbooks.

There is therefore no empirical reason, within the inspected scope, to abandon the spatial and temporal resolution proposed in the mathematical framework.

The remaining difficulty is no longer the identification of the physical schemas. It is the determination of which historical observations can be used without introducing distortions arising from incomplete coverage, changes in classification or unresolved source anomalies.

Observation-level validation must now be extended to the remaining seventeen seasons.

The availability of suitable meteorological and demographic observations must then be established. A well-structured outcome dataset is necessary for the proposed research, but it does not establish that the corresponding explanatory information exists at a compatible resolution.

Finally, the ability to describe historical emergency demand must remain distinct from the ability to anticipate future demand.

Predictive performance, causal interpretation, historical information availability and operational usefulness remain to be investigated.
