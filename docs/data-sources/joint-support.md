# Cross-source support and feasibility

## 1. The observation domain is not the analytical dataset

The FDMA outcome, the JMA descriptive meteorological indicators and the
e-Stat prefectural population statistics have been investigated separately.
This investigation measures their common support rather than assuming
that agreement of individual national coverage rates establishes
compatibility.

The expected domain is the actual FDMA collection calendar for 2008-2026
and the 47 reported prefectures. Let $K$ denote the corresponding
prefecture-day keys. The calendar contains 122,153 keys. It excludes
months outside the observed collection seasons, including May 2020.
No absence outside the collection domain is treated as zero demand.

Let $F$ be the set of unique keys with admissible reported FDMA totals
and $W_p$ the set of keys with at least one complete weather vector
under JMA quality policy $p$. The same station must contribute all four
daily elements: mean, maximum and minimum temperature and mean relative
humidity. The meteorological estimator is still the experimental
selected-station equal-weight mean, not a population exposure estimate.

The common reported-outcome and weather support is

$$
S_p=K\cap F\cap W_p.
$$

This is a set of eligible research keys, not a constructed feature matrix.
Reported primary outcome admissibility does not mean that every
supplementary statistical classification is valid. Reference quality,
geographical representativeness and point-in-time information eligibility
are separate conditions.

## 2. Common support observed

The audit re-reads all nineteen original FDMA workbooks, reproduces the
historical validation report, checks the compressed and logical hashes
of the JMA prefecture-day records and verifies the population profile.
Original source files and previous reports remain unchanged.

| Quantity | Primary policy | Sensitivity policy |
|---|---:|---:|
| Expected collection keys | 122,153 | 122,153 |
| Admissible reported totals | 120,262 | 120,262 |
| Keys with joint weather support | 122,059 | 122,131 |
| Common keys | 120,170 | 120,240 |
| Common keys as proportion of expected domain | 98.377% | 98.434% |
| Admissible target keys excluded by weather | 92 | 22 |
| Reported transports on excluded keys | 455 | 95 |
| Reported zero-count targets excluded by weather | 24 | 7 |
| Common keys with same-reference-year population | 112,985 | 113,050 |
| Common keys with an earlier documented release candidate | 120,170 | 120,240 |
| Common keys with established exact population version availability | 0 | 0 |

The 120,262 admissible reported totals sum to 1,159,778 transports.
Under the primary policy, 455 of these transports, approximately
0.0392 percent, occur on the 92 keys lacking joint weather support.
The sensitivity policy recovers 70 additional keys and retains 360
additional reported transports. The small national proportion of
excluded outcomes does not establish missingness independent of
weather, demand, geography or season.

The 1,891 expected keys without an admissible reported outcome are
not reconstructed in this audit. The 94 missing primary weather
vectors overlap with two of them; the 22 missing sensitivity vectors
do not overlap with them. Counting missingness from each source and
adding the counts would therefore overstate primary exclusions.

| Season | Expected | Reported target keys | Primary common | Sensitivity common |
|---|---:|---:|---:|---:|
| 2008 | 4,324 | 4,324 | 4,313 | 4,323 |
| 2009 | 4,324 | 4,324 | 4,322 | 4,322 |
| 2010 | 5,734 | 4,880 | 4,879 | 4,880 |
| 2011 | 5,734 | 5,580 | 5,575 | 5,576 |
| 2012 | 5,734 | 5,472 | 5,467 | 5,471 |
| 2013 | 5,734 | 5,501 | 5,494 | 5,494 |
| 2014 | 5,734 | 5,346 | 5,344 | 5,346 |
| 2015 | 7,191 | 7,191 | 7,182 | 7,190 |
| 2016 | 7,191 | 7,191 | 7,187 | 7,191 |
| 2017 | 7,191 | 7,191 | 7,189 | 7,191 |
| 2018 | 7,191 | 7,191 | 7,187 | 7,189 |
| 2019 | 7,191 | 7,191 | 7,188 | 7,191 |
| 2020 | 5,734 | 5,734 | 5,732 | 5,734 |
| 2021 | 7,191 | 7,191 | 7,184 | 7,189 |
| 2022 | 7,191 | 7,191 | 7,188 | 7,191 |
| 2023 | 7,191 | 7,191 | 7,185 | 7,190 |
| 2024 | 7,191 | 7,191 | 7,186 | 7,191 |
| 2025 | 7,191 | 7,191 | 7,183 | 7,191 |
| 2026 | 7,191 | 7,191 | 7,185 | 7,190 |

