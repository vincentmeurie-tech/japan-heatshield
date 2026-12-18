
# ADR-0006: Enforce Point-in-Time Information Integrity

## Status

Accepted

## Context

Japan HeatShield investigates predictive performance
using historical meteorological, demographic and
emergency transport data.

Information may become available after its reference
or observation period.

Historical datasets may also contain revisions
unavailable at an earlier forecast issuance time.

Ignoring these distinctions would introduce temporal
data leakage and potentially invalidate operational
forecast evaluations.

## Decision

Represent information availability explicitly.

Distinguish:

- Observation and target periods.
- Statistical reference dates.
- Information availability timestamps.
- System acquisition timestamps.
- Forecast issuance timestamps.
- Result generation timestamps.

Operational prediction inputs must satisfy the
documented information cutoff.

Historical forecast simulations must reconstruct
admissible information at each simulated issuance.

Unknown availability must be handled through
documented evidence-based policies.

Future observed meteorological conditions must
not substitute for meteorological forecasts in
operational forecast evaluation.

Distinguish retrospective estimation, operational
forecasting and hypothetical scenario analysis.

## Alternatives considered

- Join datasets using observation dates only.
- Use the latest available dataset revisions for
  every historical prediction.
- Treat retrospective predictive performance as
  operational forecast performance.

## Consequences

Positive:

- Reduced temporal leakage risk.
- More defensible forecasting claims.
- Explicit handling of reporting delays.
- Reproducible historical information contexts.
- Transparent scientific limitations.

Negative:

- Additional metadata requirements.
- More complex temporal integration.
- Potential reduction in eligible training and
  evaluation observations.
- Some forecast horizons may remain unsupported.

## Verification

Test temporal joins, availability restrictions
and historical revision handling.

Verify that operational prediction features do
not depend on unavailable information.

If the required historical information cannot
be reconstructed, restrict the corresponding
scientific claims.

## References

- mathematical-framework.md
- data-contracts.md
- validation-strategy.md
- FR-DPR-009
- FR-PRD-006
- FR-EVL-002
- BR-008
- BR-010
- DI-008
- DI-013
