
# ADR-0001: Adopt a Modular Monolithic Architecture

## Status

Accepted

## Context

Japan HeatShield combines data acquisition, analytical
processing, statistical modelling, probabilistic
forecasting and scientific evaluation.

The project must remain maintainable, reproducible
and executable on consumer-grade hardware without
mandatory paid infrastructure.

Independent service deployment and distributed
processing are not currently required.

## Decision

Adopt a modular monolithic Python backend inspired
by hexagonal architecture.

Organise the backend around explicit functional
responsibilities and architectural boundaries.

Introduce a separate web frontend during MVP 3.

Implement capabilities incrementally through
vertical functional slices.

## Alternatives considered

- Independent scripts and notebooks.
- Unstructured monolithic application.
- Microservices architecture.
- Distributed analytical processing.

## Consequences

Positive:

- Simplified local deployment.
- Reduced operational complexity.
- Easier integration testing.
- Explicit responsibility boundaries.
- Lower infrastructure requirements.

Negative:

- Modules share a common backend environment.
- Architectural boundaries require active enforcement.
- Independent service scaling is not initially supported.

## Reconsideration triggers

Reconsider this decision if measured workloads,
deployment requirements or independent scaling needs
justify additional architectural complexity.

## References

- architecture.md
- functional-decomposition.md
- NFR-MNT-001
- NFR-PRF-001
- C-001
- C-002
