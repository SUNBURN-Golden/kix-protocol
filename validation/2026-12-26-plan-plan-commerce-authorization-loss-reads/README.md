# Missing admission authorization reply

Builder evidence for `plan-plan-commerce-authorization-loss-reads`, integration step 2.
The supervisor supplied the node and design in-session. There is no task issue or task file.
Local `origin/main` and branch HEAD both resolved to `901f3bbf48fcc22d6a0f23ddc6e8ceb302379428`.
The supervisor prohibited network access and publication, so the base was read without fetching.
This is an uncommitted worktree result. Final head, non-author A2 review, hosted KTX and KIX runs and merge evidence remain outstanding.

## Reading the [fixture](../../reference/booking_resale_admission/fixtures/commerce_authorization_loss_reads_v1.json)

The caller sent one `op-booking-admission-authorize-B` with key `key-admit-B` in each independent history.
Both timed out with `UNKNOWN`, no receipt and zero automatic follow-ups.
The caller cannot infer dispatch, acceptance, failure, permission to retry or physical entry.
The following observations are separate explicit reads. Only the replay harness knows the fault point and hidden receipt.

| Fault | Dispatches | Venue admission and credential | Buyer booking | Admission ID | Admission / reservation journal counts |
|---|---:|---|---|---|---|
| Before dispatch | 0 | ELIGIBLE | ISSUED | null | 2 / 7 |
| After success | 1 | AUTHORIZED | ADMISSION_AUTHORIZED | admit-B | 3 / 8 |

Both venue reads describe the same active `issue-B` at version 1. A fresh presentation compares the holder and version and has a null decision in both cases.
The booking still carries the paid order, amount, currency, payment and quote references and issued right from setup.
Authorization appends one entry each to admission and reservation. Neither history reaches `consume-B`, sets a consume ID or advances the version.
Each source reports its own position at logical time 1000000 ms. These observations cannot reconstruct the first receipt or establish a recovery cut.
Operation recovery remains `NOT_BOUND` with no fallback or retry grant.

## Coverage and provenance

- **Sufficient for original inputs.** [Journey](../../reference/booking_resale_admission/test_commerce_journey_conformance.py) `test_payment_issuance_and_admission_are_separate_facts` and [tuple](../../reference/booking_resale_admission/test_commerce_fixture_tuple_conformance.py) `test_vectors` and `test_all_first_acceptances_resolve` cover the existing journey and receipts.
- **Partial for loss.** [Offline gate](../../integration_gate/test_offline_limits.py) `test_admission_read_after_loss` exercises consumption and `test_payment_to_entry_reads` covers ordinary checkpoints. [Admission FSM](../../reference/booking_resale_admission/test_admission_fsm.py) `test_issued_credential_is_consumed_once_and_replay_does_not_bump_version` covers successful consumption.
- **New coverage.** `CommerceGateDispatchTests.test_authorization_loss_reads` checks the fixture's five SHA-256 and Git blob pins, the vector's ordered eight-step setup through adopt-B, journey input and direct receipt at index 28, equal initial snapshots and exact write evidence. It resolves transport bindings 5, 6 and 1 for `get_admission`, `get_credential` and `get_booking` respectively. It compares complete requests and replies and checks unchanged state and journals on all five machines during each read.
- **Previously uncovered control.** `test_authorization_loss_reads_reject_swapped_branches` exchanges the replies while retaining fault labels and producer evidence. The same replay rejects the first crossed admission reply.

This standalone fixture leaves the historical indexes and pins intact. The four changed paths are the linked fixture and offline gate test, [docs index](../../docs/README.md) and this record.
Evidence is source-informed, socket-free and non-normative. The read profile stays `read-model-reference-1`, grants `none`, semantic status `HOLD_SEMANTIC`.
External acceptance by `kix-commerce-apps` remains `UNVERIFIED`. Product policy, provider facts, legal and accounting effects and economic finality remain `UNDETERMINED`.
No contract violation or new undefined behavior was identified. No authentication, real funds, production readiness, durability, distributed recovery or chain finality was tested.

## Local verification

From the repository root with `export PYTHONDONTWRITEBYTECODE=1` and `b=reference/booking_resale_admission`. Cargo ran in `runtime/`.

| Command | Result |
|---|---|
| `python3 -m unittest -v integration_gate.test_offline_limits.CommerceGateDispatchTests.test_authorization_loss_reads integration_gate.test_offline_limits.CommerceGateDispatchTests.test_authorization_loss_reads_reject_swapped_branches` | 2 passed, including rerun after binding checks |
| `PYTHONPATH=".:$b" python3 -m unittest test_commerce_journey_conformance test_commerce_fixture_tuple_conformance test_commerce_admission_lost_reply test_admission_rejection_atomicity test_admission_fsm.AdmissionFsmTests.test_issued_credential_is_consumed_once_and_replay_does_not_bump_version test_commerce_companion_evidence_index test_commerce_delivery_evidence_index` | 181 passed |
| `python3 -m unittest integration_gate.test_offline_limits` | 91 passed |
| `PYTHONPATH=. python3 -` with flattened `unittest.defaultTestLoader.discover(b, top_level_dir=b)` excluding only `test_admission_fsm.AdmissionFsmTests.test_loopback_rejects_fsm_names_and_matches_published_admit` because it opens a socket | 1,189 passed |
| `npm_config_offline=true npm --prefix sdk run conformance` | 72 passed |
| `python3 scripts/verify_runtime_architecture.py` and `python3 scripts/test_runtime_architecture.py` | Gate passed and 7 tests passed |
| `cargo fmt --all -- --check` | Passed |
| `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, `cargo tree --offline --locked -p kix-kernel --edges normal` | Each exited 101 before execution. Offline index lacks duckdb required by kix-analytics-audit. No Rust changes. |

All 14 checkers passed both modes with the following loop.

```bash
set -e
for script in scripts/check_{docs_index,ci_test_discovery,openapi_contract,integration_gate_openapi,bra_evidence_map,integration_gate_contract_evidence_map,commerce_consumer_interface_map,commerce_journey_read_coverage,consumer_read_registry_consistency,commerce_adverse_outcome_index,read_name_coverage,read_model_source_map,read_model_queries_evidence_map}.py validation/2026-11-10-plan-commerce-consumer-binding-index/check_consumer_binding_index.py; do
  python3 "$script" >/dev/null
  python3 "$script" --self-test >/dev/null
  echo "$script passed both"
done
```

Before and after work, `git hash-object runtime/crates/kix-kernel/{src/lib.rs,tests/quarantine_capacity.rs}` returned
`69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20`.
`git diff --exit-code origin/main -- reference/v0.3-rc1` was clean both times.
`git rev-parse origin/main HEAD HEAD:reference/v0.3-rc1` identified the base above and frozen tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`.
