# Phase 2: Empirical feasibility decision

Date: 22 December 2026.

## 1. Decision and scope

The initial research question is whether Japanese institutional weather,
demographic and territorial information can improve probabilistic
prediction of heat-related emergency medical transports. A forecast
requires more than a statistically plausible relationship: it requires
the information on which the forecast is conditioned to have been
available when it would have been issued.

Phase 2 investigates the empirical basis of that question. Its conclusion
is a conditional decision to proceed to retrospective dataset construction
and conditional probabilistic modelling. It is not approval of an
operational forecasting experiment, and no model has yet been evaluated.
The [design review](design-review.md) and
[complete source investigation index](data-sources/README.md) retain
the evidence and limitations behind this decision.

## 2. What the investigation establishes

The FDMA reported outcome archive covers 19 collection seasons from
2008 to 2026. Of 122,153 expected prefecture-day keys, 120,262 have
admissible reported totals, accounting for 1,159,778 transports.
The target is a count of persons transported, not an incidence rate
for all heat-related illness. There are 1,891 expected keys without
an admissible reported total; they are not assigned zero.

The JMA meteorological investigation establishes national coverage
of the selected station network and produces descriptive prefecture-day
indicators. Equal-weight means of eligible selected stations are
experimental proxies, not verified measures of population exposure.
The Tokyo population-weighted pilot illustrates the feasibility and
limitations of a different spatial aggregation method. It does not
establish national representativeness.

The [cross-source audit](data-sources/joint-support.md) establishes
120,170 common FDMA and primary-quality weather keys, or approximately
98.38 percent of the expected collection domain. The corresponding
sensitivity policy provides 120,240 keys. The primary policy excludes
92 admissible reported targets representing 455 reported transports.
The observed support is substantial but does not establish that the
excluded keys are independent of exposure or outcome.

For 2015-2025, eleven collection seasons provide 77,591 common primary
keys out of 77,644 expected. All have a same-reference-year population
representation. This is a candidate retrospective modelling domain,
not a definitive split, a count of independent observations, or an
accepted feature matrix. The annual population reference date follows
the summer season. A daily denominator requires an explicit policy
and uncertainty about the temporal and statistical representation
must be preserved.

The MOE WBGT pilots establish that observation and forecast archives
can be retrieved for the sampled requests. Their temporal, spatial,
quality and correction semantics constrain their eligibility for
modelling. A public JMA MSM example establishes local GRIB2
decodability, including the distinction between physical encoding,
valid intervals and reference times. Neither investigation establishes
recoverability of the exact forecast versions available at the proposed
historical issuance times.

## 3. Feasibility questions and remaining gates

| Question | Status at the end of Phase 2 | Evidence or restriction |
|---|---|---|
| FQ-001 Historical FDMA coverage | Established within audited domain | Nineteen seasons; complete reported total coverage in 2015-2026; gaps outside that subset retained. |
| FQ-002 Geographical and temporal resolution | Established within audited domain | Daily prefecture-level outcome; no municipal outcome resolution established. |
| FQ-003 Reporting definition consistency | Partial | Primary outcome is identifiable across source families; definition changes and classification discrepancies remain explicit. |
| FQ-004 Meteorological representativeness | Partial | National selected-station coverage and sensitivity diagnostics established; no national population exposure estimator accepted. |
| FQ-005 Demographic compatibility | Partial | Prefecture-year support and age composition established; temporal allocation, demographic vintage and exposure weighting remain conditional. |
| FQ-006 Historical publication and revision availability | Open for operational experiments | Documented dates and revisions do not establish availability of the exact versions at simulated information cutoffs. |
| FQ-007 Historical forecast availability | Partial investigation, operational gate open | MOE archive pilot and JMA sample decoding completed; exact historical forecast availability remains unestablished. |
| FQ-008 Usage and redistribution | General policies identified, product-specific gate open | See the [usage review](data-sources/source-usage.md). No blanket permission to redistribute source or derived datasets is assumed. |
| FQ-009 Storage and computation | Established for current local investigation only | Measured footprint and quality checks below; model fitting and full-scale forecast retrieval have not been benchmarked. |
| FQ-010 Independent evaluation periods | Partial | Eleven consecutive candidate seasons; final evaluation protocol, dependence and rare-event diagnostic support remain to be established. |

A partial or open status imposes a restriction on the applicable
experiment. It does not become a positive finding by closing a
development phase.

## 4. Local engineering evidence

The original Phase 2 local audit was performed on the Windows development machine
at Git commit `45c15f58fabbf21ca629f8eeda1d62658c6170fb` using Python
3.13.17. It verified the joint-support report and its 24 input
fingerprints and preserved nine institutional terms snapshots.

| Check | Observed result |
|---|---|
| Dependency consistency | Passed |
| Ruff lint | Passed |
| Ruff formatting | 112 files formatted |
| Mypy | No issues in 36 source files |
| Pytest | 571 tests and 18 subtests passed |
| Pytest reported elapsed time | 6.69 seconds |
| Git diff check and working tree | Passed, clean before documentation closure |

