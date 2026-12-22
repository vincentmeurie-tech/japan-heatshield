# FDMA Source Anomaly Register

## 1. Purpose

A spreadsheet published by a statistical institution is both a physical document and a representation of statistical information. The two structures do not necessarily coincide.

An additional formatted column, a heterogeneous geographical identifier or a change in the classification of an observation may have little consequence for a human reader while producing substantial errors in automated processing.

The purpose of this register is to identify these differences, establish their consequences and document the conditions under which they may be handled without altering the statistical meaning of the source.

Original institutional resources must remain unchanged.

A documented exception does not constitute a general relaxation of validation requirements.

## 2. Register overview

| Identifier | Finding | Status |
|---|---|---|
| FDMA-001 | Heterogeneous geographical identifier representations | Validated |
| FDMA-002 | Historical schema evolution | Validated |
| FDMA-003 | Unnamed trailing spreadsheet columns | Characterized |
| FDMA-004 | Inconsistent worksheet name separators | Handled |
| FDMA-005 | Historical missing observation keys | Quantified, mechanism unresolved |
| FDMA-006 | Additional non-statistical rows | Resolved |
| FDMA-007 | Missing unknown-age counts in 2026 | Characterized |
| FDMA-008 | Unnamed numerical cells in August 2008 | Exception validated |
| FDMA-009 | Missing transport totals in June 2014 | Reconstruction policy specified |
| FDMA-010 | Contradictory daily classifications in 2008-2009 | Characterized, temporal attribution unresolved |

The register distinguishes established source characteristics from unresolved anomalies.

A finding may be fully understood at schema level while still requiring implementation or validation at observation level.

## 3. Individual findings

### FDMA-001: Heterogeneous geographical identifier representations

The prefecture reference workbook contains geographical identifiers stored using different physical representations.

Some are represented as integers, whereas others are stored as strings containing fullwidth Unicode digits.

For example, the identifier associated with Nagasaki appears as `"４２"` rather than the integer `42`.

Both representations refer to the same geographical entity, but a direct equality comparison or relational join need not recognize them as equivalent.

String-valued identifiers are therefore subjected to Unicode NFKC normalization, followed by validation of their numerical representation and geographical domain.

The resulting reference was verified to contain exactly 47 unique identifiers, covering the integer range from 1 to 47.

The proposed canonical representation uses two-character strings.

Normalization must not silently introduce geographical identifiers outside the accepted domain, truncate fractional values or remove duplicate identifiers without reporting them.

The historical audit successfully validated the geographical identities
of all identified observation records. Historical boundary compatibility
with other institutional sources remains to be established.

### FDMA-002: Historical schema evolution

The FDMA archive contains three identifiable families of statistical columns.

| Family | Significant columns | Worksheets |
|---|---:|---:|
| A | 14 | 36 |
| B | 22 | 44 |
| C | 21 | 5 |

Family A covers 2008-2016. Family B covers 2017-2023 and 2025-2026. Family C is specific to the inspected 2024 workbook.

The introduction of eight place-of-occurrence categories in 2017 extended the statistical content of the records. The absence of the unknown-age category in 2024 represents a separate schema variation.

The three families share thirteen fields, including observation identity, the primary transport count and the known age and severity classifications.

A positional parser could interpret a category count as belonging to another classification without producing a type error.

Source columns must consequently be identified by normalized names and checked against explicit schema definitions.

All 85 monthly worksheets were subsequently examined at observation level.
The remaining numerical and coverage anomalies are documented separately.
Semantic comparability across historical reporting definitions remains
a distinct scientific question.

### FDMA-003: Unnamed trailing spreadsheet columns

Several worksheets contain more physical columns than identified statistical fields.

The affected worksheets are:

| Workbook year | Worksheet | Unnamed trailing columns |
|---|---|---:|
| 2008 | `2008_07` | 6 |
| 2008 | `2008_08` | 1 |
| 2009 | `2009_07` | 6 |
| 2015 | `2015_08` | 1 |
| 2015 | `2015_09` | 1 |

The initial profiling script treated any empty header cell as an invalid schema. This prevented classification of five otherwise recognizable worksheets.

The distinction subsequently introduced is between unnamed columns containing no values under the profiling inspection and unnamed columns containing information.

The former may be excluded from the logical schema after inspection. The latter require an explanation or a documented exception.

Four worksheets satisfied the empty-column check. The remaining worksheet is addressed separately under FDMA-008.

The profiling inspection uses cached cell values. A future production parser must account for the possibility of formulas without cached results when establishing that cells are genuinely empty.

### FDMA-004: Inconsistent worksheet name separators

The monthly worksheets generally use an underscore between the year and month.

