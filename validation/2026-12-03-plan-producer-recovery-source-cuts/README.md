# Recovery source cuts builder validation

## Task and base

- Node `plan-producer-recovery-source-cuts`, audit floor `A2`. The supplied node brief and design are the task document. Planner run `1796263339` is available locally as `/workspace/kix-run/logs/planner_1796263339_codex0.last.md`.
- Dependencies are `kix-commerce-resale-read-transport` and `plan-producer-recovery-selector-identity`.
- Branch `agent/kix-plan-producer-recovery-source-cuts`. Cached `origin/main`, the design base and the initial and final Git `HEAD` all equal `56d4e342c75c43a811d72b6500b8b3c044616d4f`. The supervisor's offline handoff uses the cached ref and reserves Git publication. The implementation is in the uncommitted worktree.
- Published profile `commerce-resale-read-transport-1` with manifest SHA-256 `a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe`. [Published read binding](../../docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json) · [Companion vector](../../sdk/conformance/vectors/commerce-recovery-source-cuts.vectors.json)

## Coverage and results

| Requirement | Existing coverage | Builder evidence |
| --- | --- | --- |
| First write in each journal and genuine cuts at the same position | Partial. `RecoverySelectorIdentityTests` covers the first resale write and its cut. `ResaleReadTransportTests.test_first_settlement_write_can_recover_after_deadline_without_binding` covers the first settlement write and receipt after a deadline. `RecoveryGenerationTests` covers cuts across gates. | `RecoverySourceCutsTests.test_published_recovery_source_cuts` starts both journals empty, accepts each original fixture body once on the same gate and checks one append to its source only. Both operation-ID cut requests return `CUT_AVAILABLE` at journal position 1 in the same generation. The resale cut includes logical time 1. The settlement cut omits logical time. |
| Both selectors recover each first receipt with a same-source cut | Partial. `RecoverySelectorIdentityTests` tests both selectors within resale. The settlement deadline test exercises both selectors for one unbound settlement. | Four same-source calls return HTTP 200, echo the exact submitted cut and carry the complete original first receipt in canonical UTF-8. The first receipts are captured directly from the two writes before any reads. |
| Crossed cuts at the same gate generation and position yield bare `UNKNOWN` | Missing. `RecoveryGenerationTests` exchanges cuts between gate generations. `ResalePointWatermarkTests` tests wrong-source minimums for point reads. | Four crossed calls exchange only `through` within each matched pair and return HTTP 200 with exactly `{"status":"UNKNOWN","retry_granted":false}`. |
| Zero retries and no state changes during recovery | Sufficient for the selector and evidence rules in `RecoveryRequestShapeTests`. Partial for the two-source case. | Both captures and all eight lookups match the pinned request and response schemas, grant zero retries, report `journalDecision=read_only` and preserve the complete fixture snapshots, including both journals. |
| Binding, portability and grant limits | Sufficient for unsupported surfaces and pending reads. `published read binding lookup` and `Commerce grant lookup` in SDK conformance cover `HOLD_SEMANTIC` and the seven `NOT_BOUND` rows. | `published recovery source cuts companion binding` verifies the manifest and pinned inputs, the unique four-field route binding, both schema and fixture pointers, both captures and the independently enumerated eight lookup rows. It checks the `local fixture resale reads only` grant and companion exclusion from the manifest and profile vector lists. |

All `Recovery*` and `ResalePointWatermarkTests` references in this table are in `integration_gate/test_offline_limits.py`. The deadline case is in `integration_gate/test_http_gate.py`. The replay found no contract violations or contract-undefined behavior. Evidence is limited to the socket-free, in-memory fixture gate. Durable or cross-process recovery, write qualification, Commerce rollout and production execution are outside the evidence. Legal, privacy and accounting policy, provider facts and economic finality stay `UNDETERMINED`.

## Local verification

Commands ran from the repository root except where the table names the temporary kernel workspace. Tool versions were Python 3.12.15, Node 24.22.1, npm 11.21.1, and Rust/Cargo 1.98.1. Python used `-B`. The test and checker batches used `PYTHONDONTWRITEBYTECODE=1` where child processes could import repository code.