The machine reported 12 logical processors, 16,929,980,416 bytes of
physical memory and 161,638,232,064 bytes of available workspace
disk space. The following counts are logical file sizes at audit time,
not filesystem allocation, peak working memory, data throughput or
training time.

| Directory | Files | Logical bytes |
|---|---:|---:|
| `data/raw` | 378 | 211,735,595 |
| `artifacts` | 11 | 1,951,241 |
| `.venv` | 6,130 | 165,265,980 |
| Total of these directories | 6,519 | 378,952,816 |

The raw directory includes preserved source resources, acquisition
metadata and historical investigation outputs. It is not solely original
institutional files. The audit excludes repository history, caches
outside those directories and temporary environments. The test process
elapsed time, including invocation overhead, was 7.520 seconds. This is
one local observation, not a statistically characterised benchmark.
No model was trained, no cloud service was required and no forecast
archive was acquired for this audit.

The original audit transcript is retained locally at
`artifacts/research/feasibility/phase2-audit.txt`, SHA256
`3e861caad5421f9f3ca329e510a5f28abf810cf5407da62bcd8f15f3e5e20e9a`.
The original term snapshots remain outside Git. Their inventory is
[tracked separately](data-sources/usage-resources.json). These are
evidence of the local run; they are not a claim that the final pull
request has passed its remote CI checks. The standalone audit scripts
are version-controlled under [research replay](../scripts/research/replay/README.md).
A repeated audit measures the current environment, not the historical timings.

### Review remediation and verification

The original audit above is a historical observation and is retained
unchanged. A subsequent local engineering review addressed the
reproducibility of the exploratory probes, strict JSON parsing and
metadata fingerprints for MOE, explicit static typing and test coverage
scope, preservation of FDMA audit reports, package import behaviour and
development instructions.

The historical GRIB and packing probes reproduced the parsed reports;
the joint-support report was reproduced with its original fingerprint.
The strict MOE replay reproduced both original pilot reports byte for byte.
The later FDMA replay reproduced the successful historical audit without
rewriting it. The review retained all 390 local raw and artifact
fingerprints during the strict MOE and final FDMA checks.

The C12c local validation on Windows and Python 3.13.17 recorded:

| Check | Observed result |
|---|---|
| Dependency consistency, Ruff lint and formatting | Passed |
| Strict Mypy | No issues in 81 source files |
| Pytest | 584 tests and 26 subtests passed |
| Pytest with coverage | 11.59 seconds |
| Combined instruction and branch coverage | 52% |
| Original local evidence after FDMA replay | All 390 fingerprints unchanged |

The coverage report includes historical research scripts, including
standalone probes whose empirical executions are not captured by that
test invocation. It does not measure scientific validity, nor does it
remove the need for automated tests of unexercised paths. No minimum
coverage threshold has been accepted for future production components.
The static type-checking exclusions are recorded in
[CONTRIBUTING.md](../CONTRIBUTING.md).

The recorded [Windows dependency inventory](../constraints/research-windows-py313.txt)
is a snapshot of installed distribution versions, not a fully locked or
cross-platform environment. The isolated GRIB replay has its own decoder
requirements. These findings do not establish model fitting cost or
operational resource requirements.

## 5. Conditions of Phase 3

### Retrospective path

The first dataset construction task should start with the prefecture-day
outcome and the selected-station descriptive weather vectors, using the
primary policy as a candidate reference and the sensitivity policy
for comparison. The pipeline must preserve source versions and
quality indicators, explicitly handle absent data and document
the collection calendar and the temporal basis of demographic
covariates. It must not equate spatial coverage with exposure
representativeness or reconstruct missing targets silently.

The first scientific experiment should estimate conditional count
distributions using realised meteorology under an explicitly
retrospective information definition. Chronological training,
validation and final evaluation blocks must be specified before
model selection; preprocessors and feature decisions must use the
appropriate training or validation information only. The final test
must not be used to select the model. The observed domain already
informs feasibility but has not been used to fit or compare models.
Dependencies between prefectures and successive days and support for
rare-event diagnostics require separate attention.

Comparison with simple reference models remains mandatory. Neither
Poisson nor negative binomial regression is accepted as superior
before evaluation. No causal inference or operational skill is implied
by a retrospective conditional model.

### Operational path

An advance forecast would require a historically admissible
meteorological forecast resource with verified origins, valid
intervals and exact-version availability, as well as an admissible
historical training and predictor information set. Where demographic
or reported-outcome versions cannot be verified, they must not be used
as if available at a simulated cutoff. The operational path remains
conditional on these requirements and on source-specific permissions
and resource costs. It cannot be substituted with realised target-day
weather or presented as a completed backtest.

### Release and communication

The software licence does not extend to independently licensed data.
Source materials and generated artifacts remain excluded from Git
under the present project policy. Public communication may describe
verified engineering observations and the unresolved limitations.
It must not claim predictive accuracy, readiness for healthcare
resource allocation or institutional endorsement.

The investigation and local review-remediation evidence support conditional
progression to the retrospective path. Integration of the remediation
branch still requires applicable remote CI and final review; local evidence
does not substitute for either. Further development of
the retrospective path is conditional on the dataset and evaluation
gates above. The independent pre-publication assessment is separate
from this internal feasibility decision.