The 2013 workbook contains three worksheets using a period instead:

| Source name | Interpreted period |
|---|---|
| `2013.07` | July 2013 |
| `2013.08` | August 2013 |
| `2013.09` | September 2013 |

A parser relying exclusively on an underscore separator would fail to identify these periods.

Both observed naming conventions may be recognized through explicit parsing rules.

The resulting year and month must still be checked against the observation dates contained in the worksheet.

The source names remain unchanged.

### FDMA-005: Historical missing observation keys

The historical inspection establishes that the physical row deficits observed between 2010 and 2013 correspond to absent geographical and temporal observation keys.

| Year | June | July | August | September | Total |
|---|---:|---:|---:|---:|---:|
| 2010 | 74 | 227 | 20 | 533 | 854 |
| 2011 | 90 | 4 | 10 | 50 | 154 |
| 2012 | 117 | 40 | 9 | 96 | 262 |
| 2013 | 96 | 26 | 14 | 97 | 233 |
| Total | 377 | 297 | 53 | 776 | 1,503 |

Missingness is unevenly distributed across geographical territories and collection periods.

September 2010 alone accounts for 533 absent keys, representing approximately 37.8% of its expected observations.

The inspection establishes the absence of the corresponding records. It does not establish their transport counts or explain why they were omitted.

The possibility of preferential omission of zero-count observations remains a hypothesis.

**Treatment:** preserve missingness. No target imputation is authorized.

**Status:** quantified; missingness mechanism unresolved.

### FDMA-006: Additional non-statistical rows

The historical inspection resolves the excess physical row counts observed in 2015 and 2023.

| Worksheet | Additional physical rows | Rows without named statistical values |
|---|---:|---:|
| 2015_08 | 2 | 2 |
| 2015_09 | 2 | 2 |
| 2023_09 | 46 | 46 |
| Total | 50 | 50 |

No duplicate or unexpected observation keys were identified in these worksheets.

The additional rows do not contain identified statistical observations.

Their exclusion restores the expected observation count without deleting any observation.

**Treatment:** exclude verified non-statistical rows.

**Status:** resolved for the inspected resource versions.

### FDMA-007: Missing unknown-age counts in 2026

The unknown-age column is physically present in the five monthly worksheets of the 2026 workbook.

However, all 7,191 corresponding values are missing.

The severity and place-of-occurrence classifications reconcile with the reported totals. All primary transport counts remain admissible under the elementary target validation rules.

The complete age reconciliation cannot be performed.

A missing category value must not be interpreted as a directly reported zero.

**Treatment:** preserve the missing category values and identify the age classification as incomplete. Assess eligibility independently for each statistical dimension.

**Status:** characterized; no modification of the reported transport totals required.

### FDMA-008: Unnamed numerical cells in the August 2008 worksheet

The August 2008 worksheet contains fifteen physical columns, although only fourteen are identified by the source headers.

Inspection of the unnamed column revealed sixteen numerical cells, from O482 to O497. All contain the integer zero. The corresponding records concern prefecture 16 (Toyama) between 16 and 31 August 2008.

No statistical definition is associated with these values. Their origin cannot be established from the workbook.

Rejecting the entire worksheet on this basis would discard up to 1,457 potentially usable daily prefecture-level observations. Conversely, allowing arbitrary unnamed columns to be ignored would create a mechanism through which meaningful information could disappear without detection.

The investigation therefore permits a narrowly defined exception.

#### Resource identity

| Property | Value |
|---|---|
| Filename | `heatstroke003_data_h20.xlsx` |
| Worksheet | `2008_08` |
| Cell range | `O482:O497` |
| Populated unnamed cells | 16 |
| Cell value | Integer zero |
| Prefecture code | 16 |
| First observation date | 2008-08-16 |
| Last observation date | 2008-08-31 |

Resource SHA-256:

`713af5a019e6a3b4bc32a65692331da7ed0936a8d91202fbe5614d94b0403644`

#### Exception conditions

The exception is applicable only when the resource fingerprint, filename, worksheet name, number of populated unnamed cells, cell coordinates, cell values and associated observation identities match the documented finding.

SHA-256 digests are represented using lowercase hexadecimal characters.

A different binary resource version requires a new assessment before the exception can be applied.

#### Verification

The historical schema profiling script recognized the documented exception.

The completed run classified all 85 worksheets, reported one documented exception and terminated with exit code zero.

This result establishes that the exception is recognized by the current investigation tool.

It does not establish the validity of the remaining fourteen columns.

The historical observation validator reproduced the exception and confirmed
complete observation coverage and numerical reconciliation for the affected
worksheet. The original workbook remains unchanged.

