# Equal outstanding exposure and claim capacity

Builder evidence for `plan-plan-capital-equal-outstanding-capacity` (A2).
The supervisor supplied the node and design inline. No issue or task file.
Branch `agent/kix-plan-plan-capital-equal-outstanding-capacity`, cached
`origin/main` and unchanged HEAD at `901f3bbf48fcc22d6a0f23ddc6e8ceb302379428`.
The supervisor prohibited network access, fetch and publication. Remote freshness,
final delivery SHA, independent review, both exact-head CI runs and merge remain
unverified. No merge recommendation.

## Scope and coverage

Under `reference/credit_advance_f04/` the changed paths are
`fixtures/capital_equal_outstanding_capacity_vectors_v1.json`,
`test_capital_equal_outstanding_capacity.py` and `README.md`.
Other changes are this record and
`docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`.

| Prior evidence in that suite | Coverage before this change |
|---|---|
| test_capital_operation_replay_vectors.py, test_frozen_face_and_shared_capacity | Sufficient for repayment and retained reservation |
| test_shared_exposure_contract.py, test_all_scenarios_replay_to_expected | Sufficient for the existing observer |
| test_capital_sibling_draw_reads.py, test_socket_free_replay | Partial for reads across independent histories |
| test_capital_frozen_claim_invariants.py, test_map_matches_recomputation | Partial, covers indexed families only |
| Paired equal outstanding and substitution in both directions | Uncovered |

The new canonical pack (SHA-256
`2ad23e5491e1a7da927e7b68b85d440a1a25de6b135d4b0568850e862599ad05`)
records four path and SHA-256 pairs in `source_pins`. Tests verify the R1
inputs and vectors, transport and profile manifest against existing pins.
An inline Python capture ran the selected writes and gate reads once.
Tests only read the resulting file. The seven checks cover ordered replay,
committed face identity, arithmetic from the single retained note and repayment
arguments, bilateral substitution, observer authority, invariant evaluation
and four socket-free reads with unchanged machine snapshots. C1–C3 and C5–C7
were checked per snapshot. C4 was checked across both sets of observations.
C8 lacks variance fields and is excluded. No index or invariant map change.

Both DRAWN histories leave 30,000 KRW outstanding. Their 30,000 and 40,000
reservations leave 70,000 and 60,000 respectively on the same 100,000 frozen
face. Group authority remains NOT_BOUND with repair NONE. No contract violation
or undefined behavior observed. Synthetic, source-informed evidence only.
No execution, durability, legal or product claim. Limits and recalculation
remain UNDETERMINED with Astra and debtor identity with the User.

## Commands and results

From the root with `F04=reference/credit_advance_f04`. The first five rows
use `python3 -B -m unittest discover -s "$F04" -t "$F04" -p FILE`.

| Command or FILE | Observed result |
|---|---|
| test_capital_equal_outstanding_capacity.py | 7 passed, including rerun |
| test_capital_operation_replay_vectors.py | 10 passed |
| test_capital_sibling_draw_reads.py | 3 passed |
| test_shared_exposure_contract.py | 19 passed |
| test_capital_frozen_claim_invariants.py | 55 passed |
| `python3 -B "$F04/shared_exposure.py" --check` | exit 0 |
| `python3 -B -m unittest discover -s "$F04" -t "$F04"` | 549 passed including focused suites |
| `python3 -B -m unittest integration_gate.test_offline_limits` | 89 passed |
| `python3 -B scripts/$check.py` and same with `--self-test` for check_credit_evidence_map, check_openapi_contract, check_integration_gate_openapi | all six exit 0 |
| `python3 -B scripts/verify_runtime_architecture.py` and `python3 -B scripts/test_runtime_architecture.py` | exit 0, 7 tests passed |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | passed |
| `cargo test --manifest-path runtime/Cargo.toml -p kix-kernel --locked` | exit 101, missing offline duckdb for kix-analytics-audit |
| `cargo clippy --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --locked -- -D warnings` and `cargo tree --manifest-path runtime/Cargo.toml -p kix-kernel --edges normal --locked` | same resolution failure |
| `cargo generate-lockfile`, `cargo test -p kix-kernel --locked`, `cargo clippy -p kix-kernel --all-targets --locked -- -D warnings`, `cargo tree -p kix-kernel --edges normal --locked` | isolated fallback passed, 139 tests, sole dependency kix-types |
| `git diff --check` and `git diff --exit-code HEAD -- reference/v0.3-rc1` | clean |

Cargo ran with `CARGO_NET_OFFLINE=true`. The fallback used a temporary
resolver-2 workspace in the worktree with symlinks to the unchanged manifests
and source entries of kix-kernel and kix-types. Its own lockfile and build
products were temporary. Full workspace dependency resolution remains unverified.

`git hash-object` before and after returned the required blobs under
`runtime/crates/kix-kernel/`.

- `src/lib.rs` — `69564b166f0c27f9af5d8422f0a466b18d74c20f`
- `tests/quarantine_capacity.rs` — `b607996c83a119c349f1cc90469ac1ba82764e20`
