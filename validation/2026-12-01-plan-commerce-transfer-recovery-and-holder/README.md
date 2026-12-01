# Commerce resale transfer receipt recovery and holder reads

Task `plan-commerce-transfer-recovery-and-holder` uses the supervisor-supplied
node specification and design as its task document. The local planner result
`planner_1796054014_codex0.last.md` corroborates the objective and acceptance
criteria. At entry, the worktree
HEAD and cached `origin/main` were both
`c1899fc0118897ca88700a813e214fe0e0577137`. The supervisor's network restriction
precluded fetching main, so remote freshness is unverified. The delivery is a
working-tree patch. The implementation and final delivery commit SHAs, A2
non-author review, and exact-head KTX and KIX CI remain supervisor-side gates.

## Coverage

| Requirement | Existing coverage | Added coverage |
|---|---|---|
| Original write identity, one attempt, caller `UNKNOWN` | Sufficient for the historical write in `CommerceTransferLostReplyTests.test_both_losses_have_the_same_caller_observation`. | `CommerceGateDispatchTests.test_transfer_recovery_and_holder` checks the same caller record and historical journal deltas at the in-process gate, including zero and one target dispatches. |
| Recover the complete original market-accept receipt | `CommerceFixtureTupleTests.test_market_full_receipts` covers the complete market golden. `CommerceGateDispatchTests.test_resale_commit_recovery_handoff` and `test_refund_receipt_recovery` cover recovery for settlement writes. | The new replay verifies bare `UNKNOWN` before dispatch. After dispatch it passes the signed resale cut verbatim on the same gate and compares the recovered receipt with both the withheld receipt and the pinned market golden. |
| Holder visibility for both buyers | Partial in `test_http_gate.py`'s `test_bound_companion_visibility_freshness_and_nonmutation` and the historical transfer's direct FSM view. | Both buyer requests follow the published `get_right` route. The replay checks the complete holder reply and the exact 404 response for the other buyer on each history. |
| Retry fence and read integrity | Partial in the settlement recovery and bound resale tests. | The new replay checks literal `retry_granted=false` on all three recovery results and preserves complete state and journal snapshots of all five machines around each of the seven reads, including both refusals. |
| Companion navigation | The index lacked both transfer-loss histories. | `CommerceCompanionEvidenceIndexTests.test_complete_index` resolves both source pins, caller and producer references, published bindings, full receipt pointer and replay symbol. `test_transfer_recovery_and_holder_associations` rejects crossed holder replies, swapped buyer responses, a local-call binding substitution and a crossed receipt reference. |

## Verification

Commands ran from the repository root with Python 3.12.15, Node 24.22.1,
and Cargo 1.98.1. The temporary kernel workspace was created inside the
worktree's ignored `.local/` directory.

