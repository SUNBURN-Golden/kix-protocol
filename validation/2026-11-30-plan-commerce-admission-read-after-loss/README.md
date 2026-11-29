# Commerce admission read after a lost consume reply

The task is `plan-commerce-admission-read-after-loss` from the supplied node
specification for KIX planner run `1795960743`. The node has no task issue or
repository task document. The starting branch
`agent/kix-plan-commerce-admission-read-after-loss` and cached `origin/main`
both pointed to `c0a0fa06857981605b13fc26b0ffeadabcb92d6c`. The supervisor's
network restriction precluded refreshing that ref. Delivery is a worktree
patch for the supervisor. The implementation head and final task head are
pending a delivery commit.

## Coverage

| Requirement | Prior coverage | This patch |
|---|---|---|
| Preserve one write attempt, missing receipt and caller `UNKNOWN` | Sufficient in `CommerceAdmissionLostReplyTests.test_loss_before_dispatch` and `test_loss_after_dispatch`. | Replays the original nine setup calls and fault points through a fresh in-memory gate per branch. Counts transport attempts and gate write dispatches before the reads. The after-dispatch branch checks the withheld first receipt at journey step 29. |
| Read admission and receipt recovery after the same loss | Partial in `ReadQueryLoopbackTests.test_admission_path_then_all_point_queries` and `CommerceGateDispatchTests.test_resale_commit_recovery_handoff`. | Compares the full HTTP status and payload from each socket-free dispatch. The point view moves from `AUTHORIZED` v1 with `admit-B` to `CONSUMED` v2 with `consume-B`. The recovery request supplies the original actor, operation and subject with `request_cut=true` and yields bare `UNKNOWN` with `retry_granted=false` both times. |
| Separate the consume append from read effects | Partial in the historical loss replay and `CommerceGateDispatchTests.test_resale_entry_evidence`. | The successful consume appends once in admission and once in reservation. Each subsequent read compares full snapshots of all five machines, verifies the recorded journal digests and issues zero FSM commands. |
| Bind each response to its branch and transport | Partial in `CommerceCompanionEvidenceIndexTests.test_resale_entry_read_pair_controls`. | The companion now validates three read pairs and retains 438 write entries. Detached controls reject crossed branch response references, exchanged bindings, a broadened point grant and a purported recovery response outside its published `UNKNOWN` variant. |
| Prevent recovery from being inferred from current state | Uncovered for a lost admission reply. | An outcome comparison rejects a detached `ACCEPTED` prediction using the live `CONSUMED` projection as a receipt. |

