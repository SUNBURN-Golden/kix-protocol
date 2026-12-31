# Cross-listing payment reference verification

The task input is the supervisor envelope for `plan-plan-commerce-cross-listing-payment-ref`.
The local tracking ref and branch HEAD both resolved to `901f3bbf48fcc22d6a0f23ddc6e8ceb302379428`.
The supervisor prohibited fetch and publication. Remote freshness is unverified.

## Coverage before this change

- Sufficient for the two issued rights and independent listings, `CommerceGateDispatchTests.test_cross_listing_transfer_id` exercises both tickets through transfer.
- Partial for payment binding, `test_commerce_payment_ref_scope_vectors.py` and `test_resale_rejection_atomicity.py` cover primary reference reuse. `CommerceGateDispatchTests.test_resale_payment_checkpoints` covers single-listing payment reads.
- Missing for same-show resale payment reuse across listings, the [new vectors](../../reference/booking_resale_admission/test_commerce_cross_listing_payment_ref_vectors.py) check receipt provenance, crossed observations, redirected pointers and altered payments. `CommerceGateDispatchTests.test_cross_listing_payment_ref` replays all writes and twelve reads, checks successful journal deltas and compares all five states and journals across refusal.

See the [consumer guide](../../docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#one-payment-reference-across-two-listings) for the fixture and scope limits.

## Local evidence

Commands used Python 3.12 from the repository root. Discovery used
`export PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1` and `b=reference/booking_resale_admission`.

| Command | Result |
| --- | --- |
| `python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_cross_listing_transfer_id` | 1 passed before changes |
| `python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_cross_listing_payment_ref` | 1 passed, HTTP 200 / 422 / 200 and resale counts 6 / 6 / 7 |
| `python3.12 -B -m unittest discover -s "$b" -t "$b" -p "$suite"` | 4 passed for test_commerce_cross_listing_payment_ref_vectors.py, 3 for test_commerce_payment_ref_scope_vectors.py, 55 for test_commerce_companion_evidence_index.py |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 90 passed |
| `python3.12 -B -m unittest discover -s "$b" -t "$b"` | 1,194 passed including Commerce after documentation changes |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Gate passed and 7 tests passed |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Passed |
| `cargo test --manifest-path runtime/Cargo.toml -p kix-kernel --locked --offline`, `cargo clippy --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --locked --offline -- -D warnings`, `cargo tree --manifest-path runtime/Cargo.toml -p kix-kernel --edges normal --locked --offline` | All exited 101 during workspace resolution. The local index lacks duckdb for kix-analytics-audit. |

All nine checkers passed in both modes on rerun. The initial docs index check
and self-test failed until docs/README.md linked this report directly.

```bash
for check in check_docs_index check_ci_test_discovery check_bra_evidence_map \
  check_integration_gate_contract_evidence_map check_openapi_contract \
  check_integration_gate_openapi check_commerce_consumer_interface_map \
  check_commerce_journey_read_coverage check_commerce_adverse_outcome_index
do
  python3.12 -B "scripts/$check.py"
  python3.12 -B "scripts/$check.py" --self-test
done
```

For a narrower offline check, a temporary workspace inside the worktree used
unchanged copies of kix-kernel and kix-types with resolver 2. It was removed on
exit. These results do not verify resolution of the repository lockfile.

```bash
cargo generate-lockfile --offline
cargo test -p kix-kernel --locked --offline
cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings
cargo tree -p kix-kernel --edges normal --locked --offline
```

All four passed with 139 tests and only kix-types as a normal dependency.

## Protected identities and remaining gates

Before and after, `git hash-object` returned `69564b166f0c27f9af5d8422f0a466b18d74c20f`
for kernel src/lib.rs and `b607996c83a119c349f1cc90469ac1ba82764e20` for
tests/quarantine_capacity.rs. `git diff --exit-code HEAD -- reference/v0.3-rc1`
was clean against tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`.
The companion JSON SHA-256 remained `094f5d0557f473a6e6da2134ea316a320addc15b230974c4c46d292bd0e9a72d`.

No contract discrepancy or undefined behavior surfaced. The uncommitted
delivery has no implementation or final commit, hosted KTX or KIX run, or
merge. A2 non-author review and exact-head verification remain outstanding.
