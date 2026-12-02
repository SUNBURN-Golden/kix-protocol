# Published recovery identity limit

Task `plan-plan-producer-recovery-identity-limit` uses the supervisor-supplied node from planner run `1796140505`. The node has no issue or repository task document. The branch `agent/kix-plan-plan-producer-recovery-identity-limit` and cached `origin/main` both started at `e137680373d61e01567ea71e6af74eb3a474b06a`.

One fresh socket-free gate accepts 1,025 `resale_set_clock` writes with distinct operation IDs, trace IDs and idempotency keys. Its resale journal contains all 1,025 writes in order. Each write produces a non-duplicate `set_clock` receipt. The current `list_open_listings` cut covers journal position and logical time 1,025. Both recovery selectors for write 1,024 return the exact first receipt. Both selectors for write 1,025 return HTTP 200 with exactly `{"status":"UNKNOWN","retry_granted":false}`. All five reads preserve the fixture states and journals. [Consumer vector](../../sdk/conformance/vectors/commerce-recovery-identity-limit.vectors.json) · [Published decision](../../docs/decisions/COMMERCE_RESALE_READ_TRANSPORT.md) · [Binding index](../../docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json)

## Coverage

| Requirement | Existing coverage | Added evidence |
| --- | --- | --- |
| Identity index saturation | Partial. `ResaleReadTransportTests.test_recovery_eviction_and_capacity_fail_closed` patches the limits to four identities and one receipt. `RecoveryRetentionBoundaryTests.test_published_recovery_retention_boundary` exercises the published 128-receipt window. | `RecoveryIdentityLimitTests.test_published_recovery_identity_limit` fills the real 2,048-entry index. It compares both selectors for the last indexed write and the first unindexed write against the same current cut. |
| First receipt and bare `UNKNOWN` | Sufficient for the wire shapes. `RecoveryRequestShapeTests.test_published_recovery_request_shapes` checks selector requests. `CommerceGateDispatchTests.test_resale_commit_recovery_handoff` checks receipt and response shapes. | The replay checks the two exact receipts returned for write 1,024 and the bare `UNKNOWN` bodies for write 1,025 against the pinned HTTP 200 schema. |
| Read-only behavior | Uncovered at the published identity limit. The preceding retention case checks the read-only behavior at receipt eviction. | The replay checks `journalDecision: read_only` and compares the complete fixture states and journals before and after each read. |
| Binding and grant | Sufficient for the published routes. SDK `published read binding lookup` resolves the four-field key and checks the grant. | SDK `published recovery identity limit companion binding` checks both routes and schema pointers, the replay recipe and lookup cases, and the `local fixture resale reads only` grant. The producer manifest and profile vector lists exclude the companion. |

The replay matches the published decision. It covers process-local fixture behavior. Durable or cross-process recovery, production retention, provider facts and economic finality remain outside this evidence. External Commerce acceptance remains `UNVERIFIED`.

## Local verification

| Command | Result |
| --- | --- |
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.RecoveryIdentityLimitTests` | 1 passed. |
| `node --test --test-name-pattern='published recovery identity limit' sdk/conformance/conformance.test.mjs` | 1 passed. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 37 passed. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits readiness.test_faults` | 135 passed. |
| `npm --prefix sdk run conformance` | 42 passed. |
| `npm --prefix sdk run verify-compat` | Passed for `read-model-reference-1`. |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | Passed at manifest SHA-256 `a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe`. |
| `python3.12 -B scripts/check_openapi_contract.py`, `scripts/check_integration_gate_openapi.py` and `scripts/check_sdk_client.py`, each plain and with `--self-test` | All six passed. The plain checks covered 94 catalogue commands. |
| `python3.12 -B scripts/check_docs_index.py`, `scripts/check_read_model_source_map.py`, `scripts/check_ci_test_discovery.py` and `scripts/check_ci_checker_wiring.py`, each plain and with `--self-test` | All eight passed. The docs index counted 520 scanned, 485 indexed and 35 allowlisted. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission -p test_commerce_bound_resale_vectors.py -q` | 12 passed. |
| `python3.12 -B scripts/verify_commerce.py --report "$kix_identity_reports/commerce.json"` and `python3.12 -B scripts/verify_canonical.py --report "$kix_identity_reports/canonical.json"` | Both passed. Reports went to a temporary directory. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture and dependency check passed. All 7 architecture tests passed. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission -p 'test_commerce_*.py' -q` | Interrupted with exit 130 before a result. The focused bound-resale discovery passed. |
| Python 3.12 commands in the **Stdlib offline document checks** step of [protocol.yml](../../.github/workflows/protocol.yml), with the loopback probe excluded | Initial batch interrupted with exit 130 before a summary. A bounded rerun reached the settlement evidence-map check, then exited 124. The read-model source-map and contract-error-code self-tests exceeded the per-check time limit in that batch. The separately run read-model source-map self-test passed. |
| `git rev-parse HEAD refs/remotes/origin/main HEAD:reference/v0.3-rc1`, `git hash-object --no-filters` on both locked kernel files, and raw comparison with `git ls-tree -rz`, `git cat-file blob` and `git show HEAD:<path>` | Both refs match the base. Both locked blobs match their pins. All 108 frozen reference files and 12 published artifacts and inputs match base bytes. |
| `git diff --check HEAD` and scoped `git diff --no-ext-diff --exit-code HEAD` over `.aiops`, `docs/tasks`, `.github/workflows`, `runtime/crates/kix-kernel`, `reference/v0.3-rc1` and `sdk/compat` | Passed. |

## Delivery scope

The supervisor reserved network access and publication, so the base check used cached `origin/main`. Local CI equivalents cover the touched socket-free gate, SDK, contract and documentation paths. The socket listener suite, hosted jobs and Rust build steps were outside this local verification. The planner log directory was unavailable in the worktree environment, so task input came from the supplied node. The uncommitted worktree awaits supervisor delivery, non-author A2 review and exact-head KTX and KIX CI evidence. Post-merge verification follows an authorized merge.

| Protected path | Verified Git object |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` |
