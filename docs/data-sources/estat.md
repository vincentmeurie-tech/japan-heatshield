# e-Stat: Demographic source investigation

## 1. What population should a weather indicator describe?

A prefectural station average gives each contributing thermometer the same
weight. It does not give each inhabitant the same weight. There is no
particular reason for the geographical distribution of observatories to
resemble that of inhabitants.

The JMA investigation has established that eight prefectures have only
one selected station, while Hokkaido has twenty-two. Removing one
eligible station can change the descriptive mean of daily minimum
temperatures by more than 7 C. Before examining a different aggregation
method, it is therefore worth asking where the population actually lives.

Population statistics could help answer that question. They must first
describe people at a geographical resolution compatible with the intended
transformation. A prefectural population total can serve as a candidate
incidence denominator, but it says nothing about the distribution of
that population within the prefecture. Conversely, a detailed population
map does not establish which meteorological observation represents the
conditions experienced by its inhabitants.

This investigation concerns the demographic source, not the selection of
a population exposure estimator.

## 2. Source and pilot domain

The [e-Stat geographical statistics portal](https://www.e-stat.go.jp/gis/statmap-search)
provides access to the candidate resources. The acquired
[T001100 definition](https://www.e-stat.go.jp/help/data-definition-information/downloaddata/T001100.pdf)
identifies the population and household table of the 2020 Population
Census under government statistics code 00200511. It specifies
1 October 2020 as the census reference date, JGD2000 as the geodetic
reference and a nominal resolution of 1 km. The archived
[statistical catalogue](https://www.e-stat.go.jp/help/data-definition-information/shuroku/00200511.xlsx)
corroborates the table identification and the selected field definitions.

Two pilot resources were examined within that statistical vintage:

| Resource | Dissemination scope | Observed mesh records |
|---|---|---:|
| `tblT001100S13.zip` | Tokyo prefecture, code 13 | 1,611 |
| `T001100-primary-5339.zip` | Primary grid square 5339 | 4,691 |

The first resource is identified by its prefectural dissemination scope;
the second by a primary grid square. Their observation supports need not
coincide. The pilot neither assumes that every possible cell is present
nor establishes nationwide population coverage.

The investigation retains the following fields, all expressed in persons:

| Field | Statistical meaning |
|---|---|
| T001100001 | Total population |
| T001100002 | Male population |
| T001100003 | Female population |
| T001100004 | Population aged 0 to 14 |
| T001100010 | Population aged 15 to 64 |
| T001100019 | Population aged 65 and over |
| T001100022 | Population aged 75 and over |

Household counts and other population classifications remain available
in the original resources but are not interpreted by the current
population rules. In particular, the presence of all 54 source columns
does not establish analytical eligibility for all of them.

## 3. What does an eight-digit mesh code identify?

A tertiary grid code can be decoded without introducing floating-point
rounding. Write its eight ASCII digits as the concatenation of two
two-digit indices $a$ and $b$, followed by four one-digit indices
$c$, $d$, $e$ and $f$. All six indices are integers. The structural
domain of the implemented decoder is:

$$
\begin{aligned}
0 &\leq a \leq 99, \\
0 &\leq b \leq 79, \\
0 &\leq c,d \leq 7, \\
0 &\leq e,f \leq 9.
\end{aligned}
$$

Each primary square is divided into eight secondary cells per axis,
each of which is divided into ten tertiary cells per axis. The angular
height and width of a tertiary cell are 30 and 45 arcseconds,
respectively. The coordinate origins are 0 degrees latitude and
100 degrees east longitude.

The bounds in integer arcseconds follow directly:

$$
\begin{aligned}
\mathrm{south} &= 30(80a + 10c + e), \\
\mathrm{west} &= 360{,}000 + 45(80b + 10d + f), \\
\mathrm{north} &= \mathrm{south} + 30, \\
\mathrm{east} &= \mathrm{west} + 45.
\end{aligned}
$$

The nominal kilometre resolution is not an assertion that the cells
are equal in physical area. In particular, their east-west extent
depends on latitude. A structural grid code also does not establish
that the cell lies within the intended administrative territory or
contains a published observation.

The pilot confirms that all its observed mesh codes satisfy the
implemented structural constraints. Every record in the primary-grid
resource has the expected four-digit prefix. No corresponding
administrative boundary test has yet been performed for the
prefectural resource.

### 3.1. A location is not an observation

An independent comparison of the two preserved archives found 1,446
mesh codes in common. For 160 of them, the published total populations
differ between dissemination scopes. On the common codes, the
population in the primary-grid file exceeds that in the prefectural
file by 568,063 persons. For example, mesh 53393445 contains 352
persons in the prefectural file and 14,250 in the primary-grid file.

It would be premature to call one of the figures erroneous. They were
not published as observations of the same administrative population.
The spatial boundary attribution responsible for individual differences
has not yet been verified.

The observation identity must therefore include the resource
dissemination scope as well as the mesh code and statistical vintage.
Joining the two files on the mesh code alone would conflate those
identities; adding their populations would risk counting inhabitants
twice. The two profiles are kept separate.

## 4. Physical representation and confidentiality

Each original ZIP contains one text member. Both tables have an
identifier row, a descriptive label row and 54 columns. The calibrated
layout contains one observation per physical data line.

Strict decoding with both CP932 and Shift_JIS produces identical
column identifiers and observation records. Seven descriptive labels
differ in the Unicode representation of the range separator. Their
field identifiers are T001100004, T001100005, T001100006, T001100010,
T001100011, T001100012 and T001100048. The pilot rejects divergent
decoded observations rather than resolving the ambiguity by replacing
characters. The original bytes and the affected label identifiers
remain recoverable.

### 4.1. The geographical support of an age count

Population disclosure introduces a difficulty that grid geometry alone
cannot resolve. The inspected files use three confidentiality states:

| HTKSYORI | Observed treatment |
|---|---|
| 0 | No confidentiality regrouping for the selected fields |
| 1 | Recipient of age counts published for a group of meshes |
| 2 | Suppressed age counts; a recipient is declared |

The HTKSAKI column identifies the recipient of a suppressed mesh;
GASSAN contains the source mesh codes declared by a recipient. A
semicolon separates multiple source codes. The selected age fields in
suppressed rows contain the token `*`, interpreted as an absent
disclosed value. Total and sex-specific populations remain numerical,
including in those rows.

Consider Tokyo mesh 49395569. Its total population is six, yet its
published count of inhabitants aged 65 and over is twelve. A share of
200% would be a rather remarkable demographic finding. It is instead
a denominator error: the age count concerns a group of five meshes
whose combined population is 31.

The local total and the grouped age count describe different supports.
A local age share cannot be calculated from them. Nor is the grouped
count sufficient to reconstruct the age distribution of each
suppressed mesh.

### 4.2. Conservation over the disclosed group support

Let $P(r,m)$ denote the published local population of mesh $m$ in
resource $r$, and let $S(r,m)$ denote the set of source meshes declared
by recipient $m$. The population of the recipient's group is

$$
G(r,m) = P(r,m) + \sum_{j \in S(r,m)} P(r,j).
$$

Within a validated closed resource, each suppressed mesh belongs to
exactly one recipient group. All outgoing and incoming confidentiality
links must be reciprocal, and no mesh identifier may occur twice.

The unsuppressed meshes and the recipient groups consequently form
a disjoint partition of the observed mesh records. Summing the local
population over the individual meshes or over that partition gives
the same number of persons.

This is a conservation property, not an estimation procedure. It
provides no information about how the undisclosed age counts are
distributed inside a group.

## 5. Empirical results

Both archives satisfy the calibrated structural and numerical rules.
There are no duplicate mesh identifiers within either file, no
unresolved confidentiality links within their respective scopes and no
violations of the local sex decomposition.

| Quantity | Tokyo prefectural file | Primary square 5339 file |
|---|---:|---:|
| Total mesh records | 1,611 | 4,691 |
| Unsuppressed records | 1,464 | 4,407 |
| Recipient records | 66 | 127 |
| Suppressed records | 81 | 157 |
| Population total | 14,047,594 | 30,215,026 |
| Male population | 6,898,388 | 14,947,845 |
| Female population | 7,149,206 | 15,267,181 |
| Population on recipient meshes | 46,993 | 86,287 |
| Population on suppressed meshes | 1,217 | 1,730 |
| Population over the disclosed group partition | 14,047,594 | 30,215,026 |
| Minimum local population | 1 | 1 |
| Maximum local population | 32,706 | 32,706 |

The groups involve 48,210 persons in the prefectural file and 88,017
in the primary-grid file, respectively 0.343% and 0.291% of their
published totals. Age counts are suppressed on 5.03% and 3.35% of the
mesh records. Confidentiality thus affects a considerably larger
fraction of the cells than of the population. Geographical and
demographic coverage are not interchangeable measures.

The following age totals sum the disclosed counts over each resource's
mesh or group support, counting each group once:

| Age classification | Tokyo prefectural file | Primary square 5339 file |
|---|---:|---:|
| 0 to 14 | 1,566,840 | 3,499,986 |
| 15 to 64 | 8,944,193 | 18,795,591 |
| 65 and over | 3,107,822 | 7,041,064 |
| 75 and over | 1,645,340 | 3,657,221 |
| Residual against total for the three disjoint age categories | 428,739 | 878,385 |

The residual represents 3.05% and 2.91% of the respective total
populations. The table definition includes inhabitants of unknown age
in the total population. With the disclosed age groups reconciled
over their common support, the difference represents the population
whose age is unknown. No age count is imputed to close that difference. The 75-and-over category
is nested within the 65-and-over category and is not included a
second time in the disjoint sum.

There are no published zero-population rows in these two resources.
This observation says nothing about the population of cells absent
from them. An observed zero, a suppressed value and an absent record
are three distinct states.

## 6. Provenance is not historical availability

The pilot preserves the four original institutional resources and
the two HTTP metadata sidecars actually available. The dictionary
and the prefectural archive have no preserved HTTP metadata in this
pilot. Their content identities remain established through their
fingerprints; unknown acquisition details are not reconstructed.

| Original resource | SHA-256 |
|---|---|
| tblT001100S13.zip | `c21c930053ca9cee10ca24f5657f34996976450e5e800202d52e52578da09110` |
| T001100-primary-5339.zip | `3a3fbad283be760891cce8b2ccd6e82928b7768d99afd2b5a87eba1160e74d57` |
| T001100.pdf | `04d17472f1ad555ab7cbe76f9c14f213adc1fbacb5e48504a13c5da3548f35a8` |
| 00200511.xlsx | `06af191368906d2f132d1457fbc76c659b0a6f4f51b70c72146db92790cdd06e` |

The [primary-grid resource](https://www.e-stat.go.jp/gis/statmap-search/data?statsId=T001100&code=5339&downloadType=2)
and the statistical catalogue were retrieved on 21 December 2026,
as established by their preserved HTTP metadata. These timestamps
describe the acquisition for this project. They do not establish when
the specific census tables, or any revisions to them, first became
available to a forecaster.

The census reference date cannot substitute for that availability
date. Joining a census table to daily weather observations does not
turn a census into a daily population measurement, any more than
downloading it in 2026 makes it information available in 2008.

The historical investigation must identify compatible grid resources
and their release and revision chronology before determining which
versions, if any, are admissible at each historical decision cutoff.
The 2020 profile must not be used retrospectively as an operational
input throughout the study period without such evidence.

## 7. Engineering and reproduction

Grid decoding, observation interpretation and archive profiling are
deterministic rules, independent of resource loading and publication.
The offline orchestration validates expected resource fingerprints,
checks the available HTTP metadata, preserves separate dissemination
scopes and publishes a deterministic report. It neither downloads
nor alters the original resources. An existing identical report is
retained; a conflicting report is rejected rather than overwritten.

The investigation can be reproduced locally, from the repository root
with the preserved inputs in their documented locations:

```shell
python -m scripts.research.run_estat_population_profile
```

The report is located at:

`artifacts/research/estat/mesh/2020/pilot/population-profile.json`

Its observed size is 5,754 bytes and its SHA-256 is:

`ba2abca5783f2ca474fd68ae222e0193ad93e36711c9bf973ad7275be9110f33`

The report was reproduced byte for byte in two execution environments.
A second execution preserved the existing report without rewriting it.
All original resource fingerprints remained unchanged, and the report
was verified to be excluded from Git.

At this checkpoint, 473 repository tests pass, including 121 e-Stat
test cases. Dependency consistency, Ruff linting and formatting, and
static type checking also pass. No additional external dependency
was introduced for the pilot. The outputs remain local research
artifacts, not accepted analytical datasets.

## 8. What remains to be established?

The pilot establishes the feasibility of interpreting two preserved
2020 population resources. Neither its geographical precision nor
its reproducibility is sufficient to establish meteorological
representativeness.

The next investigation must determine the availability of compatible
historical vintages, the meaning of their administrative dissemination
scopes, the treatment of meshes intersecting territorial boundaries,
and their compatibility with historically applicable station positions
and geodetic references. The source conditions governing use and
redistribution also remain to be established for the intended
application.

Only then can candidate methods of assigning population locations
to meteorological observations be examined. Assigning a mesh to the
nearest eligible station might be computationally convenient, but
geographical proximity alone does not establish meteorological
representativeness. Changes in station configuration, measurement
support, terrain and insular geography may matter.

The existing equal-weight station indicators remain the descriptive
baseline. No population weighting, age-share reconstruction,
historical population selection rule, production aggregation policy
or predictive improvement has been established.


## 9. Historical population resources

### 9.1. What changes between censuses?

The same primary grid square, 5339, was examined in four census
vintages. The point of examining the 2005 census is not that the
study began in 2005. It is that the study began in 2008, before the
next census had taken place.

| Reference year | Table | Published meshes | Total population | Age counts |
|---|---|---:|---:|---|
| 2005 | T000148 | 4,709 | 27,605,318 | Not supplied |
| 2010 | T000608 | 4,708 | 28,718,828 | Not supplied |
| 2015 | T000846 | 4,707 | 29,333,587 | Supplied, with confidentiality grouping |
| 2020 | T001100 | 4,691 | 30,215,026 | Supplied, with confidentiality grouping |

The older selected tables each contain five columns, whereas the
2015 and 2020 tables contain 45 and 54. Total population and its
decomposition by sex reconcile in every inspected record. The
older tables do not contain the selected age or confidentiality
fields. Their absence cannot be interpreted as a zero count or
as evidence that confidentiality treatment was unnecessary.

The union of the four observed mesh supports contains 4,790
codes; their intersection contains 4,637. It is possible, then,
to compare a large common support without pretending that the
four published populations occupy exactly the same set of cells.

Let $B_i$ and $B_j$ denote the sets of mesh codes reported in two
vintages, and let $P_i(c)$ and $P_j(c)$ denote the published
population of a cell $c$ in those respective vintages. The change
in the sum of reported populations decomposes exactly as follows:

$$
\Delta P =
\sum_{c \in B_i \cap B_j} (P_j(c)-P_i(c))
+ \sum_{c \in B_j \setminus B_i} P_j(c)
- \sum_{c \in B_i \setminus B_j} P_i(c)
$$

The decomposition uses each count only on its observed support.
It neither assigns zero to an absent record nor identifies
individual migrations.

| Interval | Common meshes | Added keys | Lost keys | Change on common keys | Population on added keys | Population on lost keys |
|---|---:|---:|---:|---:|---:|---:|
| 2005 to 2010 | 4,677 | 31 | 32 | 1,113,370 | 353 | 213 |
| 2010 to 2015 | 4,662 | 45 | 46 | 614,484 | 811 | 536 |
| 2015 to 2020 | 4,672 | 19 | 35 | 881,517 | 75 | 153 |
| 2005 to 2020 | 4,649 | 42 | 60 | 2,608,484 | 1,710 | 486 |

The reported population increased by about 2.61 million persons
between 2005 and 2020 (9.45%). The change on common codes
accounts for almost all of the difference. Only 22 of the 4,649
common codes have unchanged published totals. A fixed population
map is therefore not an innocuous default even in a grid whose
reported mesh count barely changes. The pilot does not establish
how much that matters for a weather indicator, nor whether the
same result holds elsewhere in Japan.

The disclosed 65-and-over counts rise from 6,666,753 in 2015 to
7,041,064 in 2020. Over the same interval, the difference between
total population and the three disjoint age categories rises
from 455,664 to 878,385. The selected age counts retain their
group support; neither changes in age-specific coverage nor
local age distributions can be inferred by ignoring that support.

### 9.2. When did the information become available?

A census dated 1 October is not necessarily published on 1 October.
The institutional summaries provide the following publication
dates for grid statistics. These dates concern the published
results, not the availability of the precise archived table version
retrieved by this project.

| Census reference date | Documented publication date of grid results |
|---|---|
| 1 October 2005 | Not established by the archived summary |
| 1 October 2010 | 20 November 2012 |
| 1 October 2015 | 27 June 2017 |
| 1 October 2020 | 27 July 2022 |

The [2005](https://www.stat.go.jp/data/mesh/h17_w.html),
[2010](https://www.stat.go.jp/data/mesh/h22_w.htm),
[2015](https://www.stat.go.jp/data/mesh/h27_w.html) and
[2020](https://www.stat.go.jp/data/mesh/r2_w.html)
summaries have been preserved alongside the
[grid statistics index](https://www.stat.go.jp/data/mesh/index.html),
[download guide](https://www.e-stat.go.jp/help/data-definition-information/download)
and [download notes](https://www.stat.go.jp/data/mesh/pdf/ryuijikou.pdf).

For example, the 2020 census grid results were published after
the beginning of the 2022 FDMA collection season. Using these
results throughout that season would therefore require evidence
that the specific information was available earlier. A retrospective
analysis and a simulated historical forecast must not be assigned
the same admissibility merely because they use the same calendar.

The institutional index also identifies 9 October 2025 as the
start of dissemination by prefecture for the 2015 and 2020
census grid resources. The current prefectural archive cannot
consequently be treated as evidence of historical availability
in that dissemination form. This is separate from the question
of whether equivalent information could have been constructed
from resources available at the time.

The first release and revision chronology of the exact archived
tables remains unresolved. The reports retain null availability
timestamps. No historical operational selection rule is accepted.

### 9.3. Reproduction and remaining spatial questions

The original 2020 pilot report is unchanged. The four historical
primary-grid archives and their supporting references are verified
offline by the same resource and acquisition checks. The historical
report also records the decomposition of reported population
changes, without merging the prefectural and primary-grid resources.

From the repository root:

```shell
python -m scripts.research.run_estat_population_profile --historical
```

The report is located at
`artifacts/research/estat/mesh/historical/pilot/population-profile.json`.
Its SHA-256 on the preserved pilot inputs is:

`9c09b6fbeb3038f720abc279ecb126b6eeb214a5b83058f3e94571460328da6d`

The historical interpretation is supported by 488 passing repository
tests at the preceding checkpoint. The comparison results have also
been reproduced independently from the original archives. The new
report does not establish nationwide coverage, equivalence of
historical statistical boundaries, or station representativeness.

The next question is geographical rather than arithmetical.
A mesh may intersect several prefectures, and the residents of
one mesh are not necessarily distributed in proportion to its
area. The institutional notes distinguish geodetic reference
systems and administrative dissemination scopes. These differences
must be reconciled with historical station coordinates and
boundary references before populations are assigned to stations.


## 10. When the same mesh code describes a different place

The 2020 census provides an opportunity to separate the effect of
a geodetic reference change from demographic evolution. Tables
[T001100](https://www.e-stat.go.jp/help/data-definition-information/downloaddata/T001100.pdf)
and [T001140](https://www.e-stat.go.jp/help/data-definition-information/downloaddata/T001140.pdf)
describe the same reference date and nominal grid resolution, in
JGD2000 and JGD2011 respectively. The inspected field identifiers
differ by table prefix, while their corresponding labels agree
under both tested decoders.

The population totals differ by six persons in primary square
5339 and do not differ at all in the Tokyo prefectural resource.
One might conclude that the two tables are practically identical.
The distribution of those populations tells a rather different story.

| Scope | Primary square 5339 | Tokyo prefecture |
|---|---:|---:|
| JGD2000 total | 30,215,026 | 14,047,594 |
| JGD2011 total | 30,215,032 | 14,047,594 |
| Common mesh codes | 4,691 | 1,611 |
| Common codes with different totals | 2,774 | 1,002 |
| Sum of absolute differences on common codes | 11,762 | 4,643 |
| Maximum absolute difference on a common code | 74 | 74 |
| Added codes | 0 | 1 |
| Lost codes | 0 | 0 |

More than half of the common codes exhibit a different population
count. The absolute differences remain small relative to the
aggregate population. In Tokyo, the sum of absolute differences
on common codes represents approximately 0.033% of the total.
This is a measure of discrepancy between published counts, not
a count of people who moved, and not a bound on the error of a
meteorological estimator.

The [Statistics Bureau download notes](https://www.stat.go.jp/data/mesh/pdf/ryuijikou.pdf)
identify differences in the grid results across twenty prefectures,
including Tokyo. The [Geospatial Information Authority](https://www.gsi.go.jp/sokuchikijun/jgd2000-2011.html)
documents the change of reference system and provides a coordinate
correction mechanism. The historical population tables examined
here remain in JGD2000. The comparison does not establish a
conversion rule for those resources.

The inspected MLIT administrative archive for Tokyo
(`N03-20200101_13_GML.zip`) declares JGD2011 in its metadata,
GML and shapefile reference. The GeoJSON declares EPSG:6668
and contains 6,173 polygon features. The sampled GML positions
are ordered latitude then longitude, whereas the corresponding
GeoJSON sample is ordered longitude then latitude. These
observations establish the declared coordinate systems and
sampled axis order, not the topological validity of the polygons
or complete equivalence of the representations.

The datum comparison is published separately from the historical
and original census pilot reports:

```shell
python -m scripts.research.run_estat_population_profile --datum-comparison
```

The report is located at
`artifacts/research/estat/mesh/2020/pilot/datum-comparison.json`.

The report was reproduced without rewriting the existing
artifact. Its SHA-256 is:

`e7ea37e08a93622115a3cacf2c0a057c998486bf16fff69db47a4af0e240aea1`

At this checkpoint, all 504 repository tests pass. Both
previous population reports retain their original fingerprints.

Both geodetic references are explicit in the comparison. Age
counts are validated on their disclosed mesh or confidentiality
group support, never redistributed to individual meshes.

A shared mesh code across two datums does not establish a common
physical cell. No historical coordinate transformation, territorial
allocation or population exposure estimator has been adopted.


## 11. Where a population grid meets an administrative boundary

The previous comparison established that the choice of geodetic
reference matters even when the published population total barely
changes. It is now possible to examine the Tokyo population and its
administrative boundary in a common declared reference system, JGD2011.

The [MLIT administrative area archive](https://nlftp.mlit.go.jp/ksj/gml/data/N03/N03-2020/N03-20200101_13_GML.zip)
contains 6,173 polygon features in its GeoJSON representation.
All source rings were closed, and no empty or invalid source polygon
was found. Their union is a valid MultiPolygon. No geometry repair
or coordinate transformation was applied. The boundary refers to
1 January 2020, whereas the census refers to 1 October 2020.
Agreement between the two dates' administrative definitions is not
established by this topological examination.

### 11.1. What an intersection establishes

Let $G_m$ denote the closed rectangle associated with mesh $m$ and
$P$ the union of the Tokyo administrative polygons. The four
classification categories are defined by whether the two geometries
are disjoint, touch without interior intersection, overlap partially,
or satisfy $G_m \subseteq P$. The predicates are evaluated in the
declared angular coordinate system. No area in square kilometres
is calculated.

For each dissemination scope $S$, let $n_{S,m}$ be the published
total population of mesh $m$ and $C$ one of the four geographical
categories. The reported quantity is

$$
N_{S,C} = \sum_{\substack{m \in S \\ m \in C}} n_{S,m}.
$$

This is the sum of population counts attached to meshes of a given
category. In particular, it is not an estimate of the number of people
living within the intersection of those meshes and the boundary.

| Geographical category | Primary 5339 meshes | Primary 5339 population | Tokyo meshes | Tokyo population |
|---|---:|---:|---:|---:|
| Disjoint | 3,201 | 15,295,507 | 0 | 0 |
| Boundary contact only | 0 | 0 | 0 | 0 |
| Partial intersection | 285 | 2,222,982 | 357 | 1,343,788 |
| Fully covered | 1,205 | 12,696,543 | 1,255 | 12,703,806 |
| Total | 4,691 | 30,215,032 | 1,612 | 14,047,594 |

The two columns for population describe separate dissemination
scopes and must not be added. In the Tokyo resource, approximately
9.57% of the reported population belongs to meshes only partially
covered by the prefecture's geometry. Such meshes can occur along a
coast as well as an administrative boundary.

A rectangle has a centre. Its inhabitants need not have chosen to
live there. The geometrical centre and the population distribution
are different quantities, and only the former can be calculated from
the mesh bounds.

### 11.2. Comparing the two dissemination scopes

There are 1,447 common mesh codes in the two JGD2011 resources.
Every Tokyo record within primary square 5339 has a counterpart
in the primary-grid file. For common codes in category $C$, the
discrepancy measured is

$$
D_C = \sum_{m \in M_C}
\left|n_{\mathrm{primary},m} - n_{\mathrm{Tokyo},m}\right|,
$$

where $M_C$ denotes the set of common meshes in that category.

| Common mesh category | Count | Sum of absolute population differences |
|---|---:|---:|
| Fully covered | 1,205 | 0 |
| Partial intersection | 242 | 576,972 |

All 1,205 fully covered common meshes have identical reported
counts. No Tokyo count within the common support exceeds its
primary-grid counterpart. The observed discrepancies are confined
to partially intersecting meshes, consistent with the distinction
between the two dissemination scopes. No anomaly was identified
under the implemented comparison rules.

Forty-three partially intersecting primary-grid meshes have no
counterpart in the Tokyo publication. A missing record does not,
by itself, establish a zero population within the Tokyo portion.
Nor does the discrepancy of 576,972 measure the error of any
centroid-based allocation: no such allocation has been performed.

### 11.3. Reproducibility and limits

The research implementation uses Shapely 2.1.2 and GEOS 3.13.1
for polygon validation, union and topological predicates on the
examined machine. The exact angular mesh bounds and population
interpretation rules remain unchanged. The new dependency is confined
to the research extra; its type declarations are a development
dependency.

The archive's verified SHA-256 is

`d3a6a011550c0b035e7f6cb55e5b3c09db8d00eb659f4537f8e9f0ba352009f1`.

No acquisition metadata sidecar was present for this resource.
The report consequently preserves its verified byte identity, with
unknown acquisition metadata and historical information availability.
No retrospective acquisition record was manufactured.

The offline report is generated with

```shell
python -m scripts.research.run_estat_population_profile --territorial
```

and published separately at
`artifacts/research/estat/mesh/2020/pilot/territorial-support.json`.

The report was reproduced without rewriting the existing artifact.
Its SHA-256 is:

`632e3a8fca7039335a66a839d1968f66f6e4ab7e3f526473caaa6f0f3a9b1df1`

All 518 repository tests pass at this checkpoint, and the reported
counts and geometry diagnostics agree with the independent pilot
examination.

The result establishes a territorial consistency check for two
2020 population files and one prefectural geometry. It does not
establish an allocation method for the earlier JGD2000 censuses,
the historical validity of administrative boundaries, or the
spatial representativeness of a meteorological station.

The inspected JMA surface history contains no recorded coordinate
change on either of the examined geodetic revision dates
(1 April 2002 and 21 October 2011). This absence does not establish
the datum of those historical station coordinates. A geographical
assignment can proceed only under an explicit, defensible coordinate
compatibility policy. Its sensitivity must remain distinguishable
from the actual positional uncertainty, which has not been measured.


## 12. How many inhabitants does a thermometer represent?

The Tokyo pilot now makes it possible to quantify one consequence of
giving every observatory the same weight. It combines the 1,612
JGD2011 meshes in the Tokyo census resource with the historical station
configurations applicable during the 183 observation dates from April
to September 2020.

The experiment assumes compatibility between the interpreted JMA
coordinates and the population grid. That compatibility has not been
established. Furthermore, the census reference date is 1 October
2020, after the observation period. The indicators are retrospective
and cannot serve as historically available forecasting inputs on
these dates.

### 12.1. A candidate geographical assignment

Let $M_p$ be the reported prefectural mesh support, $P_m$ the total
population disclosed for mesh $m$, $c_m$ its geometrical centre and
$x_{s,t}$ the applicable location of station $s$ on date $t$.
For the selected prefectural network $S_{p,t}$, the candidate
assignment is the nearest station under the spherical distance $d$:

$$
s^*(m,t) = \underset{s \in S_{p,t}}{\arg\min}\ d(c_m,x_{s,t}).
$$

Equal distances are resolved deterministically by station version
identifier, not interpreted as evidence that one station is more
representative than the other. The weight associated with each
station is

$$
w_{s,t} = \sum_{\substack{m \in M_p \\ s^*(m,t)=s}} P_m,
\qquad
\sum_{s \in S_{p,t}} w_{s,t} = \sum_{m \in M_p} P_m = P_p.
$$

One configuration of six stations occurs throughout the examined
season. The 14,047,594 reported inhabitants are assigned as follows.

| Station | Assigned population |
|---|---:|
| Tokyo | 14,023,133 |
| Oshima | 7,699 |
| Miyakejima | 6,622 |
| Hachijojima | 7,211 |
| Chichijima | 2,920 |
| Minamitorishima | 9 |

The Tokyo observatory receives 99.826% of the weight. The
Minamitorishima observatory receives nine inhabitants. On an
equal-weight day with all six stations eligible, the latter
thermometer would contribute just as much to the prefectural mean
as the former. It is an economical way to give the inhabitants of
an outlying mesh considerable statistical influence.

This assignment conserves the published total by construction.
It does not establish that the six stations measure the conditions
experienced by the populations assigned to them. Nor does it
redistribute confidentiality-group age counts.

The population-weighted mean distance from mesh centres to their
assigned stations is 15.275 km. The maximum distance over reported
meshes is 271.493 km. The closest selected thermometer can still
be rather far away.

### 12.2. Sensitivity of the nearest-station assignment

Let $d_1$ and $d_2$ denote the distances from a mesh centre to its
two nearest stations. If the population location can lie anywhere
within the mesh, and each station is displaced by at most a
hypothetical great-circle distance $\delta$, the triangle
inequality gives a sufficient condition for an unchanged assignment:

$$
d_2-d_1 > 2(r+\delta),
$$

where $r$ bounds the spherical distance from the centre to any
point within the mesh. With angular height 30 arcseconds and
width 45 arcseconds, a conservative latitude-plus-longitude path
bound on a sphere with radius 6,371 km is

$$
r = 6371\frac{\pi}{180}\frac{15+22.5}{3600}
  \approx 1.1583\ \mathrm{km}.
$$

| Hypothetical station displacement (km) | Population for which stability is not guaranteed |
|---:|---:|
| 0 | 67 |
| 0.1 | 67 |
| 0.5 | 270 |
| 1.0 | 270 |

These counts describe the failure of a sufficient condition,
not observed misassignments. The perturbations are scenarios;
they are not estimates or verified bounds of actual datum errors.
A stable nearest-station assignment would not establish meteorological
representativeness, irrespective of how stable it is.

### 12.3. What happens when a station observation is inadmissible?

Let $E_{p,t}^{(q)}$ denote the subset of stations satisfying the
joint four-element quality policy $q$. The represented population
and the associated coverage are

$$
P_{p,t}^{(q)} = \sum_{s \in E_{p,t}^{(q)}} w_{s,t},
\qquad
C_{p,t}^{(q)} = \frac{P_{p,t}^{(q)}}{P_p}.
$$

For a meteorological quantity $T_{s,t}$, the conditional weighted
indicator is

$$
\widehat{T}_{p,t}^{(q)}
= \frac{\sum_{s \in E_{p,t}^{(q)}} w_{s,t}T_{s,t}}
       {P_{p,t}^{(q)}},
\qquad P_{p,t}^{(q)} > 0.
$$

It is designated a full-assigned-population indicator only when
$P_{p,t}^{(q)}=P_p$. Otherwise the full-support value is undefined,
while the conditional estimate and coverage remain identifiable.
Weights are not silently reassigned to the remaining observers.

| Joint quality policy | Primary | Sensitivity |
|---|---:|---:|
| Full-support days out of 183 | 175 | 180 |
| Zero-support days | 0 | 0 |
| Mean assigned population coverage | 99.4526% | 99.9992% |
| Minimum assigned population coverage | 0.1741% | 99.9487% |

On 27 May 2020, the primary joint policy retains observations
representing just 24,461 assigned inhabitants. The sensitivity
policy admits the previously excluded station vector and restores
full assigned-population support. The quality policy has changed;
the population geography has not. This does not establish that
a quasi-normal measurement is as reliable as a normal one.

There are three days without full support even under the
sensitivity policy. The missing assigned populations on these
dates are not reconstructed.

### 12.4. Does the weighting change the indicator?

The comparison uses identical eligible station sets for the
equal-weight and population-weighted statistics on each date.
The following absolute differences are restricted to dates
with full assigned-population coverage under each policy.

| Meteorological element | Primary mean absolute difference (175 days) | Sensitivity mean absolute difference (180 days) | Maximum under either policy |
|---|---:|---:|---:|
| Daily mean temperature (C) | 2.2393 | 2.2332 | 7.7227 |
| Daily maximum temperature (C) | 2.1252 | 2.1071 | 8.9021 |
| Daily minimum temperature (C) | 2.9523 | 2.9430 | 7.7892 |
| Mean relative humidity (percentage points) | 7.4462 | 7.3603 | 27.1183 |

Differences remain substantial when the assigned population is
fully represented and when the sensitivity quality policy is used.
The comparison identifies a material dependence on estimator choice.
It does not measure estimation error against actual population
exposure, or improvement in predicting emergency transports.
No outcome model was evaluated.

### 12.5. Reproducible research result

The deterministic pilot verifies the population archive and its
acquisition metadata, the territorial report, and the historical
station association resources. Both quality policies retain
daily conditional estimates, full-support estimates, and assigned
population coverage. Neither the existing population reports nor
their contents are replaced.

```shell
python -m scripts.research.profile_jma_population_exposure
```

The report is located at
`artifacts/research/estat/mesh/2020/pilot/population-exposure.json`.
Its SHA-256 on the examined resources is

`57dbb0baa270186f095965747b77a5999c42a9addeadfde91b59b90466346fc5`.

The primary-policy results reproduce the independent exploratory
calculation; the report was reproduced without rewriting the existing
artifact. All 537 repository tests passed at this checkpoint, together
with dependency, lint, formatting and static type checks.

This establishes the feasibility of a retrospective, conditional
population-weighted indicator in one geographical domain and one
season. It does not justify national extrapolation, historical
reuse of the 2020 census, or operational forecasting. A prefectural
demographic profile for the analytical outcome domain still requires
a separate source investigation. The choice of meteorological
estimator remains subject to scientific evaluation.


## 13. A prefectural denominator is not a census mesh

The emergency transport outcome is observed at prefectural level.
A prefectural population denominator and its age composition can
therefore be investigated without allocating inhabitants to weather
stations or reconciling individual grid squares.

The examined corpus comprises 38 workbooks and seven documentary
resources, preserved with their acquisition metadata. It describes
all 47 prefectures at the annual reference date of 1 October from
2006 to 2025. The historical compilation separately covers 2000 to
2020.

### 13.1. The precision of an inhabitant

The workbooks report population in thousands of persons. Let
$P_{p,y}$ denote the published total for prefecture $p$ and reference
year $y$, in that unit, and let $A_{p,y}^{(j)}$ denote the published
counts for mutually exclusive age classes. The residual

$$
r_{p,y} = P_{p,y} - \sum_{j=1}^{k} A_{p,y}^{(j)}
$$

is retained rather than allocated to one of the classes. If the
total and each of the $k$ disjoint counts were independently rounded
to the nearest thousand, an exhaustive partition would satisfy

$$
2|r_{p,y}| \leq k+1.
$$

This is a compatibility check under the stated rounding assumption,
not a demonstration of the source's rounding mechanism. A value
reported in thousands does not acquire three additional significant
digits merely because a computer multiplies it by a thousand.

The annual tables provide either three broad age categories or
eighteen five-year categories, ending in an open-ended 85+ group.
The latter are aggregated into 0-14, 15-64, 65+ and 75+. The last
category is a subset of 65+, not a fourth disjoint class. The
historical five-year tables end in an 80+ group through 2006.

Of the 940 annual prefecture-year observations, 401 have a nonzero
age residual; none lies outside the applicable rounding bound.
The largest observed absolute residual is three thousand persons.
The implementation therefore neither demands exact reconciliation
of rounded counts nor silently manufactures it.

### 13.2. A smaller and older population

Summing the 47 reported prefectural counts gives the following
orders of magnitude. The sums are not substituted for the separate
published national totals.

| Reference year | Total (thousand persons) | Age 65+ (thousand persons) | Age 65+ share |
|---|---:|---:|---:|
| 2006 | 127,771 | 26,605 | 20.82% |
| 2010 | 128,054 | 29,484 | 23.02% |
| 2015 | 127,094 | 33,877 | 26.66% |
| 2020 | 126,146 | 36,022 | 28.56% |
| 2025 | 122,973 | 36,139 | 29.39% |

The total declined by approximately 3.8% between the two endpoints,
while the reported population aged 65 or above increased by 35.8%.
Its share rose by approximately 8.6 percentage points. A static
demographic denominator would conceal this change before the
meteorological variables had even entered the calculation.

These counts describe age composition, not age-specific exposure
or individual vulnerability. They establish neither an age effect
on emergency demand nor a causal relationship with temperature.

### 13.3. Which publication?

The historical compilation contains separate tables for prefectural
totals (Table 5), five-year age classes (Table 9), and broad age
classes (Table 10). Their physical structure and statistical vintage
are retained separately. The two sheet periods in Table 10 overlap
in 2015; both observations are preserved. In total the audit retains
1,034 prefecture-year-period records from Table 10 and 987 from
Table 9. These counts must not be added to the 940 annual observations
as if they constituted distinct populations.

For each prefecture and comparable year, the report records the
difference between the total stated in Table 5 and that in Table 10.
The signed aggregate and the largest absolute prefectural difference
are distinct quantities.

| Reference year | Prefectures with different totals | Table 5 minus Table 10, sum (thousand persons) | Largest absolute prefectural difference (thousand persons) |
|---|---:|---:|---:|
| 2007 | 39 | 265 | 90 |
| 2009 | 44 | 522 | 180 |
| 2014 | 44 | 156 | 13 |
| 2020 | 0 | 0 | 0 |

For 2009, the annual publication and historical Table 10 agree on
all 47 reported prefectural totals and 65+ counts. Table 5 does
not agree with Table 10 on 44 totals. The pattern of agreement is different for 2019: historical Tables 5
and 10 agree on every total, but Table 10 and the annual publication
differ on 44 totals, with a signed aggregate difference of 388
thousand persons (Table 10 less annual series). The latter also
differ in 65+ counts for 41 prefectures.

The source notes identify intercensal adjustments and the
allocation of unknown age in census-derived series. Neither the
notes nor numerical agreement alone establishes the history of
every archived observation. In particular, census age groups formed
by summing rounded five-year counts need not equal directly
published broad groups. In 2020, the two annual and historical
representations agree on every prefectural total but differ on
23 reported 65+ counts.

A year and a prefecture code are consequently insufficient as
identifiers for a demographic observation. Its source, table,
worksheet, publication vintage and population definition belong
to the observation's lineage.

### 13.4. Reference date is not information availability

The annual profile retains the documented publication date where
the examined references support one. The 2010 date is left null
because the examined chronology and catalogue disagree. The
availability timestamp of the exact archived resource remains
null in every case. The acquisitions made for this investigation
do not establish what a forecaster could have known in the past.

For a forecast issued at time $t$, an eligible population version
$v$ must satisfy an independently established condition

$$
\operatorname{available\_at}(v) \leq t.
$$

An unknown availability timestamp cannot establish that condition.
The annual resource with reference date 1 October must not
automatically be assigned to the preceding summer. Nor may the
revised series be substituted retrospectively and then described as
information that would have been available in real time.

No operational denominator selection rule is accepted at this
checkpoint. Retrospective demographic coverage and point-in-time
eligibility remain separate questions.

### 13.5. Reproduction

The source inventory in [estat-prefecture-resources.json](estat-prefecture-resources.json)
records the relative filenames, institutional acquisition URLs and
SHA-256 fingerprints of the 45 resources examined. Acquisition
of pilot resources is performed with PowerShell (for example
`Invoke-WebRequest -UseBasicParsing -Uri $url -OutFile $temporaryPath`),
verifying the digest before publishing the local resource and
preserving the acquisition sidecar. A newly retrieved version must
not silently replace the observed source. The raw files and their
sidecars reside under `data/raw/estat/prefecture-population`.

The offline profiler is invoked from the repository root:

```powershell
python -m scripts.research.profile_estat_prefecture_population
```

It verifies the pinned workbook fingerprints and the recorded
resource digests, preserves the acquisition metadata, and publishes

`artifacts/research/estat/prefecture-population/population-profile.json`.

The report generated from the examined resources has SHA-256

`f309cefa6c761e3ad19e996e386617f589917ab92d5ddc72035e1a6e0a4c04b8`.

An independent empirical check reproduces the observation counts
and selected published values. Repeating the profile leaves the
report, five previous reports and raw resources unchanged. A new
acquisition with different acquisition timestamps may produce a
different report fingerprint even when the source bytes agree.

At this checkpoint all 554 repository tests passed, including 17
new demographic tests, with dependency, lint, formatting and
strict static type checks also successful. The profile establishes
prefectural demographic coverage for retrospective investigation.
It establishes neither historical operational availability nor
an accepted production demographic feature.
