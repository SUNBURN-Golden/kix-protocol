# Commerce resale settlement commit recovery handoff

Task `plan-plan-commerce-commit-recovery-handoff` uses the node spec and design
supplied by the supervisor from planner run `1795917605`. The supplied spec is
the task document. The node has no issue or dedicated `docs/tasks/` file. The
branch is `agent/kix-plan-plan-commerce-commit-recovery-handoff`. Its starting
HEAD and cached `origin/main` both resolve to
`4ffc4e9dd54ef263893a8f1bc8bd1e950a0ef565`, matching the design base.

## Coverage

| Requirement | Existing coverage | Handoff replay |
| --- | --- | --- |
| Same caller observation and distinct producer histories | Sufficient for the historical write alone. `CommerceResaleCommitLostReplyTests.test_both_losses_have_the_same_caller_observation` replays both fault points. | Replays all 16 setup calls on each fresh gate, including the last `SETTLEMENT_NOT_COMMITTED` refusal. Verifies the original operation ID and body key, one caller attempt, no receipt and zero follow-up writes. Producer dispatch counts are zero and one, with settlement `CAPTURED` and `COMMITTED` respectively. |
| Cut issuance and full first receipt | Partial. `ResaleReadTransportTests.test_bound_companion_visibility_freshness_and_nonmutation` checks settlement receipt recovery for a different fixture. | Exercises the exact published route in process. Verifies bare `UNKNOWN` after the pre-dispatch drop. Checks `CUT_AVAILABLE` without a receipt after one commit append. Passes the full signed cut through the read parser, checks its echo and compares canonical UTF-8 bytes against the full pinned step-23 receipt. |
| Stale cut, wrong actor and retry denial | Partial. `ResaleReadTransportTests.test_lost_reply_recovery_never_replays_or_exposes_mismatches` checks transfer recovery fences. | Uses a genuine settlement cut from before acceptance and the wrong actor with the current cut. Also requests a cut under the wrong actor. Each returns exact bare `UNKNOWN`. All recovery responses have `retry_granted=false`. |
| State, journals and ownership | Partial. The lost-reply replay checks state after the write, and the transport suite checks nonmutation in other read histories. | Compares state and the complete exported journal of each of the five machines around each read. `listing-A` remains `PAYMENT_NOTED` with ownership transfer false. Seller `buyer-A` holds `issue-A` at version 1 and distributed fixture cash is zero. |
| Portable handoff and discovery | Uncovered for this pair of profiles. The historical companion index pins write bindings and delivery evidence. | The JSON companion pins the historical fixture, resolves its three source pins and selects the published recovery row by manifest digest, HTTP method, path and query. The replay also checks the published profile digest and grant. The Commerce companion index links the artifact and replay. |

[Portable fixture](../../reference/booking_resale_admission/fixtures/commerce_resale_commit_recovery_handoff_v1.json) ·
[Historical replay](../../reference/booking_resale_admission/test_commerce_resale_commit_lost_reply.py) ·
[HTTP suite](../../integration_gate/test_http_gate.py) ·
[Socket-free replay](../../integration_gate/test_offline_limits.py) ·
[Published read binding](../../docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json)

## Local verification

Commands ran from the repository root with Python 3.12.15, Node 24.22.1
and Rust 1.98.1. Cargo ran with `CARGO_NET_OFFLINE=true`.

