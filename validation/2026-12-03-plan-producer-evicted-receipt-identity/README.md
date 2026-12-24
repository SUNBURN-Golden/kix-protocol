# Recovery after reuse of an evicted receipt's identifier

The task input was the supervisor's specification for node `plan-producer-evicted-receipt-identity` from KIX planner run `1796295868`. The node has no issue or `docs/tasks/` document. Branch `agent/kix-plan-producer-evicted-receipt-identity` and cached `origin/main` both started at `6dbb508665621f9f2af48dbdccf65ddf16478c28`. [Companion vector](../../sdk/conformance/vectors/commerce-recovery-evicted-receipt-identity.vectors.json) · [Published decision](../../docs/decisions/COMMERCE_RESALE_READ_TRANSPORT.md)

## Coverage

| Requirement | Existing coverage | Evidence from this node |
| --- | --- | --- |
| Eviction at the published receipt limit | Sufficient. `RecoveryRetentionBoundaryTests.test_published_recovery_retention_boundary` recovers receipt 1 at position 128 and checks bare `UNKNOWN` from both identifiers at position 129. | Both new histories reuse its numbered-write fixture and 128-receipt limit. The existing checkpoints still run. |
| Accept write 130 and recover its full receipt through the fresh selector | Partial. `RecoverySingleIdConflictTests.test_published_recovery_single_id_conflict` exercises identifier reuse on a refused write. | The new test covers both reuse directions on accepted writes. It checks a non-duplicate `set_clock` and a single resale append with key `key-clock-130` in each history. It compares each recovered receipt to the canonical bytes of that history's first reply. |
| Both identifiers from write 1 stay fenced at the same cut | Uncovered for reuse after eviction on an accepted write. | All four lookups return bare `{"status":"UNKNOWN","retry_granted":false}` at the cut that recovers receipt 130. |
| Reads preserve all five journals | Partial. Neighboring tests snapshot other recovery histories. | Both cut requests and all six lookups match the pinned OpenAPI schemas, preserve the five full state and journal snapshots, and report `read_only`. |
| Wrong assignment fails | Uncovered for an evicted identifier after a later acceptance. | The replay gives each reused selector a detached, schema-valid `ACCEPTED` reply with the real receipt 130, case-local cut and the reused request's digest. The same lookup assertion rejects it as `expected bare UNKNOWN` in both histories. |
| Existing binding and grant | Sufficient for the published dispositions. SDK `published read binding lookup` and `Commerce grant lookup` exercise the binding index, the seven `NOT_BOUND` product reads and `HOLD_SEMANTIC` outside the grant. | The new SDK test checks the companion's four-field binding, pins, request and response schema pointers, retention reference, exact cases, and exclusion from both published vector lists. |

## Case results

| History | Write 130 operation ID | Write 130 trace ID | Fresh selector at `cut130` | Both write 1 identifiers at `cut130` |
| --- | --- | --- | --- | --- |
| `reuse-operation-id` | `op-clock-1` | `trace-clock-130` | `trace_id` recovers the complete `r130` receipt | Bare `UNKNOWN` |
| `reuse-trace-id` | `op-clock-130` | `trace-clock-1` | `operation_id` recovers the complete `r130` receipt | Bare `UNKNOWN` |

Each fresh selector issued a `CUT_AVAILABLE` reply at resale journal position and logical time 130. The complete `accepted_through` was passed verbatim to each lookup in its history. The accepted lookup echoed the cut. Every genuine read and each detached control carried `retry_granted: false`.

The replay surfaced no contract violations or contract-undefined behavior. Evidence covers in-process fixtures under `local fixture resale reads only`. Production retention, legal, privacy, accounting, provider facts and economic finality remain `UNDETERMINED`. External Commerce acceptance remains `UNVERIFIED`. Cross-process recovery and production runtime are outside the evidence.

## Local verification

Commands ran from the repository root unless stated otherwise. The local tool versions were Python 3.13.5 and 3.12.15, Node 24.22.1, npm 11.21.1 and Cargo 1.98.1.

