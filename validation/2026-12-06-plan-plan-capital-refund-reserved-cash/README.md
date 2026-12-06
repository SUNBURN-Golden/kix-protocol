# Capital refund with reserved cash

Builder evidence for `plan-plan-capital-refund-reserved-cash` on
`agent/kix-plan-plan-capital-refund-reserved-cash`. The supplied node brief
and design plan are the task input. They cite planner run `1796550886` at
`5d2c4df799d5dd124ba0cac8f8735503e3823528`. No task issue or repository
task document exists for this node.

The starting branch HEAD and cached `origin/main` both resolve to
`935e41b459a705439f8dd69da8d159a8c07b62a4`. This checkout is four commits
ahead of the planner source. The three pinned fixtures and Economics source
match across those commits. The supervisor's no-network instruction governs
this session, so remote freshness was unverified. The deliverable is the
worktree patch. Implementation and final delivery commit SHAs are pending
the supervisor's commit.

## Existing coverage and the added evidence

| Acceptance | Coverage before this node | Evidence added here |
| --- | --- | --- |
| Local full-refund intent | Sufficient for intent creation in isolation. `RefundTest.test_full_refund_reclassifies_and_reverses` and `CapitalRefundEffectCheckpointTests.test_refund_effect_checkpoints` cover it. | Replay the same predicate after distribution and completion as the comparison control. |
| Payout reservation and cash check | Partial. `CapitalPayoutDistributionGateTests.test_paired_replay` covers the 9,700 KRW prepared payout. `PayoutLifecycleTest.test_payout_after_full_refund_refused` covers the opposite call order. | Contrast the same refund request with 10,000 and 300 KRW available at entry. |
| Partial application on refusal | Uncovered for this composition. `SettlementRejectionAtomicityTests` covers refusals inside the settlement machine. | Read the surviving F03 obligation, absent refund effect and binding, unchanged payout reservation, and untouched group refund bookkeeping. |
| Frozen F04 draw | Sufficient for the pinned draw in isolation. `CapitalPayoutDistributionGateTests.test_paired_replay` compares credit and exposure to that draw. | Compare the full credit snapshot and shared exposure at both return points with the pinned draw. |
| Index rejects erasure | Uncovered for this refusal. The index already checks pins and pointer associations. | `test_reserved_cash_refusal_erased_obligation` substitutes the pre-refund claim and recomputes both pins. The index rejects the resulting claim at its valid post-refund pointer. |

[New paired replay](../../reference/credit_advance_f04/test_capital_refund_reserved_cash.py) · [Companion index verifier](../../reference/credit_advance_f04/test_capital_companion_evidence_index.py)

## Fixture pins and observed state

