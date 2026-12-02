# Recovery after a single-identifier conflict

Task `plan-producer-recovery-single-id-conflict` uses the supervisor-supplied node specification from planner run `1796214621`. The node has no issue or repository task document. The task branch `agent/kix-plan-producer-recovery-single-id-conflict` and cached `origin/main` started at `05cef7c2e157c9bc00d1e96ae9549581dea0edb5`.

Two fresh socket-free gates each accept the pinned `resale_set_clock` fixture and refuse a second body with the same FSM idempotency key. Each refusal is HTTP 422 `IDEMPOTENCY_CONFLICT` and leaves the first entry as the only resale journal entry. One case reuses the operation ID and one reuses the trace ID. The reused identifier and the fresh identifier on the refused write both return bare `UNKNOWN` for cut requests and receipt lookups. The untouched original identifier issues a cut after the refusal and recovers the complete first receipt through that cut. All twelve reads preserve fixture states and journals and grant zero retry authority. [Companion vector](../../sdk/conformance/vectors/commerce-recovery-single-id-conflict.vectors.json) · [Published decision](../../docs/decisions/COMMERCE_RESALE_READ_TRANSPORT.md)

## Coverage

| Requirement | Existing coverage | Evidence in this task |
| --- | --- | --- |
| Exactly one recovery selector | Sufficient. `RecoveryRequestShapeTests.test_published_recovery_request_shapes` covers identity and watermark field combinations. | Every replay request carries the fixture actor and typed subject, one selector and one of `request_cut` or `through`. |
| Conflict fencing and retained receipt | Partial. `ResaleReadTransportTests.test_queued_conflict_that_times_out_fences_recovery_identities` exercises a deadline with both original identifiers reused. The single-identifier cases were uncovered. | `RecoverySingleIdConflictTests.test_published_recovery_single_id_conflict` checks both single-identifier refusals, the bare `UNKNOWN` replies, and the cut and full receipt for the untouched identifier. |
| No journal appends | Partial. The queued deadline regression preserves fixture state and journals when both identifiers are reused. | The socket-free replay verifies the unchanged snapshot after each refusal and after each of the twelve reads, plus the `read_only` observation for every read. |
| Binding, grant and dispositions | Sufficient for the published routes. SDK `published read binding lookup` covers the four-field binding, `HOLD_SEMANTIC` and the seven `NOT_BOUND` reads. | SDK `published recovery single-id conflict companion binding` verifies the companion's binding, schema pointers, pinned fixture, pairings and outcome matrix. The manifest and profile exclude the companion from their vector lists. |

The replay matched the published decision and surfaced no undefined behavior. It covers process-local fixture recovery under the `local fixture resale reads only` grant. Durable and cross-process recovery, caller authorization beyond fixture actor labels, production behavior and Commerce rollout are outside this evidence. Legal, privacy, accounting, provider facts and economic finality remain `UNDETERMINED`.

## Local verification

Commands ran from the repository root unless a Cargo workspace is named. Tool versions were Python 3.12.15, Node 24.22.1, npm 11.21.1 and Rust/Cargo 1.98.1.

| Command | Result |
| --- | --- |
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.RecoverySingleIdConflictTests` | Passed, one test with both conflict cases. |
| `node --test --test-name-pattern='published recovery single-id conflict' sdk/conformance/conformance.test.mjs` | Passed, one test. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 39 passed. |
| `npm --prefix sdk run conformance` | 43 passed. |
| `npm --prefix sdk run verify-compat` | Passed for `read-model-reference-1`. |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | Passed at manifest SHA-256 `a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe`. |
| `python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission -p test_commerce_bound_resale_vectors.py -q` | 12 passed. |
| `python3.12 -B scripts/check_openapi_contract.py`, plain and with `--self-test` | Both passed. The contract pins 94 commands. |
| `python3.12 -B scripts/check_integration_gate_openapi.py`, plain and with `--self-test` | Both passed. |
| `python3.12 -B scripts/check_sdk_client.py`, plain and with `--self-test` | Both passed. |
| `python3.12 -B scripts/check_docs_index.py`, plain and with `--self-test` | Both passed. The index scanned 523 files, with 488 indexed and 35 allowlisted. |
| `python3.12 -B scripts/check_ci_test_discovery.py`, plain and with `--self-test` | Both passed. The workflow reaches the offline gate suite. |
| `python3.12 -B scripts/check_read_model_source_map.py`, plain and with `--self-test` | Both passed. |
| `python3.12 -B scripts/verify_runtime_architecture.py` | Architecture and dependency boundary passed. |
| `python3.12 -B scripts/test_runtime_architecture.py` | 7 passed. |
| `cargo fmt --all -- --check` in `runtime/` | Passed. |
| `cargo test --offline --locked -p kix-kernel` in `runtime/` | Exit 101 before build. The offline index lacks `duckdb`, a dependency of workspace member `kix-analytics-audit`. |
| `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings` in `runtime/` | Exit 101 with the same dependency resolution error. |
| `cargo tree --offline --locked -p kix-kernel --edges normal` in `runtime/` | Exit 101 with the same dependency resolution error. |
| `python3.12 -B scripts/check_cargo_offline_cache.py` with JSON output summarized in Python | The first summarizer exited 1 with a quoting error. The corrected run found 16 of 378 registry archives present. The `duckdb` 1.20000.1 archive was missing. |
| `cargo generate-lockfile --offline` in the temporary kernel workspace | Passed. The two package records matched `runtime/Cargo.lock`. |
| `cargo fmt --all -- --check` in the temporary kernel workspace | Passed. |
| `cargo test --offline --locked -p kix-kernel` in the temporary kernel workspace | 139 passed, including the locked-source hash test. |
| `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings` in the temporary kernel workspace | Passed. |
| `cargo tree --offline --locked -p kix-kernel --edges normal` in the temporary kernel workspace | Passed. The sole normal dependency was `kix-types`. |
| `git rev-parse HEAD refs/remotes/origin/main HEAD:reference/v0.3-rc1 refs/remotes/origin/main:reference/v0.3-rc1` | Each pair matched. |
| `git hash-object` before and `git hash-object --no-filters` after on both locked kernel files | Both matched their pins in each check. |
| `sha256sum sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json` and a `python3.12 -B` byte comparison using `git ls-tree -rz` and `git show HEAD:<path>` | Both checks passed before and after implementation. All 108 frozen reference files and 13 published artifacts and inputs matched their base bytes. |
| `git diff --check HEAD` and a scoped `git diff --no-ext-diff --exit-code HEAD` over the protected paths | Both passed. |

## Changed paths

- `sdk/conformance/vectors/commerce-recovery-single-id-conflict.vectors.json`
- `integration_gate/test_offline_limits.py`
- `sdk/conformance/conformance.test.mjs`
- `docs/status/COMMERCE_RESALE_READ_TRANSPORT.md`
- `docs/README.md`
- `validation/2026-12-02-plan-producer-recovery-single-id-conflict/README.md`

## Handoff

The supervisor's network restriction limited the base check to cached `origin/main` and local verification to socket-free checks. For the offline Cargo fallback, a Python harness copied the kernel and its only dependency, `kix-types`, into a temporary workspace under the worktree's ignored `.local/verification/`. It checked the copies byte for byte and removed the temporary workspace when complete. Full-workspace Cargo build verification remains pending a host with the locked dependencies.

| Protected path | Verified Git object |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` |

The builder delivery is an uncommitted worktree. Implementation and final task commit SHAs, non-author A2 review, and exact-head KTX kernel and KIX protocol CI run IDs and results are pending supervisor delivery. Merge SHA and post-merge verification apply after an authorized merge.
