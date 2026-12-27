# plan-commerce-cancel-refusal-after-issue

Local builder delivery on `agent/kix-plan-commerce-cancel-refusal-after-issue`.
The supervisor supplied the node and design directly. No issue or separate task file exists.
`git rev-parse origin/main HEAD` returned `901f3bbf48fcc22d6a0f23ddc6e8ceb302379428`
for both cached main and task HEAD before and after work. This agrees with the design base.
The supervisor prohibited network access, including fetch, so remote freshness is unverified.
Implementation is in the working tree. No implementation commit, final delivery SHA,
KTX or KIX CI run, independent A2 review, merge or post-merge result is available.

## Coverage and result

Under `reference/booking_resale_admission/` the following existing tests sufficiently
cover individual predicates.

- `test_commerce_temporal_vectors.py::test_paid_reservation_expiry` covers refusal after payment.
- `test_commerce_admission_cancellation_vectors.py::test_issued_credential_survives_cancellation_and_explicit_entry_stages` covers refusal after issuance.
- `test_reservation_rejection_atomicity.py::test_cancel_compensation_undefined_leaves_no_trace` and `test_cancel_after_issue_leaves_no_trace` cover rejection atomicity.
- `integration_gate/test_offline_limits.py::CommerceGateDispatchTests.test_issuance_read_after_loss` covers paid and issued reads without admission adoption.

Together these partly covered the journey. The same rejected key across issuance,
a fresh cancellation beside it, their paired current reads and swapped-refusal
controls lacked integrated coverage. The new vector suite replays nine inputs
on one host, compares full canonical receipts and source pins and rejects even
a coordinated swap of expectations and outcomes. The offline gate checks the four
write replies, both read queries through the local-call handler, and state and
journal equality. The companion check rejects crossed outcome references.

The paid refusal and its exact replay both return `COMPENSATION_UNDEFINED`.
Explicit issuance advances the accepted journal from five entries to six.
The fresh key returns `CANCEL_AFTER_ISSUE`. Both later reads retain the active
`issue-B` ticket at version 1 for buyer-B in slot 1. All four credential reads
return `UNKNOWN_RIGHT`. No settlement or admission event occurred.

No contract violation or new undefined behavior was observed under booking
§§9.2–9.6 and read-model §§2.3, 2.10 and 3. This is source-informed in-memory
evidence. Rejected keys do not survive accepted-journal restore. Compensation,
refund obligations, restitution and legal effects remain undetermined.
No provider, funds, chain, production, admission success, consumer acceptance,
durability or finality claim follows. Semantic status remains HOLD_SEMANTIC.

## Commands and results

From the repository root with `b=reference/booking_resale_admission`.
The checker loop ran each listed script normally and with `--self-test`.

| Command | Result |
|---|---|
| `python3 -B -m unittest discover -s "$b" -t "$b" -p 'test_commerce_cancel_refusal_after_issue_vectors.py'` | 5 passed |
| `python3 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_cancel_refusal_after_issue_reads` | 1 passed |
| `python3 -B -m unittest discover -s "$b" -t "$b" -p 'test_commerce_companion_evidence_index.py'` | 56 passed |
| `python3 -B -m unittest discover -s "$b" -t "$b"` | 1,196 passed |
| `python3 -B -m unittest integration_gate.test_offline_limits` | 90 passed |
| `python3 -B scripts/check_${check}.py` and `python3 -B scripts/check_${check}.py --self-test` for `commerce_consumer_interface_map`, `commerce_journey_read_coverage`, `commerce_adverse_outcome_index`, `consumer_read_registry_consistency`, `openapi_contract`, `integration_gate_openapi` | All passed |
| `python3 -B scripts/verify_runtime_architecture.py` and `python3 -B scripts/test_runtime_architecture.py` | Passed, 7 tests |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Passed |
| `cargo test --manifest-path runtime/Cargo.toml -p kix-kernel --locked` | Offline resolution blocked |
| `cargo clippy --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --locked -- -D warnings` | Offline resolution blocked |
| `cargo tree --manifest-path runtime/Cargo.toml -p kix-kernel --edges normal --locked` | Offline resolution blocked |
| `git diff --check`, `git diff --exit-code HEAD -- reference/v0.3-rc1`, `git status --porcelain --untracked-files=all -- reference/v0.3-rc1` | Clean |

With `CARGO_NET_OFFLINE=true`, workspace resolution could not find cached
`duckdb` for `kix-analytics-audit`. For a narrower check, Python
`TemporaryDirectory(dir='.')` and `shutil.copytree` copied the unchanged
`runtime/crates/{kix-kernel,kix-types}` under the same relative paths.
From the temporary kernel crate, `cargo generate-lockfile --offline`,
`cargo test --offline --locked` (139 passed),
`cargo clippy --offline --locked --all-targets -- -D warnings` and
`cargo tree --offline --locked --edges normal` passed. The sole normal
dependency was kix-types. Full workspace resolution remains unverified.

`git hash-object runtime/crates/kix-kernel/{src/lib.rs,tests/quarantine_capacity.rs}`
matched before and after, respectively `69564b166f0c27f9af5d8422f0a466b18d74c20f`
and `b607996c83a119c349f1cc90469ac1ba82764e20`.
A Python JSON comparison against `git show HEAD:docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`
confirmed unchanged original packs and pairs, with 21 families, 467 steps and 97 pairs across 34 fixtures in total.

## Changed paths

- `docs/status/COMMERCE_ADVERSE_OUTCOME_INDEX_V1.json`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/status/COMMERCE_CONSUMER_INTERFACE_MAP_V1.json`
- `docs/status/COMMERCE_CONSUMER_INTERFACE_MAP_V1.md`
- `docs/status/COMMERCE_JOURNEY_READ_COVERAGE_MATRIX_V1.json`
- `docs/status/COMMERCE_JOURNEY_READ_COVERAGE_MATRIX_V1.md`
- `docs/status/CONSUMER_READ_REGISTRY_CONSISTENCY_V1.json`
- `integration_gate/test_offline_limits.py`
- `reference/booking_resale_admission/fixtures/commerce_cancel_refusal_after_issue_inputs_v1.json`
- `reference/booking_resale_admission/fixtures/commerce_cancel_refusal_after_issue_reads_v1.json`
- `reference/booking_resale_admission/fixtures/commerce_cancel_refusal_after_issue_receipts_v1.json`
- `reference/booking_resale_admission/test_commerce_cancel_refusal_after_issue_vectors.py`
- `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`
- `scripts/check_commerce_consumer_interface_map.py`
- `validation/2026-12-27-plan-commerce-cancel-refusal-after-issue/README.md`
