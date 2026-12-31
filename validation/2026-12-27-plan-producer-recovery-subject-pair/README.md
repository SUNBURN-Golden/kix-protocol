# plan-producer-recovery-subject-pair

Integration step 1, A2. The supervisor supplied the node brief directly without an issue or task file.
Branch `agent/kix-plan-producer-recovery-subject-pair` had local `origin/main` and HEAD
`901f3bbf48fcc22d6a0f23ddc6e8ceb302379428` before and after work.
The supervisor prohibited network access, fetch, commit and publication. No implementation
commit, final delivery SHA, hosted KTX or KIX run, merge or post-merge result exists for this patch.

## Coverage and outcome

- Sufficient for the two equal-gross commits and distinct identities —
  `integration_gate/test_offline_limits.py::SettlementReadPhaseTests.test_settlement_subject_collision`.
  Its negative controls exchange nested claims.
- Partial for the recovery route, cut and immutable receipts —
  `RecoveryActionBindingTests.test_published_recovery_action_binding` in the same file
  crosses actions for one settlement. The existing snapshot and schema helpers cover read invariance.
- Previously uncovered — `RecoverySubjectPairTests.test_published_recovery_subject_pair`
  replays both on one gate. The two writes return distinct committed receipts at positions 4 and 8.
  Each of four selectors yields one matching cut, one matching receipt and two bare
  UNKNOWN results across the two request forms. All 16 reads preserve state and journals,
  grant no retry and use HTTP 200. Both detached receipt substitutions fail the same
  canonical first-receipt comparison used for successful lookups.
- `published recovery subject pair companion binding` verifies the source bytes, resolves
  the published route and schemas and independently checks the complete matrix and swaps.
  The vector records SHA-256 pins for action binding, subject collision and settlement read phases.
  The published resale manifest digest remains `a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe`.

## Changed paths

- `sdk/conformance/vectors/commerce-recovery-subject-pair.vectors.json`
- `sdk/conformance/conformance.test.mjs`
- `integration_gate/test_offline_limits.py`
- `docs/status/COMMERCE_RESALE_READ_TRANSPORT.md`
- `docs/status/COMMERCE_CONSUMER_INTERFACE_MAP_V1.json` (transport source pins)
- `docs/status/CONSUMER_READ_REGISTRY_CONSISTENCY_V1.json` (interface map digest)
- `docs/README.md` (additional direct index link required by the docs checker)
- `validation/2026-12-27-plan-producer-recovery-subject-pair/README.md`

## Local evidence

Python 3.12.15, Node 24.24.0, Cargo 1.98.1. Cargo and npm ran offline.

| Command | Result |
| --- | --- |
| `git rev-parse origin/main HEAD HEAD:reference/v0.3-rc1`, `git status --short --branch`, `git diff HEAD --exit-code -- reference/v0.3-rc1` | Same local base, protected tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` unchanged |
| `git hash-object runtime/crates/kix-kernel/{src/lib.rs,tests/quarantine_capacity.rs}` | Before and after, respectively `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.RecoverySubjectPairTests` | 1 passed on each run |
| `node --test --test-name-pattern='published recovery subject pair' sdk/conformance/conformance.test.mjs` | 1 passed |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 90 passed |
| `npm --prefix sdk run conformance` | 73 passed |
| `npm --prefix sdk run verify-compat` | read-model-reference-1 passed |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | Passed |
| `python3.12 -B <checker>` and `python3.12 -B <checker> --self-test` for each path below | All 15 passed both modes. The initial docs index failure cleared after adding the validation link. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture passed, 7 tests passed |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Passed |
| `cargo test --manifest-path runtime/Cargo.toml -p kix-kernel --locked` | Exit 101, offline index lacks duckdb required by kix-analytics-audit |
| `cargo clippy --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --locked -- -D warnings` and `cargo tree --manifest-path runtime/Cargo.toml -p kix-kernel --edges normal --locked` | Both exited 101 for the same reason |
| `git archive HEAD runtime/crates/kix-kernel runtime/crates/kix-types rust-toolchain.toml` into a temporary two-crate workspace with resolver 3, then `cargo generate-lockfile --offline` | Passed, temporary lock only |
| `cargo test --offline -p kix-kernel --locked --quiet`, `cargo clippy --offline -p kix-kernel --all-targets --locked -- -D warnings`, `cargo tree --offline -p kix-kernel --edges normal --locked` there | 139 passed, Clippy passed, only kix-types under kix-kernel |
| `git diff --check` | Passed |

Checkers run in both modes

```text
scripts/check_integration_gate_openapi.py
scripts/check_sdk_client.py
scripts/check_read_name_coverage.py
scripts/check_commerce_consumer_interface_map.py
scripts/check_consumer_read_registry_consistency.py
scripts/check_resale_read_sdk_boundary.py
scripts/check_producer_qualification_tuple.py
scripts/check_docs_index.py
scripts/check_ci_test_discovery.py
validation/2026-11-10-plan-commerce-consumer-binding-index/check_consumer_binding_index.py
scripts/check_producer_tuple_delta.py
scripts/check_commerce_journey_read_coverage.py
scripts/check_integration_gate_contract_evidence_map.py
scripts/check_sdk_compat_manifest_evidence_map.py
scripts/check_read_model_queries_evidence_map.py
```

No contract violation or new undefined behavior observed. Full workspace verification remains
unconfirmed. The grant stays `local fixture resale reads only`. Unsupported surfaces remain
`HOLD_SEMANTIC`. External Commerce acceptance remains `UNVERIFIED`. Production recovery,
durability, privacy, provider facts, legal and accounting effects and economic finality remain
`UNDETERMINED`. No live provider, network or chain testing.
