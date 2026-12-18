
# ADR-0003: Adopt Local Analytical Storage

## Status

Accepted for the initial architecture.

Physical implementation remains subject to data
investigation and benchmarking.

## Context

Japan HeatShield must support reproducible acquisition,
normalisation and analytical processing of publicly
accessible Japanese datasets.

The initial development environment has approximately
16 GB of RAM and consumer-grade CPU resources.

No mandatory database server, distributed processing
platform or paid cloud infrastructure is required.

## Decision

Adopt a local analytical storage architecture with
distinct logical layers:

1. Raw resources.
2. Normalised datasets.
3. Analytical datasets.
4. Scientific artifacts.

Preserve original institutional resources as files.

Use Parquet as the preferred candidate format for
normalised and analytical datasets.

Use DuckDB as the preferred candidate local analytical
query engine.

Use structured JSON manifests for relevant metadata
and provenance.

Keep acquired datasets and generated scientific artifacts
outside Git by default.

## Alternatives considered

- CSV-only analytical storage.
- SQLite.
- PostgreSQL.
- Distributed data lake infrastructure.
- Managed cloud data warehouse.

## Consequences

Positive:

- No mandatory external database service.
- Efficient analytical querying and columnar storage.
- Straightforward local deployment.
- Clear separation between source and derived data.
- Compatibility with reproducible batch processing.

Negative:

- Local disk capacity limits.
- Explicit management of file versions and metadata.
- Concurrent writes require an appropriate access policy.
- Distributed workloads are not supported initially.

## Verification

Assess actual source formats, storage volumes,
memory consumption, query performance and library
compatibility before finalising physical schemas.

## Reconsideration triggers

Reconsider the storage implementation if measured
data volumes, concurrency or performance requirements
exceed the capabilities of the initial solution.

## References

- architecture.md
- data-contracts.md
- FR-DPR-008
- NFR-PRF-001
- NFR-PRF-002
- C-001
