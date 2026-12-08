# Capital refund after paid payout

Builder evidence for `plan-capital-refund-after-paid-payout` on
`agent/kix-plan-capital-refund-after-paid-payout`. The supplied node brief
is the task input; it cites KIX planner run `1796641128` and has no GitHub
issue or repository task document under `docs/tasks/`.

The starting branch HEAD and cached `origin/main` both resolve to
`278344687077b5feada171443837f16feeeade34` (zero local base delta). The
supervisor's no-network instruction governs this session, so no `git fetch`
occurred and remote freshness is unverified. The deliverable is the worktree
patch; implementation and final delivery commit SHAs are pending the
supervisor's commit.

## Existing coverage and the added evidence

| Acceptance | Coverage before this node | Evidence added here |
| --- | --- | --- |
| Control (`PREPARED` payout, `10,000/9,700/300` KRW cash, `REFUND_INSUFFICIENT_CONFIRMED_FUNDS`) | Sufficient in isolation via `test_capital_refund_reserved_cash.py::CapitalRefundReservedCashTests.test_paired_replay` (`#/cases/1`). | Reused verbatim as Case 0 (`payout_prepared`), checked for parity against the pinned predecessor case. |
| Paid organizer payout (`DONE` via `STATUS` and `FUNDS`) | Sufficient in isolation via `test_capital_payout_exposure.py::CapitalPayoutExposureTests.test_payout_exposure` (`#/cases/0`) and `reference/economics/test_payouts.py::PayoutLifecycleTest.test_full_observation_reaches_done`. | Composed before the same full cash refund as Case 1 (`payout_done`), recording intermediate `STATUS` (`10,000/9,700/300` KRW) and `FUNDS` (`300/0/300` KRW) cash snapshots and matching checkpoints 3–6 of the pinned payout-exposure vector. |
| Full cash refund refusal after `DONE` payout (`300/0/300` KRW, surviving 10,000 KRW F03 obligation, zero mock acceptance, no refund effect, frozen 6,000 KRW F04 exposure) | Not covered for a `DONE` payout followed by a full cash refund request. | Verified in `CapitalRefundAfterPaidPayoutTests.test_paired_replay` and indexed in `CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`. |
| Swap control rejecting exchanged payout histories at equal available cash (300 KRW) and refund error | Not covered. | Added `CapitalRefundAfterPaidPayoutTests.test_swapped_payout_histories_fail` (full history swap, cash-only swap, effect-only swap) and `CapitalCompanionEvidenceIndexTests.test_refund_after_paid_payout_swapped_histories` (swapped observation pointers, detached rehashed history swap, detached rehashed cash-only swap, and detached F03 obligation erasure). |
| Capital index and open policy posture | Existing 52-pack index and field guide did not cover the reserved-versus-paid refusal comparison. | Added 53rd pack `capital_refund_after_paid_payout` (2 entries, 26 supplemental observations), updated index docs and field guide, and retained refund-versus-payout priority as `UNDETERMINED` with Astra. |

[New paired replay](../../reference/credit_advance_f04/test_capital_refund_after_paid_payout.py) · [Companion index verifier](../../reference/credit_advance_f04/test_capital_companion_evidence_index.py)

## Fixture pins and observed state

