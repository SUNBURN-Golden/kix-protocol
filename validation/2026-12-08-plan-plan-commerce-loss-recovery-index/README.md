# Commerce loss/recovery index

Task `plan-plan-commerce-loss-recovery-index` uses the supplied builder
brief and design plan as its task document. The source is planner run
`1796693731`; there is no GitHub issue and no file under `docs/tasks/`.
The worktree branch is `agent/kix-plan-plan-commerce-loss-recovery-index`,
cut from current `main`. After `git fetch origin main`, the observed
`origin/main` and the task HEAD both resolved to
`1242e27f074977238157a1a59fb7cf2f88a552ea`. Delivery is the local
worktree patch; the supervisor publishes it. A2 non-author review and
exact-head KTX kernel and KIX protocol CI are pending publication. There
are no delivery or merge SHAs and no CI run IDs yet.

The companion record `docs/status/COMMERCE_LOSS_RECOVERY_INDEX_V1.json`
is non-normative and is linked from the delivery index by one new key,
`loss_recovery_ref`. It completes the integration-step-2 consumer
adverse-path map for the three merged loss histories that are not among
the delivery index's eight fixtures: the initial hold loss, the resale
payment recovery and the lost delisting receipt. All six cases keep the
caller-visible outcome `UNKNOWN` with one attempt, a null receipt and
zero follow-up calls. Initial hold has no published recovery binding and
stays `NOT_BOUND` with no fallback. Resale payment and lost delisting
resolve to the already-published
`POST /x-kix-contract-only/read/get_operation_recovery` binding
(`docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/15`)
under `commerce-resale-read-transport-1`, grants `local fixture resale
reads only`, with `retry_granted: false` in every observed response. No
unresolved `UNKNOWN` is polled, retried or replaced.

## Coverage

The three fixtures and their socket-free replays already existed. This
node adds an index-level association, not new runtime behavior.

| Requirement | Existing coverage | Added evidence |
|---|---|---|
| Initial hold caller/producer outcomes before and after dispatch | Sufficient in `CommerceGateDispatchTests.test_initial_hold_loss` in [test_offline_limits.py](../../integration_gate/test_offline_limits.py); the fixture already pins its source vector and journey receipts. | An ordered index entry with the two cases, exact caller/producer pointers, the hidden journey receipt and `NOT_BOUND` recovery with every binding field null. |
| Resale payment recovery before and after dispatch | Sufficient in `CommerceGateDispatchTests.test_resale_payment_recovery`; the fixture already carries the published recovery observations. | An ordered entry recording `UNKNOWN`/`CUT_AVAILABLE`, the exact first receipt, and binding 15 under its documented profile and grant with `retry_granted: false`. |
| Lost delisting receipt before and after dispatch | Sufficient in `CommerceGateDispatchTests.test_lost_delisting_receipt`; the fixture already carries the recovery observations. | The same ordered entry shape, resolving to the entry/resale-order step-12 receipt. |
| Only documented recovery bindings are claimed | Partial before this node: no index enumerated the recovery binding per loss family. | The validator resolves binding 15, matches its route/method/query, the profile grant and the manifest SHA-256, and rejects every other recovery binding. |
| Initial hold claims no recovery | Uncovered at index level. | `NOT_BOUND` with all binding fields and `fallback_ref` null, plus a scan proving `get_operation_recovery` does not occur in that fixture. |
| Index coverage, order and pin integrity | The parent validator checked its eight fixtures and 11 pins. | Detached controls reject a missing entry, a duplicate entry, reordered entries, reordered cases, crossed operations, crossed receipts, a `BOUND` claim on initial hold, a non-binding-15 claim, a stale pin and a wrong parent link. |

The existing eight delivery fixtures, their 17 cases and their 11 pins
are unchanged. Only the parent exact-key set and the link assertion
change.

## Worktree evidence

