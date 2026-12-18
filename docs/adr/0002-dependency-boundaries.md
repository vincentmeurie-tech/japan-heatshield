
# ADR-0002: Enforce Explicit Internal Dependency Boundaries

## Status

Accepted

## Context

Institutional data formats, persistence technologies,
statistical libraries and presentation frameworks may
evolve independently.

Direct coupling between these components would increase
maintenance costs and reduce scientific reproducibility.

## Decision

Organise the backend into the following logical layers:

- Domain.
- Scientific Core.
- Application.
- Infrastructure.
- Presentation.
- Composition Root.

Internal dependencies must conform to the rules defined
in architecture.md.

Use dependency inversion and explicit dependency
injection where external implementations must remain
substitutable.

Place external dependency construction in the
composition root.

Scientific libraries may be used directly within the
scientific core when additional abstraction provides
no demonstrated benefit.

## Alternatives considered

- Unrestricted package dependencies.
- Traditional database-centred layered architecture.
- Mandatory abstraction of every external library.

## Consequences

Positive:

- Reduced coupling between scientific and technical
  responsibilities.
- Improved testability.
- More stable internal contracts.
- Acyclic inter-layer dependency structure.

Negative:

- Additional interface design where substitution
  is required.
- Architectural rules must be maintained as the
  codebase evolves.

## Verification

Introduce automated architecture checks when the
corresponding packages are implemented.

Verify interchangeable implementations through
appropriate contract tests.

## References

- architecture.md
- domain-model.md
- NFR-MNT-001
- NFR-MNT-002
- NFR-MNT-004
