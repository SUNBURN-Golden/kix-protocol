# Receipt recovery across two gate generations

The supervisor supplied the task specification for `plan-plan-producer-recovery-generation` from planner run `1796226172`. The node has no issue or `docs/tasks/` document. Branch `agent/kix-plan-plan-producer-recovery-generation` and cached `origin/main` started at `f86e04684da6681bd8362911bd77db0eed45f26a`, matching the design base. [Companion vector](../../sdk/conformance/vectors/commerce-recovery-generation.vectors.json) · [Published decision](../../docs/decisions/COMMERCE_RESALE_READ_TRANSPORT.md)

## Coverage

| Requirement | Existing coverage | New evidence |
| --- | --- | --- |
| Local recovery preserves the first receipt | Partial. `RecoverySingleIdConflictTests.test_published_recovery_single_id_conflict` recovers one untouched identity after a conflict on one gate. | `RecoveryGenerationTests.test_recovery_cuts_stay_with_the_accepting_gate` compares full receipts and explicitly checks the original times 1 and 2 for both identifiers on their respective gates. |
| Foreign cuts fail closed with matching retained identities | Uncovered. `ResalePointWatermarkTests.test_minimum_watermarks_on_bound_point_reads` exercises foreign minima on point reads. `ResaleReadTransportTests.test_lost_reply_recovery_never_replays_or_exposes_mismatches` tests recovery against an empty restarted gate. | Both directions and both selectors return HTTP 200 with the exact bare `UNKNOWN` response. Each gate's source, journal length and clock match at cut issuance, and the generations differ. |
| Reads append zero entries | Partial. Neighboring recovery tests snapshot a single gate. | All four cut requests and all eight lookups pass their pinned OpenAPI schemas, preserve each machine's state and complete journal, and report `read_only`. |
| Swapped receipt expectations fail | Uncovered. | The replay runs the same full comparison with swapped receipt references on each of the four observed local successes and requires a receipt mismatch. |
| Published binding and dispositions | Sufficient for the published routes. SDK `published read binding lookup` and `Commerce grant lookup` cover existing grants and `HOLD_SEMANTIC`. | SDK `published recovery generation companion binding` verifies the companion's manifest binding, schema pointers, pinned write fixture, ordered recipe and full lookup matrix, and its exclusion from both published vector lists. |

The replay surfaced no contract violations or undefined behavior. The evidence is builder-authored and covers local in-memory fixtures under `local fixture resale reads only`. Unsupported surfaces retain `HOLD_SEMANTIC`. Durable or cross-process recovery, production behavior and Commerce rollout are outside the evidence. Product and privacy policy, legal and accounting effects, provider facts and economic finality remain `UNDETERMINED`.

## Local verification

Commands ran from the repository root except where noted. Tool versions were Python 3.12.15, Node 24.22.1, npm 11.21.1 and Rust/Cargo 1.98.1.

