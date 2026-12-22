# Ministry of the Environment: Archived WBGT forecasts

## 1. A forecast is not necessarily information available in the past

The [historical survey investigation](moe.md) establishes the existence of
past WBGT observations. An operational model must predict emergency
transport demand before the weather for the target period is known.
Substituting realised weather for the forecast available at the time would
answer a different question.

The Ministry of the Environment (MOE) advertises archived WBGT forecasts
from 2021. These constitute a candidate source of meteorological forecast
information, distinct from the survey archive beginning in 2010. The
institutional API specification, station master and download notices have
already been preserved in the [survey resource inventory](moe-wbgt-resources.json).
The forecast investigation uses that same reference snapshot.

## 2. Acquisition and physical representation

Ten JSON responses were acquired on 22 December 2026 using the institutional
`getForecastData` endpoint. The [forecast resource inventory](moe-forecast-resources.json)
records the exact requests, effective URLs, byte counts and fingerprints of
both the response and its original acquisition metadata. The requests use
station restrictions and either a single forecast origin
(`date_search_type=3`) or an inclusive range of origins
(`date_search_type=1`).

Acquisition was performed sequentially in PowerShell, with the original
bytes and acquisition sidecars retained under `data/raw/moe/wbgt/forecast/`.
A request can be repeated using an inventory URL, for example:

```powershell
$inventory = Get-Content docs/data-sources/moe-forecast-resources.json -Raw |
    ConvertFrom-Json
$url = $inventory.resources[0].requested_url
$temporaryPath = Join-Path $env:TEMP ("moe-forecast-" + [guid]::NewGuid() + ".json")
Invoke-WebRequest -UseBasicParsing -Uri $url -OutFile $temporaryPath
Get-FileHash -LiteralPath $temporaryPath -Algorithm SHA256
```

This example retrieves one response for inspection, not a reconstruction of
the original snapshot. A new retrieval requires its own provenance. The
retrieved bytes may change at the same URL. No existing source file should
be overwritten. Acquisition at national scale is not authorised by this pilot.

Nine responses contain records. The remaining response, for Tokyo at 06:00
on 1 August 2020, reports success with an empty array and a count of zero.
This is consistent with the announced archive period; one empty response
does not establish that no forecasts were produced in 2020. API errors,
invalid envelopes and inconsistent declared counts are distinct from an
empty successful response.

Each retrieved record contains five fields:

| Source field | Interpretation in the pilot |
|---|---|
| `wbgt_no` | MOE station identifier |
| `reference_time` | Forecast reference or origin time |
| `forecast_time` | Forecast valid time |
| `forecast_val` | Raw integer string, or null if unavailable |
| `flag` | Integer source flag, uninterpreted |

The candidate statistical key is $(s,r,t)$, where $s$ denotes the source
station, $r$ the reference time and $t$ the valid time. The lead time is

$$
h=t-r,\qquad h>0.
$$

Times are retained in the source clock. JST is a working assumption,
not a verified conversion contract. A valid timestamp is not yet a
defined averaging interval. The source does not establish an ensemble
distribution or a probability of a given WBGT value.

All 4,068 returned rows have flag 0 and a non-null integer string.
The integers range from 170 to 340 and are all multiples of ten.
A scale of one tenth of a degree Celsius would produce physically
plausible values, but the inspected evidence does not establish the
conversion factor. The integer is therefore retained without scaling.
The flag is not assigned the quality-code semantics of the survey API.

## 3. Forecast support and lead times

Four origin requests cover the same three station identifiers on
1 August at 06:00 in 2021, 2023, 2025 and 2026. Other requests examine
continuous issue-time windows and periods associated with institutional
correction notices.

| Requested origin(s), source clock | Stations | Requested station-origin pairs | Returned pairs | Rows |
|---|---:|---:|---:|---:|
| 1 August 2020, 06:00 | 1 | 1 | 0 | 0 |
| 1 August 2021, 06:00 | 3 | 3 | 3 | 66 |
| 1 August 2023, 06:00 | 3 | 3 | 3 | 66 |
| 1 August 2025, 06:00 | 3 | 3 | 3 | 66 |
| 1 August 2026, 06:00 | 3 | 3 | 3 | 66 |
| 1 August 2026, Tokyo | 1 | 24 | 24 | 492 |
| 20 July 2026, Tokyo | 1 | 24 | 18 | 360 |
| 28-29 August 2026, Nanao | 1 | 48 | 48 | 984 |
| 9 September 2026, Tokyo | 1 | 24 | 24 | 492 |
| 19-21 September 2026, Tokyo | 1 | 72 | 72 | 1,476 |
| **Total across responses** | | **205** | **198** | **4,068** |

The totals count support across the separate requests, including their
overlap. There are four distinct station identifiers in the nonempty
responses. No duplicate key is present within a response.

