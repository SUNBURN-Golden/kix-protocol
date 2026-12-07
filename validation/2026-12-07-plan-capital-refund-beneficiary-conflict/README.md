# Capital refund beneficiary conflict

Task `plan-capital-refund-beneficiary-conflict` uses the node specification and
design plan supplied in the builder request. It depends on
`plan-capital-refund-composition-vectors` and cites planner run `1796599592`.
The request supplies the loop-proposed node specification. There is no task
issue or document under `docs/tasks/`, and the planner log path was unavailable.

The starting worktree was clean on `agent/kix-plan-capital-refund-beneficiary-conflict`.
Its HEAD and cached `origin/main` both resolved to
`947978447a1883abda692004fb4bf49b66a80f7b`.

## Existing coverage and new evidence

| Requirement | Prior coverage | Evidence added |
| --- | --- | --- |
| Bind and accept 100,000 KRW with the original beneficiary | Sufficient in `CapitalRefundCompositionVectorTests.test_cumulative_refunds_remain_requester`. | The new replay checks all three original envelopes and snapshots against the pinned R2 history at the same cuts. |
| Refuse the second beneficiary and excess acceptance without mutation | Sufficient for the isolated errors in `SettlementRejectionAtomicityTests.test_bind_refund_beneficiary_conflict_leaves_no_trace` and `test_acceptance_exceeds_obligation_leaves_no_trace`. The combined path was uncovered. | The changed branch differs in one request field. Both refusals preserve the complete prior snapshot, including the settlement view, journal, canonical state and digest. Only `accept-30` appends a row after the fork. |
| Open external return, frozen F04 credit and shared exposure across the pair | Partial in `CapitalRefundCompositionVectorTests.test_settlement_actions_preserve_credit`. | The replay pins F03 balances independently of the receipts and compares the entire credit and exposure snapshots to the fork at every checkpoint. |
| Branch-specific result association at equal outstanding balances | Uncovered. | `CapitalCompanionEvidenceIndexTests.test_refund_beneficiary_conflict_crossed_results` checks exchanged pointers and exchanged payloads. The detached payload control recomputes both artifact pins. |

Both histories reuse the two mock observations from R2. The original binds
and accepts 100,000 KRW. The changed branch returns
`REFUND_BENEFICIARY_CONFLICT`, accepts 30,000 KRW, then returns
`REFUND_ACCEPTANCE_EXCEEDS_OBLIGATION`. At the end, face, accepted amount and PG
adjustment are each 100,000 KRW in the original and 30,000 KRW in the changed
branch. Both have zero refund outstanding and an open external return.
The frozen F04 claim has 100,000 KRW open and reserved, and the shared exposure
counts it once with 100,000 KRW drawn and outstanding, and zero repaid.

