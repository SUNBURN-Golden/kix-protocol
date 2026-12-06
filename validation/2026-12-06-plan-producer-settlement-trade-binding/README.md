# Settlement trade binding validation

Task `plan-producer-settlement-trade-binding` uses the node and design supplied
from planner run `1796535350`. The task has no issue or `docs/tasks/` document.
The starting and final local branch HEAD on
`agent/kix-plan-producer-settlement-trade-binding` and cached `origin/main`
were `dbfe6628e015e1c077838b8a4c5016b8dd994fd2`. The supervisor's local-only
instruction superseded `git fetch origin main`. The patch is in the worktree
and its implementation and final task SHAs await the supervisor's commit.

## Coverage

| Requirement | Existing coverage | Added evidence |
| --- | --- | --- |
| Exact exception and ordinary equality | Partial. `integration_gate/test_http_gate.py::test_qualified_settlement_binding_preserves_distinct_trade_id` covers the exact fixture tuple over loopback. `integration_gate/test_offline_limits.py::SettlementReadPhaseTests.test_paired_settlement_read_phases` covers ordinary equality for `list-1`. | Both positives now use one replay family with the same organizer and match both reads to their full committed receipt view. |
| Reject each independent ID substitution after binding and commit | Uncovered. `integration_gate/test_http_gate.py::test_unrelated_settlement_binding_is_not_visible` checks an unrelated trade over loopback. `integration_gate/test_offline_limits.py::SettlementReadPhaseTests.test_settlement_subject_collision` checks distinct subject selection. | `test_settlement_trade_binding` verifies each `BOUND` listing and committed settlement, then compares the local-call claim with the commit receipt and checks the dedicated route's complete 404 body. The SDK matrix checks the isolated substitutions and the equality control. |
| Preserve five machine journals | Sufficient for the snapshot mechanism in `test_paired_settlement_read_phases` and `test_settlement_subject_collision`. | The same helper compares canonical state and full exported journals around each of the ten requests, including all three refusals. |
| Use both pinned bindings and retain their grants | Sufficient for the published inventory in SDK `published read binding lookup` and `paired settlement read phases`. | SDK `settlement trade binding` pins both routes using their four-field keys, verifies each manifest with its indexed gate input, and checks the companion's absence from both manifests and profiles. |

## Observed fixture results

| Case | Listing ID | Settlement ID | Trade ID | By listing ID | By settlement ID |
| --- | --- | --- | --- | --- | --- |
| Exact exception | `listing-A` | `settle-resale` | `trade-resale-A` | 200 | 200 |
| Listing only | `listing-B` | `settle-resale` | `trade-resale-A` | 404 `NOT_FOUND` | 200 |
| Settlement only | `listing-A` | `settle-resale-B` | `trade-resale-A` | 404 `NOT_FOUND` | 200 |
| Trade only | `listing-A` | `settle-resale` | `trade-resale-B` | 404 `NOT_FOUND` | 200 |
| Ordinary equality | `listing-B` | `settle-resale` | `listing-B` | 200 | 200 |

Every setup write returned HTTP 200 with `duplicate: false`. Every case ran
on a fresh gate. The reads used actor `organizer-1` and preserved the states
and journals of reservation, resale, settlement, admission, and credit. Each
successful reply returned the full `COMMITTED` view matching the receipt,
with movement `mv-resale`, the expected settlement and trade IDs in the
claim, 12,000 KRW in synthetic confirmed cash, and `funds_executed: false`.
Each 404 returned exactly `{"error":"NOT_FOUND","rejected":true}`.
`commerce-resale-read-transport-1` grants `local fixture resale reads only`.
`read-model-reference-1` retains `HOLD_SEMANTIC` with grant `none`.

The observed results match the [published decision](../../docs/decisions/COMMERCE_RESALE_READ_TRANSPORT.md).
The tests found zero contract violations or contract-undefined behaviors
in these cases. Production visibility, privacy, legal and accounting effects,
provider facts, and economic finality remain `UNDETERMINED`. External Commerce
acceptance remains `UNVERIFIED`.

## Local verification

Python 3.12.15, Node 24.22.1, and Cargo 1.98.1.

