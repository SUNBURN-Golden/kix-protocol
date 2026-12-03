# Original booking and current holder after resale

The task input for `plan-commerce-original-booking-after-resale` was the
supplied node and design from planner run `1796270697`. The planner output is
`/workspace/kix-run/logs/planner_1796270697_codex0.last.md`. The node has no task
issue or repository task document.

| Revision or gate | Evidence |
|---|---|
| Cached `origin/main`, task base and starting branch HEAD | `81bcb794cc2ce70a88091bc96767adcef2551ecc` on `agent/kix-plan-commerce-original-booking-after-resale`. This matches the design base. |
| Implementation and final task head | Implementation is in the worktree. The branch HEAD remains at the base under the supervisor's publication boundary. |
| KTX kernel verification | Exact-head run ID, status and conclusion are pending a supervisor commit and hosted CI. |
| KIX protocol verification | Exact-head run ID, status and conclusion are pending a supervisor commit and hosted CI. |
| A2 non-author review | Pending the final task head. |
| Merge commit and post-merge main CI | Pending any authorized merge. |

## Coverage

| Requirement | Existing coverage | Evidence for this node |
|---|---|---|
| Pinned source writes, including distinct acceptance keys | Sufficient. `CommerceFixtureTupleTests.test_vectors` and `test_booking_branch_full_receipts` verify the qualified writes and the full branch-specific payment and issuance receipts. | The socket-free replay runs the 15 setup writes and dispatches the three checkpoint writes once each on the same gate. It checks complete write outcomes and the original input identities. |
| Original purchase and holder visibility at each checkpoint | Partial. `CommerceGateDispatchTests.test_refused_transfer_recovery` covers holder visibility in recovery histories. `test_issuance_collision_reads` exercises both read transports for a different purchase. | `test_original_booking_after_resale` compares the complete booking result to the branch issuance receipt. The two right reads show version 1 for buyer A before and after the settlement commit, then version 2 for buyer B after acceptance. Each nonholder receives the complete 404 refusal. |
| Complete replies and journal preservation | Partial. The previous read pairs cover other histories and transport grants. | The replay compares all nine complete canonical status and response pairs. It verifies each successful resale watermark on the gate and checks every state and accepted journal before and after each read, with recorded digests for all five journals. |
| Read binding and qualifications | Partial. The SDK's `published read binding lookup` covers the transport inventory. | The companion validator resolves all nine observations by manifest digest, method, path and query, checks their grants and source pointers, and checks the booking profile's `HOLD_SEMANTIC` and the transport index's seven `NOT_BOUND` needs. |
| Wrong-holder fixture control | Uncovered for this journey. | `test_original_booking_after_resale_rejects_booking_buyer_as_holder` substitutes the booking's buyer in the post-transfer right, recomputes both fixture digests on all three detached index rows and verifies rejection against the pinned transfer receipt. The test then validates the original index. |

## Changed paths

