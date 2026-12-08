# Capital shared-exposure reconcile completeness gap

Builder evidence for `plan-capital-reconcile-completeness-gap` on
`agent/kix-plan-capital-reconcile-completeness-gap`. The supplied node brief
is the task input; it cites KIX planner run `1796722115` and has no GitHub
issue or repository task document under `docs/tasks/`.

The starting branch HEAD and cached `origin/main` both resolve to
`f7b64a645a92d9fdab30fb32cc6f0d8f64440762` (zero local base delta). The
supervisor's no-network instruction governs this session, so no `git fetch`
occurred and remote freshness is unverified. The deliverable is the worktree
patch; implementation and final delivery commit SHAs are pending the
supervisor's commit.

## Existing coverage and added evidence

| Acceptance requirement | Coverage before this node | Evidence added here |
| --- | --- | --- |
| Single-claim reconcile receipt freshness vs post-refund variance | Sufficient in isolation via `test_capital_reconcile_freshness_vectors.py::CapitalReconcileFreshnessVectorTests.test_complete_history_vectors` (`F1_historical_reconcile_current_gap`). | Reused R3 setup recipe and synthetic literals (`100,000` KRW gross, `15,000` KRW advance, `100,000` KRW full refund, `100,000` KRW limit, `0` tolerance) across two claims in one pack. |
| Distinct-claim shared-exposure aggregation under caller-supplied limit | Sufficient in isolation via `test_shared_exposure_contract.py::SharedExposureContractTests.test_all_scenarios_replay_to_expected` and `test_capital_cross_claim_history_vectors.py`. | Composed `claim-fresh` / `adv-fresh` and `claim-stale` / `adv-stale` into `synthetic-completeness-pool` (`limit=100,000`), verifying `claim_count=2`, `advance_count=2`, `group_open_face=200,000`, `group_reserved_open=30,000`, `group_outstanding_exposure=30,000`. |
| Matched-only sum vs full-group observation distinguishability when one member's matched receipt is stale | Not covered across two claims in one shared-exposure group. | Verified in `CapitalSharedExposureReconcileCompletenessTests.test_complete_replay`, `test_state_and_journals_unchanged`, and `test_group_and_matched_only_are_distinguishable` (`0` matched-only diagnostic sum vs `-100,000` current stale variance and `claim_count=2` full group). |
| Detached controls rejecting a substituted matched-instead-of-stale claim | Not covered. | Added `CapitalSharedExposureReconcileCompletenessTests.test_detached_matched_substitution_is_rejected` and `CapitalCompanionEvidenceIndexTests.test_shared_exposure_reconcile_completeness_crossed_references`. |
| Class B recording for contract-undefined currentness/completeness relation | Not indexed for this pack. | Recorded below and indexed as `CB-219` in `docs/status/CLASS_B_CHARACTERIZATION_INDEX.md`. |
| Companion index, field guide, frozen-claim invariant map, fact binding matrix and docs index | Existing 53-family index/map/matrix did not include the new comparison pack. | Appended 54th family `capital_shared_exposure_reconcile_completeness` (3 entries, 13 supplemental observations), updated field guide, regenerated invariant map (`54` packs, `1074` units, `850` checked, `224` skipped, `0` findings), updated fact binding matrix (`54` families, `124` cells, `21` `NOT_BOUND`), and indexed in `docs/README.md`. |

[New replay suite](../../reference/credit_advance_f04/test_capital_shared_exposure_reconcile_completeness.py) · [Companion index verifier](../../reference/credit_advance_f04/test_capital_companion_evidence_index.py)

## Class B characterization (AGENTS.md §8 B)

No explicit contract violation (Class C) was found. The contract-undefined
relation is recorded as Class B instead of asserted as protocol semantics:

Class B (pack capital_shared_exposure_reconcile_completeness): CREDIT_ADVANCE_F04.md §7.11 does not define which reconcile receipt is current, any group reconciliation-completeness predicate over matched rows, or any refund-component variance; owner: Astra / payment provider.

Test citation:
`reference/credit_advance_f04/test_capital_shared_exposure_reconcile_completeness.py::CapitalSharedExposureReconcileCompletenessTests.test_complete_replay`

## Fixture pins and observed state