| Command | Result |
| --- | --- |
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.RecoveryGenerationTests` | Passed. One test checked four captures and eight lookups, including the receipt-swap control on each local lookup. |
| `node --test --test-name-pattern='published recovery generation' sdk/conformance/conformance.test.mjs` | First run failed because `parseStrict` rejects the companion's formatting whitespace. Passed on rerun with `JSON.parse`, consistent with neighboring companion tests. |
| `python3.12 -B -` with `Path.read_bytes` patched to swap only the four `receipt_from` values in memory | All four local cases failed with `first receipt mismatch`, as required. No vector file was edited during this control. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 41 passed. |
| `npm --prefix sdk run conformance` | 44 passed, including the published binding and grant checks. |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | Passed at SHA-256 `a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe`. |
| `npm --prefix sdk run verify-compat` | Passed for `read-model-reference-1`. |
| `python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission -q` | Interrupted with exit 130 after discovery started local loopback HTTP tests. |
| `python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission -p test_commerce_bound_resale_vectors.py -q` | 12 passed in the socket-free bound-resale suite. |
| `python3.12 -B -m unittest readiness.test_faults` | 98 passed. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B -m unittest integration_gate.test_offline_limits readiness.test_faults` | The combined rerun passed all 139 tests. |
| `python3.12 -B scripts/check_docs_index.py`, plain and with `--self-test` | Both passed. The index scanned 525 files, with 490 indexed and 35 allowlisted. |
| `python3.12 -B scripts/check_openapi_contract.py`, `python3.12 -B scripts/check_integration_gate_openapi.py`, and `python3.12 -B scripts/check_sdk_client.py`, each plain and with `--self-test` | All passed. The pinned catalogue has 94 commands. |
| `python3.12 -B scripts/check_read_model_source_map.py` and `python3.12 -B scripts/check_ci_test_discovery.py`, each plain and with `--self-test` | All passed. The full workflow reaches `integration_gate.test_offline_limits`. |
| `python3.12 -B` harness running the `Stdlib offline document checks` commands from `.github/workflows/protocol.yml`, excluding `check_loopback_host.py` | All 67 invocations passed. The harness also reran the six OpenAPI and SDK checker invocations successfully. |
| `python3.12 -B scripts/verify_commerce.py --report <temporary>/commerce.json` and `python3.12 -B scripts/verify_canonical.py --report <temporary>/canonical.json` | Both returned `PASS`. Temporary reports were removed. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture and dependency boundary passed. All seven architecture tests passed. |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Passed. |
| `cargo test --manifest-path runtime/Cargo.toml -p kix-kernel --offline --locked` | Exit 101 before build. The offline index lacks `duckdb`, required by workspace member `kix-analytics-audit`. |
| `cargo clippy --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --offline --locked -- -D warnings` and `cargo tree --manifest-path runtime/Cargo.toml -p kix-kernel --edges normal --offline --locked` | Both exited 101 at the same dependency resolution step. |
| `cargo test --manifest-path runtime/Cargo.toml --workspace --offline --locked` and `cargo clippy --manifest-path runtime/Cargo.toml --workspace --all-targets --offline --locked -- -D warnings` | Both exited 101 at the same dependency resolution step. |
| `cargo generate-lockfile --offline` and `cargo fmt --all -- --check` in the temporary kernel workspace | Both passed. The two temporary lock records match `runtime/Cargo.lock`. |
| `cargo test --offline --locked -p kix-kernel` in the temporary kernel workspace | 139 passed, including the locked-source hash test. |
| `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings` and `cargo tree --offline --locked -p kix-kernel --edges normal` in the temporary kernel workspace | Both passed. The sole normal dependency was `kix-types`. |
| `git rev-parse`, `git hash-object --no-filters`, and `python3.12 -B` comparing `git ls-tree` and `git show` against the worktree bytes | Both refs matched the observed base. Both locked blobs matched before and after work. The final comparison verified all 108 frozen files and six published artifacts byte for byte. The first comparison detected five ignored bytecode files in the frozen directory from the test batch. The rerun passed after removing the generated caches. |
| `git diff --check HEAD` and `git diff --exit-code HEAD -- .aiops docs/tasks .github/workflows reference/v0.3-rc1 runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Both passed. `git status --short --branch --untracked-files=all` listed only the six files below. |

| Protected path | Verified Git object |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` |

## Changed files

- `sdk/conformance/vectors/commerce-recovery-generation.vectors.json`
- `integration_gate/test_offline_limits.py`
- `sdk/conformance/conformance.test.mjs`
- `docs/status/COMMERCE_RESALE_READ_TRANSPORT.md`
- `docs/README.md`
- `validation/2026-12-03-plan-plan-producer-recovery-generation/README.md`

## Handoff

The supervisor's network restriction prevented a fresh `git fetch origin main`. The cached base matched the design base. The isolated Cargo run copied the tracked `kix-kernel` and `kix-types` files byte for byte into a temporary workspace under `.local/verification/`, then removed it. Full Rust workspace verification still needs the locked dependency cache. The full HTTP, loopback preflight, Sui, Move, ZK and storage workflow jobs remain unverified here.

The builder delivery is an uncommitted worktree. Implementation and final task commit SHAs, non-author A2 review, and exact-head KTX kernel and KIX protocol CI run IDs and results are pending supervisor delivery. Merge SHA and post-merge verification apply after an authorized merge.