| Command | Result |
| --- | --- |
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.SettlementReadPhaseTests.test_settlement_trade_binding` | Passed, including all five case replays. |
| `node --test --test-name-pattern='settlement trade binding' sdk/conformance/conformance.test.mjs` | Passed. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 69 passed. |
| `PYTHONDONTWRITEBYTECODE=1 npm --prefix sdk run conformance` | 57 passed. The rerun with `python3` on a temporary PATH entry pointing to Python 3.12.15 also passed all 57 tests. |
| `npm --prefix sdk run verify-compat` | Passed for `read-model-reference-1` against the archived gate input. |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1 --integration-gate-input docs/contracts/openapi/kix-protocol.integration-gate.openapi.json` | Passed for `commerce-resale-read-transport-1` against the published gate input. |
| `python3.12 -B -m unittest integration_gate.test_http_gate readiness.test_faults` | 156 passed. The suite emitted a `ResourceWarning` for an unclosed text file. |
| `python3.12 -B <checker> [--self-test]` for the 69 protocol workflow document invocations plus both modes of `check_openapi_contract.py`, `check_integration_gate_openapi.py`, and `check_sdk_client.py` | The first command extractor stopped before running any checkers because it omitted two invocations under `validation/`. The corrected extraction ran all 75 with exit 0, including both modes of `check_docs_index.py` and `check_ci_test_discovery.py`. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B -m unittest discover -s reference/settlement_f01_f03 -t reference/settlement_f01_f03` | 225 passed. |
| `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=reference/booking_resale_admission python3.12 -B -m unittest test_resale_fsm test_commerce_bound_resale_vectors` | 21 passed. |
| `python3.12 -B scripts/verify_commerce.py --report <scratch>/commerce.json` | Passed with zero external calls. |
| `python3.12 -B scripts/verify_canonical.py --report <scratch>/canonical.json` | Passed. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | The architecture gate passed, and all 7 tests passed. |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Passed. |
| `cargo test --offline --manifest-path runtime/Cargo.toml -p kix-kernel --locked` | Exit 101. The workspace cache lacks `duckdb`, required by `kix-analytics-audit`. |
| `cargo clippy --offline --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --locked -- -D warnings` | Exit 101, same workspace dependency. |
| `cargo tree --offline --manifest-path runtime/Cargo.toml -p kix-kernel --edges normal --locked` | Exit 101, same workspace dependency. |
| `cargo test --offline --manifest-path runtime/Cargo.toml --workspace --locked` and `cargo clippy --offline --manifest-path runtime/Cargo.toml --workspace --all-targets --locked -- -D warnings` | Both exited 101, same workspace dependency. |
| `git archive HEAD runtime/crates/kix-kernel runtime/crates/kix-types rust-toolchain.toml`, then `cargo generate-lockfile --offline --manifest-path runtime/Cargo.toml` and the three `-p kix-kernel` commands above in a temporary two-crate workspace | Lockfile generated, kernel tests and Clippy passed, and the normal dependency tree showed `kix-types` as the sole dependency. |
| `git diff --check`, protected path hashes, and final changed-path inventory | The first inventory found seven generated `.pyc` files under the historical fixture. Removed those files and their empty cache directory, then reran the checks. All 108 original fixture paths and raw blobs matched the base. |

## Protected paths and handoff

| Path | Check | Value before and after |
| --- | --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | `git hash-object --no-filters` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `git hash-object --no-filters` | `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | `git ls-tree -rz origin/main` and `git hash-object --no-filters --stdin-paths` | All 108 worktree paths and raw blobs match base tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`. |

Changed paths

- [Trade binding vector](../../sdk/conformance/vectors/commerce-settlement-trade-binding.vectors.json)
- [Socket-free gate test](../../integration_gate/test_offline_limits.py)
- [SDK conformance test](../../sdk/conformance/conformance.test.mjs)
- [Read transport handoff](../../docs/status/COMMERCE_RESALE_READ_TRANSPORT.md)
- [Documentation index](../../docs/README.md)
- `validation/2026-12-06-plan-producer-settlement-trade-binding/README.md`

The replay follows the supplied design. The Rust cache limitation required the
isolated kernel check. Reference testing covered the settlement suite and the
resale modules closest to the change. CLI bootstrap, storage probes, Move,
ZK, Sui localnet, and external services were outside the local checks.
Non-author A2 review and exact-head KTX and KIX protocol workflow run IDs,
statuses, and conclusions await a published head. Merge SHA, merge-commit
lock verification, and post-merge CI are inapplicable to the builder handoff.