| Command | Result |
|---|---|
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.CommerceGateDispatchTests.test_transfer_recovery_and_holder` | Exit 0. One test passed, covering both loss histories and all seven reads. |
| `PYTHONPATH=reference/booking_resale_admission python3.12 -B -m unittest -v test_commerce_transfer_lost_reply test_commerce_companion_evidence_index` | Exit 0. 25 tests passed, including all four new detached association controls. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | Exit 0. 30 tests passed. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p 'test_commerce*.py'` with `bra=reference/booking_resale_admission` | Exit 0. 227 Commerce tests passed. |
| Python `unittest.defaultTestLoader.discover(root, top_level_dir=root)` for `reference/booking_resale_admission`, filtering out `test_commerce*` IDs and the one loopback test | Exit 0. The other 890 socket-free tests passed. The single excluded test was `test_admission_fsm.AdmissionFsmTests.test_loopback_rejects_fsm_names_and_matches_published_admit`. |
| `python3.12 -B scripts/$check.py` and the same with `--self-test` for `check_docs_index`, `check_ci_test_discovery`, `check_openapi_contract`, `check_integration_gate_openapi`, and `check_integration_gate_contract_evidence_map` | All exit 0. The docs index reached this record, CI discovery reached both edited suites, and the OpenAPI checks found 94 commands. |
| `python3.12 -B scripts/check_sdk_client.py` and the same with `--self-test` | Both exit 0. Checked 94 commands. |
| `npm --prefix sdk run conformance` | Exit 0. 38 tests passed. |
| `npm --prefix sdk run verify-compat` | Exit 0. Verified `read-model-reference-1`. |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | Exit 0. Verified the published resale transport manifest. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Both exit 0. The architecture check and seven architecture tests passed. |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Exit 0. |
| `cargo test --offline --manifest-path runtime/Cargo.toml -p kix-kernel --locked`, `cargo clippy --offline --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --locked -- -D warnings`, and `cargo tree --offline --manifest-path runtime/Cargo.toml -p kix-kernel --edges normal --locked` | Each exited 101 during workspace dependency resolution. The local index lacks `duckdb`, required by the unchanged `kix-analytics-audit` crate. |
| `cargo test --offline --manifest-path runtime/Cargo.toml --workspace --locked` and `cargo clippy --offline --manifest-path runtime/Cargo.toml --workspace --all-targets --locked -- -D warnings` | Both exited 101 at the same DuckDB dependency resolution step. |
| `diff -qr` on both temporary crate copies, `cargo generate-lockfile --offline --manifest-path "$scratch/Cargo.toml"`, and a Python `tomllib` comparison with `runtime/Cargo.lock` | All exit 0. The copies of `kix-kernel` and `kix-types` were byte-identical, with the same lock version and package entries. |
| `cargo test --offline --manifest-path "$scratch/Cargo.toml" -p kix-kernel --locked` | Exit 0. 139 kernel tests passed. |
| `cargo clippy --offline --manifest-path "$scratch/Cargo.toml" -p kix-kernel --all-targets --locked -- -D warnings` and `cargo tree --offline --manifest-path "$scratch/Cargo.toml" -p kix-kernel --edges normal --locked` | Both exit 0. The kernel's normal dependency tree contained only `kix-types`. |

KTX kernel verification and KIX protocol verification have no run ID, status,
or conclusion for this patch. The supervisor owns publication and subsequent
CI and review. No merge commit or post-merge result exists for this patch.

## Preservation

| Command | Result |
|---|---|
| `git rev-parse HEAD refs/remotes/origin/main` | Both refs were `c1899fc0118897ca88700a813e214fe0e0577137` before and after work. |
| `git hash-object runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Before and after, the blobs were `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20`, respectively. |
| `git rev-parse HEAD:reference/v0.3-rc1`, `git ls-files --others -- reference/v0.3-rc1`, and Python byte comparison with `git ls-tree -rz` and `git cat-file blob` | The reference tree was `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`. All 108 tracked files matched HEAD byte for byte and there were no untracked files in the tree. |
| `sha256sum` and `git hash-object` on the historical lost-reply fixture | SHA-256 `b3745176bb07970360d3cb180f52f9893fbf43b42c9d18843d838e2406dcc287`, Git blob `b7dc81e3f9e0058df946400826a7dd10a751f9bc`. |
| Python comparison of the companion index against `git show HEAD:docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json` | The two read pairs and their seven observations are the sole additions. The prior read pairs and all 19 write packs with 438 entries match HEAD. |
| `git diff --exit-code HEAD -- .aiops docs/tasks .github/workflows runtime reference/v0.3-rc1` and `git diff --check` | Both exit 0. |

## Changed paths

- `docs/README.md`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md`
- `integration_gate/test_offline_limits.py`
- `reference/booking_resale_admission/fixtures/commerce_transfer_recovery_and_holder_v1.json`
- `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`
- `validation/2026-12-01-plan-commerce-transfer-recovery-and-holder/README.md`

## Scope

The replay found no explicit contract violations or contract-undefined
behavior. The recovery evidence is source-informed and process-local.
External Commerce acceptance is `UNVERIFIED`. Product policy, provider
facts, legal and accounting effects, and economic finality are
`UNDETERMINED`. The replay makes no findings about cross-process
durability, live providers, real funds, public endpoints, Sui testnet or
mainnet, or production runtime.

The supervisor's network restriction excluded standalone HTTP and readiness
loopback checks. The Move, disposable-chain, and ZK workflow jobs were
outside the local check scope. The kernel-only Cargo fallback leaves full
workspace dependency resolution and verification to CI.
