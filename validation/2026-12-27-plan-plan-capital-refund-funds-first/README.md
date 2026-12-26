# Refund cash before confirmation against frozen F04 credit

Builder evidence for `plan-plan-capital-refund-funds-first`, integration step 3,
2026-12-27. Input was the supplied node from planner run `1798098336` (no issue or task file).
Local `origin/main` and branch `agent/kix-plan-plan-capital-refund-funds-first`
both resolved to `901f3bbf48fcc22d6a0f23ddc6e8ceb302379428` before and after.
The supervisor prohibited network access and publication, so no fetch or remote
freshness check was performed. Changes remain uncommitted. Final implementation
SHA, non-author A2 review and exact-head KTX and KIX protocol CI are pending.
No hosted run IDs, merge or post-merge results exist for this delivery.

## Scope and prior coverage

The three new files are

- `reference/credit_advance_f04/fixtures/capital_refund_funds_first_vectors_v1.json`
- `reference/credit_advance_f04/test_capital_refund_funds_first.py`
- `validation/2026-12-27-plan-plan-capital-refund-funds-first/README.md`

| Requirement | Prior coverage | Added evidence |
|---|---|---|
| F scenario and replay | Sufficient in `test_capital_refund_effect_checkpoints.py::_inputs` and `_replay` | Verify four raw pins, identical inputs and full predecessor `acceptance_first` history |
| Ordered observations and obligations | Partial in `test_refund_effect_checkpoints` (acceptance timing), `reference/v0.3-rc1/test_core.py::test_funds_before_status_debits_cash_without_claiming_refund_done` (cash only) and `test_capital_payout_exposure.py::test_payout_exposure` (payout) | `test_refund_funds_first` checks ten snapshots, identical prefix, independent amounts, flags and final effect equality |
| Frozen credit | Partial in `test_capital_frozen_claim_invariants.py::test_c4_frozen_face_is_constant` and `test_capital_exposure_mutation_provenance.py::test_i3_detached_mutation_on_refund_observation_detected` for indexed families | Direct checks on this standalone pack preserve identity, journal, digest, views and shared balances |
| Substituted first observation | Uncovered for this pair | `test_status_first_payload_rejected_as_funds_first` retains the FUNDS label and requires failure on cash amounts |
| Reconciliation ownership | Sufficient in matrix fact 7 and Gap 3 | Preserve unbound mapping, false execution flags and existing owners |

The predecessor fixture `capital_refund_effect_checkpoints_vectors_v1.json`
has SHA-256 `35a8fc1433ee69ecef2e37aee8798772adc8f794600b492c99b362eece8c6ca2`.
The new pack's `source_pins` also carries the predecessor's three pins for
economics credit inputs, credit vectors and partial_refund.json. The canonical
pack SHA-256 is `1885b0879572ffbce6b488ead982f4af6e4a910a4cf14be47a0a5d7be3b622cc`.
Published inventories remain unchanged.

## F_full_before_distribution

Each session draws both advances before creating the same full refund.
Amounts are KRW. The cash columns track the effect independently of the F03 obligation.

| Step | State | Confirmed | Funds | Applied | Refund face | Accepted | Outstanding | PG adjustment outstanding |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Drawn | No effect | — | — | — | 0 | 0 | 0 | 0 |
| Refund intent | OUTCOME_UNKNOWN | 0 | 0 | 0 | 10000 | 0 | 10000 | 0 |
| Mock acceptance | OUTCOME_UNKNOWN | 0 | 0 | 0 | 10000 | 10000 | 0 | 10000 |
| STATUS first | OUTCOME_UNKNOWN | 10000 | 0 | 0 | 10000 | 10000 | 0 | 10000 |
| FUNDS first | OUTCOME_UNKNOWN | 0 | 10000 | 0 | 10000 | 10000 | 0 | 10000 |
| Second observation in either order | DONE | 10000 | 10000 | 10000 | 10000 | 10000 | 0 | 10000 |

Both `advance-f-1` and `advance-f-2` remain DRAWN with 6,000 and 4,000
outstanding. The frozen claim reserves the entire 10,000 in `synthetic-pool-f`.
No repayment occurs. The mock PG adjustment remains open even at DONE.

