# plan-plan-capital-repayment-order-restore

Builder evidence for the supervisor-supplied integration step 3 node, dated
2026-12-22. The task came directly from the supervisor with no issue or
docs/tasks document. Local origin/main and starting and ending HEAD were
`51eb6daf67e7b69cc47794eb53a28ffb5d215761`. The supervisor excluded fetch,
network access, commits and publication. Remote freshness is unverified.
No implementation commit, CI run, independent A2 review or merge is claimed.

## Coverage before implementation

Under `reference/credit_advance_f04/` the following tests informed the comparison.

| Test | Coverage |
|---|---|
| test_credit_fsm.py · CreditFsmTests.test_repayment_order_partial_and_double_application | Sufficient for isolated ordering and double application |
| test_capital_operation_replay_vectors.py · CapitalOperationReplayVectorTests.test_complete_history_vectors | Partial for the R2 history, full receipts and shared exposure |
| test_capital_draw_refusal_after_restore.py · CapitalDrawRefusalAfterRestoreTests.test_draw_refusal_pair | Partial for rejected-key loss across restoration, covering draw |
| test_capital_frozen_claim_invariants.py and test_capital_exposure_mutation_provenance.py | Existing C1–C8 and I1–I5 walkers lacked the new family |
| Identical refused repayment across two histories and crossed-history controls | Uncovered |

## Comparison

The [canonical pack](../../reference/credit_advance_f04/fixtures/capital_repayment_order_restore_vectors_v1.json)
pins the operation-replay input and golden output by SHA-256. Its own SHA-256 is
`73f3027ea8e91aade5a1b2a7be8383cdbdff7510d936f0bfc48acfa879e12e77`.
The [replay](../../reference/credit_advance_f04/test_capital_repayment_order_restore.py)
compares setup and the R2 prefix through repay-1, including zero-seq and bool-seq.
F04 §§7.2–7.4 explain why the same five accepted entries and state digest
cannot prove the same rejected-key history. The original remembers skip.
Restoration excludes it. Both reconciliations match their own accepted journal.

| Synthetic KRW checkpoint | Repaid | Outstanding | Accepted entries |
|---|---:|---:|---:|
| Drawn and each early refusal | 0 | 50,000 | 4 |
| Sequence 1 and restored checkpoint | 20,000 | 30,000 | 5 |
| Original skip, repeat and reconciliation | 20,000 | 30,000 | 5 |
| Restored skip, duplicate and reconciliation | 20,001 | 29,999 | 6 |

For each branch separately, §7.12 counts one advance and one claim.
Outstanding equals 50,000 less accepted notes. Frozen open face 100,000
less reservation 50,000 leaves 50,000 unreserved throughout. The restored
duplicate adds nothing. Detached swaps of results, snapshots and reconciliation
receipts fail semantic checks. Crossed index references fail independently.

The companion now has 56 families, 559 entries and 536 observations.
Of the 20 new units, 18 carry frozen-claim checks. Missing fields account
for skips, including absent settlement variance for C8. Both case transitions
receive I1, I2 and I5 checks. I3 and I4 lack separate observation pairs for
those transitions. The 18 supplemental references repeat checkpoints or lack
transition fields. The focused test compares complete snapshots across repeat
and reconcile. Neither map reported findings or undefined behavior.

## Verification

From repository root with `PYTHONDONTWRITEBYTECODE=1` and
`F=reference/credit_advance_f04`. The following commands summarize the runs
with loop variables expanded as indicated.

| Command | Result |
|---|---|
| `git status -sb`, `git rev-parse origin/main HEAD` | Initial tree clean, local tips identical |
| `git hash-object runtime/crates/kix-kernel/{src/lib.rs,tests/quarantine_capacity.rs}` | Before and after matched 69564b166f0c27f9af5d8422f0a466b18d74c20f and b607996c83a119c349f1cc90469ac1ba82764e20 |
| `python3 -m unittest discover -s $F -t $F -p test_capital_$test.py` | repayment_order_restore 2, operation_replay_vectors 10, draw_refusal_after_restore 1, companion_evidence_index 57, frozen_claim_invariants 55 and exposure_mutation_provenance 44 passed |
| `for f in $F/capital_*support.py; do python3 "$f"; done` | Regenerated both JSON and Markdown maps before their focused checks |
| `python3 scripts/check_$check.py` and same with `--self-test` | Passed for capital_fact_binding_matrix, capital_adverse_outcome_index, capital_read_gap_decision_evidence, capital_exposure_mutation_provenance, consumer_read_registry_consistency and credit_evidence_map |
| `python3 -m unittest discover -s "reference/$suite" -t "reference/$suite"` | Passed credit_advance_f04, settlement_f01_f03, booking_resale_admission, ai_delegation, token_reward, provider_facts, payment_effects and economics |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Passed |
| `cargo test --manifest-path runtime/Cargo.toml -p kix-kernel --locked --offline` | Exit 101 before compilation, offline duckdb unavailable for kix-analytics-audit |
| `cargo clippy --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --locked --offline -- -D warnings` | Same resolution failure |
| `cargo tree --manifest-path runtime/Cargo.toml -p kix-kernel --edges normal --locked --offline` | Same resolution failure |
| `cargo generate-lockfile --offline`, `cargo test -p kix-kernel --locked --offline`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings`, `cargo tree -p kix-kernel --edges normal --locked --offline` | Passed in a temporary two-member workspace linking unchanged kix-kernel and kix-types sources. This used a separate lockfile and leaves full workspace resolution unverified. |
| `git diff --check`, `git diff --exit-code HEAD -- reference/v0.3-rc1/ runtime .aiops docs/tasks .github` | Passed |

Source-informed synthetic evidence only. No contract violation identified.
No retry, recovery, exposure, lending or execution authority. Mapping stays
NOT_BOUND with repair NONE. Product limits and tolerances remain UNDETERMINED
with Astra, legal responsibility UNDETERMINED with User/legal and external
kix-capital acceptance UNVERIFIED. No live services, durability or finality tested.