| Protected path | Identity |
|---|---|
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` (before and after) |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` (before and after) |
| `reference/v0.3-rc1/` | Git tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` (unchanged) |

The patch changes these five paths.

- `docs/status/COMMERCE_LOSS_RECOVERY_INDEX_V1.json` (new)
- `docs/status/COMMERCE_DELIVERY_EVIDENCE_INDEX_V1.json` (one new key)
- `reference/booking_resale_admission/test_commerce_delivery_evidence_index.py`
- `docs/README.md`
- `validation/2026-12-08-plan-plan-commerce-loss-recovery-index/README.md`

No fixture byte, command, route, policy value, runtime file, contract or
CI workflow changes.

## Local commands and results

Python verification used Python 3.12 with `PYTHONDONTWRITEBYTECODE=1` and
`-B`. `$bra` is `reference/booking_resale_admission`. Commands ran in the
foreground.

| Command | Actual result |
|---|---|
| `git fetch origin main`; `git rev-parse origin/main HEAD` | Exit 0. Both refs `1242e27f074977238157a1a59fb7cf2f88a552ea`. |
| `git hash-object runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Both locked blobs matched, before and after the work. |
| `PYTHONPATH="$bra" python3.12 -B -m unittest -v test_commerce_delivery_evidence_index` | Exit 0. 17 tests passed: the six existing tests plus eleven new positive/negative checks. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_initial_hold_loss ...test_resale_payment_recovery ...test_lost_delisting_receipt` | Exit 0. 3 tests passed. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra"` | Exit 0. 1,158 tests passed. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | Exit 0. 77 tests passed. |
| `python3 -B scripts/check_docs_index.py` and `--self-test` | Exit 0 both. The new validation record is indexed and the self-test passed. |
| `python3 -B scripts/check_ci_test_discovery.py` and `--self-test` | Exit 0 both. The edited reference validator is already discovered; the self-test passed 18 negative controls. |
| `npm_config_offline=true npm --prefix sdk run conformance` | Exit 0. 60 tests passed, including the delivery-index fixture count and the unbound reads/proposed recovery lookup. |
| `python3 -B scripts/verify_runtime_architecture.py` and `python3 -B scripts/test_runtime_architecture.py` | Exit 0 both. Architecture gate passed; 7 tests passed. |
| `cargo +1.98.1 fmt --manifest-path runtime/Cargo.toml --all -- --check` | Exit 0. |
| `cargo +1.98.1 test -p kix-kernel --locked --offline` | Exit 0. 139 tests passed across the kernel test binaries; doc-tests ran 0. |
| `cargo +1.98.1 clippy -p kix-kernel --all-targets --locked --offline -- -D warnings` | Exit 0. |
| `git diff --check` | Exit 0. |
| `git diff --stat -- .aiops docs/tasks runtime reference/v0.3-rc1 reference/booking_resale_admission/fixtures sdk docs/contracts .github/workflows` | Empty. No protected tracked difference. |
| `git status --short --branch --untracked-files=all` | The five paths above are the complete change set. |

## Deviations

None from the supplied design. The initial-hold after-dispatch case
records the fixture's hidden journey receipt in both `producer_receipt_ref`
and `recovered_receipt_ref`; there is no recovery observation, and every
recovery field for that entry stays null. The design listed the three
after-dispatch receipt pointers in entry order, so this follows it
literally while keeping recovery `NOT_BOUND`.

## Limits and non-claims

The replay is source-informed and in-memory. Contract violations found:
zero. Contract-undefined characterization recorded: the initial hold
fixture exposes a producer hidden receipt after dispatch but publishes no
recovery binding, so the index records that receipt as producer evidence
only and does not infer recovery semantics. Product policy, provider
facts, legal and accounting effects, and economic finality stay
`UNDETERMINED`; privacy in the delisting fixture stays `UNDETERMINED`.
External Commerce acceptance stays `UNVERIFIED`. Real funds, provider
services, public endpoints, Sui testnet/mainnet, chain finality,
durability, production behavior and distributed fencing were outside the
verification. The proposed recovery command
(`producer-grant-selection.vectors.json#/cases/27`) stays `NOT_BOUND`;
binding 15 is a published read, not that command and not a retry grant.