- `reference/booking_resale_admission/fixtures/commerce_original_booking_after_resale_v1.json`
- `integration_gate/test_offline_limits.py`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`
- `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/README.md`
- `validation/2026-12-03-plan-commerce-original-booking-after-resale/README.md`

## Commands and results

Python checks used Python 3.12.15 with `PYTHONDONTWRITEBYTECODE=1` and
`PYTHONPATH=.` from the repository root. Node was 24.22.1 and npm ran in
offline mode. Cargo commands targeted the repository's Rust 1.98.1 toolchain.

| Command | Observed result |
|---|---|
| `git status --short --branch` and `git rev-parse HEAD refs/remotes/origin/main` | Clean worktree at start. Both refs resolved to the base recorded above. |
| `python3.12 -B -` running the one-gate probe, then `python3.12 -B /tmp/kix-original-booking-capture.py` | The probe matched the pinned purchase and right receipts at all three checkpoints. The capture recorded nine routed reads and appended three index rows. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_original_booking_after_resale` | 1 passed. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p test_commerce_companion_evidence_index.py`, where `bra=reference/booking_resale_admission` | 32 passed, including the repinned wrong-holder control and pristine index validation. |
| `node --test --test-name-pattern='published read binding lookup' sdk/conformance/conformance.test.mjs` | 1 passed. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 48 passed. |
| `python3.12 -B -` with `unittest.defaultTestLoader.discover(bra, top_level_dir=bra)`, where `bra=reference/booking_resale_admission` | 1,126 discovered. All 1,093 selected tests passed. The runner excluded the one loopback test and the 32 tests in the separate companion-index invocation. It installed a Python audit hook to reject socket binds, connects and lookups. |
| `npm --prefix sdk run conformance` | 47 passed. |
| `npm --prefix sdk run verify-compat` | Exited 0 with `ok: true` for `read-model-reference-1`. |
| `python3.12 -B scripts/check_docs_index.py`, `scripts/check_openapi_contract.py`, `scripts/check_integration_gate_openapi.py`, `scripts/check_read_model_source_map.py`, `scripts/check_ci_test_discovery.py` and `scripts/check_sdk_client.py`, each also with `--self-test` | All 12 invocations exited 0. The docs index scanned 533 files, indexed 498 and allowlisted 35. |
| `python3.12 -B scripts/check_bra_evidence_map.py`, `scripts/check_producer_qualification_tuple.py` and `validation/2026-11-10-plan-commerce-consumer-binding-index/check_consumer_binding_index.py`, each also with `--self-test` | All 6 invocations exited 0. The consumer binding check counted 13 historical `NOT_BOUND` reads. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture gate passed. All 7 architecture tests passed. |
| `python3.12 -B scripts/check_cargo_offline_cache.py --require` | Exited 1. The cache contained 16 of 378 locked registry archives and lacked `duckdb`. |
| `cargo fmt --all -- --check` from `runtime/` | Passed. |
| `cargo test --offline --locked -p kix-kernel` from `runtime/` | Exited 101 during offline resolution of `duckdb`, required by `kix-analytics-audit`. |
| `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings` from `runtime/` | Exited 101 during offline resolution of `duckdb`. |
| `cargo tree --offline --locked -p kix-kernel --edges normal` from `runtime/` | Exited 101 during offline resolution of `duckdb`. |
| `cargo test --offline --locked --workspace` from `runtime/` | Exited 101 during offline resolution of `duckdb`. |
| `cargo clippy --offline --locked --workspace --all-targets -- -D warnings` from `runtime/` | Exited 101 during offline resolution of `duckdb`. |
| `cargo generate-lockfile --offline`, `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings` and `cargo tree --offline --locked -p kix-kernel --edges normal` in a temporary workspace of the copied `kix-kernel` and `kix-types` crates | All passed. The kernel ran 139 tests, Clippy reported zero warnings and the only normal dependency was `kix-types`. The temporary workspace was cleaned up. |
| `git rev-parse`, `git hash-object` and scoped `git diff HEAD --exit-code` | Before and after, the locked blobs matched `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20`. The frozen tree matched `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`. |
| `python3.12 -B -` checking the frozen tree against `git ls-tree -rz HEAD -- reference/v0.3-rc1` and the index prefix against `git show HEAD:<index path>` | All 108 tracked frozen blobs and the full frozen file inventory matched. The index preserved byte-for-byte all 438 original write entries and 36 earlier read pairs, with three new rows and nine new observations. |
| `git diff --check` and `git status --short --untracked-files=all` | Whitespace check passed. The worktree contains only the seven changed paths listed above. |

## Deviations and remaining verification

- The supervisor's network restriction superseded the startup fetch. The
  cached `origin/main` and branch HEAD matched the design base. Remote
  freshness is unverified.
- The broader discovery excluded
  `AdmissionFsmTests.test_loopback_rejects_fsm_names_and_matches_published_admit`
  under the supervisor's network restriction. The separate HTTP workflow step
  and unrelated storage, Move and ZK jobs were outside the local checks.
- The full workspace Cargo commands require a local registry with the locked
  dependencies. A2 review and exact-head hosted CI remain with the supervisor.

## Scope

The replay found no contract violations or contract-undefined behavior. This is
source-informed evidence for synthetic in-memory fixtures. External
`kix-commerce-apps` acceptance remains `UNVERIFIED`. Product policy, provider
facts, privacy, legal and accounting treatment, and economic finality remain
`UNDETERMINED`. Production authentication, durability, live funds, provider
calls and chain finality are outside the test coverage.

[Checkpoint matrix and replay](../../docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#original-booking-and-current-holder-after-resale)
