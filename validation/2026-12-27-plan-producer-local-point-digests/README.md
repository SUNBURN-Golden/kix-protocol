# Local point query digest evidence

The supervisor supplied node `plan-plan-producer-local-point-digests` directly
for integration step 1. No task file or issue exists for this node.
Local `origin/main` and branch HEAD both resolved to
`901f3bbf48fcc22d6a0f23ddc6e8ceb302379428`. The supervisor prohibited fetching,
publication and commits. Implementation and final commit IDs, exact-head KTX
and KIX run IDs and merge evidence are therefore unavailable.

## Coverage and provenance

The [companion](../../sdk/conformance/vectors/local-point-query-digests.vectors.json)
copies the full [invocation requests](../../sdk/conformance/vectors/point-query-invocation.vectors.json)
with `operation_id` mapped to `operationId` and `name` to `action`.

| Machine | Query | Body values |
| --- | --- | --- |
| reservation | get_show | show-a |
| reservation | get_booking | resv-a1 |
| admission | get_admission | right-a2 |
| admission | get_credential | right-a6, version 1, buyer-6 |
| credit | get_credit_advance | adv-1 |
| credit | get_credit_claim | settle-credit |

- **Partial coverage** in [SDK conformance](../../sdk/conformance/conformance.test.mjs)
  included ten invocation positives and four local controls in
  `paired read query digests` for get_listing, get_right, get_presentation
  and get_settlement. The new `local-only point query digests` checks all ten
  unique binding tuples against the published index.
- **Previously uncovered** for these six requests, Node independently checks
  the canonical UTF-8 hex and SHA-256 of the action and body alone. Rotating
  expected digests and changing one hex digit each produce digest assertion
  failures. These controls exercise the verifier. The gate receives no expected digest.
- **Partial gate coverage** in [HTTP tests](../../integration_gate/test_http_gate.py)
  included `test_admission_path_then_all_point_queries` and
  `test_each_query_matches_the_live_view_and_does_not_mutate`.
  [ReadQueryDigestTests.test_local_only_point_query_digests](../../integration_gate/test_offline_limits.py)
  uses the default seeded `build_scenario()` machines, including the synthetic
  ReservationMachine in place of GuardedReservationMachine. It exercises real
  envelope parsing and gate dispatch without sockets. Each 200 response matches
  the source fixture body and watermark. All five journals, canonical states and
  state digests match before and after each read. The second successful show
  fixture (`show-b`) changes only the subject. Node bytes and hashes differ
  and the gate returns a different digest. This control remains test-only.
- **Sufficient existing coverage** from the invocation positives and compatibility
  verifier protects the published pins. The new test also checks that the
  companion stays outside the manifest and profile vector lists.

## Local verification

Commands ran from the repository root with Node 24.24.0 and Python 3.13.5
except for the isolated Cargo runs described below.

| Command | Result |
| --- | --- |
| `node --test --test-name-pattern='local-only point query digests\|paired read query digests\|published point-query invocation' sdk/conformance/conformance.test.mjs` | 4 passed |
| `python3 -B -m unittest integration_gate.test_offline_limits.ReadQueryDigestTests` | 3 passed |
| `npm --prefix sdk run conformance` | 73 passed |
| `npm --prefix sdk run verify-compat` | Passed, manifest `3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8` |
| `python3 -B -m unittest integration_gate.test_offline_limits` | 90 passed |
| `python3 -B scripts/$check.py` and `python3 -B scripts/$check.py --self-test` | Both passed for check_sdk_client, check_openapi_contract, check_integration_gate_openapi, check_read_name_coverage, check_read_model_queries_evidence_map and check_docs_index |
| `python3 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission` | 1,190 passed |
| `python3 -B scripts/verify_runtime_architecture.py` and `python3 -B scripts/test_runtime_architecture.py` | Gate passed, 7 tests passed |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Passed |
| `cargo test --manifest-path runtime/Cargo.toml -p kix-kernel --locked --offline` | Workspace resolution blocked by uncached duckdb |
| `cargo clippy --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --locked --offline -- -D warnings` | Same resolution failure |
| `cargo tree --manifest-path runtime/Cargo.toml -p kix-kernel --edges normal --locked --offline` | Same resolution failure |

The unrelated kix-analytics-audit dependency prevented offline resolution.
A temporary resolver-2 workspace inside this worktree contained unchanged
copies of kix-kernel and kix-types. Its separate lockfile limits this evidence
to the two local crates. The temporary workspace was removed after verification.

| Isolated command | Result |
| --- | --- |
| `cargo generate-lockfile --offline` | Passed |
| `cargo test -p kix-kernel --locked --offline` | 139 passed |
| `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings` | Passed |
| `cargo tree -p kix-kernel --edges normal --locked --offline` | Only kix-types |

Before and after, `git hash-object` returned
`69564b166f0c27f9af5d8422f0a466b18d74c20f` for kernel src/lib.rs and
`b607996c83a119c349f1cc90469ac1ba82764e20` for tests/quarantine_capacity.rs.
The reference/v0.3-rc1 tree remained unchanged.

## Limits

No explicit contract violation surfaced. The observed encoding characterizes
`read-model-reference-1` only. The general algorithm remains `UNDETERMINED`
under [§8](../../docs/contracts/READ_MODEL_QUERIES.md). Candidate ReadObservationV1
fields, including its unbound digest and canonical input, supply no digest evidence.
Grants remain `none`, semantic consumers remain `HOLD_SEMANTIC`, and pending
product reads stay unbound. This evidence establishes no production readiness,
durability, authorization, external payment behavior or chain finality.
