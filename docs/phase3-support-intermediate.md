# Phase 3: From collection coverage to joint support

The Phase 2 audit found 120,262 admissible reported targets and 120,170
common outcome and weather keys under the primary policy. The difference
is not an arithmetic inconvenience. It represents 92 reported
prefecture-days, including 455 emergency transports, whose weather inputs
would not satisfy that policy. Counting only the rows that survive a join
would conceal precisely the observations we need to account for.

This first implementation increment (P3.1a) therefore aligns two selected
source representations on an explicitly supplied collection domain. For each
expected prefecture-day it retains the presence or absence of the reported
count record and the descriptive joint-station support record. A reported
zero, a source row with no total and an absent source row are different
states. The panel retains all three. It computes the intersection and the
excluded target volume independently for the primary and sensitivity
policies. An observation outside a supplied fixture is not thereby proved
outside the national collection calendar.

## Implementation boundary

The implementation is a support intermediate, not a DC-009 analytical
dataset or a complete implementation of DC-003 through DC-005. It consumes
reported counts and joint station support cardinalities, not raw workbooks,
individual station measurements or a weather exposure estimate. The caller
must supply the selected domain and source representations; the code does
not yet establish the domain from source files. Source references retain
resource identifiers, selected dataset version identifiers, record
references and SHA-256 representations. Their syntax and consistency are
checked, but the bytes themselves are not yet authenticated by an adapter.
The tests use synthetic references rather than institutional resources.

Daily identities preserve the leading zero of the prefecture code and
represent half-open JST calendar days. The three scalar interpretation
functions formerly defined in the FDMA research rules are now shared with
the package, and the historical module re-exports them. This avoids two
interpretations of the same accepted count or geography without changing
how the audit treats a record. In particular, Python booleans are not
emergency transport counts, however convenient their integer inheritance
might be.

The alignment rejects duplicate keys, unexpected domain keys, mixed dataset
versions and contradictory resource fingerprints before constructing the
panel. The expected domain controls cardinality; neither input can multiply
an outcome. The primary support count cannot exceed the sensitivity support
count, which in turn cannot exceed the expected station count. The algorithm
indexes each input once and sorts the expected keys for deterministic
output. For n expected keys and m input records, indexing and intersection
use O(n + m) space and the deterministic ordering costs O(n log n) time.
A lookup currently scans the panel; it is a fixture convenience, not a
production query engine.

No new dependencies or normative architectural decisions are introduced.
The domain depends on the standard library only, and the scientific
processing module depends on the domain. The research layer consumes the
shared scalar rules, not the other way round.

## Verification and traceability

| Evidence or rule | Contract / invariant | Implemented behaviour | Verification |
| --- | --- | --- | --- |
| Absent FDMA keys and missing totals are not zeros | DC-003, DI-001, DI-004, BR-004, FR-DPR-005 | Retain source record presence and nullable count | `test_calendar_and_reported_zero_are_preserved`, invalid-count cases |
| Canonical prefecture and daily date | DC-002, DC-003, DI-003, DI-020, FR-DPR-003 | Two-digit codes, half-open day | Canonical-code, source normalization and boundary cases; existing FDMA tests |
| Joint support depends on quality policy | DC-005, DC-009 integration constraints, DI-024, FR-DPR-006 | Nested support cardinalities and separate reports | Count-boundary cases, hand-calculated intersections |
| One-to-one outcome-to-weather alignment | DC-009, section 20, FR-DPR-005/006 | Reject duplicates and unexpected keys | Duplicate and outside-domain cases |
| Immutable selected source versions | ADR-0005, FR-DPR-010 (partial) | Retain and compare resource identifiers, version and digest | Version and resource-conflict cases |

## Remaining work in the first vertical slice

The next increment must introduce fixture adapters with actual input byte
fingerprints and complete weather vectors with units, availability and
quality metadata. It must persist and reopen a versioned support
intermediate with an explicit schema and validation report, through an
application-owned retrieval port. This does not yet justify a storage
technology decision or an operational context. The demographic policy and
its sensitivity analysis remain necessary before DC-009 dataset acceptance.

The historical evidence and published research results remain untouched.
The present synthetic checks do not reproduce the national cardinalities or
establish empirical eligibility. The appropriate editorial status is
**candidate, deferred until end-to-end execution**: a small but measurable
step towards explaining what gets lost in an analytical join.
