# Recovery after a duplicate changes one identifier

Task `plan-producer-duplicate-recovery-ids` uses the supervisor-supplied node specification and design from planner run `1796335236`. The node has no issue or repository task document. The task branch `agent/kix-plan-producer-duplicate-recovery-ids` and cached `origin/main` both started at `59c23dab9f660653a7ad9ad0a962bddb70bd1e14`.

Two fresh socket-free gates each accept the pinned `resale_set_clock` fixture. Each replays the same actor, action, body and FSM idempotency key with one identifier changed. Both replays return HTTP 200 with `duplicate: true` and `applied: null`, and each gate keeps one resale journal entry. The original operation ID yields a covering cut after each replay.

| Changed identifier | Original operation ID | Original trace ID | Fresh identifier |
| --- | --- | --- | --- |
| Trace ID | `ACCEPTED` | `ACCEPTED` | `UNKNOWN` |
| Operation ID | `ACCEPTED` | `UNKNOWN` | `UNKNOWN` |

The three `ACCEPTED` replies echo the complete same-gate cut and match every canonical byte of their first receipt. Each of the three `UNKNOWN` replies is exactly `{"status":"UNKNOWN","retry_granted":false}`. The two captures and six lookups leave fixture state and journals intact and grant zero retry authority. [Companion vector](../../sdk/conformance/vectors/commerce-recovery-duplicate-ids.vectors.json) · [Published decision](../../docs/decisions/COMMERCE_RESALE_READ_TRANSPORT.md)

## Coverage

| Requirement | Existing coverage | Evidence in this task |
| --- | --- | --- |
| Four-field route binding and recovery request shape | Sufficient. SDK `published read binding lookup` and `RecoveryRequestShapeTests.test_published_recovery_request_shapes` cover the binding tuple and request fields. | Both new tests resolve the one binding and its request and HTTP 200 response schemas. The SDK checks both release digests, the fixture pointer, the grant and the companion's absence from the manifest and profile vector lists. |
| Duplicate receipt recovery | Partial. `ResaleReadTransportTests.test_lost_reply_recovery_never_replays_or_exposes_mismatches` changes both IDs. `RecoverySingleIdConflictTests.test_published_recovery_single_id_conflict` changes the body and gets a refusal. The six lookups after successful single-ID replays were uncovered. | `RecoveryDuplicateIdsTests.test_published_recovery_duplicate_ids` verifies both duplicate writes and all six selector outcomes. SDK `published recovery duplicate ids companion binding` independently asserts the scripted cases and their expected outcomes. |
| Covering cut, zero appends and zero retry authority | Partial for this matrix. The lost-reply and single-identifier conflict tests cover these properties with different intervening writes. | The socket-free replay captures a cut at resale position 1 and logical time 1 on each gate. It checks both schemas, the `read_only` observation and the full fixture snapshots for all eight reads. |

The replay matched the published decision and surfaced no contract violation or undefined behavior. The evidence covers process-local fixture recovery under the `local fixture resale reads only` grant. Durable and cross-process recovery, authorization beyond fixture actor labels, write qualification, production behavior and Commerce rollout are outside this evidence. Legal, privacy, accounting, provider facts and economic finality remain `UNDETERMINED`.

## Local verification

Commands ran from the repository root unless a Cargo workspace is named. Tool versions were Python 3.12.15, Node 24.22.1, npm 11.21.1 and Cargo 1.98.1.

