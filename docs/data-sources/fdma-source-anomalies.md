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
| FDMA-001 | Heterogeneous geographical identifier representations | Normalization tested |
| FDMA-002 | Historical schema evolution | Schema profiling completed |
| FDMA-003 | Unnamed trailing spreadsheet columns | Characterized |
| FDMA-004 | Inconsistent worksheet name separators | Identified |
| FDMA-005 | Historical worksheet row deficits | Open |
| FDMA-006 | Historical worksheet row excesses | Open |
| FDMA-007 | Missing unknown-age counts in 2026 | Open |
| FDMA-008 | Unnamed numerical cells in August 2008 | Profiling exception tested |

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

The reference normalization has been tested. Its application to the complete set of historical observation records remains part of the forthcoming validation.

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

The historical profiling run classified all 85 monthly worksheets. Observation-level compatibility and semantic consistency across the full archive remain to be established.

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

### FDMA-005: Historical worksheet row deficits

The physical dimensions of several worksheets between 2010 and 2013 are smaller than those expected from complete coverage of the 47 prefectures.

| Year | Expected observations | Physical rows excluding header | Difference |
|---|---:|---:|---:|
| 2010 | 5,734 | 4,880 | -854 |
| 2011 | 5,734 | 5,580 | -154 |
| 2012 | 5,734 | 5,472 | -262 |
| 2013 | 5,734 | 5,501 | -233 |
| Total | 22,936 | 21,433 | -1,503 |

The largest discrepancy occurs in 2010. The number of physical rows is approximately 15% lower than the theoretical observation count.

These differences are calculated from worksheet dimensions. They must not be interpreted directly as verified missing observation keys.

The consequences for statistical modelling depend on the nature of the discrepancy.

If observations were omitted because no transport occurred, the archive may contain an implicit representation of zero counts. If observations were omitted for another reason, reconstructing them as zeros would bias the outcome distribution.

Neither explanation has been established.

The next investigation must compare the observed geographical and temporal keys with the expected collection domain, examine the distribution of absent keys and seek documentary evidence concerning historical reporting practices.

No outcome imputation is authorized on the basis of this finding.

### FDMA-006: Historical worksheet row excesses

Three worksheets contain more physical rows than expected.

| Worksheet | Expected observations | Physical rows excluding header | Difference |
|---|---:|---:|---:|
| `2015_08` | 1,457 | 1,459 | +2 |
| `2015_09` | 1,410 | 1,412 | +2 |
| `2023_09` | 1,410 | 1,456 | +46 |
| Total | 4,277 | 4,327 | +50 |

An excess physical row count does not establish the presence of duplicate observations.

The additional rows may be empty, formatted, annotated or populated with statistical records. They may also contain observations outside the expected collection period.

Their actual contents must be examined.

If repeated observation keys are identified, the corresponding records must be compared before any decision concerning deduplication can be made.

Automatic removal of duplicate keys is not authorized by this finding.

### FDMA-007: Missing unknown-age counts in 2026

Preliminary inspection of the first observation in each of the five 2026 worksheets revealed a missing value in the unknown-age column.

The physical schema contains the field `年齢区分：不明`, but the inspected cells return `None` when read with OpenPyXL using cached values.

This differs from the 2024 workbook, in which the field is absent, and the 2025 workbook, in which the field is present and the validated counts are zero.

The distinction has a direct consequence for the statistical representation.

A missing category count cannot be assumed to be zero merely because the corresponding column exists.

The frequency and distribution of these missing values must be established through exhaustive inspection. Their cause, including the possibility of differences in spreadsheet representation, remains unknown.

The age breakdown must be assessed separately from the primary transport count. A record with incomplete age information may still contain a valid outcome observation.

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

The original workbook remains unchanged. Observation coverage, data types and numerical consistency must still be verified independently.

## 4. General treatment principles

Source irregularities do not all have the same statistical consequences.

A non-standard worksheet name affects period identification. A missing outcome affects the statistical sample. An incomplete age classification affects the interpretation of a supplementary dimension.

The validation process must preserve these distinctions rather than reduce all findings to a single binary quality indicator.

An exception must identify the condition it permits, the evidence supporting that decision and the limits of its applicability.

Any information excluded from the normalized representation must remain recoverable from the original institutional resource.

## 5. Reproduction

The findings were established through the acquisition and profiling tools maintained under `scripts/research/`, together with targeted inspection of the affected workbooks.

The primary historical profiling command is:

```bash
python scripts/research/profile_fdma_schemas.py
```

The current schema profiling reference is:

| Indicator | Result |
|---|---:|
| Annual workbooks | 19 |
| Monthly worksheets | 85 |
| Classified worksheets | 85 |
| Rejected worksheets | 0 |
| Schema families | 3 |
| Recognized documented exceptions | 1 |
| Exit code | 0 |

Observation-level validation of the complete historical archive remains pending.

See [FDMA source investigation](fdma.md) for the statistical interpretation of these findings.