### FDMA-009: Missing transport totals in June 2014

The worksheet `2014_06` contains all 1,410 expected observation keys.

For 388 of these observations, the total transport count is absent.

Inspection in formula-reading mode returned objects of type `EmptyCell` for every affected target cell. No formula was detected in those cells.

All six age categories and all five severity categories contain valid integer zeros for every affected observation.

| Indicator | Result |
|---|---:|
| Expected observation keys | 1,410 |
| Present observation keys | 1,410 |
| Admissible reported totals | 1,022 |
| Absent totals | 388 |
| Complete and concordant supplementary classifications | 388 |
| Concordant classification sums equal to zero | 388 |

The affected workbook is `heatstroke003_data_h26.xlsx`.

Resource SHA-256:

`43f1f4bdcbfa1a4e7053be579ae8dc9f76d8cec4613fc94fa2d2f09f90077f6e`

The corresponding age and severity classifications support deterministic reconstruction under the assumption that both classifications are exhaustive and correctly reported.

The reconstructed value is distinguishable from a directly reported total.

**Treatment:** reconstruction restricted to the documented resource version and the 388 identified observations, subject to the conditions specified in the data quality policy.

**Status:** reconstruction policy specified; production implementation pending.

### FDMA-010: Contradictory daily classifications in 2008 and 2009

Seventeen observations exhibit discrepancies between their reported totals and supplementary classifications.

Six observations occur in July 2008, eight in August 2009 and three in September 2009.

For fifteen observations, the age and severity classifications agree with each other but contradict the reported total.

For the other two observations, the severity classification agrees with the total while the age classification does not.

The discrepancies compensate over consecutive days within the same prefecture.

| Prefecture code | Period | Source rows | Aggregate transports |
|---|---|---|---:|
| 08 | 2008-07-11 to 2008-07-12 | 229, 230 | 28 |
| 40 | 2008-07-13 to 2008-07-14 | 1223, 1224 | 42 |
| 47 | 2008-07-11 to 2008-07-12 | 1438, 1439 | 5 |
| 21 | 2009-08-11 to 2009-08-12 | 492, 539 | 20 |
| 37 | 2009-08-13 to 2009-08-14 | 602, 649 | 5 |
| 28 | 2009-08-17 to 2009-08-18 | 781, 828 | 44 |
| 45 | 2009-08-19 to 2009-08-20 | 892, 939 | 11 |
| 19 | 2009-09-26 to 2009-09-28 | 1195, 1242, 1289 | 3 |
| Total | | | 158 |

Within each interval, the aggregated reported total agrees with both aggregated classification sums.

The observed pattern suggests an inconsistency in the temporal assignment of some counts. Its cause cannot be established from the supplied workbooks.

Agreement between two classifications does not constitute independent evidence that the reported daily total is incorrect.

**Treatment:** preserve the original daily totals, record the reconciliation failures and support sensitivity analyses excluding the affected observations. No automatic temporal redistribution is authorized.

**Status:** characterized; correct daily attribution unresolved.

See the [FDMA data quality policy](fdma-data-quality-policy.md) for the applicable treatment conditions.

## 4. General treatment principles

Source irregularities do not all have the same statistical consequences.

A non-standard worksheet name affects period identification. A missing outcome affects the statistical sample. An incomplete age classification affects the interpretation of a supplementary dimension.

The validation process must preserve these distinctions rather than reduce all findings to a single binary quality indicator.

An exception must identify the condition it permits, the evidence supporting that decision and the limits of its applicability.

Any information excluded from the normalized representation must remain recoverable from the original institutional resource.

## 5. Reproduction

The documented findings were established through the following investigation tools:

```bash
python scripts/research/profile_fdma_schemas.py
python scripts/research/inspect_fdma.py
python scripts/research/investigate_fdma_anomalies.py
```

The completed historical audit establishes the following reference results.

| Indicator | Result |
|---|---:|
| Annual workbooks | 19 |
| Monthly worksheets | 85 |
| Schema families | 3 |
| Documented structural exceptions | 1 |
| Expected observations | 122,153 |
| Admissible reported counts | 120,262 |
| Missing observation keys | 1,503 |
| Missing primary totals | 388 |
| Unexpected observation keys | 0 |
| Duplicate observation keys | 0 |
| Failed classification checks | 32 |
| Historical baseline failures | 0 |
| Audit exit code | 0 |

The structured historical validation report preserves the source fingerprints and detailed findings.

Its successful generation establishes completion of the audit, not acceptance of an analytical dataset.

The [FDMA source investigation](fdma.md) provides the statistical interpretation of the results. The [FDMA data quality policy](fdma-data-quality-policy.md) defines the permitted treatments.