| Command | Result |
| --- | --- |
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.RecoveryDuplicateIdsTests` | Passed, one test exercising both cases. |
| `node --test --test-name-pattern='published recovery duplicate ids companion binding' sdk/conformance/conformance.test.mjs` | Passed, one test. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 51 passed. |
| `npm --prefix sdk run conformance` | 48 passed. |
| `npm --prefix sdk run verify-compat` | Passed for `read-model-reference-1`. |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | Passed for the published resale transport manifest. |
| `python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission -p test_commerce_bound_resale_vectors.py -q` | 12 passed. |
| `python3.12 -B -m unittest readiness.test_faults` | 98 passed. |
| `python3.12 -B scripts/check_openapi_contract.py`, plain and with `--self-test` | Both passed. The contract pins 94 commands. |
| `python3.12 -B scripts/check_integration_gate_openapi.py`, plain and with `--self-test` | Both passed. |
| `python3.12 -B scripts/check_sdk_client.py`, plain and with `--self-test` | Both passed. |
| `python3.12 -B scripts/check_docs_index.py`, plain and with `--self-test` | Both passed. The index scanned 537 files, with 502 indexed and 35 allowlisted. |
| `python3.12 -B scripts/check_ci_test_discovery.py`, plain and with `--self-test` | Both passed. The workflow reaches the socket-free gate suite. |
| `python3.12 -B scripts/check_read_model_source_map.py`, plain and with `--self-test` | Both passed. |
| `python3.12 -B scripts/check_integration_gate_contract_evidence_map.py`, plain and with `--self-test` | Both passed. |
| `python3.12 -B scripts/check_sdk_compat_manifest_evidence_map.py`, plain and with `--self-test` | Both passed. |
| `python3.12 -B scripts/check_producer_qualification_tuple.py`, plain and with `--self-test` | Both passed. |
| `python3.12 -B validation/2026-11-10-plan-commerce-consumer-binding-index/check_consumer_binding_index.py`, plain and with `--self-test` | Both passed. |
| `python3.12 -B scripts/verify_runtime_architecture.py` | Architecture and dependency boundary passed. |
| `python3.12 -B scripts/test_runtime_architecture.py` | 7 passed. |
| `cargo fmt --all -- --check` in `runtime/` | Passed. |
| `cargo test --offline --locked -p kix-kernel` in `runtime/` | Exit 101 before compilation. The offline index lacks `duckdb`, a dependency of workspace member `kix-analytics-audit`. |
| `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings` in `runtime/` | Blocked by the same offline dependency resolution error. |
| `cargo tree --offline --locked -p kix-kernel --edges normal` in `runtime/` | Exit 101 with the same dependency resolution error. |
| `cargo generate-lockfile --offline` in the temporary kernel workspace | Passed. Both package records matched `runtime/Cargo.lock`. |
| `cargo test --offline --locked -p kix-kernel --quiet` in the temporary kernel workspace | 139 passed, including the locked-source hash test. |
| `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings` in the temporary kernel workspace | Passed. |
| `cargo fmt --all -- --check` in the temporary kernel workspace | Passed. |
| `cargo tree --offline --locked -p kix-kernel --edges normal` in the temporary kernel workspace | Passed. The sole normal dependency was `kix-types`. |
| `git rev-parse HEAD refs/remotes/origin/main`, `git rev-parse HEAD:reference/v0.3-rc1`, and a `python3.12 -B` byte comparison using `git ls-tree -rz`, `git show` and `git hash-object --no-filters` | Before and after implementation, both locked blobs, 108 frozen reference files and 13 published inputs and artifacts matched the cached base. |
| `git diff --check HEAD`, scoped `git diff --no-ext-diff --exit-code HEAD` over the protected paths, and `git status --short --branch --untracked-files=all` | The diff checks passed and status showed the six task paths. |

## Protected inputs

| Protected path or pin | Verified identifier |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | Git tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` |
| Published resale transport manifest | SHA-256 `a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe` |
| Published resale transport profile | SHA-256 `cef261993fa1371a74d12afb9266bc179839f9cb0eb3201b86a3846f0ceb1517` |

## Changed paths

- `sdk/conformance/vectors/commerce-recovery-duplicate-ids.vectors.json`
- `integration_gate/test_offline_limits.py`
- `sdk/conformance/conformance.test.mjs`
- `docs/status/COMMERCE_RESALE_READ_TRANSPORT.md`
- `docs/README.md`
- `validation/2026-12-04-plan-producer-duplicate-recovery-ids/README.md`

## Handoff

The supervisor prohibited network actions, so the base check used cached `origin/main` and gate verification used socket-free tests. The planner log was absent at the supplied path. The supplied node and design served as the task input.

A Python harness copied the untouched kernel and `kix-types` source into a temporary workspace under ignored `.local/verification/`, checked the copies byte for byte, and removed the workspace after testing. Full-workspace Cargo build verification remains pending a host with the locked dependencies.

The builder delivery is an uncommitted worktree. Implementation and final task commit SHAs, non-author A2 review, and exact-head KTX kernel and KIX protocol CI run IDs, statuses and conclusions are pending supervisor delivery. Merge SHA, lock checks at merge and post-merge CI apply after an authorized merge.
