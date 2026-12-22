# Japan Meteorological Agency: Numerical weather forecast products

## 1. Forecast availability and physical decodability

The [MOE archive investigation](moe-forecast.md) establishes the existence of
past WBGT forecasts, but not the availability of the retrieved versions at
their stated origins. The model also requires weather variables that a WBGT
value alone cannot supply. Numerical weather prediction products are therefore
a candidate alternative source, rather than a replacement already accepted
for operational evaluation.

Nine institutional reference pages and one public MSM example were acquired
on 22 December 2026. Their original bytes and sidecars are retained under
`data/raw/jma/forecast/`. The [resource inventory](jma-forecast-resources.json)
records the URLs, sizes and fingerprints of the acquired snapshot. All ten
acquisitions succeeded.

| Route | Evidence and remaining limitation |
|---|---|
| [JMA GPV sample catalogue](https://www.data.jma.go.jp/developer/gpv_sample.html) | Public examples permit examination of file structure. One example does not establish access to a historical series. |
| [JMBSC MSM product description](https://www.jmbsc.or.jp/jp/online/file/f-online10200.html) | Describes the distributed product; present specifications cannot establish the structure of past vintages. |
| [Kyoto University RISH](https://database.rish.kyoto-u.ac.jp/arch/jmadata/) and [original GPV information](https://database.rish.kyoto-u.ac.jp/arch/jmadata/gpv-original.html) | Archive documentation identifies a potential research access route. Eligibility, permissions and the required historical files have not been established for this project. |
| [DIAS GPV archive](https://search.diasjp.net/en/dataset/GPV) | Identifies a potential archive route with a provider policy limiting use to non-commercial research and education. No authenticated data acquisition or permission assessment has been completed. |
| [JMA WIS GSM service](https://www.wis-jma.go.jp/cms/gsm/) | Describes a dissemination service; it is not evidence that the required MSM historical vintages can be recovered. |

The [JMA website terms](https://www.jma.go.jp/jma/en/copyright.html) refer to
the Public Data License unless separate notices apply. That policy must not
be assumed to extend to every third-party archive or every redistribution
of its contents. The [DIAS terms](https://diasjp.net/en/terms/) and
[download instructions](https://diasjp.net/en/use/howto_download/) require
separate consideration. In particular, permission for public repository
publication of archive data or derived material has not been established.
No archive credentials were used, and no archive data were acquired.

## 2. A public MSM sample

The archive `mesmodel_171205.zip` contains 90,522,259 compressed bytes and
two GRIB2 members from the model reference time of 5 December 2017 at
00:00 UTC. December data were selected by the public catalogue, not because
they represent summer heat exposure. The investigation cannot establish
the availability, composition or accuracy of summer forecasts.

| Member | Bytes | Physical GRIB2 envelopes | Field groups | Fields |
|---|---:|---:|---:|---:|
| Pressure levels | 50,522,465 | 1 | 92 | 552 |
| Surface | 69,241,393 | 1 | 12 | 190 |
| Total | 119,763,858 | 2 | 104 | 742 |

Member SHA256 fingerprints:

- Pressure levels: `200a92e3fcc6f6c61fdcd825f8869ac8ab413b6c15f87f7a43a53fd624292297`
- Surface: `91f1532457890357c4d93c599040b99460868c5176e448d247b5ff98684a12fb`

Each envelope contains repeated sections 4 through 7. Counting physical
messages as meteorological fields would yield two instead of 742.
An independent binary framing check and an ecCodes multi-field traversal
agree on the field counts. No duplicate descriptor-time key is observed
within either member. The pressure-level payloads were inventoried, not
decoded as numerical arrays.

The decoder ran locally on Windows with Python 3.13.17, ecCodes Python and
library 2.51.0, and NumPy 2.5.5, in a temporary environment. No project
dependency was added. The surface grid has 481 longitude coordinates and
505 latitude coordinates, hence 242,905 points per field.

| Axis | First coordinate | Last coordinate | Increment in scan order |
|---|---:|---:|---:|
| Longitude | 120.0 E | 150.0 E | 0.0625 degrees |
| Latitude | 47.6 N | 22.4 N | -0.05 degrees |

The grid is regular in angular coordinates, not in physical area.
No territorial intersection or population weighting has been attempted.
Across 190 surface fields, 46,151,950 numerical values were decoded.
No missing or non-finite value was found. These counts describe the entire
grid, including maritime areas; they are not counts of Japanese land cells.

## 3. Physical descriptors and temporal support

| Surface quantity | Discipline:category:number | Template | Fields |
|---|---|---:|---:|
| Air temperature | 0:0:0 | 0 | 16 |
| Relative humidity | 0:1:1 | 0 | 16 |
| Wind zonal component | 0:2:2 | 0 | 16 |
| Wind meridional component | 0:2:3 | 0 | 16 |
| Surface pressure | 0:3:0 | 0 | 16 |
| Mean sea-level pressure | 0:3:1 | 0 | 16 |
| Mean downward short-wave radiation flux | 0:4:7 | 8 | 15 |
| Unresolved decoder label (accumulation) | 0:1:8 | 8 | 15 |
| Unresolved decoder label (instantaneous) | 0:6:1 | 0 | 16 |
| Low, medium and high cloud cover | 0:6:3/4/5 | 0 | 48 |

The two unresolved ecCodes labels are not discarded or assigned units by
analogy. A source-specific interpretation against the applicable table
vintage remains necessary before integration. A descriptor must retain the
originating centre and table versions, raw parameter identifiers, the
fixed-surface code, and the product definition template.

The surface sample contains ten instantaneously defined descriptor groups
with lead times of 0 through 15 hours. Two groups use product template 4.8.
The independent binary inspection confirms that the 15 intervals of each
group are individually of the form

$$
[r+k\,\mathrm{h},\ r+(k+1)\,\mathrm{h}],
\qquad k\in\{0,\ldots,14\},
$$

where $r$ is the model reference time. The raw statistical process codes
are 0 for the radiation average and 1 for the unresolved accumulation.
These are one-hour intervals, not a series of accumulations beginning at
the model origin. This conclusion refers to the observed sample only.
A valid timestamp does not capture the interval semantics.

For temperature and humidity the raw fixed-surface type is 103, with
scale factor 1 and scaled value 15. The physical height is therefore

$$
h=15\times10^{-1}=1.5\,\mathrm{m}.
$$

ecCodes presents the simplified level as 2. The raw height is consistent
with the [JMA numerical prediction documentation, Appendix C.2](https://www.jma.go.jp/jma/kishou/books/nwptext/52/Appendix_C.pdf).
The exact source representation must be retained rather than inferred from
a rounded convenience key. The wind components have a reported height of
10 m. Temperature is represented in kelvin, humidity in percent, wind in
metres per second, pressure in pascals and mean short-wave flux in watts
per square metre.

## 4. Quantization and humidity

The 16 humidity fields comprise 3,886,480 grid values. An independent
standard-library decoder reads the reference, scale factors and packed
unsigned integers directly from the GRIB2 sections. As specified by
[GRIB2 template 5.0](https://www.nco.ncep.noaa.gov/pmb/docs/grib2/grib2_doc/grib2_temp5-0.shtml),
the reconstruction is

$$
y=(R+X2^E)10^{-D},\qquad q=2^E10^{-D}.
$$

All 16 humidity fields use 12-bit simple packing, with $E=-5$ and $D=0$.
The quantization spacing is 0.03125 percentage points. The independent
decoder reproduces the ecCodes extrema of 13.7837038040 and 100.0156154633
percent. There are 845 values above 100 percent, approximately 0.02174
percent of the decoded humidity values.

The maximum excess is 0.015615463256835938 percentage points, or
0.49969482421875 quantization steps. Under nearest-value rounding, the
half-step bound is 0.015625 percentage points. All observed excesses lie
within this bound. This establishes compatibility with quantization;
it does not establish the unquantized model values or their cause.
No clipping, replacement or exclusion was applied to the source values.

A future analytical transformation may distinguish small excursions
compatible with the field-specific packing from larger anomalies. Its
policy and provenance must be explicit. A tolerance inferred from
this one example must not be used indiscriminately for other encodings.

## 5. Evidence and reproducibility

Two exploratory probes were executed offline on the pinned example. The first uses ecCodes and
independent envelope counting; the second uses the Python standard
library for raw fixed-surface, interval and humidity packing inspection.
The probes are now version-controlled under
[research replay](../../scripts/research/replay/README.md). Their synthetic
checks run in the automated test suite; full sample replay requires the
preserved resources and the documented decoder environment. They remain
sample-specific diagnostics rather than production parsers.
The closure verifies the fingerprints and preserves the original
reports without rewriting them.

| Local report below `artifacts/research/jma/forecast/pilot/` | SHA256 |
|---|---|
| `grib-probe.json` | `8257d62e2ccda5b05fcaa557249b9c7593f3e76c2f610291f83d486d70fc21d0` |
| `packing-probe.json` | `c3a050739a583108a25cae8c2b1ffeb11f8bbfe2d6ec41b420f151841a77f65` |

Raw source files, acquisition sidecars and generated reports remain
outside Git. The reports retain the exact local execution evidence.
No national-scale computation, acquisition or storage estimate has
been validated. One compressed sample cannot establish archive volume.

## 6. Consequences for the research design

The sample establishes a technically viable local decoding route for
this specific historical example. It does not establish a viable
historical forecast acquisition route. A future operational dataset
must distinguish reference time, actual dissemination or version
availability time, and the valid instant or interval. The reference
time is not evidence of publication time.

FQ-007 remains partially resolved: the sample proves decodability,
not coverage or recoverability of the required historic origins.
FQ-006 remains open for publication and revision availability.
FQ-004, FQ-008 and FQ-009 remain open for territorial representativeness,
archive permissions and full-scale resource requirements. DC-008
remains unchanged. The example is not eligible as the basis of an
operational backtest or a national forecast feature set.

If a suitable archive cannot be obtained, retrospective modelling with
realised weather may still be scientifically useful, provided that
its results are not presented as operational forecast performance.
The distinction must be maintained in the final feasibility assessment.
