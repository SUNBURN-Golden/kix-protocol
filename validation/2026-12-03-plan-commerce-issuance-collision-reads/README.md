# Cross-order issuance collision reads

Task `plan-commerce-issuance-collision-reads`. The task input was the supplied
node and design from planner run `1796250250`. The local planner record was
`/workspace/kix-run/logs/planner_1796250250_codex0.last.md`. There was no task
issue or repository task document for this node.

| Revision | Evidence |
|---|---|
| Cached `origin/main`, task base and starting branch HEAD | `15f3a835a0ae7be93eb93afe0fa104b9f7767ce3` on `agent/kix-plan-commerce-issuance-collision-reads`. The local base matched the plan. Remote freshness was unverified under the supervisor's network restriction. |
| Implementation and final task head | The implementation is in the working tree. The branch HEAD remains at the base. |
| KTX kernel verification | Exact-head run ID, status and conclusion are pending a supervisor commit and CI. |
| KIX protocol verification | Exact-head run ID, status and conclusion are pending a supervisor commit and CI. |
| Merge commit and post-merge main CI | Pending any authorized merge. |
| A2 non-author exact-head review | Pending the final task head. |

## Coverage

| Requirement | Existing coverage | Added evidence |
|---|---|---|
| Distinct and colliding issuance writes | Sufficient. `CommerceCrossOrderIssuanceVectorTests.test_complete_output_bytes_and_references` checks complete receipts and refusal, the pinned checkpoint and both diagnostic snapshots. | `CommerceGateDispatchTests.test_issuance_collision_reads` replays the same 16 steps and each branch write through the socket-free gate, including the `reuse-primary` refusal. |
| Booking phase, payment reference, slot and issue identity | Partial. `test_reused_slot_booking_reads` covers checkout through the local-call booking transport in a different history. | The two routed booking replies match the branch diagnostics and explicitly check `order-2`, `reserve-2`, the payment reference and the slot/right relationship. |
| Holder visibility, ownership and zero consumption | Partial. `test_transfer_recovery_and_holder` covers holder and nonholder route behavior. The cross-order write vectors cover zero consumption. | Both branches check buyer-2's complete right view with `ticket.reservation_id="reserve-1"`, buyer-3's complete 404 for the same right, both null consume IDs and zero `consume` journal entries. |
| Read purity and transport scope | Partial. Prior read suites verify purity and grants for other histories. | Replay compares canonical state and complete journals across each of the six requests. The fixture records before/after digests for all five journals. The validator checks the exact published manifest and route tuple, actors, subjects, grants and missing-binding status. |
| Wrong-booking control | Uncovered for these reads. | `test_issuance_collision_rejects_wrong_booking` attaches `issue-1` to `reserve-2` in a detached copy, recomputes both fixture pins and requires the ownership error against the pinned branch outcome. It then validates the original. |

## Changed paths

