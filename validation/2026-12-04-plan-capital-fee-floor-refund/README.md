# Capital fee floor refund builder validation

The task input for `plan-capital-fee-floor-refund` is the supervisor's node brief
and design plan from planner run `1796335236`. The node has no issue or
`docs/tasks/` document. The named predecessors are
`k-stage6-economics-reference`, `plan-capital-payee-order-recovery` and
`plan-plan-capital-companion-evidence-index`.

`agent/kix-plan-capital-fee-floor-refund` started clean at
`59c23dab9f660653a7ad9ad0a962bddb70bd1e14`, equal to the observed local
`origin/main`. The supervisor's offline rule took precedence over the startup
fetch. Remote main freshness is unverified.

## Existing coverage and added evidence

| Requirement | Coverage before this node | Evidence added |
| --- | --- | --- |
| Fee floor and omitted zero faces | Sufficient for the arithmetic rule. `reference/settlement_f01_f03/test_primary_fee_split.py::PrimaryFeeSplitPfC02Tests.test_boundary_goldens`. | Both histories authenticate the pinned synthetic `fee-1` at 300 bps and check the actual payee sets across the 33/34 KRW boundary. |
| Fully backed commit and full distribution | Partial for this composition. `reference/credit_advance_f04/test_capital_fully_held_statement.py::CapitalFullyHeldStatementTests.test_fully_held_statement` checks a fully cash-backed commit. `reference/settlement_f01_f03/test_settlement_multi_payee_refund.py::RefundReservationPerPayeeTests.test_g_reservation_at_full_distribution_is_all_recovery` checks recovery after full distribution at a different gross. | The replay checks the commit cash, the exact per-payee distribution effect, every refund row, full gross refund face and zero acceptance. |
| Literal frozen face and unchanged draw | Sufficient for literal journal retention. `reference/credit_advance_f04/test_settlement_credit_boundary.py::SettlementCreditBoundaryTests.test_credit_journal_stores_the_literal_face`. The 33/34 KRW history pair was uncovered. | The observer compares the offer argument to the live claim. All three checkpoints verify both credit views, the four accepted entries and the frozen face. Exposure stays drawn 1, repaid 0 and outstanding 1 KRW. |
| Wrong but balanced recovery | Partial. `reference/credit_advance_f04/test_capital_payee_order_recovery.py::CapitalPayeeOrderRecoveryTests.test_swapped_payee_attribution` tests other amounts and payees. | `test_extra_krw_assigned_to_organizer` shifts the platform KRW to the organizer in detached replayed rows. The gross sum and face conservation still pass. The same row comparator used by the positive replay rejects the change. |
| Indexed 33/34 KRW histories | Uncovered. The companion validator already checks pack membership and pointer association. | `test_complete_index` checks 38 families, 519 entries, 231 supplemental observations and 12 supporting entries. `test_fee_floor_refund_crossed_result_references` rejects swapped successful result pointers even though both resolve. |

