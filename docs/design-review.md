
# Japan HeatShield: Initial Design Review

## 1. Purpose

This review assesses the internal consistency and
implementation readiness of the initial scientific
and software design.

It does not establish empirical data feasibility,
predictive performance or operational readiness.

## 2. Review scope

- Project charter.
- System requirements.
- Mathematical framework.
- Functional decomposition.
- Domain model.
- Software architecture.
- Data contracts.
- Scientific validation strategy.
- Architecture decision records.

## 3. Review findings

| ID | Finding | Resolution |
| --- | --- | --- |
| DR-001 | Architectural dependency consistency | Preserve application-mediated access to external resources |
| DR-002 | Historical revision identity | Explicit version-aware identities and availability metadata |
| DR-003 | Feature and target isolation | Explicit inference input restrictions |
| DR-004 | Model comparison eligibility | Report prediction availability and common evaluation subsets |
| DR-005 | Zero-rate Poisson baselines | Define the degenerate boundary distribution |
| DR-006 | Documentation diagram syntax | Use standard GitHub-compatible Mermaid blocks |
| DR-007 | Documentation discoverability | Provide a technical documentation index in the README |

## 4. Outstanding feasibility questions

| ID | Question |
| --- | --- |
| FQ-001 | Historical FDMA outcome coverage |
| FQ-002 | Actual geographical and temporal resolution |
| FQ-003 | Historical reporting definition consistency |
| FQ-004 | Meteorological station coverage and representativeness |
| FQ-005 | Demographic dataset compatibility |
| FQ-006 | Historical publication and revision availability |
| FQ-007 | Archived meteorological forecast availability |
| FQ-008 | Source usage and redistribution conditions |
| FQ-009 | Storage and computational resource requirements |
| FQ-010 | Sufficient independent scientific evaluation periods |

These questions must be investigated during the next
development phase.

## 5. Implementation restrictions

- Candidate schemas must not be treated as verified
  institutional source schemas.
- Forecast horizons remain conditional on information
  availability.
- Statistical model superiority remains unestablished.
- Scientific assumptions require empirical assessment.
- No operational readiness claim is supported.

## 6. Exit criteria

Phase 1 may be closed when:

- The design documents are present and internally
  consistent.
- The principal architectural decisions are recorded.
- Identified design corrections are incorporated.
- Documentation is accessible from the repository.
- Automated software quality checks succeed.
- Outstanding empirical feasibility questions are
  explicitly documented.

## 7. Conclusion

The initial design establishes a provisional foundation
for institutional data investigation and incremental
implementation.

Proceed to Phase 2 after completing the exit criteria.

Implementation decisions may be revised in response
to empirical evidence.

## 8. Empirical follow-up: FDMA historical investigation

**Checkpoint: 19 December 2026**

The initial design review retained several open questions concerning the availability of the primary outcome, its geographical and temporal resolution, and the consistency of historical reporting.

The FDMA investigation provides the first empirical evidence against which these design assumptions can be assessed.

Nineteen annual workbooks have been acquired, covering collection seasons from 2008 to 2026. Their 85 monthly worksheets have been classified into three source schema families.

The primary outcome fields are common to the identified families.

Exhaustive validation of the 2024 and 2025 seasons establishes complete daily coverage of the 47 prefectures over their respective collection periods. Both datasets satisfy the tested observation identity, count validity and classification reconciliation constraints.

Their combined 14,382 observations represent 198,088 reported transports.

This evidence supports retaining the proposed daily prefecture-level outcome representation.

It does not establish the completeness of the remaining historical seasons. Preliminary examination has revealed discrepancies between expected observation counts and physical worksheet dimensions, particularly in the 2010-2013 workbooks.

The historical archive also demonstrates that source schemas are not immutable. Statistical classifications change, geographical identifiers may have heterogeneous physical representations, and a spreadsheet may contain values that are not associated with identified statistical fields.

These findings support the architectural separation between source-specific parsing, canonical domain representations and independent validation.

No architectural replacement is justified by the evidence obtained so far.

| Design question | Empirical status |
|---|---|
| Existence of the primary outcome | Established |
| Daily prefecture-level representation | Established for the validated seasons |
| Historical schema identification | Completed for the acquired archive |
| Complete historical observation coverage | Partially established |
| Historical semantic consistency | Further investigation required |
| Meteorological integration | Not established |
| Demographic integration | Not established |
| Historical information availability | Not established |
| Operational forecasting feasibility | Not established |

The next investigation will extend observation-level validation to the remaining seasons before determining the usable historical sample.

See the [institutional data source investigation](data-sources/README.md), the [FDMA source assessment](data-sources/fdma.md) and the [FDMA anomaly register](data-sources/fdma-source-anomalies.md).
