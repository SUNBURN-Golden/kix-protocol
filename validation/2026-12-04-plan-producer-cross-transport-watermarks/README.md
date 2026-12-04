# Cross-transport settlement watermarks

Task `plan-producer-cross-transport-watermarks` uses the supplied node and
design from planner run `1796392716`. The supplied node is the task document.
The node has no issue or file under `docs/tasks/`. Cached `origin/main` and
the starting branch HEAD both resolved to
`a1539013ea07b9f19c66a5dd530e3c7637dd0cc7`. The supervisor required a
local-only builder session, so the base comparison used the cached ref.

## Coverage

| Requirement | Existing evidence | Coverage before this task |
| --- | --- | --- |
| Exact binding lookup, published profile grants, and pending reads | SDK `published read binding lookup` | Sufficient for the published inventory and grant limits |
| Same committed settlement view and live journal position | `SettlementReadPhaseTests.test_paired_settlement_read_phases` | Sufficient for the baseline pair |
| Resale accepts its own signed minimum | `ResalePointWatermarkTests.test_minimum_watermarks_on_bound_point_reads` | Sufficient for same-gate reuse and HTTP 422 when a well-formed cut fails freshness. Partial for the paired committed checkpoint. |
| Exchange the genuine watermarks in both directions | Existing phase and point watermark tests | Missing. They did not exchange the signed watermark and the position-only watermark. |
| Journal preservation | Existing phase and point watermark tests | Partial. Both covered preservation in their replays. The crossed refusals had no coverage. |

The new socket-free test `SettlementReadPhaseTests.test_cross_transport_settlement_watermarks`
replays the manifest-pinned setup and the cumulative writes through
`after-commit`. It matches both baseline envelopes against their published
inputs and compares the complete settlement views. Both report journal
position 4, confirmed against the live journal. The resale watermark has
source `settlement`, generation and token. Its settlement cut omits logical time.

| Submitted watermark | Target | Observed result |
| --- | --- | --- |
| Resale `accepted_through` | Resale `/minimum_watermark` on the same gate | HTTP 200, same full view and signed watermark. Canonical digest includes the submitted minimum. |
| Local-call `accepted_through` | Resale `/minimum_watermark` | HTTP 400 with exactly `{"error":"READ_REQUEST_INVALID","rejected":true}` |
| Resale `accepted_through` | Local-call `/body/minimum_watermark` | HTTP 400 `SCHEMA_REJECTED`, `rejected: true`, detail `body: unknown fields minimum_watermark` |

The two captures and three submissions each preserve the canonical state and
complete journals of reservation, resale, settlement, admission, and credit.
The SDK test `cross-transport settlement watermarks` checks the vector bindings,
their manifest and profile digests, and the request references. It invokes
the SDK with the exact local-call envelope refused in the socket-free replay.
The unmodified baseline reaches its counting transport once. The envelope
with the signed watermark throws `CatalogueRejection` with `UNKNOWN_FIELD`
and adds zero transport calls.

## Evidence scope

The vector is a non-normative companion outside both manifests and profiles.
`read-model-reference-1` carries grant `none` and retains `HOLD_SEMANTIC`.
`commerce-resale-read-transport-1` carries `local fixture resale reads only`.
The seven pending product reads remain `NOT_BOUND`. No contract violation or
contract-undefined behavior was observed in this fixture replay.
Production visibility, privacy, provider facts, legal and accounting effects,
and economic finality remain `UNDETERMINED`. External Commerce acceptance
remains `UNVERIFIED`.

## Local verification

Toolchain used was Python 3.12.15, Node 24.22.1, npm 11.21.1, and Cargo 1.98.1.
For the Node test and npm conformance, `PATH` was prefixed with the directory
reported by `dirname "$(command -v python3.12)"` so the Python child used 3.12.

