# Capital free/paid claim boundary builder evidence

Task `plan-capital-free-paid-claim-boundary` uses the supervisor-supplied
node brief and design plan from planner run `1796054014` as its task
document. It has no issue or `docs/tasks/` file. The starting task HEAD
and cached `origin/main` both resolved to
`aabd8328774f6af9cbb953d050a1c59e6449c2ee` on
`agent/kix-plan-capital-free-paid-claim-boundary`. Both matched the
planner base. The supervisor owns publication, so implementation, final
task and merge commit SHAs are pending.

Both prerequisites are present in the base. The stage 6 validation
history includes `e4dbaddfb16bf12e69077fb642877137dd42194b`, and the
asset claim isolation vector was added by
`4fe9975c808c62d87cd369d6b661b1ec17fea7fc`.

## Coverage

| Requirement | Prior coverage | New evidence |
| --- | --- | --- |
| Free creation and zero legs | Sufficient in isolation in `reference/economics/test_free_orders.py::FreeOrderTest.test_free_order_completes_at_creation` and `test_free_order_plans_zero_legs`. Mixed-order coverage was absent. | `free_created` verifies `COMPLETED`, zero payable, empty payment plan, zero capture-ledger legs for the order and group pair, and a null settlement ID alongside the paid group. |
| Confirmed capture, committed claim and frozen F04 face | Partial. `reference/credit_advance_f04/test_capital_asset_claim_isolation.py::CapitalAssetClaimIsolationTests.test_asset_claim_isolation` covers the paid KRW trace with a token sibling. | `paid_drawn` ties capture admission and confirmation to the paid group and leg. The full committed claim equals the F04 offer journal face and is the order's sole claim. |
| Free settlement and refund after the paid draw | Sufficient refusal codes in isolation in `FreeOrderTest.test_settle_free_order_refused` and `test_refund_free_order_refused`. No coverage with existing F04 exposure. | Separate calls return `FREE_ORDER_NO_SETTLEMENT` and `FREE_ORDER_NO_REFUND`. The five checkpoint reads agree on a 10,000 KRW frozen face, 6,000 KRW outstanding, zero repaid, and both four-entry accepted journals, including operation bodies and keys. |
| Capital navigation to the paid source | Partial. `reference/credit_advance_f04/test_capital_companion_evidence_index.py::CapitalCompanionEvidenceIndexTests.test_asset_claim_isolation_crossed_result_references` covers crossed result pointers, while source-group association was absent. | The index resolves `group-krw` and joins its settlement and trade IDs to the offered face. A detached index with swapped, resolvable source pointers is rejected. The expanded inventory is 30 packs, 504 entries, 156 supplemental observations and 12 supporting entries. |