[Vector pack](../../reference/credit_advance_f04/fixtures/capital_refund_beneficiary_conflict_vectors_v1.json) · [Replay verifier](../../reference/credit_advance_f04/test_capital_refund_beneficiary_conflict.py) · [Settlement rejection verifier](../../reference/settlement_f01_f03/test_settlement_rejection_atomicity.py) · [Refund composition verifier](../../reference/credit_advance_f04/test_capital_refund_composition_vectors.py) · [Field guide](../../docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-refund-beneficiary-conflict) · [Companion index](../../docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#refund-beneficiary-conflict)

## Changed paths

- `docs/README.md`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`
- `reference/credit_advance_f04/fixtures/capital_refund_beneficiary_conflict_vectors_v1.json`
- `reference/credit_advance_f04/test_capital_companion_evidence_index.py`
- `reference/credit_advance_f04/test_capital_refund_beneficiary_conflict.py`
- `validation/2026-12-07-plan-capital-refund-beneficiary-conflict/README.md`

## Commands and results

Python 3.12.15 ran with `PYTHONDONTWRITEBYTECODE=1` and `PYTHONPATH=.`.
Inline fixture and index commands also added `reference/credit_advance_f04` to
`PYTHONPATH`. Here `s=reference/settlement_f01_f03` and `c=reference/credit_advance_f04`.
Cargo commands used toolchain 1.98.1 and offline dependency resolution.

| Command | Actual result |
| --- | --- |
| `git status --short --branch` and `git rev-parse refs/remotes/origin/main HEAD` | Clean requested branch at start. Both refs resolved to the same recorded base. |
| `git hash-object` on both locks and `git ls-files reference/v0.3-rc1 -z \| xargs -0 sha256sum \| sha256sum` | Both kernel blobs and the 108-file archive digest matched the supplied pins before editing. |
| Inline `python3.12 -` checking whether the identity suite's `check_checkpoint` applies to the R2 fork | The identity helper's confirmed-cash check failed. Its scenario uses 10,000 KRW and R2 uses 60,000 KRW. The new test uses R2 predicates and reuses the identity suite's replay function. |
| Inline `python3.12 -` with `replay` and `canonical` | Captured the two canonical cases. Replay tests subsequently read the checked-in artifact. |
| `sha256sum`, `git hash-object` and `wc -c` on the vector | SHA-256 `84c7fc751bd9e90cc1d6f353687412203d684b9fe6e5ee0b89542f3c3ec6f83c`, Git blob `a6a8ee9d32e542533d90587b103a8cfae089dc56`, 60,405 bytes. |
| Inline `python3.12 -` with `_expected_associations` and `_pin` | Confirmed the original index serialization and appended one family with two entries and ten observations. |
| `python3.12 -m unittest discover -s "$s" -t "$s" -p test_settlement_rejection_atomicity.py` | 113 passed. |
| `python3.12 -m unittest discover -s "$c" -t "$c" -p test_capital_refund_composition_vectors.py` | 7 passed. |
| `python3.12 -m unittest discover -s "$c" -t "$c" -p test_capital_refund_beneficiary_conflict.py` | 1 passed, covering both branches. |
| `python3.12 -m unittest discover -s "$c" -t "$c" -p test_capital_companion_evidence_index.py` | 52 passed. The index validates 51 families, 549 entries, 457 observations and 12 supporting entries. |
| `python3.12 -m unittest discover -s "reference/$suite" -t "reference/$suite"` for `settlement_f01_f03`, `booking_resale_admission`, `credit_advance_f04`, `ai_delegation`, `token_reward`, `provider_facts`, `payment_effects` and `economics` | All 2,582 passed. Suite counts in command order were 225, 1,144, 421, 182, 397, 86, 28 and 99. |
| `python3.12 scripts/check_$check.py` and `python3.12 scripts/check_$check.py --self-test` for `docs_index`, `ci_test_discovery`, `settlement_evidence_map`, `credit_evidence_map` and `class_b_index` | All ten invocations passed. CI discovery reaches all 66 F04 test files. |
| `python3.12 scripts/verify_runtime_architecture.py` and `python3.12 scripts/test_runtime_architecture.py` | Architecture gate and all 7 tests passed. |
| `cargo fmt --all -- --check` in `runtime/` | Passed. |
| `cargo test -p kix-kernel --locked --offline`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings`, `cargo tree -p kix-kernel --edges normal --locked --offline`, `cargo test --workspace --locked --offline` and `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` in `runtime/` | All five exited 101 before compilation. The resolver lacked the `duckdb` package required by `kix-analytics-audit`. |
| `python3.12 scripts/check_cargo_offline_cache.py --require` | Exit 1. The cache contained 16 of 378 locked registry archives. |
| Inline `python3.12 -` with `diff -qr` in a temporary workspace inside the worktree | All six crate trees matched the originals. The temporary lockfile kept their original package entries. The temporary workspace was removed after verification. |
| `cargo test -p kix-kernel --locked --offline --quiet`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings` and `cargo tree -p kix-kernel --edges normal --locked --offline` in the temporary workspace | All 139 kernel tests and Clippy passed. The normal kernel dependency tree contains only `kix-types` below the kernel. |
| `cargo test --workspace --locked --offline --quiet` and `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` in the temporary workspace | All 332 tests and workspace Clippy passed. |
| `git hash-object --no-filters` and `git rev-parse HEAD:<path>` on both locks, and `find reference/v0.3-rc1 -type f -print0 \| sort -z \| xargs -0 sha256sum \| sha256sum` | Both locks and all 108 archive files matched the starting pins after implementation and verification. |
| `git diff HEAD --exit-code` for protected paths and predecessor fixtures, `git diff --check`, `git rev-parse refs/remotes/origin/main HEAD` and `git status --short --untracked-files=all` | Protected paths and whitespace checks passed. The refs still resolve to the starting base. Exactly the eight listed paths are in the delivery. |
| Inline `python3.12 -` with `git show HEAD:<index>`, `_resolve` and `git ls-files --others --exclude-standard -z` | Removing the appended family restored the original index bytes. All 13 new Markdown JSON pointers resolved and new-file whitespace checks passed. |

## Protected bytes

| Path | Verified before and after |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/**` | 108-file sorted SHA-256 manifest `45ec1688d8af35fe409e17a59980d80754704731b67420fb7c1bdbed9618193b` |

## Deviations and remaining gates

The supervisor's network restriction superseded the startup fetch. Remote
freshness remains unverified. The local refs matched each other.

The Rust fallback covered `kix-types`, `kix-feature-semantics`,
`kix-feature-ir`, `kix-kernel`, `kix-kernel-v5` and `kix-delegated-exec`.
Full workspace testing and Clippy still require the offline dependencies of
`kix-analytics-audit` and `kix-bcs1`.

The replay matched the explicit F03 and F04 contract predicates. It found
no new contract-undefined behavior. This source-informed Class B evidence
covers process-local mock acceptance and exposure. External Capital
acceptance remains `UNVERIFIED`. Refund–credit netting and product limits
remain `UNDETERMINED` with Astra, and legal responsibility remains
`UNDETERMINED` with the User and legal counsel. Live funds, provider calls,
bank movement, legal compliance, durability, distributed fencing, chain
finality and production operation were outside the local verification.

The implementation is an uncommitted worktree handoff. Implementation and
final task commit SHAs, A2 non-author review, and hosted verification are
pending the supervisor's delivery.

| Hosted verification | Run ID | Status | Conclusion |
| --- | --- | --- | --- |
| KTX kernel verification on the final task head | Pending | Pending | Pending |
| KIX protocol verification on the final task head | Pending | Pending | Pending |

The merge commit and post-merge verification are inapplicable to this handoff.