[Field guide](../../docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-fee-floor-refund) · [Companion index](../../docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#fee-floor-refund)

## Changed paths

- `docs/README.md`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`
- `reference/credit_advance_f04/fixtures/capital_fee_floor_refund_vectors_v1.json`
- `reference/credit_advance_f04/test_capital_companion_evidence_index.py`
- `reference/credit_advance_f04/test_capital_fee_floor_refund.py`
- `validation/2026-12-04-plan-capital-fee-floor-refund/README.md`

## Commands and results

Commands used Python 3.12.15 and Cargo 1.98.1. The Python commands ran from
the repository root. In the table, `$f04` is `reference/credit_advance_f04`.

| Command | Actual result |
| --- | --- |
| `git status --short --branch`, `git rev-parse HEAD origin/main` | The worktree started clean on the requested branch. Both local refs resolved to the base above. |
| Inline `PYTHONPATH=reference/credit_advance_f04 python3.12 -B -` using `replay_scenario_with_state` and `canonical` | Wrote 79,576 canonical bytes. Gross 33 distributed 33 KRW to the organizer. Gross 34 distributed 33 KRW to the organizer and 1 KRW to the platform. Refund faces were 33 and 34, with zero mock acceptance in each case. |
| Inline `PYTHONPATH=reference/credit_advance_f04 python3.12 -B -` using index `_pin` | Appended two entries with matching input and output pins. Before append, serialization reproduced the original index bytes. |
| `python3.12 -B -m unittest discover -s "$f04" -t "$f04" -p test_capital_fee_floor_refund.py` | 2 passed before and after deferring the fixture import. |
| `python3.12 -B -m unittest discover -s "$f04" -t "$f04" -p test_capital_companion_evidence_index.py` | 38 passed, including the crossed-result control. |
| First `python3.12 -B -m unittest discover -s "reference/$suite" -t "reference/$suite"` loop for `settlement_f01_f03`, `credit_advance_f04` and `economics` | Settlement passed 225 tests. F04 exited 1 during discovery because the new top-level economics import prepended the sibling directory containing another `test_restore_fingerprint_equivalence`. Economics was skipped by the loop. |
| Inline `python3.12 -B -` using `unittest.defaultTestLoader.discover` on F04 after the import fix | Discovered 385 tests. |
| Rerun of the three-suite discovery loop after the import fix | Passed. Settlement 225, F04 385 and economics 99 tests. |
| `python3.12 -B "scripts/check_$check.py"` and the same with `--self-test` for `docs_index`, `ci_test_discovery`, `settlement_evidence_map`, `credit_evidence_map` and `primary_price_fee_evidence_map` | All ten invocations passed. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture gate passed. All 7 checker tests passed. |
| `cargo fmt --all -- --check` in `runtime/` | Passed. |
| `cargo test -p kix-kernel --locked --offline`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings`, `cargo tree -p kix-kernel --edges normal --locked --offline`, `cargo test --workspace --locked --offline`, and `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` in `runtime/` | Each exited 101 during dependency resolution. The offline registry index lacks `duckdb`, required by `kix-analytics-audit`. |
| `python3.12 -B scripts/check_cargo_offline_cache.py --require` | Exit 1. The cache contains 16 of 378 registry archives. |
| Inline `python3.12 -B -` using `TemporaryDirectory`, `copytree`, `diff -qr` and the original Cargo lock entries | Six copied crate trees matched their originals byte for byte. The isolated workspace used their original lock entries and was removed after verification. |
| `cargo test -p kix-kernel --locked --offline --quiet` in the isolated workspace | 139 passed. |
| `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings` in the isolated workspace | Passed. |
| `cargo tree -p kix-kernel --edges normal --locked --offline` in the isolated workspace | Passed. The sole normal kernel dependency was `kix-types`. |
| `cargo test --workspace --locked --offline --quiet` in the isolated workspace | 332 passed across six crates. |
| `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` in the isolated workspace | Passed. |
| `python3.12 -B scripts/verify_commerce.py --report <temporary-directory>/commerce.json` | `PASS`, `CALCULATION_ONLY`, zero external calls and zero ledger mutations. |
| `git hash-object` before editing and `git hash-object --no-filters` afterward, `git ls-tree -r HEAD -- reference/v0.3-rc1`, sorted `find`/SHA-256 manifest, `sha256sum` on the source and new pack, and `git diff HEAD --exit-code` on protected paths | Both locked blobs and the sorted 108-file manifest matched before and after. The source and pack matched their pins. The protected paths, including contracts, CI, task documents and `.aiops/`, produced an empty diff. |
| `git diff --check`, `git status --short --untracked-files=all` and inline `python3.12 -B -` using `git show HEAD:<index>` and `git status --porcelain=v1 -z --untracked-files=all` | Eight expected paths and clean whitespace. Removing the appended family reproduced the prior index byte for byte. |
| `python3.12 -B scripts/check_docs_index.py` and `git diff --check` after recording results | Both passed. |

## Protected bytes and pins

| Path | Identity |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/**` | Sorted 108-file SHA-256 manifest digest `45ec1688d8af35fe409e17a59980d80754704731b67420fb7c1bdbed9618193b` |
| `reference/economics/support.py` | SHA-256 `f65319deba81ed5b5216b6995d18547448e0762369142ea449a3e84205ec4c69` |
| `capital_fee_floor_refund_vectors_v1.json` | SHA-256 `3092779e6e212227312214985022ae90297b81c45906a65123265ebf2ebe2251`, Git blob `4d961723a62d1d61a5f09fc87d6641c169d1f921` |

## Deviations and delivery gates

The fixture and index follow the supplied design. The replay imports economics
support inside the test method, following the existing F04 discovery pattern.
The full Rust workspace test and lint gate remains open. The offline fallback
covered `kix-types`, `kix-feature-semantics`, `kix-feature-ir`, `kix-kernel`,
`kix-kernel-v5` and `kix-delegated-exec`. Full-workspace checks involving
`kix-analytics-audit` and `kix-bcs1` are pending on a host with the locked cache.

The replay surfaced zero explicit contract violations and zero additional
contract-undefined behavior. It provides source-informed, in-memory Class B
evidence through obligation binding. Collection, repayment, real providers,
external payment execution, production runtime and legal compliance are
outside verification. Product fee policy and payee priority are
`UNDETERMINED` with Astra. Legal liability is `UNDETERMINED` with the User and
legal counsel. External `kix-capital` acceptance is `UNVERIFIED`.

This handoff is an uncommitted worktree at the base SHA. Implementation,
final task and merge commit SHAs are unavailable. A2 non-author review and
exact-head KTX kernel and KIX protocol verification remain supervisor gates.
Both hosted run IDs, statuses and conclusions are unavailable. Post-merge
verification is inapplicable at this handoff.
