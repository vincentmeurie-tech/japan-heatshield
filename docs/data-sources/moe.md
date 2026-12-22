# Ministry of the Environment: Historical WBGT

## 1. What the indicator measures

Air temperature alone does not describe the conditions under which the body
exchanges heat with its environment. Humidity and radiant heat also matter.
The Ministry of the Environment (MOE) publishes the Wet Bulb Globe Temperature
(WBGT) through its Heat Illness Prevention Information website.

The acquired institutional definition distinguishes 47 locations providing
WBGT based on globe observations from 794 providing estimated WBGT. For the
former, the published calculation is

$$
\operatorname{WBGT}=0.7T_w+0.2T_g+0.1T_a,
$$

where $T_w$ is wet-bulb temperature, $T_g$ globe temperature and $T_a$ air
temperature, all in degrees Celsius. The wet-bulb term is itself calculated
from meteorological observations. At the other locations, the MOE uses
a statistical expression based on ordinary weather elements, including
estimated solar radiation where a radiation measurement is unavailable
(Ono et al., 2014, DOI: [10.11227/seikisho.50.147](https://doi.org/10.11227/seikisho.50.147)).

The source also describes substitution of estimated meteorological inputs
when measurements are missing. The name of the published statistic therefore
does not establish that each term was directly measured at the specified hour.

Both products concern standard meteorological observing conditions.
They do not measure exposure inside dwellings, at workplaces or beside
sunlit walls. Nor is the additional information relative to temperature
and humidity established merely because WBGT has a different name.
Its incremental predictive contribution is an empirical question.

## 2. Source resources and acquisition

Fourteen resources were acquired on 22 December 2026: six institutional
reference resources and eight historical survey responses. The detailed
[resource inventory](moe-wbgt-resources.json) records the acquisition URLs,
byte counts and SHA-256 fingerprints of the pilot snapshot.

The institutional references comprise the API specification version 1.1
(24 June 2026), the station master published on 15 May 2026, the download
interface, its instructions, the indicator definition and the revision
history. The notices on the download interface are also part of the evidence:
they describe changes that are not apparent from the JSON observation
records alone.

The survey API accepts location and observation-time restrictions.
The June 2026 specification permits requests for both estimated and
measured classes in one response. It sets an upper limit of 25,000
records per response and returns an error rather than a partial result
when the limit is exceeded.

The original resources and acquisition sidecars are preserved locally,
outside Git. Their acquisition was performed in PowerShell (for example,
`Invoke-WebRequest -UseBasicParsing -Uri $url -OutFile $temporaryPath`).
The downloaded bytes are checked against the inventory before publication,
and the retrieval metadata is preserved alongside them. A subsequent
retrieval must be treated as a new acquisition: it may return different
bytes at the same URL. Use sequential requests, not parallel or frequent
automated calls; the download page explicitly asks users to avoid
high-frequency access. No national acquisition is authorised by this pilot.

## 3. Physical representation and statistical identity

The successful pilot responses contain a status, a record array and its
declared count. Each observation contains a station code, a timestamp,
a class, a regional and territorial code, a quality code and three
temperature-valued fields: WBGT, wet-bulb and globe temperature.
The numerical fields in the acquired JSON are decimal strings or null,
despite the numerical field type described in the specification.
The research reader represents the decimal strings as integer tenths of a
degree Celsius. It does not interpret null as zero.

The source class distinguishes the location's nominal estimated or
globe-based product. A class-1 observation can nevertheless contain
estimated components. The quality code represents the availability of
meteorological inputs, following the decision tree in section 1-2-5 of
the API specification:

| Code | Condition in the institutional decision tree |
|---|---|
| 0 | Temperature or sunshine duration unavailable |
| 1 | Temperature and sunshine duration available; humidity unavailable |
| 2 | Humidity also available; solar radiation unavailable |
| 3 | Solar radiation also available; globe observation unavailable |
| 4 | All preceding inputs and globe observation available |

The number does not quantify error or uncertainty. It is not a continuous
confidence score and cannot be used as a statistical weight without a
separate justification. Class, quality and numerical availability are
retained independently. No quality-specific analytical exclusion rule
has been selected.

Let $s$ be a source station identifier, $h$ an hourly source timestamp
and $c$ the source product class. The pilot checks uniqueness of $(s,h,c)$.
It separately profiles the support of $(s,h)$, because two product classes
at a single hour would not represent two hours of exposure. No rule for
merging such records is established. The timestamp is retained in the
source clock, without conversion to UTC. The working assumption of JST
remains unverified by the inspected specification.

## 4. Eight acquisition windows

Each window covers 72 consecutive hourly slots. Ishikari is an administrative
subregion of Hokkaido, not an observation of the whole prefecture.

| Scope | Dates | Stations returned | Records | Null WBGT |
|---|---|---:|---:|---:|
| Tokyo | 1-3 August 2010 | 12 | 864 | 1 |
| Tokyo | 1-3 August 2015 | 11 | 792 | 0 |
| Tokyo | 1-3 August 2020 | 12 | 864 | 0 |
| Ishikari | 1-3 August 2020 | 9 | 648 | 0 |
| Okinawa | 1-3 August 2020 | 16 | 1,152 | 0 |
| Tokyo | 1-3 August 2025 | 11 | 792 | 0 |
| Tokyo | 1-3 August 2026 | 11 | 792 | 0 |
| Tokyo | 19-21 September 2026 | 11 | 792 | 0 |
| **Total** | | | **6,696** | **1** |

The 37 distinct source identifiers have no duplicate station-hour-class keys
and no overlapping classes at the same station-hour in these samples.
Every returned station has all 72 hourly records in its respective window.
This denominator is conditional on the network returned by the API; it
does not establish completeness relative to every historically active
station.

Numerical WBGT is present in 6,695 records (99.985%). However, 72 of the 73
quality-0 records contain a numerical WBGT. Conversely, 11 of the 576
class-1 records have quality code 3, all at Ishikari in August 2020.
The combined distribution is:

| Quality | Records |
|---|---:|
| 0 | 73 |
| 1 | 2,823 |
| 2 | 2,288 |
| 3 | 947 |
| 4 | 565 |

Only 8.44% of the records have quality code 4. Restricting the observation
domain to that code would discard more than nine tenths of the pilot
records, principally because the products are constructed differently.
This is not evidence that the remaining records are unusable. It is evidence
that measurement quality criteria must correspond to the scientific
quantity being estimated.

## 5. Geography and historical station periods

The MOE master contains 865 unique source station identifiers, of which
841 have an open-ended validity marker and 49 have a specified globe
measurement period. An open-ended date is a source convention, not a
guarantee that a station will continue reporting indefinitely.

The MOE territorial codes are not the standard prefectural identifiers
used for the FDMA outcome. The pilot explicitly maps the three observed
scopes:

| MOE region | MOE territory | JIS prefecture | Scope |
|---:|---:|---|---|
| 1 | 14 | 01 (Hokkaido) | Ishikari only |
| 3 | 44 | 13 (Tokyo) | Prefecture |
| 11 | 9194 | 47 (Okinawa) | Prefecture |

The acquired master matches the geographical labels for the returned
station identifiers. Two historical station periods do not reconcile:

| Source identifier | Window | Records outside documented activity period |
|---|---|---:|
| 44071 (Nerima) | August 2010 | 72 |
| 44356 (Minami-Torishima) | August 2020 | 72 |

In August 2010, 72 records each at stations 44071 and 44112 also carry
class 0 during the globe measurement periods recorded in the master.
The two diagnostics overlap at 44071; they cannot be added to count
distinct anomalous observations.

These are comparisons against the contemporary master, not demonstrated
errors in the historical observations. The MOE itself warned on 15 May
2026 that changes of station number and relocation dates in the master
may differ from those in the estimated series for sites moved in or
before 2020. The dates and values are therefore preserved as supplied.
Historical coordinates, station relocation lineage, datum compatibility
and identity with JMA records remain to be established. The 2020 Tokyo
population-to-station weights calculated for the separate JMA network
cannot simply be transferred to this network.

## 6. The distinction between observation and availability

The archive provides past observations. It does not necessarily provide
the observations as they were known in the past.

The acquired download notices and revision history document several
examples:

| Institutional notice | Reported change |
|---|---|
| 14 May 2026 | Replacement of preliminary 2025 measured and estimated WBGT by final values |
| 7 September 2026 | Recalculation and replacement of Nanao observations and affected forecasts |
| 16 September 2026 | Removal of erroneous observations for affected 2026 dates, and of affected archived forecasts for 2021-2026; recalculated values to be published for 2026 |
| 30 September 2026 | Documentation of a 20 September globe-data communication failure at 47 locations, including Tokyo; estimated products were supplied during the outage and the previous day's values subsequently recalculated and replaced |

The last event falls within the September pilot. Its current response
contains 24 class-1, quality-4 observations for Tokyo station 44132
on 20 September. That is consistent with the documented retrospective
replacement, not evidence that those values
were available during the incident.

The exact original dissemination times, intermediate values and version
availability have not been established. The profile therefore records
acquisition timestamps separately and leaves historical availability
unknown. Assigning the observation hour to the availability timestamp
would create information that the source does not establish.

The download notices also advertise forecast archives from 2021, while
the historical survey archive begins in 2010. The forecast API distinguishes
issue time and forecast valid time. The forecasts were not acquired in the survey pilot. The separate
[forecast archive investigation](moe-forecast.md) examines their sampled
coverage, lead-time semantics, raw fields and revision history.
The documented forecast corrections already preclude assuming that
an archived issue timestamp is proof of contemporaneous availability.

## 7. Reproduction and analytical eligibility

With the original fourteen resources and their acquisition sidecars
under `data/raw/moe/wbgt/`, run from the repository root:

```powershell
.\.venv\Scripts\python.exe -m scripts.research.profile_moe_wbgt
.\.venv\Scripts\python.exe -m pytest tests/test_moe_wbgt_rules.py -q
```

The report is written to
`artifacts/research/moe/wbgt/pilot/survey-profile.json`. Its verified
pilot SHA-256 is
`f2f2a3bad926f5d5f388f5232c6d5d973eeebeec72e71333c170153926aaaf1a`.
The reader requires both the raw and acquisition sidecar fingerprints
to match the pinned snapshot. It rejects duplicate JSON object keys and
non-finite numbers, including in the acquisition metadata. A new acquisition
of identical content with different metadata requires its own explicitly
pinned acquisition inventory and report; it is not a replay of this snapshot.
Identical reports are not rewritten; conflicting reports are rejected.
An independently derived numerical baseline agrees with the report.
The nine new tests and ten subtests passed; the full suite contained
563 passing tests at the checkpoint.

The established result is the feasibility of interpreting the sampled
historical responses without losing their source distinctions. Neither
national and historical coverage nor the use of WBGT in a forecast
dataset has been established. No daily aggregation, population weighting,
missing-hour imputation, model fitting or predictive performance claim
is made here.

FQ-004 remains open for spatial representativeness and historical
station compatibility. FQ-006 remains open for point-in-time eligibility.
FQ-007 is addressed separately in the forecast archive investigation. FQ-008 and
FQ-009 remain open for definitive reuse conditions and full-scale
acquisition and resource requirements. DC-007 is not advanced to an
accepted production contract: its future implementation must preserve
the source class, component availability, observation-hour support
and historical location reference before deriving a daily statistic.