The point binding carries `grants=none` and `HOLD_SEMANTIC`. Admission's
point watermark is ineligible as a cut on the resale and settlement recovery
route. [Companion index and replay](../../docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#admission-read-after-a-lost-consume-reply)

## Changed paths

- `docs/README.md`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md`
- `integration_gate/test_offline_limits.py`
- `reference/booking_resale_admission/fixtures/commerce_admission_read_after_loss_v1.json`
- `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`
- `validation/2026-11-30-plan-commerce-admission-read-after-loss/README.md`

## Local evidence

| Command | Result |
|---|---|
| `git status --short --branch && git rev-parse HEAD origin/main && git rev-parse HEAD:reference/v0.3-rc1` | Clean starting worktree, matching branch and cached main SHAs, frozen tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`. |
| `git hash-object runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Initial blobs match `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20`. |
| One-shot `python3.12 -B` capture using `_replay_setup`, `_check_dispatch`, `gate.perform` and `gate.perform_read` under the socket guard | Captured both complete responses per branch with matching before and after journal hashes. Fixture SHA-256 `0274b2c110d085b0888743457e588d1a29b50e5f620cdafcef149296682d03dd`, Git blob `4f36389bbb99ca9d5777129fd58ac034765cee04`. |
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.CommerceGateDispatchTests.test_admission_read_after_loss` | 1 test passed, both branches exercised. |
| `PYTHONPATH=reference/booking_resale_admission python3.12 -B -m unittest -v test_commerce_admission_lost_reply test_commerce_companion_evidence_index` | 22 tests passed. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 24 tests passed. |
| `python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission` | 1,114 tests passed. |
| `python3.12 -B -m unittest discover -s "reference/$suite" -t "reference/$suite"` for the other seven suites from the protocol workflow reference loop | All passed. `settlement_f01_f03` 225, `credit_advance_f04` 347, `ai_delegation` 182, `token_reward` 397, `provider_facts` 86, `payment_effects` 28, `economics` 99. |
| `python3.12 -B scripts/check_<name>.py` and the same with `--self-test` for `docs_index`, `ci_test_discovery`, `openapi_contract`, `integration_gate_openapi` and `sdk_client` | All ten invocations passed. |
| Python here-doc reading the `Stdlib offline document checks` step of `.github/workflows/protocol.yml`, executing its invocations with `python3.12 -B` | All executed checks passed. Invocations included the loopback self-test and excluded the real loopback socket probe. |
| `npm_config_offline=true npm --prefix sdk run conformance` | 35 tests passed. |
| `npm_config_offline=true npm --prefix sdk run verify-compat` | Passed for `read-model-reference-1`. |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | Passed for `commerce-resale-read-transport-1`. |
| `python3.12 -B scripts/verify_commerce.py --report .local/verification/commerce.json` | Passed with zero external calls. |
| `python3.12 -B scripts/verify_runtime_architecture.py` | Architecture and KTX-R1 declared dependency check passed. |
| `python3.12 -B scripts/test_runtime_architecture.py` | 7 tests passed. |
| `cargo fmt --all -- --check` from `runtime/` | Passed. |
| `cargo test --offline -p kix-kernel --locked`, `cargo clippy --offline -p kix-kernel --all-targets --locked -- -D warnings`, `cargo tree --offline -p kix-kernel --edges normal --locked` from `runtime/` | Each exited 101 during workspace resolution. The offline index lacks `duckdb` required by `kix-analytics-audit`. |
| `cargo test --offline --workspace --locked` and `cargo clippy --offline --workspace --all-targets --locked -- -D warnings` from `runtime/` | Both exited 101 with the same missing workspace dependency. |
| `rustc --edition=2024` on `kix-types` and `kix-kernel`, then `rustc --test` and invocation of each kernel test binary from `runtime/` | Passed 139 tests across the seven integration binaries. The library test binary passed with zero tests. |
| `clippy-driver --edition=2024 --emit=metadata -D warnings` on the kernel library, library test target, seven integration test targets and performance example | Passed all targets with the locally compiled crate dependencies. |
| `git diff --check` and Python byte comparison against `git ls-tree -r -z HEAD reference/v0.3-rc1` and `git show HEAD:docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json` | Passed. Both locked blobs still match, all 108 frozen reference files match their Git blobs, and the original resale read pair and 438 write entries match the baseline. |

The direct Rust checks used the installed 1.98.1 toolchain on the original
sources. The build linked the local `kix-types` library with `--extern`, then
linked both libraries for the test binaries and example. It set
`CARGO_MANIFEST_DIR` to the actual kernel crate to preserve the Git blob
assertions. The build outputs and Commerce calculation report are in the
ignored `.local/verification/` directory.

## Scope and delivery gates

The replay found no contract violations or contract-undefined cases. The
evidence is source-informed, socket-free and process-local. External
`kix-commerce-apps` acceptance remains `UNVERIFIED`. Product policy,
provider facts, legal and accounting effects, and economic finality remain
`UNDETERMINED`. Durable recovery, production runtime, real payments and
chain execution are outside this evidence.

Offline Rust checks used direct kernel compilation and linting because
workspace Cargo resolution was unavailable. The standalone loopback HTTP
suite, socket probe, Move, ZK and local-chain workflow steps were outside
the local verification scope.

A2 non-author review is pending. Exact-head KTX kernel verification and KIX
protocol verification have no run ID, status or conclusion for this
uncommitted patch. No merge commit or post-merge CI applies.
