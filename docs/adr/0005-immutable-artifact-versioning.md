
# ADR-0005: Version Scientific Artifacts Immutably

## Status

Accepted

## Context

Institutional datasets may be revised, transformations
may evolve and statistical models may be retrained.

Overwriting previously validated resources would
compromise scientific reproducibility and prevent
reliable investigation of historical results.

## Decision

Treat published dataset versions, fitted model
artifacts and evaluation reports as immutable
scientific resources.

Corrections and recomputations must produce
distinguishable versions.

Preserve original acquired content and record its
integrity using SHA-256 checksums.

Associate derived resources with relevant:

- Source resource identifiers.
- Parent dataset versions.
- Schema versions.
- Transformation configurations.
- Software revisions.
- Execution metadata.
- Model or evaluation identifiers.

Represent lineage between immutable resource versions
as an acyclic directed graph.

Distinguish content integrity from scientific validity.

## Alternatives considered

- Overwrite resources with their latest versions.
- Store all datasets and artifacts directly in Git.
- Introduce a dedicated external artifact registry
  from the beginning of the project.

## Consequences

Positive:

- Reproducible scientific workflows.
- Explicit provenance.
- Historical comparison of results.
- Improved investigation of data corrections.
- Auditable prediction and evaluation records.

Negative:

- Additional storage consumption.
- Metadata and lineage management.
- Explicit resource retention policies are required.

## Verification

Verify resource checksums, version identity,
reference integrity and lineage acyclicity.

Failed updates must not replace previously validated
resource versions.

Resource availability and redistribution restrictions
must be documented.

## References

- domain-model.md
- data-contracts.md
- FR-DAQ-005
- FR-DAQ-006
- FR-DPR-010
- NFR-REP-003
- DI-018
- DI-019