| Command | Actual result |
| --- | --- |
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.RecoverySourceCutsTests` | Passed. One test checked two writes, two captures and all eight lookups. |
| `node --test --test-name-pattern='published recovery source cuts companion binding' sdk/conformance/conformance.test.mjs` | One test passed. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 45 passed. |
| `npm --prefix sdk run conformance` | 46 passed. |
| `npm --prefix sdk run verify-compat` | `ok: true` for `read-model-reference-1`. |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | `ok: true` at the pinned resale manifest digest. |
| `python3.12 -B scripts/check_integration_gate_openapi.py`, plain and with `--self-test` | Both passed. The catalogue lists 94 commands. |
| `python3.12 -B scripts/check_openapi_contract.py`, plain and with `--self-test` | Both passed. |
| `python3.12 -B scripts/check_sdk_client.py`, plain and with `--self-test` | Both passed. |
| `python3.12 -B scripts/check_docs_index.py`, plain and with `--self-test` | Both passed. Scanned 531 files, with 496 indexed and 35 allowlisted. |
| `python3.12 -B scripts/check_ci_test_discovery.py`, plain and with `--self-test` | Both passed. Protocol CI reaches `integration_gate.test_offline_limits`. |
| `python3.12 -B scripts/check_read_model_source_map.py`, plain and with `--self-test` | Both passed. |
| `python3.12 -B -m unittest discover -s reference/settlement_f01_f03 -t reference/settlement_f01_f03` | 225 passed. |
| `python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission` | Optional broader run reached an existing loopback HTTP test. Interrupted with exit 130. |
| `python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission -p test_commerce_bound_resale_vectors.py -q` | 12 passed. |
| `python3.12 -B -m unittest readiness.test_faults` | 98 passed. |
| `python3.12 -B scripts/verify_commerce.py --report <temporary>/commerce.json` and `python3.12 -B scripts/verify_canonical.py --report <temporary>/canonical.json` | Both returned `PASS`. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture check and all seven architecture tests passed. |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Passed. |
| `cargo test --manifest-path runtime/Cargo.toml -p kix-kernel --locked --offline` | Exit 101 during resolution. The offline index lacks `duckdb`, required by `kix-analytics-audit`. |
| `cargo clippy --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --locked --offline -- -D warnings` and `cargo tree --manifest-path runtime/Cargo.toml -p kix-kernel --edges normal --locked --offline` | Both exited 101 at the same offline dependency resolution step. |
| `cargo test --manifest-path runtime/Cargo.toml --workspace --locked --offline` and `cargo clippy --manifest-path runtime/Cargo.toml --workspace --all-targets --locked --offline -- -D warnings` | Both exited 101 at the same offline dependency resolution step. |
| `cargo generate-lockfile --offline` and `cargo fmt --all -- --check` in the temporary `kix-kernel` and `kix-types` workspace | Both passed. All 19 source files matched `HEAD` byte for byte, and both package lock records matched `runtime/Cargo.lock`. |
| `cargo test -p kix-kernel --locked --offline` in the temporary workspace | 139 passed, including locked-source verification. |
| `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings` and `cargo tree -p kix-kernel --edges normal --locked --offline` in the temporary workspace | Both passed. `kix-types` was the sole normal dependency. |
| `git rev-parse HEAD origin/main HEAD:reference/v0.3-rc1`, `git hash-object --no-filters` for both locks, and `python3.12 -B` byte comparison using `git ls-tree` and `git show` | Refs match the design base. Both locks match before and after work. All 108 frozen files and the pinned transport artifacts match `HEAD` byte for byte. |
| `git diff --check HEAD`, protected-path `git diff --exit-code HEAD`, whitespace and byte checks for the new files, and `git status --short --branch --untracked-files=all` | Passed. The worktree lists only the six task files. |

## Changed paths and delivery evidence

- [Vector](../../sdk/conformance/vectors/commerce-recovery-source-cuts.vectors.json)
- [Gate replay](../../integration_gate/test_offline_limits.py)
- [SDK conformance](../../sdk/conformance/conformance.test.mjs)
- [Transport handoff](../../docs/status/COMMERCE_RESALE_READ_TRANSPORT.md)
- [Docs index](../../docs/README.md)
- `validation/2026-12-03-plan-producer-recovery-source-cuts/README.md`

| Protected path | Git object verified before and after |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` |

The kernel fallback used temporary copies because the offline cache lacks a full workspace dependency. The temporary workspace and both calculation reports were cleaned up. Full Rust workspace checks need the locked cache. The full HTTP, storage, Sui, Move and ZK workflow steps were outside local verification.

Builder acceptance is complete locally. The implementation and final task commit SHAs, non-author A2 review, and exact-head KTX kernel and KIX protocol CI run IDs, statuses and conclusions are pending supervisor delivery. Merge SHA, locked-blob verification on the merge commit, and post-merge CI evidence apply after an authorized merge.