| Artifact | SHA-256 | Git blob |
| --- | --- | --- |
| [Comparison pack](../../reference/credit_advance_f04/fixtures/capital_shared_exposure_reconcile_completeness_vectors_v1.json) | `08acf40e479acd68d9c8b6069d12127e9041f00c1ca17fae40d74dcf1b6a06fe` | `e09f6d0d9441a1331ec69f040fa5ccc71b5f43d9` |
| [Companion index JSON](../../docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json) | `248f6910f66465f58df18ae226cd6a56319e5058aeb4d3d63c2a0b899609daa9` | `03addcb3c2579c3146daba78ce4a503da359b916` |

Both claims reuse the R3 setup recipe (`100,000` KRW gross, `97,000` KRW
confirmed cash, `3,000` KRW fee, `95,000` organizer + `5,000` platform,
`15,000` KRW drawn advance, `85,000` KRW residual unreserved). Both claims
carry `matched=true` process-local settlement and credit reconcile receipts at
`entry_count=4`. On `claim-fresh`, current settlement remains at 4 journal
entries with matching `state_digest`, `100,000` KRW settlement outstanding and
`0` KRW variance (`ZERO`, `within_tolerance=true` at caller-supplied
`tolerance=0`). On `claim-stale`, a later full-gross `bind_refund` (`100,000`
KRW) appends the single 5th settlement journal entry (`FIXTURE_FULL_GROSS_RECLASS`,
`0` KRW settlement outstanding), changing `state_digest` so the earlier
`matched=true` receipt (and its original-key duplicate replay) is stale while
current variance is `-100,000` KRW (`NEGATIVE`, `within_tolerance=false`) and
the refund component stays `NOT_BOUND`. Both frozen F04 faces, reserved sums,
advance views and 4-entry credit journals remain byte-identical across every
observation. `observe_shared_exposure` on `synthetic-completeness-pool`
(`limit=100,000`) counts both claims once (`claim_count=2`, `advance_count=2`,
`group_open_face=200,000`, `group_reserved_open=30,000`,
`group_outstanding_exposure=30,000`, `group_residual_unreserved=170,000`,
`within_limit=true`).

## Changed paths