Every returned origin follows the same candidate valid-time grid: the first
three-hour clock boundary strictly after the origin, followed by every
three-hour boundary through midnight at the beginning of the third day
after the origin date, inclusive. If $d(r)$ denotes midnight at the
beginning of the origin date, this grid can be written as

$$
G(r)=\left\{d(r)+3k\,\mathrm{h}: k\in\{1,\ldots,24\},
\;d(r)+3k\,\mathrm{h}>r\right\}.
$$

For an origin at 06:00 this gives 22 values at leads of 3 to 66 hours.
At 23:00 there are 17 values, starting one hour later. Across the pilot,
the union of observed leads is every integer hour from 1 to 72.
This does not mean that each origin provides 72 hourly forecasts.

All 198 returned station-origin pairs match this candidate grid exactly.
The denominator is the requested pilot support, not the historically
active national station network. A pilot-specific grid is a diagnostic,
not a general guarantee of the archive's forecast schedule.

The August 2026 single-origin request and the Tokyo range request share
22 keys. All 22 agree in both raw value and flag; 44 keys occur only in
the first request and 470 only in the second. There are consequently
4,046 distinct keys across the ten responses. This establishes consistency
between the overlapping requests in this snapshot, not immutability of
the historical forecast values.

## 4. Absence, correction and republication

The Tokyo range on 20 July 2026 contains 18 of 24 requested origins.
The six absent origins are 00:00, 01:00, 02:00, 12:00, 13:00 and 14:00,
matching the hours identified in the acquired MOE notice for that date.
The missing origins account for 132 candidate forecast slots; the 360
returned records account for the remainder of the 492-slot candidate
grid. There are no missing or extra valid times within returned origins.
The absence is thus an origin-support issue rather than a scattering of
missing individual values. It cannot be repaired by assigning neighbouring
origins the missing reference times.

The Nanao and September range requests are nonempty and match the candidate
grid. However, the institutional notices document recalculation,
replacement, withdrawal and redistribution of archived information
(see [the survey investigation](moe.md#6-the-distinction-between-observation-and-availability)).
The response obtained in December does not identify which version was
disseminated at the original reference time. A complete grid after a
correction is not evidence that the grid was complete before it.

Let $a_v(s,r,t)$ denote the first established availability of the exact
archived version $v$ and $c$ the model's information cutoff. For a future
valid instant, operational eligibility requires at least

$$
r\le a_v(s,r,t)\le c<t.
$$

The reference time is present in the records; $a_v$ remains unknown.
The December acquisition timestamp establishes retrieval in December,
not the availability of that version on the historical forecast date.
The profile therefore retains unknown historical availability.

## 5. Reproduction

The investigation is reproducible offline with the ten original responses
and their metadata sidecars:

```powershell
.\.venv\Scripts\python.exe -m scripts.research.profile_moe_forecast
.\.venv\Scripts\python.exe -m pytest tests/test_moe_forecast_rules.py -q
```

The report is written to
`artifacts/research/moe/wbgt/forecast/pilot/forecast-profile.json`.
Both data and sidecar fingerprints must match the pinned snapshot. A
different acquisition sidecar cannot reproduce the original snapshot,
even when the raw response is unchanged. The reader rejects duplicate
JSON object keys and non-finite numbers, verifies the request's station
and origin scope, and rejects duplicate observation keys, invalid
timestamps and inconsistent envelopes.
The report is not rewritten if its bytes are unchanged; conflicting
publication is rejected.

The independent empirical baseline agrees with the profile. Reproduction
on Windows yielded the same SHA-256 as the initial offline validation:

`4e32c318aea8128a8aa3bacbab070de08fad2fc51600d78053500352536576c5`.

The eight new tests and eight subtests passed. The full suite passed
571 tests and 18 subtests, with no reported Ruff or mypy errors.
All previously generated research reports and raw fingerprints were
unchanged. Neither raw resources nor generated reports are tracked in Git.

## 6. Eligibility decision

The sampled archive is accepted for further retrospective source and
support investigation, with explicit version and unit qualifications.
It is not accepted as a point-in-time operational forecasting feature.
The retrievals demonstrate existence, not national coverage, historical
continuity, contemporaneous availability or forecast accuracy.

The MOE product is WBGT, not the separate temperature and humidity
forecast variables of DC-008. The contract would require addressing
WBGT forecast semantics, source clock, valid-time support, model or
product identity and historical version availability before production
integration. No production contract change is made by this pilot.

FQ-007 is partially resolved for sampled archive existence and structure;
FQ-006 remains open for historical availability of exact versions.
FQ-004 remains open for territorial assignment and population-exposure
representativeness, and FQ-008 and FQ-009 for reuse and acquisition at
the required scale.

The next forecast-source assessment must establish whether another
institutional archive preserves originally disseminated model cycles,
their time semantics and version provenance. Until then, realised
weather analyses must be identified as retrospective, and corrected
historical forecasts must not be presented as inputs that an operational
system would necessarily have had at its disposal.
