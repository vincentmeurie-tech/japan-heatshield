
# Architecture Decision Records

This directory records significant architectural and
scientific engineering decisions for Japan HeatShield.

ADRs document the context, rationale, alternatives
and consequences associated with each decision.

## Decision registry

| ID | Decision | Status |
| --- | --- | --- |
| [ADR-0001](0001-modular-monolith.md) | Modular monolithic architecture | Accepted |
| [ADR-0002](0002-dependency-boundaries.md) | Internal dependency boundaries | Accepted |
| [ADR-0003](0003-local-analytical-storage.md) | Local analytical storage | Accepted |
| [ADR-0004](0004-training-inference-separation.md) | Training and inference separation | Accepted |
| [ADR-0005](0005-immutable-artifact-versioning.md) | Immutable scientific artifact versioning | Accepted |
| [ADR-0006](0006-point-in-time-integrity.md) | Point-in-time information integrity | Accepted |

## Decision lifecycle

- Proposed: under consideration.
- Accepted: adopted for the current architecture.
- Rejected: considered but not adopted.
- Deprecated: no longer recommended.
- Superseded: replaced by a subsequent decision.

Accepted decisions may be reconsidered when empirical
evidence invalidates their underlying assumptions.

Superseded decisions must remain accessible for
historical traceability.

## ADR template

Each new ADR should contain:

1. Title and identifier.
2. Status.
3. Context.
4. Decision.
5. Alternatives considered.
6. Consequences.
7. Verification or reconsideration criteria.
8. Relevant references.

ADRs should remain concise and avoid duplicating
existing technical specifications.