- `reference/credit_advance_f04/fixtures/capital_shared_exposure_reconcile_completeness_vectors_v1.json` (new)
- `reference/credit_advance_f04/test_capital_shared_exposure_reconcile_completeness.py` (new)
- `reference/credit_advance_f04/test_capital_companion_evidence_index.py`
- `reference/credit_advance_f04/capital_frozen_claim_invariant_support.py`
- `reference/credit_advance_f04/test_capital_frozen_claim_invariants.py`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`
- `docs/status/CAPITAL_FROZEN_CLAIM_INVARIANTS_MAP_V1.json`
- `docs/status/CAPITAL_FROZEN_CLAIM_INVARIANTS_MAP_V1.md`
- `docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.json`
- `docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.md`
- `scripts/check_capital_fact_binding_matrix.py`
- `docs/status/CLASS_B_CHARACTERIZATION_INDEX.md`
- `docs/README.md`
- `validation/2026-12-08-plan-capital-shared-exposure-reconcile-completeness/README.md` (new)

## Local verification

Commands ran from the repository root with Python 3.13.5 and
`PYTHONDONTWRITEBYTECODE=1`.

| Command | Actual result |
| --- | --- |
| `git status -sb`, `git rev-parse HEAD`, `git rev-parse --verify origin/main`, `git hash-object runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Branch `agent/kix-plan-capital-reconcile-completeness-gap`, `HEAD` and `origin/main` both `f7b64a645a92d9fdab30fb32cc6f0d8f64440762`; locked blobs `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20`. |
| Inline `python3` using `shared_exposure.canonical` to write `capital_shared_exposure_reconcile_completeness_vectors_v1.json`, plus `git hash-object` | Wrote 53,244 canonical bytes (`sha256=08acf40e479acd68d9c8b6069d12127e9041f00c1ca17fae40d74dcf1b6a06fe`, `gitBlob=e09f6d0d9441a1331ec69f040fa5ccc71b5f43d9`). |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p 'test_capital_shared_exposure_reconcile_completeness.py' -v` | Passed: 5 tests OK (including detached matched-claim substitution controls). |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p 'test_capital_companion_evidence_index.py' -v` | Passed: 55 tests OK (`54` packs, `556` entries, `518` observations, `12` supporting entries, including `test_shared_exposure_reconcile_completeness_crossed_references`). |
| `PYTHONDONTWRITEBYTECODE=1 python3 reference/credit_advance_f04/capital_frozen_claim_invariant_support.py` | Regenerated JSON and Markdown maps (`packs=54 units_total=1074 units_checked=850 units_skipped=224 findings=0 class_b=0`). |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p 'test_capital_frozen_claim_invariants.py' -v` | Passed: 54 tests OK. |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04` | Passed: 487 tests OK. |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s "reference/$suite" -t "reference/$suite"` across all 7 other reference suites | Passed 2,175 tests (`settlement_f01_f03` 225, `booking_resale_admission` 1,158, `ai_delegation` 182, `token_reward` 397, `provider_facts` 86, `payment_effects` 28, `economics` 99); 2,662 total across all 8 suites. |
| `scripts/check_docs_index.py`, `scripts/check_class_b_index.py`, `scripts/check_capital_fact_binding_matrix.py`, `scripts/check_ci_test_discovery.py`, `scripts/check_credit_evidence_map.py`, `scripts/check_settlement_evidence_map.py` (plain and `--self-test`) | All 12 passed (`docs index ok: scanned=596 indexed=561 allowlisted=35`; `class B index ok: rows=219 sources=74 symbols=48`; `capital fact binding matrix ok: families=54 facts=8 reads=3 cells=124 not_bound=21`; `ci test discovery ok: reference/credit_advance_f04 files=70`). |
| Full `protocol.yml` `Stdlib offline document checks` block (77 executed commands: all plain + `--self-test` checkers, with `--self-test` for host/cache checkers) | Exit 0 (`ALL_STDLIB_CHECKS_PASS`). |
| `integration_gate.test_offline_limits`, `scripts/verify_commerce.py --report /tmp/kix-completeness-gap-commerce.json`, `scripts/verify_runtime_architecture.py`, `scripts/test_runtime_architecture.py`, `scripts/check_openapi_contract.py` (+ `--self-test`), `scripts/check_integration_gate_openapi.py` (+ `--self-test`), `scripts/check_ci_checker_wiring.py` (+ `--self-test`), `scripts/check_evidence_map_rollup.py` (+ `--self-test`) | All passed (`77` offline-limits tests, commerce `PASS`, architecture gate OK + `7` tests, OpenAPI `94` commands pinned, `42` wired CI checkers, `25` rolled-up contracts). |
| `git diff --name-only -- runtime/`, `git hash-object` on locked blobs, `(cd runtime && cargo fmt --all -- --check)`, `scripts/check_cargo_offline_cache.py` | Empty `runtime/` diff; locked blobs unchanged; `cargo fmt --check` exit 0; offline Cargo cache has `16/378` crates, so full `cargo test -p kix-kernel --locked --offline` was not run locally and awaits hosted exact-head KTX CI. |

## Non-claims, protected files and remaining gates

- This is source-informed Class B offline synthetic evidence, not clean-room
  verification, independent review, external `kix-capital` acceptance or
  production readiness.
- No completeness predicate, closed group total, tolerance default, product
  limit, netting rule, waterfall, legal debtor binding or new protocol command
  is introduced. Both observers keep `NOT_BOUND`, `repair=NONE`,
  `refund_component=NOT_BOUND`, `fail_closed=true`, `mutates_state=false`,
  `authorizes_exposure=false`, and `legal_debtor_bound=false`.
- Product limits and tolerance remain `UNDETERMINED` with Astra; external cash
  reconciliation remains `UNDETERMINED` with the payment provider; legal
  responsibility remains `UNDETERMINED` with User/legal; external `kix-capital`
  acceptance remains `UNVERIFIED`.
- No real funds, real PG/bank/KYC calls, public endpoints, Sui testnet or
  mainnet, R2/storage engine, new coin/TIX module, secrets or production
  runtime are used.
- Locked blobs (`runtime/crates/kix-kernel/src/lib.rs`
  `69564b166f0c27f9af5d8422f0a466b18d74c20f` and
  `runtime/crates/kix-kernel/tests/quarantine_capacity.rs`
  `b607996c83a119c349f1cc90469ac1ba82764e20`) and `reference/v0.3-rc1/**`
  (`45ec1688d8af35fe409e17a59980d80754704731b67420fb7c1bdbed9618193b`) remain
  byte-identical.
- A2 non-author exact-head review, hosted exact-head KTX kernel verification
  and KIX protocol verification, and merge authorization remain separate
  delivery gates outside this builder session.