| Command | Result |
| --- | --- |
| `python3 -B -m unittest -v integration_gate.test_offline_limits.RecoveryEvictedReceiptIdentityTests integration_gate.test_offline_limits.RecoveryRetentionBoundaryTests integration_gate.test_offline_limits.RecoverySingleIdConflictTests` | All 3 passed, including both wrong-assignment controls. |
| `node --test --test-name-pattern='published recovery evicted receipt identity' sdk/conformance/conformance.test.mjs` | One test passed. |
| `python3 -B -m unittest integration_gate.test_offline_limits` | All 50 tests passed. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | All 50 tests passed on the Python CI version. |
| `npm --prefix sdk run conformance` | All 48 tests passed, including the existing binding lookup and Commerce grant checks. |
| `npm --prefix sdk run verify-compat` | Passed for `read-model-reference-1`. |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | Passed at SHA-256 `a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe`. |
| `python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission` | Exit 130. The full discovery run reached local loopback tests and was interrupted. Five ignored `.pyc` files generated in the frozen reference directory were removed. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission -p test_commerce_bound_resale_vectors.py -q` | All 12 socket-free bound-resale tests passed. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B -m unittest readiness.test_faults` | All 98 tests passed. |
| `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/check_openapi_contract.py`, `scripts/check_integration_gate_openapi.py`, `scripts/check_sdk_client.py`, and `scripts/check_docs_index.py`, each plain and with `--self-test` | All 8 invocations passed. The catalogue has 94 commands. The docs index scanned 536 files, with 501 indexed and 35 allowlisted. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B -` harness for the `Stdlib offline document checks` block of `.github/workflows/protocol.yml`, omitting `check_loopback_host.py` and adding the six OpenAPI and SDK checker invocations | Interrupted with exit 130 while output was buffered. An unbuffered `python3.12 -Bu -` rerun passed 71 of 73 invocations. The source-map and contract-error-code self-tests exceeded its 20-second per-command limit. |
| `PYTHONDONTWRITEBYTECODE=1 timeout 35s python3 -Bu -c '…' --self-test` with `runpy` and a six-second diagnostic traceback for `scripts/check_read_model_source_map.py` and `scripts/check_contract_error_codes.py` | The source-map self-test passed. The contract-error-code self-test advanced through its controls and reached the 35-second limit, exiting 124. |
| `PYTHONDONTWRITEBYTECODE=1 python3 -Bu scripts/check_contract_error_codes.py --self-test` | Passed without the shorter wrapper limit. All 73 checker invocations passed across the batch and the two targeted reruns. |
| `python3.12 -B scripts/verify_commerce.py --report <temporary>/commerce.json` and `python3.12 -B scripts/verify_canonical.py --report <temporary>/canonical.json` | Both returned `PASS`. The temporary reports were removed. |
| `python3 -B scripts/verify_runtime_architecture.py` and `python3 -B scripts/test_runtime_architecture.py` | The architecture and dependency gate passed. All 7 architecture tests passed. |
| `cargo fmt --all -- --check` in `runtime/` | Passed. |
| `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, and `cargo tree --offline --locked -p kix-kernel --edges normal` in `runtime/` | Each exited 101 before compilation. The offline index lacks `duckdb`, required by workspace member `kix-analytics-audit`. |
| `cargo generate-lockfile --offline` and `cargo fmt --all -- --check` in the temporary workspace | Both passed. Both lock records matched `runtime/Cargo.lock`. |
| `cargo test --offline --locked -p kix-kernel --quiet` in the temporary workspace | All 139 tests passed, including the locked-source hash test. |
| `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings` and `cargo tree --offline --locked -p kix-kernel --edges normal` in the temporary workspace | Both passed. The sole normal dependency was `kix-types`. |
| `git rev-parse`, `git hash-object` before and `git hash-object --no-filters` after, and `python3 -B` using `git ls-tree` and `git show` for byte checks | The local base and branch HEAD matched. Both locked blobs matched their pins before and after work. At handoff all 108 frozen files and 13 published artifacts and referenced inputs matched `HEAD` byte for byte. |
| `git diff --check HEAD`, `git diff --exit-code HEAD -- .aiops docs/tasks .github/workflows reference/v0.3-rc1 runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/quarantine_capacity.rs`, and `git status --short --branch --untracked-files=all` | Both diff checks passed. Status listed the six paths below. |

| Protected path | Verified Git object |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` |

## Changed files

- `sdk/conformance/vectors/commerce-recovery-evicted-receipt-identity.vectors.json`
- `integration_gate/test_offline_limits.py`
- `sdk/conformance/conformance.test.mjs`
- `docs/status/COMMERCE_RESALE_READ_TRANSPORT.md`
- `docs/README.md`
- `validation/2026-12-03-plan-producer-evicted-receipt-identity/README.md`

## Handoff

The supervisor's network restriction limited base verification to the cached `origin/main`. For the kernel checks, a disposable workspace under the ignored `.local/verification/` directory used 19 byte-verified copies of the tracked `kix-kernel` and `kix-types` files. The workspace was removed after verification. Full Rust workspace verification still requires the locked dependency cache. Full HTTP, loopback preflight, Sui, Move, ZK and storage CI jobs remain unverified in this worktree.

The builder delivery is an uncommitted worktree. Implementation and final task commit SHAs are pending. Non-author A2 review and both exact-head workflows, KTX kernel verification and KIX protocol verification, await supervisor delivery. Run IDs, statuses and conclusions are pending. Merge and post-merge evidence apply after an authorized merge.
