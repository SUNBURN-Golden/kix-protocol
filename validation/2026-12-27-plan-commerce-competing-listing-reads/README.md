# plan-commerce-competing-listing-reads

The supervisor supplied this node inline without an issue or task file.
The task branch and local origin/main both started at
`901f3bbf48fcc22d6a0f23ddc6e8ceb302379428`. The supervisor prohibited fetch,
publication and commits. Remote freshness, A2 review and exact-head KTX and
KIX results remain unverified.

## Coverage before this change

| Requirement | Coverage | Evidence |
|---|---|---|
| Issuance and listing setup, venue lock | Partial | integration_gate/test_offline_limits.py, test_entry_after_delisting and test_relisted_ticket_reads cover cancellation and relisting |
| Second live listing refusal and atomicity | Sufficient at FSM level | reference/booking_resale_admission/test_resale_fsm.py, test_stale_listing_policy_and_expiry_do_not_transfer and test_resale_rejection_atomicity.py, list_resale RIGHT_SALE_LOCKED row |
| Payment, issuance and admission separation | Partial | reference/booking_resale_admission/test_commerce_entry_resale_order_vectors.py, test_complete_output_bytes_and_references |
| Missing listing | Partial | sdk/conformance/vectors/commerce-read-refusals-by-transport.vectors.json covers individual refusals |
| Both IDs, market cardinality, holder, version, credential, portable replies and swapped IDs across this refusal | Uncovered | New test_competing_listing_reads and test_competing_listing_reads_rejects_swapped_listing_details exercise the fork and both negative controls |
| Binding grants and pending reads | Sufficient for existing rows | test_commerce_companion_evidence_index.py, test_complete_index extended to both new checkpoints |

[Fixture and replay](../../docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#second-listing-attempt-on-an-active-ticket)
cover sequential offline dispatch. The active listing makes matches_current_right
false despite the unchanged holder and version. The venue credential stays
ELIGIBLE with a stale presentation. No contract discrepancy or undefined
behavior was observed. No concurrency, external acceptance, provider, production,
durability or economic finality claim follows.

## Local verification

From the root with Python 3.12.15, `PYTHONPATH=.`, `PYTHONDONTWRITEBYTECODE=1`
and `bra=reference/booking_resale_admission`. The commands below use shell
brace expansion for the paired dispatch tests.

| Command | Result |
|---|---|
| `python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_{competing_listing,relisted_ticket}_reads` | 2 passed |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p test_resale_fsm.py` | 9 passed |
| Same discovery with `-p test_resale_rejection_atomicity.py` | 119 passed |
| Same discovery with `-p test_commerce_companion_evidence_index.py` | Initially 1 of 56 failed because the generic envelope check rejected the swap before the expected diagnostic. Added an explicit survivor check. Replayed with `-k competing_listing` (1 passed), then all companion tests passed in full discovery. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 90 passed |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra"` | 1191 passed |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Gate passed and 7 tests passed |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Passed |

Ran each checker below both normally and with `--self-test`. All 26
invocations passed after refreshing the journey matrix pin in the adverse
outcome index and rerunning both adverse checks. Only source pins changed
in that index. The 14 outcomes and the existing journey associations remain
unchanged. Companion coverage is 95 read pairs across 34 fixtures.

```sh
for check in commerce_consumer_interface_map commerce_journey_read_coverage \
  commerce_adverse_outcome_index consumer_read_registry_consistency \
  docs_index status_register read_name_coverage read_model_source_map \
  openapi_contract integration_gate_openapi bra_evidence_map \
  integration_gate_contract_evidence_map producer_qualification_tuple
do
  python3.12 -B "scripts/check_${check}.py"
  python3.12 -B "scripts/check_${check}.py" --self-test
done
```

With `CARGO_NET_OFFLINE=true`, all three workspace commands below exited
101 during dependency resolution. The local index lacks `duckdb` required
by `kix-analytics-audit`.

```sh
cargo test --manifest-path runtime/Cargo.toml -p kix-kernel --locked
cargo clippy --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --locked -- -D warnings
cargo tree --manifest-path runtime/Cargo.toml -p kix-kernel --edges normal --locked
```

For an offline fallback, copied unchanged kix-kernel and kix-types directories
into a temporary worktree-local directory preserving their relative paths.
From the copied kernel, `cargo generate-lockfile`, `cargo test --locked`
(139 passed), `cargo clippy --all-targets --locked -- -D warnings` and
`cargo tree --edges normal --locked` (only kix-types) passed. This used an
isolated lockfile and leaves workspace verification outstanding.

## Preservation

Before and after, `git hash-object runtime/crates/kix-kernel/{src/lib.rs,tests/quarantine_capacity.rs}`
returned `69564b166f0c27f9af5d8422f0a466b18d74c20f` and
`b607996c83a119c349f1cc90469ac1ba82764e20` respectively.
`git rev-parse HEAD:reference/v0.3-rc1` returned
`a6ecb124dc2b2267ca6be19e39fbe2aef143074b`.
`git diff --exit-code HEAD -- reference/v0.3-rc1 .aiops docs/tasks .github/workflows`
and `git diff --check` passed. No protocol, runtime, manifest or grant changed.
