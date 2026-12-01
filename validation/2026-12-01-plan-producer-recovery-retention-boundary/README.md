# Published recovery receipt retention boundary

Task `plan-producer-recovery-retention-boundary` uses the supervisor-supplied node and design plan from planner run `1796122755`. The task has no issue or repository task document. The branch `agent/kix-plan-producer-recovery-retention-boundary` and cached `origin/main` both resolved to `538aaf4fb52484c41cc92621c9e5bb2d630204a4` at entry. The supervisor supplied the base and reserved remote access and publication.

One fresh in-memory gate accepted 129 distinct `resale_set_clock` writes. At journal position 128, both selectors recovered the complete original receipt 1. At position 129, both selectors returned HTTP 200 with exactly `{"status":"UNKNOWN","retry_granted":false}` for receipt 1. Both selectors for receipts 2 and 129 recovered their complete original replies using the same position-129 cut. Both cuts came from the same process generation and carried the current resale journal position and fixture clock. The two cut requests and eight lookups matched the pinned request and HTTP 200 schemas and preserved the fixture states and journals. [Consumer vector](../../sdk/conformance/vectors/commerce-recovery-retention-boundary.vectors.json) · [Published contract](../../docs/decisions/COMMERCE_RESALE_READ_TRANSPORT.md) · [Binding index](../../docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json)

## Coverage

| Requirement | Existing coverage | Added evidence |
| --- | --- | --- |
| Selector syntax, response envelopes and original receipt | Sufficient. `RecoveryRequestShapeTests.test_published_recovery_request_shapes` and `CommerceGateDispatchTests.test_resale_commit_recovery_handoff` cover the request and response forms, including comparison to the original receipt. | The new replay applies the same schema and receipt checks to both retention checkpoints. |
| Eviction at the published limit | Partial. `ResaleReadTransportTests.test_recovery_eviction_and_capacity_fail_closed` patches the limits to one receipt and four identities. The 128-to-129 transition was uncovered. | The socket-free replay exercises the actual bounds without overrides and checks receipts 2 and 129 as positive controls against the cut used for the evicted receipt. |
| Binding and fixture-only grant | Sufficient. SDK `published read binding lookup` checks the four-field key and grant. The Commerce grant tests cover `HOLD_SEMANTIC` for unsupported surfaces. | The SDK case checks one exact binding, the recipe and case inventory, and exclusion from both published producer vector lists. |
| Read-only behavior at the boundary | Uncovered. Existing recovery fixtures check nonmutation in other scenarios. | Each of the ten routed reads compares the complete fixture states and journals and requires `journalDecision: read_only`. |

The evidence covers `local fixture resale reads only`. Unsupported surfaces retain `HOLD_SEMANTIC`. Production retention periods, privacy, legal and accounting effects, provider facts and economic finality remain `UNDETERMINED`. External Commerce acceptance remains `UNVERIFIED`. The replay revealed no contract violation or contract-undefined behavior.

## Local verification

The SDK and integration gate paths select full verification in both workflows. Checks used Python 3.12.15, Node 24.22.1 and Rust 1.98.1. The Python commands ran with `PYTHONDONTWRITEBYTECODE=1` and `-B`.

