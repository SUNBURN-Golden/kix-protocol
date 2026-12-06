# Order B payment refusals through venue entry

Node `plan-commerce-payment-to-entry-reads` uses the supervisor-supplied node
specification and design as its task input. The node has no issue or task
document under `docs/tasks/`. The local `origin/main` ref and the task branch
`agent/kix-plan-commerce-payment-to-entry-reads` both resolved to
`1fe9e51d0fa28275021cf2dab0b16f5b6be29b06` at session start.

## Coverage

| Requirement | Before this node | Local evidence |
|---|---|---|
| Original write identities, receipts and refusal codes | Sufficient for isolated writes. `CommerceGateDispatchTests.test_control_outcomes` checks controls on fresh histories. `CommerceFixtureTupleTests.test_vectors` and `test_booking_branch_full_receipts` replay pinned vectors and receipts. | One gate dispatches the 12 original envelopes, checks full outcomes and verifies each accepted write's per-machine journal delta. |
| Booking and venue visibility around the refusals | Partial. `CommerceGateDispatchTests.test_payment_loss_booking_reads` and `test_issuance_read_after_loss` cover payment and issuance visibility in different histories. | The new replay checks `CONFIRMED` after amount 1 is rejected, `PAYMENT_NOTED` after the valid fixture payment of 12000, and `ISSUED` for `issue-B` paired with `UNKNOWN_RIGHT` after the adoption refusal. |
| Separate adoption, authorization and consumption after the refusals | Partial. The three writes have journey receipts and existing tuple coverage. | The same replay checks complete reads after each valid write, ending at `CONSUMED` with `consume-B` and version 2. Both refusals and all 12 point reads preserve all five business snapshots and accepted journals. |
| Checkpoint-specific index links and a later-read substitution | Uncovered for this history. | Six appended rows pin the fixture and published transport map. Detached tests reject a freshly pinned post-adoption status and body, a substituted body alone, and a response pointer redirected to adoption. |

[Fixture, checkpoint table and focused replay](../../docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#order-b-payment-refusals-through-venue-entry)

## Commands and results

Python 3.12.15 and Rust toolchain 1.98.1 were available locally. Commands run
from the repository root unless indicated otherwise.

| Command | Result |
|---|---|
| `git status --short --branch` | Clean starting worktree on the expected branch. |
| `git rev-parse origin/main HEAD HEAD:reference/v0.3-rc1` | Local refs matched at the base above. Frozen tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`. |
| `git hash-object runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Both baseline blobs matched the required IDs below. |
| `ls -ld /workspace/kix-run/logs/planner_1796517506` | Planner-log directory absent. The supplied design was the implementation input. |
| Inline Python socket-guarded replay of vector positions 22, 23, 24, 25, 84, 26, 28, 29, 87, 30, 31, 32 | Observed the planned outcomes and journal counts, then captured the full fixture and generated the six index rows. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_payment_to_entry_reads` | Passed, 1 test. |
| `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=reference/booking_resale_admission python3.12 -B -m unittest test_commerce_companion_evidence_index test_commerce_fixture_tuple_conformance` | Passed, 56 tests. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | Passed, 68 tests. |
| `python3.12 -B -m unittest discover -s reference/booking_resale_admission -p 'test_commerce*.py'` | Passed, 249 tests. |
| `python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission` | Passed, 1,140 tests. Included the existing disposable localhost gate test. |
| Inline `python3.12 -B -` with the same unittest discovery, a `socket.*` audit guard, and a filter for the one listener-based test | Passed, 1,139 tests and one excluded. |
| `python3.12 -B scripts/check_<name>.py`, each with and without `--self-test`, for `docs_index`, `ci_test_discovery`, `read_model_source_map`, `openapi_contract`, `integration_gate_openapi`, `bra_evidence_map`, `integration_gate_contract_evidence_map`, `sdk_compat_manifest_evidence_map`, and `ci_checker_wiring` | All 18 commands passed. |
| `python3.12 -B validation/2026-11-10-plan-commerce-consumer-binding-index/check_consumer_binding_index.py`, with and without `--self-test` | Both passed. The historical index still reports 13 `NOT_BOUND` read rows. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture check and seven tests passed. |
| `cargo fmt --all -- --check` in `runtime/` | Passed. |
| `cargo test --offline -p kix-kernel --locked`, `cargo clippy --offline -p kix-kernel --all-targets --locked -- -D warnings`, `cargo tree --offline -p kix-kernel --edges normal --locked` in `runtime/` | Each exited 101 at dependency resolution. The offline cache lacks `duckdb`, required by workspace member `kix-analytics-audit`. |
| `python3.12 -B scripts/check_cargo_offline_cache.py --require`, summarized from JSON | Exit 1. Missing 362 archives, including `duckdb` 1.20000.1. |
| Inline Python temporary workspace under `.local/verification` with `diff -qr` crate comparisons, `cargo generate-lockfile --offline`, lock record comparison and the same three Cargo commands | A shell cleanup form was rejected before execution. The Python temporary directory ran successfully and was removed. Both crate copies and lock records matched. Kernel 139 tests passed, Clippy passed with warnings denied, and `kix-types` was the sole normal dependency. |
| `git hash-object --no-filters` on both locked paths, `git rev-parse HEAD origin/main HEAD:reference/v0.3-rc1`, and inline Python comparing the working tree to `git ls-tree -rz HEAD` | Both locked blobs and all 108 frozen file blobs matched. A first inventory also found five ignored bytecode files generated by test subprocesses. They were removed and the complete file inventory then matched. |
| Inline Python comparing the companion JSON to `git show HEAD:<path>` and resolving links in the new checkpoint section | Preserved the existing bytes for 19 packs and 64 read pairs. All 19 documentation links and pointers resolved. |
| `git diff --exit-code HEAD -- .aiops docs/tasks .github/workflows runtime reference/v0.3-rc1`, `git diff --check`, and `git status --short --branch --untracked-files=all` | Protected paths and whitespace checks passed. Status listed the seven task files. |

## Changed paths

- `docs/README.md`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md`
- `integration_gate/test_offline_limits.py`
- `reference/booking_resale_admission/fixtures/commerce_payment_to_entry_reads_v1.json`
- `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`
- `validation/2026-12-06-plan-commerce-payment-to-entry-reads/README.md`

## Preservation and review

| Locked path | Required Git blob |
|---|---|
| `runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` |

The supervisor's no-network rule takes precedence over the session-start
fetch. Remote freshness is unverified. The broader booking discovery included
`test_loopback_rejects_fsm_names_and_matches_published_admit`, which opened a
disposable localhost listener. The new replay and its index suite ran offline.
The rerun blocked socket use and excluded that listener test. Original-workspace
Rust verification is limited by the offline cache. The two-crate fallback
verified the kernel from unchanged source copies and matching lock records.

The delivery is an uncommitted patch with `HEAD` still at the base. The
supervisor handles the implementation and final task commits. A2 non-author
exact-HEAD review and both hosted workflows, KTX kernel verification and KIX
protocol verification, await the final commit. Run IDs, conclusions and
post-merge verification are pending.

No contract violation or undefined behavior was found in this replay. These
source-informed in-memory results cover synthetic evidence only. External
Commerce acceptance is `UNVERIFIED`. Prices, fees, TTLs, provider terms, legal
effects and accounting remain `UNDETERMINED` with their existing owners.
Operational funding, provider calls, public endpoints, chain execution,
production durability, distributed fencing and retry authority are outside
the evidence.
