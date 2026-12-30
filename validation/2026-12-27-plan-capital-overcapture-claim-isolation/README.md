# Refused excess capture through frozen F04 credit

Builder evidence for `plan-capital-overcapture-claim-isolation`, integration step 3.
The supervisor supplied the node inline with no issue or task file. Local
`origin/main` and branch `agent/kix-plan-capital-overcapture-claim-isolation`
both resolved to `901f3bbf48fcc22d6a0f23ddc6e8ceb302379428` before and after.
The supervisor prohibited network access and publication, so no fetch,
implementation commit, exact-head KTX or KIX CI run, merge or post-merge
verification took place. Remote freshness remains unverified.

## Changes and prior coverage

- [Canonical comparison](../../reference/credit_advance_f04/fixtures/capital_overcapture_claim_isolation_vectors_v1.json)
- [Public API replay](../../reference/credit_advance_f04/test_capital_overcapture_claim_isolation.py)
- [Field guide](../../docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-overcapture-claim-isolation)
- This validation record

| Requirement | Prior coverage | Evidence |
| --- | --- | --- |
| Atomic excess refusal | Sufficient within Economics | `reference/economics/test_captures.py` tests `test_over_capture_refused_atomically_and_retryable`, `test_over_capture_checked_before_admission`, `test_fixture_multiple_intents_and_over_capture` |
| Split settlement and draw | Partial | F04 `test_capital_split_capture_claim.py::CapitalSplitCaptureClaimTests.test_split_capture_claim` varies the second completion |
| Capture identity and frozen capacity | Partial | F04 `test_capital_cross_group_capture_id.py::CapitalCrossGroupCaptureIdTests.test_cross_group_capture_id` varies group attribution |
| Matched refusal through commitment and freeze, portable checkpoints and contamination controls | Missing | New `CapitalOvercaptureClaimIsolationTests` covers these together |

Raw SHA-256 pins checked by `sha256sum` and replay against the split-capture sources

| Input | SHA-256 |
| --- | --- |
| `reference/economics/fixtures/capture_plan.json` | `b22a68b126d176af881d31d79816b98f41da2aceb66981e6f97bddf748bb93b2` |
| `reference/credit_advance_f04/fixtures/economics_credit_consumer_v1.json` scenario 0, advance 0 and beneficiary role | `19af14b0a788a7d82cc5afce7f0f3a41e28ee0b15409442580ecaec5995eb098` |

## Result and scope

Only `confirmed_then_over_capture` submits `cap-3` for 1 KRW. The exact
`OVER_CAPTURE` refusal preserves the entire view, both first results and
completion records. Confirmed/open/remaining stay 10,000/0/0. Both histories
commit 4,000 + 6,000 KRW with identical settlement envelopes. F04 freezes
10,000, reserves 6,000 and leaves 4,000. Drawn/repaid/outstanding are
6,000/0/6,000. Separate corruptions of gross, claim capacity and advance
capacity fail the arithmetic oracle even when face and residual rise together.
Canonical replay independently checks all bytes.

Each history has a fresh invariant timeline. C1 and C5 checked each step,
C3 applied from draw, C2 and C7 applied to the final snapshot. C4 ran across
draw and final observations within each history. Individual C4 units were
single snapshots. C6 and C8 lacked fields. I1, I2 and I5 checked approve,
bind and draw. Offer lacked a predecessor. I3 and I4 lacked an observation
pair or comparable prior face. No findings. Skips carry no pass credit.
Only draw changed exposure. These supplemental cases leave the 56 indexed
families and derived maps unchanged.

Synthetic only. All observed funds flags were false, including decoded first
results. No provider failure or replacement, retry, repayment, live service,
funds movement or production execution. No contract violation or new undefined
behavior observed. Product limits and legal responsibility remain undetermined.
External Capital acceptance, independent A2 review and merge readiness remain
unverified.

## Local verification

Commands below group repeated invocations by the substituted suite, pattern or script.
The canonical file was written from the replay with
`PYTHONPATH=reference/credit_advance_f04 python3 -B -c 'import test_capital_overcapture_claim_isolation as t; t.PACK.write_bytes(t.canonical(t._pack()))'`.

| Command | Result |
| --- | --- |
| `python3 -B -m unittest discover -s reference/economics -t reference/economics -p test_captures.py` | 14 passed |
| `python3 -B -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p "test_capital_$test.py"` | Passed for split_capture_claim 1, cross_group_capture_id 1, overcapture_claim_isolation 5, companion_evidence_index 57, frozen_claim_invariants 55, exposure_mutation_provenance 44 |
| `python3 -B scripts/check_$check.py` and each with `--self-test` | Passed for capital_fact_binding_matrix, capital_adverse_outcome_index, capital_read_gap_decision_evidence, capital_exposure_mutation_provenance, credit_evidence_map, settlement_evidence_map and ci_test_discovery |
| `python3 -B -m unittest discover -s "reference/$suite" -t "reference/$suite"` | settlement_f01_f03 225, economics 99, credit_advance_f04 547 passed |
| `python3 -B scripts/verify_runtime_architecture.py` and `python3 -B scripts/test_runtime_architecture.py` | Gate passed, 7 tests passed |
| `CARGO_NET_OFFLINE=true cargo test --manifest-path runtime/Cargo.toml -p kix-kernel --locked` and corresponding `cargo clippy --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --locked -- -D warnings` offline | Both exited 101 during workspace resolution. Uncached duckdb required by kix-analytics-audit |
| `CARGO_NET_OFFLINE=true cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Passed |
| `cargo generate-lockfile --offline`, `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings` | 139 tests passed and Clippy passed in a temporary resolver-2 workspace with unchanged copies of kix-kernel and kix-types. Separate local lockfile. Original workspace dependency resolution remains unverified |
| `git diff --check`, `git status --short`, `git diff --exit-code HEAD -- reference/v0.3-rc1` | Clean whitespace, only listed paths changed, historical tree unchanged |
| `git hash-object runtime/crates/kix-kernel/{src/lib.rs,tests/quarantine_capacity.rs}` | Before and after matched `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20` respectively |