| Command | Result |
| --- | --- |
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.RecoveryRetentionBoundaryTests` | 1 passed. |
| `node --test --test-name-pattern='published recovery retention boundary' sdk/conformance/conformance.test.mjs` | 1 passed. |
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.RecoveryRequestShapeTests integration_gate.test_offline_limits.CommerceGateDispatchTests.test_resale_commit_recovery_handoff integration_gate.test_offline_limits.RecoveryRetentionBoundaryTests` | 3 passed. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 35 passed. |
| `python3.12 -B -m unittest readiness.test_faults` | 98 passed. |
| `npm --prefix sdk run conformance` | 41 passed, including the binding and grant checks. |
| `npm --prefix sdk run verify-compat` | Passed for `read-model-reference-1` at manifest SHA-256 `3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8`. |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | Passed at manifest SHA-256 `a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe`. |
| `python3.12 -B scripts/check_openapi_contract.py`, `scripts/check_integration_gate_openapi.py` and `scripts/check_sdk_client.py`, each plain and with `--self-test` | All six passed. The plain checks reported 94 commands. |
| `python3.12 -B scripts/check_docs_index.py`, plain and with `--self-test` | Both passed. The index counted 517 scanned, 482 indexed and 35 allowlisted. |
| Python 3.12 commands in the **Stdlib offline document checks** step of [protocol.yml](../../.github/workflows/protocol.yml) | All 68 invoked checks passed. The plain loopback probe was skipped and its self-test passed. The offline Cargo cache check found 16 of 378 registry archives. |
| `python3.12 -B -m unittest discover -s "reference/$suite" -t "reference/$suite" -q` | Passed for `settlement_f01_f03` (225), `credit_advance_f04` (367), `ai_delegation` (182), `token_reward` (397), `provider_facts` (86), `payment_effects` (28) and `economics` (99). |
| `python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission -q` | Interrupted with exit 130 when discovery reached an embedded loopback gate test. |
| `python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission -p test_commerce_bound_resale_vectors.py -q` | 12 passed in the socket-free resale subset. |
| `python3.12 -B scripts/verify_commerce.py --report "$kix_retention_reports/commerce.json"` and `python3.12 -B scripts/verify_canonical.py --report "$kix_retention_reports/canonical.json"` | Both passed and wrote reports to a temporary directory. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture and dependency check passed. All 7 architecture tests passed. |
| `cargo fmt --all -- --check` from `runtime/` | Passed. |
| `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, `cargo test --offline --locked --workspace`, `cargo clippy --offline --locked --workspace --all-targets -- -D warnings` and `cargo tree --offline --locked -p kix-kernel --edges normal` from `runtime/` | All five exited 101 before compilation. The local registry index lacks `duckdb`, required by `kix-analytics-audit`. |
| Same five Cargo commands in a temporary workspace with six byte-matched crate directories and their original lockfile entries | 139 kernel tests and 332 subset workspace tests passed. Both Clippy commands passed. The kernel's only normal dependency was `kix-types`. The subset excludes `kix-analytics-audit` and `kix-bcs1`. |
| `git rev-parse HEAD refs/remotes/origin/main HEAD:reference/v0.3-rc1`, `git hash-object --no-filters` on both locked files and `sha256sum` on the published manifest, gate OpenAPI and replay vector | Both refs matched the recorded base, both blobs matched their locks and the SHA-256 values matched the published pins. |
| Raw byte comparisons using `git ls-tree -rz`, `git cat-file blob` and `git show HEAD:<path>` | All 108 frozen reference files matched. The published-input comparison initially exited 1 because the check used `.sha256` instead of `.json.sha256` for the manifest sidecar. With the corrected path, all 12 published artifacts and inputs matched the base. |
| `git diff --check HEAD`, scoped `git diff --no-ext-diff --exit-code HEAD`, `git --no-optional-locks status --porcelain=v1 --untracked-files=all --ignored` and a whitespace check of both new files | Protected paths and whitespace passed. The worktree inventory contains the six changed paths below. |

## Deviations

The cached `origin/main` ref supplies the base check under the supervisor's network restriction. Full booking and resale discovery briefly exercised an embedded local loopback gate before interruption. The focused resale suite and `integration_gate.test_offline_limits` supplied the socket-free results. The dedicated HTTP listener suite, loopback preflight, hosted bootstrap, Move, proving, chain and storage-continuity jobs were outside the local verification scope.

## Delivery

Both locked kernel files were verified at entry and after local verification. The frozen reference tree was verified against its base bytes.

| Protected path | Git object |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` |

Changed paths

- `docs/README.md`
- `docs/status/COMMERCE_RESALE_READ_TRANSPORT.md`
- `integration_gate/test_offline_limits.py`
- `sdk/conformance/conformance.test.mjs`
- `sdk/conformance/vectors/commerce-recovery-retention-boundary.vectors.json`
- `validation/2026-12-01-plan-producer-recovery-retention-boundary/README.md`

This is builder evidence for the uncommitted worktree. The implementation and final task commit SHAs, non-author A2 review and exact-head KTX and KIX CI run IDs, statuses and conclusions await supervisor delivery. Post-merge main CI and locked-blob evidence await an authorized merge.