| Command | Result |
| --- | --- |
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.CommerceGateDispatchTests.test_resale_commit_recovery_handoff` | Exit 0 on both runs. One test passed per run, exercising both loss histories and all seven local reads. |
| `PYTHONPATH=reference/booking_resale_admission python3.12 -B -m unittest -v test_commerce_resale_commit_lost_reply test_commerce_companion_evidence_index test_commerce_delivery_evidence_index` | Exit 0. 25 tests passed. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | Exit 0. 20 tests passed. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission` | Exit 0. 1,112 tests passed, including existing local loopback checks. |
| `python3.12 -B scripts/$check.py` and the same with `--self-test` for `check_docs_index`, `check_ci_test_discovery`, `check_openapi_contract`, `check_integration_gate_openapi`, `check_sdk_client` and `check_read_model_source_map` | All exit 0. The docs index reached the validation record. CI discovery reached the offline gate module. Both OpenAPI checks and the SDK client check reported 94 commands. |
| `python3.12 -B validation/2026-11-10-plan-commerce-consumer-binding-index/check_consumer_binding_index.py` and the same with `--self-test` | Both exit 0. The historical index reported 13 `NOT_BOUND` reads. All 10 negative controls passed. |
| `npm --prefix sdk run conformance` | Exit 0. 33 tests passed, including published read binding lookup. |
| `npm --prefix sdk run verify-compat` | Exit 0. `read-model-reference-1` verified. |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | Exit 0. The pinned read profile verified. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Both exit 0. Architecture and dependency checks passed. Seven architecture tests passed. |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Exit 0. |
| `cargo test --manifest-path runtime/Cargo.toml -p kix-kernel --locked`, `cargo clippy --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --locked -- -D warnings`, and `cargo tree --manifest-path runtime/Cargo.toml -p kix-kernel --edges normal --locked` | Each exited 101 before running the check. The offline workspace could not resolve `duckdb` for `kix-analytics-audit`. |
| `cargo test --manifest-path runtime/Cargo.toml --workspace --locked` and `cargo clippy --manifest-path runtime/Cargo.toml --workspace --all-targets --locked -- -D warnings` | Each exited 101 at the same offline dependency resolution step. |
| `cargo generate-lockfile --manifest-path "$scratch/Cargo.toml"`, then the three kernel test, Clippy and dependency commands above against `"$scratch/Cargo.toml"` | All exit 0. The temporary workspace used byte copies of `kix-kernel` and `kix-types`. The generated lock matched the two repository lock entries and lock version. 139 kernel tests passed, Clippy passed, and the normal dependency tree contained only `kix-types`. |
| `git diff --check` | Exit 0. |

## Preservation

| Command or check | Result |
| --- | --- |
| `git rev-parse HEAD origin/main HEAD:reference/v0.3-rc1` | Both refs matched the base before and after. The reference tree was `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` both times. |
| `git hash-object runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | The before and after blobs matched `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20`, respectively. |
| `git ls-tree -rz HEAD -- reference/v0.3-rc1` with a worktree path and raw blob comparison in Python | All 108 paths and blobs matched HEAD before and after. |
| `git diff --exit-code HEAD -- .aiops docs/tasks .github/workflows runtime reference/v0.3-rc1` and `git status --short --branch --untracked-files=all` | Exit 0. The worktree contains only the five changes listed below. |
| `sha256sum` on the historical write fixture and read manifest, and `git hash-object` on the historical write fixture | The write SHA-256 is `e7d0b544cb9e2ab715b8facac60bb2aab403b0807da3df9a58e49cfe97d9fa07` and its blob is `100942709a1763eb8e58a0773916e81d4599b787`. The read manifest SHA-256 is `a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe`. |

## Delivery state and limits

The supervisor owns Git and GitHub publication. The network restriction
required using cached `origin/main`, so remote freshness is unverified.
The planner run directory was unavailable locally. The supplied task and
design provided the execution input. The isolated kernel workspace supplied
local kernel evidence while full workspace resolution remained unavailable.
The local check scope excludes the standalone HTTP and readiness suite,
Move, disposable chain and ZK jobs.

| Gate | State |
| --- | --- |
| Implementation head and final task head | Worktree delivery. HEAD remains at `4ffc4e9dd54ef263893a8f1bc8bd1e950a0ef565` pending supervisor commit. |
| KTX kernel verification | Exact-head run ID, status and conclusion unavailable. |
| KIX protocol verification | Exact-head run ID, status and conclusion unavailable. |
| A2 non-author review | Pending on the supervisor's committed head. |
| Merge, merge-blob verification and main CI | No merge or post-merge run for this delivery. |

The replay found no contract violations or contract-undefined behavior.
This is source-informed evidence for the same running, in-memory gate.
External Commerce acceptance is `UNVERIFIED`. Product policy, provider
facts, legal and accounting effects, and economic finality are
`UNDETERMINED`. The evidence scope excludes restart recovery, durability,
real provider or fund execution, chain finality and production readiness.

## Changed paths

- `docs/README.md`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md`
- `integration_gate/test_offline_limits.py`
- `reference/booking_resale_admission/fixtures/commerce_resale_commit_recovery_handoff_v1.json`
- `validation/2026-11-29-plan-plan-commerce-commit-recovery-handoff/README.md`