All seasons from 2015 to 2026 have complete reported total coverage
on their respective collection calendars. Their 84,835 expected
keys yield 84,776 primary and 84,828 sensitivity common keys.
Restricting to 2015-2025 gives 77,644 expected keys, 77,591 primary
common keys and 77,638 sensitivity common keys. The eleven-season
period has same-reference-year demographic records throughout.
Coverage is not a measure of the number of statistically independent
observations; national weather patterns and temporal dependence
make such an interpretation inappropriate.

## 3. Demographic reference date and availability

The annual demographic resource describes the population on 1 October.
For a summer outcome, the same-reference-year population describes a
later date and cannot be assumed to have been known during that summer.
The audit counts the existence of this representation for retrospective
research without authorising its use in an operational experiment.
The 2026 season has no same-reference-year record in the inspected
population profile.

For each season starting on date $s$, the audit also screens candidates
with an earlier reference year $y$ and a documented publication date
$d_y$. It selects the latest reference year satisfying

$$
y<\operatorname{year}(s),\qquad d_y<s,
$$

and a reference date strictly before $s$. Undefined publication dates
are excluded from the screen. Strict inequality is used because a
date without a time of day cannot establish availability on the date
itself. The screen does not determine the release time or prove that
the snapshot corresponds to that historical release.

| Season | Latest earlier reference year satisfying the screen | Documented publication date |
|---|---:|---|
| 2008 | 2007 | 2008-04-15 |
| 2009 | 2008 | 2009-04-16 |
| 2010 | 2009 | 2010-04-16 |
| 2011 | 2009 | 2010-04-16 |
| 2012 | 2011 | 2012-04-17 |
| 2013 | 2012 | 2013-04-16 |
| 2014 | 2013 | 2014-04-15 |
| 2015 | 2014 | 2015-04-17 |
| 2016 | 2014 | 2015-04-17 |
| 2017 | 2016 | 2017-04-14 |
| 2018 | 2017 | 2018-04-13 |
| 2019 | 2018 | 2019-04-12 |
| 2020 | 2019 | 2020-04-14 |
| 2021 | 2019 | 2020-04-14 |
| 2022 | 2021 | 2022-04-15 |
| 2023 | 2022 | 2023-04-12 |
| 2024 | 2023 | 2024-04-12 |
| 2025 | 2024 | 2025-04-14 |
| 2026 | 2024 | 2025-04-14 |

The screen finds a candidate for every season. Nevertheless all
sourced annual population availability timestamps remain undefined.
No exact archived version has received point-in-time eligibility.
No denominator has been assigned to a day; the audit performs
neither interpolation nor feature construction.

## 4. Implications for experimental scope

The initial candidate domain for retrospective modelling with demographic
information is 2015-2025, subject to a documented denominator rule and
further checks on meteorological representativeness and eligibility.
Older incomplete seasons and the 2026 season can support explicitly
defined sensitivity experiments. A candidate period is not a final
training, validation or test split.

An experiment conditioned on observed target-day weather asks how
the distribution of transport counts relates to the weather that
occurred. It does not answer how accurately an advance forecast could
have anticipated that weather or demand. If used as a comparator of
conditional statistical performance, it must be labelled retrospective,
with its information assumptions stated, and with chronological
model selection and evaluation. Historical outcome version availability
is also unestablished for simulated retraining cutoffs. The evaluation
protocol must explicitly distinguish analysis on a fixed retrospective
snapshot from a reconstruction of past operational information.

The number of common keys supports proceeding to retrospective dataset
design. It does not establish statistical power for rare extremes,
predictive calibration, independent evaluation periods or model
superiority. No model is fitted in this investigation. The chronological
evaluation periods and missingness diagnostics must be specified before
model evaluation.

The MOE and JMA forecast pilots remain separate investigations and are
not part of this join. No historical operational forecast performance
claim is supported by this evidence.

## 5. Evidence

The sample-specific offline audit was run on the Windows development
machine using the existing research environment. The original report is
retained at
`artifacts/research/feasibility/joint-support-profile.json`, with SHA256

`30d1974ef02afc2a40d6f9bc160e410aaec09399b48eb51314b231fd5e19307d`.

The report records input hashes and counts by year, prefecture and policy.
The standalone exploratory probe is version-controlled under
[research replay](../../scripts/research/replay/README.md). It is not a
production pipeline component and does not export a
combined feature dataset. The synthetic domain and availability checks
passed and source fingerprints remained unchanged.
