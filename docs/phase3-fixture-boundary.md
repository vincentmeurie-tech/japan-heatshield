# Phase 3: Verify the fixture boundary before persistence

A fingerprint written beside a record is not proof that the bytes
interpreted by a program match that fingerprint. P3.1a deliberately
checked only the shape and consistency of source references. P3.1b
closes this gap for synthetic fixture files, without acquiring or
modifying institutional resources.

The caller supplies three distinct resource identities, selected version
identifiers and expected SHA-256 digests, independently of the files.
The adapter reads each byte sequence once, verifies all three digests,
then interprets those same bytes. This detects a file changed relative
to the expected digest; it does not authenticate the provenance of the
expected digest or prove the institutional origin of any file.

## Synthetic input contract (version 1)

These JSON documents are fixtures, not the FDMA or JMA native formats.
UTF-8, unique JSON members, the exact schema identifier and exact field
sets are required. The envelope contains only `schema` and `records`;
the schema is `heatshield.fixture.<kind>.v1`, where kind is calendar,
targets or weather. Each record contains canonical `prefecture_code`
and `period_start` (YYYY-MM-DD). Calendar keys are unique. Targets add
`count`, a non-negative integer or null. A missing target record is
still distinct from a null count.

Weather records add `expected_stations`, `aggregation` (the literal
`joint_station_arithmetic_mean`), `units` (temperature degC, relative
humidity percent), `primary_quality_codes` (8) and
`sensitivity_quality_codes` (5, 8), as ordered string arrays. The fields
`primary` and `sensitivity` each contain `joint_count`,
`temperature_min_c`, `temperature_mean_c`, `temperature_max_c` and
`relative_humidity_pct`. A zero joint count requires four null means.
A positive joint count requires four finite numerical means, with
minimum temperature no greater than mean temperature, no greater than
maximum temperature, and relative humidity in [0, 100]. Because the
quality policies are nested over a common station domain, equal joint
counts require equal vectors.

The fields `available_at` and `availability_evidence` must both be null
or both present. A present timestamp must have a UTC offset and must not
precede the exclusive end of the JST day. Evidence is a non-empty
string, supplied by the fixture author. This validates coherence, not
the evidence itself. The adapter does not infer a publication time
from filesystem metadata or a download timestamp.

The output includes the three verified resource references, even if a
source contains no rows; the P3.1a support panel; and the policy-specific
weather details ordered by key. JSON Pointer record references
(`/records/0`, for example) refer to the verified source bytes, not
the sorted panel. The units, aggregation and code sets are fixed by
the fixture schema rather than configurable properties of each result.
Original station-level quality codes and identities are not reconstructed
from the declared aggregate policies.

## Boundary and verification

| Rule | Related contract or evidence | Check |
| --- | --- | --- |
| Verify actual input bytes before interpretation | ADR-0005, DC-001 (partial) | Mutation of each selected resource |
| Reject ambiguous JSON and duplicate domain keys | DC-002, DC-003, DI-003 | Strict schema, duplicate keys and canonical dates |
| Preserve nulls and joint support | DC-003, DC-005, JMA quality policy | Independent joint vectors, invalid counts and means |
| Do not infer publication time | ADR-0006, DC-005 | Paired metadata, offset and JST end of period |
| Preserve source and record identity | DC-001, ADR-0005 | Resource identifiers and JSON Pointer references |

The infrastructure adapter uses the domain and scientific core; neither
depends on the adapter. The file format is small-fixture JSON, not a
storage technology decision. Reading three files into memory is adequate
here and is not a streaming implementation for national resources.
No dependencies are added. Unit and integration tests use only generated
synthetic inputs. This increment does not establish a national
reproduction or a DC-009 analytical dataset.

P3.1 is split once more: persistence and reopening through an
application-owned retrieval port are P3.1c. That increment must retain
the verified source references, weather values, validation report and a
versioned manifest. It will need to detect altered persisted bytes and
reject incompatible schema versions. Real FDMA/JMA parsing remains P3.2.
Editorial status: candidate, deferred until the local vertical slice is
complete and national reproduction can be measured.