| Source or new artifact | SHA-256 | Git blob |
| --- | --- | --- |
| [Prepared payout control](../../reference/credit_advance_f04/fixtures/capital_refund_reserved_cash_vectors_v1.json#/cases/1) | `ae7c2bad6d8c899b371a1c8055b4e846ab3c56d9177c47ba788f01083200334d` | `663c22f875e0d376c2f164005c5399066ecc182b` |
| [Payout exposure predecessor (`drawn` and `DONE`)](../../reference/credit_advance_f04/fixtures/capital_payout_exposure_vectors_v1.json#/cases/0/expected_result/ok/checkpoints/6) | `72ed3a2d982684dc76f6dfba69b9d6008a9f0c15f4d643550a4665664f650b05` | `f210fea518c779cc5457862856f3466aef57ac26` |
| [New paired vector](../../reference/credit_advance_f04/fixtures/capital_refund_after_paid_payout_vectors_v1.json) | `c03696e65e9d6bfe50dda092a418a90a96f47641994ce60395cc499bfc030b30` | `397c9672fbb7087f97ef4bbad4a287fc5ddff7e1` |

Both cases start from the same 10,000 KRW primary purchase, frozen 6,000 KRW
F04 draw, organizer-then-platform distribution, `COMPLETED` group, and
prepared 9,700 KRW organizer payout `eff-1`. In `payout_prepared`, pool cash,
reserved cash, and available cash are `10,000 / 9,700 / 300` KRW and `eff-1`
remains `PREPARED` and unsent with `0 / 0 / 0` confirmed / funds / applied.
In `payout_done`, `send_effect` emits `FIRST_SEND_INTENT`, `STATUS` (`st-1`)
leaves cash at `10,000 / 9,700 / 300` KRW in `OUTCOME_UNKNOWN`, and `FUNDS`
(`fn-1`, `mv-out-1`) debits 9,700 KRW so `eff-1` reaches `DONE` (`9,700 /
9,700 / 9,700` on `provider-eff-1`) and pool / reserved / available cash
becomes `300 / 0 / 300` KRW.

Both refund calls submit the identical full `CASH_REFUND_FIXTURE` request
once with zero retries and return `EconomicsLocalError:
REFUND_INSUFFICIENT_CONFIRMED_FUNDS` after F03 `bind_refund` writes the
10,000 KRW `FIXTURE_FULL_GROSS_RECLASS` obligation (`refund_face=10000`,
`refund_outstanding=10000`, `refund_accepted=0`,
`pg_adjustment_outstanding=0`, `external_return_closed=false`, recovery due
9,700 KRW organizer and 300 KRW platform). Both leave `refund_effect=None`,
`core_effect_ids=['eff-1']`, `core_event_status='COMPLETED'`, unchanged
`effectBindings` and group bookkeeping (`phase='COMPLETED'`, empty
`refundedLines` and `refundReserved`), `manual_reconciliation_required=True`,
and unchanged frozen F04 snapshots (6,000 KRW outstanding, 0 repaid, 4,000
KRW residual, 4-entry journal).

No explicit contract violation was found. The cross-machine write order
(F03 `bind_refund` before the Core reversal cash check) is an existing
source-informed Class B characterization requiring manual review.
Refund-versus-payout priority, reconciliation, repayment policy, and product
limits remain `UNDETERMINED` with Astra; legal responsibility remains
`UNDETERMINED` with the User and legal counsel; external `kix-capital`
acceptance remains `UNVERIFIED`. Real funds, live provider observations,
distributed durability, production operation, and on-chain execution are
outside the evidence scope.

## Changed paths

- `reference/credit_advance_f04/fixtures/capital_refund_after_paid_payout_vectors_v1.json`
- `reference/credit_advance_f04/test_capital_refund_after_paid_payout.py`
- `reference/credit_advance_f04/test_capital_companion_evidence_index.py`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`
- `docs/README.md`
- `validation/2026-12-08-plan-capital-refund-after-paid-payout/README.md`

## Local verification

Python reference suites used Python 3.12.15 with `PYTHONPATH=.` and
`PYTHONDONTWRITEBYTECODE=1`. Architecture scripts used system `python3`
(3.13.5). Rust and Cargo used 1.98.1.

| Command | Result |
| --- | --- |
| `git rev-parse HEAD` and `git rev-parse origin/main` | Both resolved to `278344687077b5feada171443837f16feeeade34`. |
| Baseline narrow suites (`test_capital_payout_exposure.py`, `test_capital_refund_reserved_cash.py`, `test_capital_companion_evidence_index.py`, `reference/economics/test_payouts.py`, `reference/economics/test_refunds.py`) | Passed before edits: 2, 1, 53, 5, and 10 tests, respectively. |
| Inline `python3.12` calling `_paired_replay()` and `canonical()` to capture the fixture, then `git hash-object` | Wrote 40,713 canonical bytes (`sha256=c03696e65e9d6bfe50dda092a418a90a96f47641994ce60395cc499bfc030b30`, `gitBlob=397c9672fbb7087f97ef4bbad4a287fc5ddff7e1`). |
| Focused narrow verification (`test_capital_refund_after_paid_payout`, `test_capital_payout_exposure`, `test_capital_payout_distribution_gate`, `test_capital_refund_reserved_cash`, `test_complete_index`, `test_refund_after_paid_payout_swapped_histories`, plus `reference/economics/test_payouts.py` and `test_refunds.py`) | Passed: 9 F04 tests (including 2 in the new replay with swap controls), 5 Economics payout tests, and 10 Economics refund tests. |
| Full CI reference suites `python3.12 -m unittest discover -s "reference/$suite" -t "reference/$suite"` across all 8 suites | Passed 2,591 tests total: `settlement_f01_f03` 225, `booking_resale_admission` 1,147, `credit_advance_f04` 427 (including all 54 tests in `test_capital_companion_evidence_index.py` and 2 in `test_capital_refund_after_paid_payout.py`), `ai_delegation` 182, `token_reward` 397, `provider_facts` 86, `payment_effects` 28, `economics` 99. |
| `CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json` delta check vs `HEAD` | Verified prior 52 packs and non-pack fields unchanged; 1 pack appended (`capital_refund_after_paid_payout`, 2 entries, 26 observations); totals 53 packs, 553 entries, 505 observations, 12 supporting entries. |
| `scripts/check_openapi_contract.py` and `scripts/check_integration_gate_openapi.py` (plain and `--self-test`) plus `python3.12 -m unittest integration_gate.test_offline_limits` | All 4 OpenAPI checks passed (94 commands pinned) and 77 offline-limits tests passed. |
| `python3 scripts/verify_runtime_architecture.py` and `python3 scripts/test_runtime_architecture.py` | Architecture dependency gate and 7 tests passed. |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Passed. |
| `python3 scripts/check_cargo_offline_cache.py --require` and `(cd runtime && cargo test -p kix-kernel --locked --offline --quiet)` | Exited 1 (cache has 16 of 378 locked archives) and 101 (stopped at unavailable `duckdb` crate for `kix-analytics-audit`). |
| Temporary 6-crate offline Cargo workspace (`kix-types`, `kix-feature-semantics`, `kix-feature-ir`, `kix-kernel`, `kix-kernel-v5`, `kix-delegated-exec`) with `diff -qr` parity, `cargo generate-lockfile --offline`, `cargo test`, `cargo clippy --all-targets -- -D warnings`, `cargo tree -p kix-kernel --edges normal` | Passed and cleaned up: `kix-kernel` 139 tests passed, 6-crate workspace 332 tests passed, both Clippy runs passed with warnings denied, and `kix-types` was the sole normal dependency of `kix-kernel`. |
| Stdlib offline document checks from `.github/workflows/protocol.yml` (68/69 commands executed with Python 3.12; plain `check_loopback_host.py` skipped while `check_loopback_host.py --self-test` and `check_stage5_host.py --self-test` ran) | Passed all 68 executed commands, including `check_docs_index`, `check_ci_test_discovery`, `check_ci_checker_wiring`, `check_credit_evidence_map`, and `check_settlement_evidence_map` (plain and `--self-test`). |
| `git diff --check`, `git diff --exit-code HEAD` on protected trees, `git hash-object` on locked blobs, `reference/v0.3-rc1/**` manifest hash, and `git status --short --untracked-files=all` | Passed; both locked blobs and the 108-file `reference/v0.3-rc1/**` manifest matched before and after; exactly 8 changed/new paths. |

## Protected file verification and review gates

| Path or manifest | Command | Before and after |
| --- | --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | `git hash-object` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `git hash-object` | `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/**` | `find reference/v0.3-rc1 -type f -print0 \| LC_ALL=C sort -z \| xargs -0 sha256sum \| sha256sum` | `45ec1688d8af35fe409e17a59980d80754704731b67420fb7c1bdbed9618193b` |

The A2 non-author exact-head review is pending. Hosted KTX kernel verification
and KIX protocol verification await the supervisor's committed delivery head;
run IDs, statuses, and conclusions are unavailable in this offline worktree
session. Merge and post-merge verification are outside this builder session.