| Command | Actual result |
| --- | --- |
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.SettlementReadPhaseTests.test_cross_transport_settlement_watermarks` | 1 passed, including all five HTTP requests. Passed again after tightening the reply comparisons to use canonical bytes. |
| `node --test --test-name-pattern='cross-transport settlement watermarks' sdk/conformance/conformance.test.mjs` | 1 passed, including on the final rerun. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 57 passed, including on the final rerun. |
| `python3.12 -B -m unittest integration_gate.test_http_gate readiness.test_faults` | 156 passed. |
| `npm --prefix sdk run conformance` | 51 passed, including on the final rerun. |
| `npm --prefix sdk run verify-compat` | Passed for `read-model-reference-1` with the archived gate input. |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | Passed with the published resale integration OpenAPI. |
| `python3.12 -B scripts/<check>.py` and the same command with `--self-test` for `check_docs_index`, `check_ci_test_discovery`, `check_openapi_contract`, `check_integration_gate_openapi`, and `check_sdk_client` | All 10 invocations passed. |
| `python3.12 -B` with each checker and argument from `protocol.yml`'s `Stdlib offline document checks` step | All 69 invocations passed. |
| `python3.12 -B -m unittest discover -s "reference/$suite" -t "reference/$suite"` in workflow order | The first sweep was stopped after it failed to return a terminal result. The bounded retries below establish the available suite results. |
| `timeout -k 5s 50s python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission -v` with `PYTHONDONTWRITEBYTECODE=1` | Exit 124 while running `test_commerce_calculation_console`. Full booking and resale reference discovery remains unverified. |
| `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=reference/booking_resale_admission python3.12 -B -m unittest test_resale_fsm test_commerce_bound_resale_vectors` | All 21 targeted resale tests passed. |
| `timeout -k 5s 45s python3.12 -B -m unittest discover -s "reference/$suite" -t "reference/$suite"` with `PYTHONDONTWRITEBYTECODE=1` for the other seven reference suites | Passed `settlement_f01_f03` (225), `ai_delegation` (182), `provider_facts` (86), `payment_effects` (28), and `economics` (99). `credit_advance_f04` and `token_reward` each timed out with exit 124. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture check passed and all 7 tests passed. |
| `python3.12 -B scripts/verify_commerce.py --report /tmp/kix-cross-transport-watermarks-commerce.json` | Passed, calculation-only with zero external calls. |
| `python3.12 -B scripts/verify_canonical.py --report /tmp/kix-cross-transport-watermarks-canonical.json` | Passed. |
| `cargo fmt --all -- --check` in `runtime/` | Passed. |
| `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, and `cargo tree --offline --locked -p kix-kernel --edges normal` in `runtime/` | Each exited 101 during dependency resolution because the workspace cache lacks `duckdb`. |
| `cargo test --offline --locked --workspace` and `cargo clippy --offline --locked --workspace --all-targets -- -D warnings` in `runtime/` | Each exited 101 at the same offline dependency resolution step. |
| `git archive HEAD runtime/crates/kix-kernel runtime/crates/kix-types` to a temporary workspace, `cargo generate-lockfile --offline`, and the same test, Clippy, and dependency commands for `-p kix-kernel` | Passed in the isolated workspace. All 139 kernel tests passed, Clippy passed, and `kix-types` was the sole dependency. |
| `sha256sum runtime/Cargo.lock runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/transitions.rs` | Produced the KTX source checksums. |
| `git diff --check`, `git hash-object`, `git rev-parse HEAD:reference/v0.3-rc1`, and `git ls-tree -rz HEAD -- reference/v0.3-rc1` with a raw blob comparison | Passed. All 108 tracked reference files matched their blobs byte for byte. |

## Protected inputs and handoff

| Protected path | Git value checked before and after |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` |

Test subprocesses generated 11 ignored bytecode cache files under the
reference tree. Those cache files were removed and the tree was checked again.

Changed paths

- [Companion vector](../../sdk/conformance/vectors/commerce-cross-transport-watermarks.vectors.json)
- [Socket-free gate tests](../../integration_gate/test_offline_limits.py)
- [SDK conformance tests](../../sdk/conformance/conformance.test.mjs)
- [Resale read transport handoff](../../docs/status/COMMERCE_RESALE_READ_TRANSPORT.md)
- [Documentation index](../../docs/README.md)
- `validation/2026-12-04-plan-producer-cross-transport-watermarks/README.md`

The worktree is ready for the supervisor's review. Implementation and final
task commit SHAs are pending supervisor action. Exact-head A2 review and the
KTX kernel and KIX protocol CI run IDs, statuses, and conclusions are pending
a published head. Merge SHA and post-merge checks are inapplicable at this
handoff. Hosted CI, network bootstrap, storage probes, Move, ZK, and Sui
localnet evidence are outside the builder verification.

The implementation follows the supplied fixture design. Local verification
used cached `origin/main` and the isolated kernel workspace described above.
The full Rust workspace remains unverified here because its offline cache
lacks a dependency. The two requested gate and SDK paths passed their local
CI equivalents.
