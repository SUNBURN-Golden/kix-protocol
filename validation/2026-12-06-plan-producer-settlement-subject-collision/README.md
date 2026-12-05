# Settlement subject collision validation

Task `plan-producer-settlement-subject-collision` uses the supplied node and
design from planner run `1796509055`. The node has no task issue or
`docs/tasks/` document. Starting HEAD on
`agent/kix-plan-producer-settlement-subject-collision` and cached
`origin/main` both resolved to `5ac753cdecc5b6e500fda9ab405a81b6d481a13d`.
The supervisor's local-only instruction superseded the fetch step.

## Coverage

| Requirement | Existing coverage | Added evidence |
| --- | --- | --- |
| Four-field binding lookup and grants | Sufficient. SDK `published read binding lookup` resolves the published inventory. | SDK `settlement subject collision` ties the two vector cases to those bindings, verifies both manifests with their own gate inputs, and checks that the companion sits outside the manifests and profiles. |
| Read shape, status, journal cuts and query digests | Partial. Gate `test_paired_settlement_read_phases` checks both routes against the same claim. | Gate `test_settlement_subject_collision` validates the actual collision requests and HTTP 200 replies using the pinned schemas or observed envelope. It checks each digest from the actual request and each route's settlement cut at position 8. |
| Select the correct claim when both IDs match the input literal | Uncovered. The phase companion reaches a single claim via both routes. | On the same gate, four first acceptances commit the second settlement. Both replies identify the expected settlement, trade, movement, and nested claim. |
| Reject same-phase, same-gross claim swaps | Uncovered. The phase companion swaps whole views across different phases. | Both detached claim-only swaps pass the receiving envelope check and preserve all fields outside the claim. The same assertion used on genuine replies rejects both swapped identities. |
| Zero journal appends | Sufficient for the snapshot mechanism in `test_paired_settlement_read_phases`. | The same helper compares canonical state and full journals immediately around each collision read for reservation, resale, settlement, admission, and credit. |

## Observed fixture results

| Request subject | HTTP status | Settlement and nested claim ID | Outer and nested trade ID |
| --- | --- | --- | --- |
| Local-call `body.settlement_id = "list-1"` | 200 | `list-1` | `trade-collision-2` |
| Resale `listing_id = "list-1"` | 200 | `settle-read-1` | `list-1` |

Both views were `COMMITTED` with gross 8,000 KRW and
`funds_executed: false`. Each read appended zero journal entries. The local
view's movement was `move-collision-2` and the resale view's movement was
`move-read-1`. The resale watermark was verified with the same gate's live
fixture generation and token.

The two published bindings matched their fixture contracts. No explicit
contract violation surfaced. The same-position collision is a source-informed
fixture characterization. Production visibility, privacy, provider facts,
legal and accounting effects, and economic finality remain `UNDETERMINED`.
External Commerce acceptance remains `UNVERIFIED`.
`read-model-reference-1` retains `HOLD_SEMANTIC` with grant `none`.
`commerce-resale-read-transport-1` grants `local fixture resale reads only`.

## Local verification

Python 3.12.15, Node 24.22.1, and Cargo 1.98.1.

| Command | Result |
| --- | --- |
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.SettlementReadPhaseTests.test_settlement_subject_collision` | Passed on both runs |
| `node --test --test-name-pattern='settlement subject collision' sdk/conformance/conformance.test.mjs` | Passed on both runs |
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.SettlementReadPhaseTests` | 3 passed |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 65 passed, including the final rerun |
| `npm --prefix sdk run conformance` | 55 passed. The suite also passed with its `python3` subprocesses pinned to Python 3.12.15 via a temporary PATH entry. |
| `npm --prefix sdk run verify-compat` | Passed for `read-model-reference-1` against its archived gate input |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | Passed for the resale manifest against its published gate input |
| `python3.12 -B -m unittest integration_gate.test_http_gate readiness.test_faults` | 156 passed. The suite emitted a `ResourceWarning` for an unclosed text file. |
| `python3.12 -B <checker> [--self-test]`, using the 69 invocations from the protocol workflow's stdlib document step and both modes of `check_openapi_contract.py`, `check_integration_gate_openapi.py`, and `check_sdk_client.py` | 75 passed, including both modes of `check_docs_index.py` and `check_ci_test_discovery.py` |
| `python3.12 -B -m unittest discover -s reference/<suite> -t reference/<suite>`, in workflow order | `settlement_f01_f03` passed 225 tests. Stopped the sweep during `booking_resale_admission` with exit 130 after several minutes of discovery and testing. |
| `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=reference/booking_resale_admission python3.12 -B -m unittest test_resale_fsm test_commerce_bound_resale_vectors` | 21 passed |
| `python3.12 -B scripts/verify_commerce.py --report <scratch>/commerce.json` | Passed with zero external calls |
| `python3.12 -B scripts/verify_canonical.py --report <scratch>/canonical.json` | Passed |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture gate passed and 7 tests passed |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Passed |
| `cargo test --offline --manifest-path runtime/Cargo.toml -p kix-kernel --locked` | Exit 101. Offline workspace resolution could not find `duckdb` for `kix-analytics-audit`. |
| `cargo clippy --offline --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --locked -- -D warnings` | Exit 101, same dependency gap |
| `cargo tree --offline --manifest-path runtime/Cargo.toml -p kix-kernel --edges normal --locked` | Exit 101, same dependency gap |
| `cargo test --offline --manifest-path runtime/Cargo.toml --workspace --locked` and `cargo clippy --offline --manifest-path runtime/Cargo.toml --workspace --all-targets --locked -- -D warnings` | Both exited 101, same dependency gap |
| `git archive HEAD runtime/crates/kix-kernel runtime/crates/kix-types rust-toolchain.toml`, then `cargo generate-lockfile --offline` and the three `-p kix-kernel` commands above in a temporary two-crate workspace, using its manifest | Lockfile generated, 139 kernel tests passed, Clippy passed, and the normal dependency tree contained only `kix-types` under `kix-kernel` |
| `git diff --check`, protected path hashes, and final worktree path inventory | Passed |

## Protected paths and handoff

| Path | Check | Value before and after |
| --- | --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | `git hash-object --no-filters` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `git hash-object --no-filters` | `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | `git ls-tree -rz HEAD` and `git hash-object --no-filters --stdin-paths` over all 108 worktree files | Every blob matches the base tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` |

Changed paths

- [Collision vector](../../sdk/conformance/vectors/commerce-settlement-subject-collision.vectors.json)
- [Offline gate test](../../integration_gate/test_offline_limits.py)
- [SDK conformance test](../../sdk/conformance/conformance.test.mjs)
- [Read transport handoff](../../docs/status/COMMERCE_RESALE_READ_TRANSPORT.md)
- [Documentation index](../../docs/README.md)
- `validation/2026-12-06-plan-producer-settlement-subject-collision/README.md`

The replay follows the supplied design. Verification used cached
`origin/main` and an isolated kernel run because network access for fetch
and dependency downloads was outside the builder session. The broader
reference sweep was partial. Its directly relevant resale suites passed
separately. Subprocesses generated ignored Python bytecode caches during the
broader checks. The caches were removed and the archived directory was
checked against the base file inventory and raw blobs. CLI bootstrap,
storage probes, Move, ZK, and Sui localnet are outside this changed-path
evidence. The worktree is ready for supervisor handoff. Implementation
and final task SHAs await a supervisor commit. Non-author A2 review and the
required exact-head KTX and KIX CI run IDs, statuses, and conclusions are
pending a published head. Merge SHA, merge-commit lock verification, and
post-merge workflow results are inapplicable at this handoff.