- `reference/booking_resale_admission/fixtures/commerce_issuance_collision_reads_v1.json`
- `integration_gate/test_offline_limits.py`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`
- `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/README.md`
- `validation/2026-12-03-plan-commerce-issuance-collision-reads/README.md`

## Commands and results

Python checks ran with Python 3.12 and `PYTHONPATH=.` from the repository root.
In the table, `$bra` stands for `reference/booking_resale_admission`.

| Command | Observed result |
|---|---|
| `git status --short --branch` and `git rev-parse origin/main HEAD` | Clean branch at start. Both refs resolved to the recorded base at start and end. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p test_commerce_cross_order_issuance_vectors.py` | 1 passed. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_issuance_collision_reads` | First attempt errored because fixture generation stopped on a canonical JSON state string. After decoding that string and writing the fixture, the replay passed. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p test_commerce_companion_evidence_index.py` | 31 passed, including the wrong-booking rejection and validation of the original index. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 44 passed. |
| `python3.12 -B -` with `unittest.defaultTestLoader.discover(bra, top_level_dir=bra)` and the two previously run modules excluded | 1,093 passed out of 1,125 discovered. The two narrow runs cover the other 32, including the full Commerce subset. The broad run includes the existing admission loopback test. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p test_commerce_calculation_client.py` | 7 passed. Child processes in the earlier broad run had created ignored bytecode. Removed those generated files, including five under the frozen reference path, before this rerun. |
| `python3.12 -B scripts/check_docs_index.py` and the same command with `--self-test` | Both passed. The index scanned 529 files, indexed 494 and allowlisted 35. |
| `node --test --test-name-pattern='published read binding lookup' sdk/conformance/conformance.test.mjs` | 1 passed. |
| `npm --prefix sdk run conformance` and `npm --prefix sdk run verify-compat` with `npm_config_offline=true` | 45 conformance tests passed. Compatibility verdict `ok: true` for `read-model-reference-1`. |
| `python3.12 -B scripts/check_openapi_contract.py`, `python3.12 -B scripts/check_integration_gate_openapi.py`, `python3.12 -B scripts/check_sdk_client.py`, `python3.12 -B scripts/check_read_model_source_map.py`, `python3.12 -B scripts/check_ci_test_discovery.py`, each also run with `--self-test` | All ten checks passed. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture gate passed. All 7 architecture tests passed. |
| `cargo fmt --all -- --check` from `runtime/` | Passed. |
| `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, `cargo tree --offline --locked -p kix-kernel --edges normal`, `cargo test --offline --locked --workspace`, `cargo clippy --offline --locked --workspace --all-targets -- -D warnings` from `runtime/` | Each exited 101 during offline resolution. The local registry lacks `duckdb`, required by workspace member `kix-analytics-audit`. |
| `python3.12 -B scripts/check_cargo_offline_cache.py --require` | Exit 1. The cache contained 16 of 378 locked registry archives and lacked `duckdb`. |
| `cargo generate-lockfile --offline`, `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, `cargo tree --offline --locked -p kix-kernel --edges normal` in a temporary workspace containing copies of `kix-kernel` and `kix-types` | All passed. The kernel ran 139 tests. Clippy had no warnings and the sole normal dependency was `kix-types`. The temporary workspace was removed. |
| `git ls-tree HEAD`, `git hash-object`, `git diff HEAD --exit-code`, and `git ls-files --others` scoped to the protected paths | Before and after, the two kernel blobs matched: `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20`. The frozen tree was `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`. The final check found no protected edits or untracked files. |
| `python3.12 -B -` comparing working tree bytes with `git ls-tree -rz HEAD -- reference/v0.3-rc1` and the previous companion index with `git show HEAD:<index path>` | All 108 frozen tracked blobs matched. The append preserved the bytes for all 438 write entries and the prior 34 read pairs, then added 2 read pairs with 6 observations. |
| `git diff --check` and `git status --short` | Clean whitespace check and the seven task paths listed above. |

## Deviations and outstanding verification

- The supervisor's network restriction superseded the startup fetch. The
  cached main and task branch matched the plan base.
- CI-style booking/resale/admission discovery used the completed narrow modules
  once and ran every remaining test in one pass. The dedicated HTTP/readiness
  workflow step and unrelated Move, ZK, and storage jobs were outside the local
  touched-path checks. No external endpoints were contacted.
- Workspace Cargo tests, workspace Clippy and the workspace-context kernel
  checks remain pending a host with the locked registry archives. The temporary
  two-crate workspace provided separate kernel coverage.
- Publication, A2 review and both exact-head CI results remain with the
  supervisor. No merge commit exists for this worktree delivery.

## Scope

The replay found no contract violations or contract-undefined behavior.
The producer-side evidence covers synthetic in-memory fixture reads. Booking
retains grant `none` and `HOLD_SEMANTIC`. Holder-scoped resale retains grant
`local fixture resale reads only`. Missing bindings retain `NOT_BOUND`.
External `kix-commerce-apps` acceptance remains `UNVERIFIED`. Product policy,
provider facts, privacy, legal and accounting treatment, and economic finality
remain `UNDETERMINED`. The replay supplies no production authentication,
durability, live payment or chain evidence.

[Companion index and replay](../../docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#reads-after-a-cross-order-issuance-id-collision)
