
# ADR-0004: Separate Model Training from Predictive Inference

## Status

Accepted

## Context

Statistical model training and predictive inference
have distinct computational and scientific
responsibilities.

Retraining models implicitly during prediction
requests would increase execution costs and reduce
traceability and reproducibility.

## Decision

Separate model training from predictive inference.

Training operations must produce identifiable fitted
model artifacts containing the information required
for compatible prediction.

Inference operations must consume an existing fitted
model artifact and an admissible feature representation.

Prediction requests must not implicitly retrain models.

Preserve fitted preprocessing parameters and feature
schema definitions alongside model parameters.

Use explicit scientific contracts for interchangeable
model implementations where justified.

## Alternatives considered

- Train a model for every prediction request.
- Maintain only an unversioned in-memory model.
- Combine training, inference and presentation into
  a single application component.

## Consequences

Positive:

- Reusable fitted models.
- Lower inference execution costs.
- Improved prediction traceability.
- Independent testing of training and inference.
- Reproducible model comparisons.

Negative:

- Artifact persistence and compatibility management
  are required.
- Explicit model selection and retraining policies
  must be established.
- Obsolete models must remain distinguishable from
  current supported models.

## Verification

Verify that inference does not invoke training.

Verify feature schema and artifact compatibility
before prediction.

Verify reproducibility using persisted model artifacts
and documented input configurations.

## References

- mathematical-framework.md
- domain-model.md
- architecture.md
- FR-MOD-008
- FR-MOD-009
- FR-PRD-005
- DI-017
- DI-018