The replay compares the full resulting pack with the published canonical
JSON bytes. [Replay verifier](../../reference/credit_advance_f04/test_capital_free_paid_claim_boundary.py) · [Companion index](../../docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#freepaid-claim-boundary)

## Source pins and protected bytes

| Path | Identity |
| --- | --- |
| `reference/economics/fixtures/free_order.json` | SHA-256 `42746ec51145f79f245af76be42090af92e3c632dcb5fc39ca366b9d2520b999` |
| `reference/economics/fixtures/multi_asset_order.json` | SHA-256 `8e153cee07c18ba497c4dae2787e3868b6977295c77e38ab6eb429c3c3e54fc2` |
| `reference/credit_advance_f04/fixtures/economics_credit_consumer_v1.json` | SHA-256 `19af14b0a788a7d82cc5afce7f0f3a41e28ee0b15409442580ecaec5995eb098` |
| `reference/credit_advance_f04/fixtures/capital_free_paid_claim_boundary_vectors_v1.json` | SHA-256 `13ea307b09593670a86a23fd59022485caf9b62760007b7dbc747165c080d2ae`, Git blob `0a3d2af47626f0f376bad1a6a9e951637f578fd7` |
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/**` | 108-file SHA-256 manifest, digest `45ec1688d8af35fe409e17a59980d80754704731b67420fb7c1bdbed9618193b` |

## Changed paths

- [Vector](../../reference/credit_advance_f04/fixtures/capital_free_paid_claim_boundary_vectors_v1.json)
- [Replay verifier](../../reference/credit_advance_f04/test_capital_free_paid_claim_boundary.py)
- [Companion index JSON](../../docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json)
- [Companion index verifier](../../reference/credit_advance_f04/test_capital_companion_evidence_index.py)
- [Companion index guide](../../docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md)
- [Consumer field guide](../../docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-freepaid-claim-boundary)
- [Documentation index](../../docs/README.md)
- `validation/2026-12-01-plan-capital-free-paid-claim-boundary/README.md`

## Commands and results

Python checks used Python 3.12.15, `-B`, `PYTHONPATH=.` and
`PYTHONDONTWRITEBYTECODE=1`. The inline fixture generation and index
append also added `reference/credit_advance_f04` to `PYTHONPATH`.
Rust checks used Cargo and rustc 1.98.1.

| Command | Observed result |
| --- | --- |
| `git status --short --branch` and `git rev-parse origin/main HEAD` | Clean starting branch. Both refs matched the supplied base. |
| Inline `python3.12 -B -` using `canonical(_replay())`, then `sha256sum` and `git hash-object` | Wrote 99,143 canonical bytes. The three source digests and both vector digests matched the pins above. |
| Inline `python3.12 -B -` using `_expected_associations` and `_pin` | Appended the four cases under one pack, sharing the same input and output pin. |
| `python3.12 -B -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p test_capital_free_paid_claim_boundary.py` | The first run found an incorrect expected settlement journal operation label. After changing it to the observed `initiate`, the focused replay passed. |
| `python3.12 -B -m unittest discover -s reference/economics -t reference/economics -p test_free_orders.py` | 6 passed. |
| F04 discovery with `-p test_capital_resale_distribution_checkpoints.py` and `-p test_capital_companion_evidence_index.py` | 2 and 30 passed respectively. |
| `python3.12 -B -m unittest discover -s "reference/$suite" -t "reference/$suite" --quiet` for the eight protocol reference suites | 2,496 passed. Settlement 225, booking/resale/admission 1,118, F04 361, AI delegation 182, token reward 397, provider facts 86, payment effects 28 and economics 99. The first pass stopped at an F04 import error in the existing resale replay. Restoring the helper's original entry point fixed it. The focused resale and index reruns passed, followed by full F04 and the remaining suites. |
| Inline `python3.12 -B -u -` executing the `Stdlib offline document checks` block of `.github/workflows/protocol.yml` with Python 3.12, omitting the plain loopback host probe | All 68 passed, including `check_docs_index.py`, `check_ci_test_discovery.py` and `check_credit_evidence_map.py`, each plain and with `--self-test`. |
| `python3.12 -B scripts/check_openapi_contract.py` and `python3.12 -B scripts/check_integration_gate_openapi.py`, both plain and with `--self-test` | All four passed. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 30 passed. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture check and seven tests passed. |
| `python3.12 -B scripts/check_cargo_offline_cache.py --require` | Exit 1. The local cache contained 16 of 378 locked registry archives. |
| `cargo fmt --all -- --check` from `runtime/` | Passed. |
| `cargo test -p kix-kernel --locked --offline`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings`, `cargo tree -p kix-kernel --edges normal --locked --offline`, `cargo test --workspace --locked --offline`, and `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` from `runtime/` | All five exited 101 during workspace resolution. The offline index lacked `duckdb` for `kix-analytics-audit`. |
| `sha256sum runtime/Cargo.lock runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/transitions.rs` | Captured the three KTX source digests. |
| Inline `python3.12 -B -u -` copying six crates into a temporary workspace, calling `diff -qr` and `cargo generate-lockfile --offline`, then comparing parsed lock entries | All six crate trees and lock entries matched the originals. The temporary workspace was removed at the end. |
| Same five Cargo commands in the six-crate workspace, with `--quiet` on test commands | 139 kernel tests and 332 total tests passed. Both Clippy checks passed. The kernel's sole normal dependency was `kix-types`. |
| `git hash-object` and `git rev-parse HEAD:<path>` for both locks, sorted `git ls-files` and `sha256sum` manifests for `reference/v0.3-rc1`, and `cmp` | Both kernel blobs match the required pins and HEAD. Before and after manifests match for all 108 files. |
| `git diff --check`, protected-path `git diff --exit-code HEAD`, `git status --short --untracked-files=all`, and inline `python3.12 -B -` comparing the index against `git show HEAD:<path>` and checking the path inventory | Exactly eight task paths changed. Protected paths match HEAD. Removing the appended pack reproduces the original index bytes. |

## Deviations and outstanding gates

The supervisor's offline instruction superseded the startup fetch. The
cached main ref matched the planner base. The supplied plan was used
directly because the planner log directory was absent in this environment.
The plain loopback host probe, dependency bootstrap, storage probes,
localnet, Move and ZK checks were outside the local verification scope.
Booking and resale discovery included its existing synthetic loopback
tests. The six-crate fallback covered `kix-types`,
`kix-feature-semantics`, `kix-feature-ir`, `kix-kernel`,
`kix-kernel-v5` and `kix-delegated-exec`. The full Rust workspace
remained unavailable offline.

The replay surfaced no contract violation or contract-undefined behavior.
This source-informed Class B evidence covers synthetic in-memory execution.
Real funds, provider calls, public endpoints, Sui testnet/mainnet, production
runtime, durability, bank exactly-once, chain finality and legal compliance
are outside its verification scope. External `kix-capital` acceptance is
`UNVERIFIED`. Product limits and repayment terms are `UNDETERMINED` with
Astra. Legal responsibility is `UNDETERMINED` with the User and legal counsel.

A2 non-author review, KTX kernel verification and KIX protocol verification
are pending the supervisor's final head. There is no exact-head run ID,
status or conclusion for either workflow. Post-merge checks are pending an
authorized merge.