[Matrix fact 7](../../docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.json#/facts/7)
and [Gap 3](../../docs/status/CAPITAL_READ_GAP_DECISION_EVIDENCE_V1.md#gap-3--reconciliation-status)
retain `read=null`, `read_status=NOT_BOUND` and `repair=NONE`.
External cash status (payment provider), tolerance and repair policy (Astra)
and variance liability (User/legal) remain UNDETERMINED. Repayment policy
remains undetermined here. External kix-capital acceptance is UNVERIFIED.
This is source-informed Class B synthetic evidence. No contract violation or
new undefined behavior was observed. It establishes no real cash movement,
settlement rule, legal conclusion, durability or production readiness.

## Local commands and results

Python 3.12.15 and Rust 1.98.1. Commands below use the repository root.
Fixture generation ran once. Test runs only read the pack.

```bash
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. CARGO_NET_OFFLINE=true
f04=reference/credit_advance_f04
PYTHONPATH=.:$f04 python3.12 -c 'import test_capital_refund_funds_first as v; v.PACK.write_bytes(v.canonical(v._replay_pack()))'
python3.12 -m unittest discover -s "$f04" -t "$f04" -p test_capital_refund_funds_first.py -v
for name in capital_refund_effect_checkpoints capital_split_refund_movements capital_refund_movement_identity capital_refund_movement_overage capital_payout_exposure capital_refund_versus_repayment capital_frozen_claim_invariants capital_exposure_mutation_provenance shared_exposure_contract; do
python3.12 -m unittest discover -s "$f04" -t "$f04" -p "test_${name}.py" || exit 1
done
python3.12 -m unittest discover -s reference/economics -t reference/economics -p test_refunds.py
for suite in settlement_f01_f03 booking_resale_admission credit_advance_f04 ai_delegation token_reward provider_facts payment_effects economics; do
python3.12 -m unittest discover -s "reference/$suite" -t "reference/$suite" || exit 1
done
for check in capital_fact_binding_matrix capital_adverse_outcome_index capital_read_gap_decision_evidence capital_exposure_mutation_provenance ci_test_discovery; do
python3.12 "scripts/check_${check}.py" || exit 1
python3.12 "scripts/check_${check}.py" --self-test || exit 1
done
```

| Command group | Result |
|---|---|
| Generation and focused replay | Pack written, 2 tests passed |
| Nine F04 modules in loop order | 3, 2, 2, 2, 2, 1, 55, 44, 19 passed |
| Economics refunds | 10 passed |
| Eight reference suites in loop order | 225, 1190, 544, 182, 397, 86, 28, 99 passed (2,751 total, includes focused coverage) |
| Five scripts and their self-tests | All ten invocations passed |

| Kernel command | Result |
|---|---|
| `python3.12 scripts/verify_runtime_architecture.py` | Passed |
| `python3.12 scripts/test_runtime_architecture.py` | 7 passed |
| `cargo test --manifest-path runtime/Cargo.toml -p kix-kernel --locked` | Blocked during offline workspace resolution |
| `cargo clippy --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --locked -- -D warnings` | Same resolution failure |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Passed |

The offline registry lacked `duckdb` for unrelated `kix-analytics-audit`.
The closest local kernel check used a temporary two-member workspace inside
the worktree with symlinks to unchanged sources and its own lockfile.
139 kernel tests passed and Clippy passed. Full workspace resolution remains unverified.

```bash
python3.12 - <<'PY'
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
with TemporaryDirectory(dir='.') as temp:
    root = Path(temp) / 'runtime'
    (root / 'crates').mkdir(parents=True)
    for name in ('kix-types', 'kix-kernel'):
        (root / 'crates' / name).symlink_to(Path('runtime/crates', name).resolve())
    (root / 'Cargo.toml').write_text('[workspace]\nresolver = "2"\nmembers = ["crates/kix-types", "crates/kix-kernel"]\n')
    for args in ('generate-lockfile', 'test -p kix-kernel --locked', 'clippy -p kix-kernel --all-targets --locked -- -D warnings'):
        subprocess.run(['cargo', *args.split()], cwd=root, check=True)
PY
```

## Protected files

`git rev-parse origin/main HEAD HEAD:reference/v0.3-rc1` recorded the base
above and tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`.
`git diff --exit-code HEAD -- reference/v0.3-rc1` passed.
`git hash-object runtime/crates/kix-kernel/{src/lib.rs,tests/quarantine_capacity.rs}`
matched both locks before and after work, respectively
`69564b166f0c27f9af5d8422f0a466b18d74c20f` and
`b607996c83a119c349f1cc90469ac1ba82764e20`.