| Source checkpoint | SHA-256 | Git blob |
| --- | --- | --- |
| [Distributed and completed group](../../reference/credit_advance_f04/fixtures/capital_payout_distribution_gate_vectors_v1.json#/cases/1) | `5ba6f454aaf7113d319d4ced0d97a769e57effc6c9d0f3424d262b367135943e` | `5e99d79e8888b9493053584cc6e65b63f46c8b7f` |
| [Frozen F04 draw](../../reference/credit_advance_f04/fixtures/capital_payout_exposure_vectors_v1.json#/cases/0/expected_result/ok/checkpoints/0) | `72ed3a2d982684dc76f6dfba69b9d6008a9f0c15f4d643550a4665664f650b05` | `f210fea518c779cc5457862856f3466aef57ac26` |
| [Cash refund intent predicates](../../reference/credit_advance_f04/fixtures/capital_refund_effect_checkpoints_vectors_v1.json#/cases/0/expected_result/ok/checkpoints/1) | `35a8fc1433ee69ecef2e37aee8798772adc8f794600b492c99b362eece8c6ca2` | `2c1aff57841fc0486af24aaa4a9f9c7e65dc0530` |
| [New paired vector](../../reference/credit_advance_f04/fixtures/capital_refund_reserved_cash_vectors_v1.json) | `ae7c2bad6d8c899b371a1c8055b4e846ab3c56d9177c47ba788f01083200334d` | `663c22f875e0d376c2f164005c5399066ecc182b` |

The control returns `FULL` with `FIRST_SEND_INTENT`. The worker claim is
still required and the refund effect is `OUTCOME_UNKNOWN` with zero applied.
The group becomes `REFUNDED`. With the existing 9,700 KRW payout reserved,
the same call returns `REFUND_INSUFFICIENT_CONFIRMED_FUNDS`. The group and
Core event stay `COMPLETED`. The original allocation-bound payout remains
`PREPARED` and unsent with zero applied. The F03 claim survives in both cases
with 10,000 KRW outstanding, zero mock acceptance and zero PG adjustment.
Payee recovery due is 9,700 KRW organizer and 300 KRW platform in both cases.
The refusal requires manual reconciliation. Each branch makes one refund call
with zero retries. Both preserve the F04 journal, frozen claim, advance view,
and state digest, with 6,000 KRW outstanding, zero repaid and 4,000 KRW residual.

The refusal is a source-informed characterization of the cross-machine write
order. The F03 write precedes the Core reversal cash check. The existing
Economics composition notes assign failures after a write to manual review.
No explicit contract violation surfaced. This vector leaves reconciliation,
refund-versus-payout priority, product limits and repayment policy
`UNDETERMINED` with Astra, and legal responsibility `UNDETERMINED` with the
User and legal counsel. External `kix-capital` acceptance remains `UNVERIFIED`.
This Class B result covers in-memory fixture state through the call boundary.
Real funds, provider observations, provider settlement or return, distributed
durability, production operation and on-chain execution are outside the evidence.

## Changed paths

- `reference/credit_advance_f04/fixtures/capital_refund_reserved_cash_vectors_v1.json`
- `reference/credit_advance_f04/test_capital_refund_reserved_cash.py`
- `reference/credit_advance_f04/test_capital_companion_evidence_index.py`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`
- `docs/README.md`
- `validation/2026-12-06-plan-plan-capital-refund-reserved-cash/README.md`

## Local verification

Python reference suites used Python 3.12.15 with
`PYTHONPATH=.` and `PYTHONDONTWRITEBYTECODE=1`. The architecture scripts used
the system `python3` (3.13.5). Rust and Cargo used 1.98.1.

| Command | Result |
| --- | --- |
| `git rev-parse --verify refs/remotes/origin/main` and `git rev-parse --verify HEAD` | Both resolved to the starting base above. |
| `git rev-list --count 5d2c4df799d5dd124ba0cac8f8735503e3823528..HEAD` and `git diff --stat 5d2c4df799d5dd124ba0cac8f8735503e3823528 HEAD -- reference/credit_advance_f04/fixtures/capital_{payout_distribution_gate,payout_exposure,refund_effect_checkpoints}_vectors_v1.json reference/economics` | Four intervening commits and no difference in those inputs. |
| `sha256sum` and `git hash-object` on the named fixtures | Matched the pins above. |
| `python3.12 -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p "test_capital_$name.py"` for `refund_reserved_cash`, `payout_distribution_gate`, `refund_effect_checkpoints`, `companion_evidence_index` | 1, 2, 3, and 49 tests passed, respectively. The new replay matched the canonical fixture bytes. The baseline run of the three existing suites passed 2, 3, and 48 tests. |
| `python3.12 -m unittest discover -s reference/economics -t reference/economics -p "test_$name.py"` for `refunds` and `payouts` | 10 and 5 tests passed on both the baseline and final narrow runs. |
| `rg -nF '](../validation/2026-12-06-plan-plan-capital-refund-reserved-cash/README.md)' docs/README.md` | Found the direct validation link. |
| `python3.12 "scripts/check_$checker.py"` with and without `--self-test` for `docs_index`, `ci_test_discovery`, `ci_checker_wiring`, `settlement_evidence_map`, and `credit_evidence_map` | All five checks and their self-tests passed. |
| `python3.12 -m unittest discover -s "reference/$suite" -t "reference/$suite"` | All eight CI reference suites passed: `settlement_f01_f03` 225, `booking_resale_admission` 1142, `credit_advance_f04` 414, `ai_delegation` 182, `token_reward` 397, `provider_facts` 86, `payment_effects` 28, and `economics` 99. |
| `python3 scripts/verify_runtime_architecture.py` and `python3 scripts/test_runtime_architecture.py` | Architecture and declared dependency gate passed. All 7 architecture tests passed. |
| `cargo fmt --all -- --check` in `runtime/` | Passed. |
| `cargo test -p kix-kernel --locked --offline --quiet`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings`, `cargo tree -p kix-kernel --edges normal --locked --offline` in `runtime/` | All stopped during workspace dependency resolution at the unavailable `duckdb` entry (exit 101). |
| `cargo test --workspace --locked --offline --quiet` and `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` in `runtime/` | Both stopped at the same dependency (exit 101). |
| `python3 scripts/check_cargo_offline_cache.py --require` | Exit 1. The cache had 16 of 378 locked registry archives. |
| `cargo generate-lockfile --offline` and the five Cargo test, Clippy, and tree commands above in a temporary six-crate workspace | Passed. Kernel tests passed 139 cases and the six-crate run passed 332. Both Clippy invocations passed with warnings denied. The kernel tree showed only `kix-types` as a normal dependency. |
| `git diff --check` and `git status --short --untracked-files=all` | Whitespace check passed and the status matched the eight intended paths. |

The index JSON comparison against `git show HEAD:docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`
found one appended family, matching input and output artifact digests, and
one refund call with zero retries in each handoff.

The workflows classify the fixture and test paths as full-verification
changes. The local equivalents cover the planned offline Python suites,
document checks and the Rust checks above. The Rust fallback used copies of
`kix-types`, `kix-feature-semantics`, `kix-feature-ir`, `kix-kernel`,
`kix-kernel-v5`, and `kix-delegated-exec` with a generated offline lockfile
inside a temporary directory under the ignored `runtime/target/`. The checked
workspace lockfile and sources stayed intact. `kix-analytics-audit` and
`kix-bcs1` need registry packages outside the available cache.

The vector also records both cash snapshots, Core event status and Core
effect IDs. Those observations show that the payout reservation survived
and that the refusal preceded cancellation and refund effect creation.

## Protected file verification and review gates

| Path or manifest | Command | Before and after |
| --- | --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | `git hash-object` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `git hash-object` | `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/**` | `find reference/v0.3-rc1 -type f -print0 \| LC_ALL=C sort -z \| xargs -0 sha256sum \| sha256sum` | `45ec1688d8af35fe409e17a59980d80754704731b67420fb7c1bdbed9618193b` |

The A2 non-author exact-head review is pending. Hosted KTX kernel verification
and KIX protocol verification each await the supervisor's committed delivery
head. Run IDs, statuses, and conclusions are unavailable for this patch.
Merge and post-merge verification are outside this builder session.
