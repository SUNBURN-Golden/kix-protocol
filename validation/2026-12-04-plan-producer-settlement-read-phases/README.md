# Paired Commerce settlement read phases

Task `plan-producer-settlement-read-phases` uses the supplied node and design
from planner run `1796346331`. The node has no task issue or repository task
document. Cached `origin/main` and the starting worktree head both resolved to
`59c23dab9f660653a7ad9ad0a962bddb70bd1e14`. The supervisor required a local-only
builder session, so the cached ref was used without fetching it.

## Coverage

| Requirement | Existing evidence | Coverage before this task |
| --- | --- | --- |
| Resolve read bindings and check published grants | SDK `published read binding lookup` in [conformance.test.mjs](../../sdk/conformance/conformance.test.mjs) | Sufficient for the published binding inventory and grant limits |
| Read and validate the settlement pair | `ReadQueryDigestTests.test_paired_read_query_digests`, `ResalePointResponseTests.test_bound_point_response_schemas` and `ResalePointWatermarkTests` in [test_offline_limits.py](../../integration_gate/test_offline_limits.py) | Partial. The tests cover committed replies, response shape and freshness. The watermark replay binds after capture. |
| Listing visibility while initiated, claim recognition at capture, and valid-shape swaps | [Point response vectors](../../sdk/conformance/vectors/commerce-resale-point-responses.vectors.json) | Missing the paired before-bind, after-bind and after-capture checkpoints in this fixture. Existing shape controls reject malformed replies. |

`SettlementReadPhaseTests.test_paired_settlement_read_phases` drives the eight
reads through the in-process gate's HTTP dispatch and compares snapshots before
and after each read. The snapshots cover canonical state and full journals of
reservation, resale, settlement, admission, and credit. SDK
`paired settlement read phases` checks the companion's exact routes,
checkpoints, write IDs and swap inventory. It runs the compatibility verifier
for both manifests against their own gate inputs and checks the published
grant limits and the companion's absence from both manifests and profiles.

## Observed fixture behavior

| Checkpoint | Local-call by settlement ID | Resale route by listing ID | Settlement journal entries |
| --- | --- | --- | --- |
| `initiate` | 200, `INITIATED`, null claim | 404, exactly `{"error":"NOT_FOUND","rejected":true}` | 1 |
| `bind` | 200, `INITIATED`, null claim | 200, same view | 1 |
| `authorize`, `capture` | 200, `CAPTURED`, claim `settle-read-1`, 8,000 KRW open receivable and zero cash | 200, same view | 3 |
| `commit` | 200, `COMMITTED`, movement `move-read-1`, zero open receivable and 8,000 KRW confirmed cash | 200, same view | 4 |

Every successful view reported `settle-read-1`, trade `list-1`, currency `KRW`,
and `funds_executed: false`. Envelope checks covered the local publication's six
keys and the resale operation's full status-specific schemas. All successful
replies matched their route's query digest and live settlement journal
position. The resale watermarks were authenticated on the same gate. The four
detached captured/committed swaps passed their receiving envelope shape checks
and failed the receiving phase assertions. All eight reads preserved the five
machine snapshots.

## Evidence scope

The companion is fixture evidence. `read-model-reference-1` carries grant
`none` and retains `HOLD_SEMANTIC`. `commerce-resale-read-transport-1` carries
`local fixture resale reads only`. No contract violation was observed in the
two pinned routes. Production visibility policy, provider facts, legal and
accounting effects, and economic finality remain `UNDETERMINED`. External
Commerce acceptance remains `UNVERIFIED`.

## Verification

The local toolchain was Python 3.12.15, Node 24.22.1, and Cargo 1.98.1.

| Command | Result |
| --- | --- |
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.SettlementReadPhaseTests` | Passed the four-checkpoint replay and all four swap controls |
| `node --test --test-name-pattern='paired settlement read phases' sdk/conformance/conformance.test.mjs` | Initial run failed because the manifest parser rejected the companion's JSON whitespace. Switched the companion reads to `JSON.parse` and reran successfully. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 51 passed |
| `npm --prefix sdk run conformance` | 48 passed |
| `npm --prefix sdk run verify-compat` | Passed for `read-model-reference-1` using its archived gate input |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | Passed for the resale manifest using its published gate input |
| `python3.12 -B scripts/<check>.py` and the same commands with `--self-test`, for `check_docs_index`, `check_ci_test_discovery`, `check_openapi_contract`, `check_integration_gate_openapi`, and `check_sdk_client` | All passed |
| `python3.12 -B` with each checker and argument from the protocol workflow's stdlib document step | Partial run. Checks passed through the plain `check_contract_error_codes.py` invocation. The sweep was interrupted during that checker's self-test with exit 130. The five changed-path checks above ran to completion separately. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -m unittest discover -s "reference/$suite" -t "reference/$suite"` in the protocol workflow's reference suite order | `settlement_f01_f03` passed all 225 tests. The loop was interrupted during `booking_resale_admission` with exit 130. |
| `python3.12 -B -m unittest reference.booking_resale_admission.test_resale_fsm reference.booking_resale_admission.test_commerce_bound_resale_vectors` | First attempt failed to import the two suites' sibling modules |
| `PYTHONPATH=reference/booking_resale_admission python3.12 -B -m unittest test_resale_fsm test_commerce_bound_resale_vectors` | Reran with the reference directory on the module search path. All 21 tests passed. |
| `python3.12 -B -m unittest integration_gate.test_http_gate readiness.test_faults` | 156 passed. The suite emitted a `ResourceWarning` for an unclosed text file. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture check passed and seven tests passed |
| `python3.12 -B scripts/verify_commerce.py --report /tmp/kix-settlement-read-phases-commerce.json` | Passed with zero external calls |
| `python3.12 -B scripts/verify_canonical.py --report /tmp/kix-settlement-read-phases-canonical.json` | Passed |
| `cargo fmt --all -- --check` in `runtime/` | Passed |
| `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, and `cargo tree --offline --locked -p kix-kernel --edges normal` in `runtime/` | Each exited 101 during workspace dependency resolution. The offline cache lacks `duckdb` from the analytics crate. |
| `cargo test --offline --locked --workspace` and `cargo clippy --offline --locked --workspace --all-targets -- -D warnings` in `runtime/` | Each exited 101 at the same offline dependency resolution step |
| `cargo generate-lockfile --offline`, followed by the same three `-p kix-kernel` commands in a temporary workspace containing the two unchanged crates from `git archive HEAD` | Passed. 139 kernel tests passed, Clippy passed, and the tree showed `kix-types` as the sole dependency. |
| `git diff --check` and the raw blob checks below | Passed |

## Protected inputs and handoff

| Path | Check | Value before and after |
| --- | --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | `git hash-object` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `git hash-object` | `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | `git rev-parse HEAD:reference/v0.3-rc1` and `git diff HEAD -- reference/v0.3-rc1`. The post-check also hashed all 108 tracked files against their tree entries. | `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` |

Changed paths

- [Settlement read phase vectors](../../sdk/conformance/vectors/commerce-settlement-read-phases.vectors.json)
- [Socket-free gate tests](../../integration_gate/test_offline_limits.py)
- [SDK conformance tests](../../sdk/conformance/conformance.test.mjs)
- [Resale read transport handoff](../../docs/status/COMMERCE_RESALE_READ_TRANSPORT.md)
- [Documentation index](../../docs/README.md)
- `validation/2026-12-04-plan-producer-settlement-read-phases/README.md`

The replay follows the supplied design. The Rust dependency gap limited
workspace verification to formatting, the architecture gate, and the
isolated kernel run. The broad document and reference sweeps were interrupted
and the changed-path checks ran separately to completion.
Hosted workflows, CLI bootstrap, storage probes, Move, ZK, and Sui localnet
journeys were outside the local evidence. The worktree changes are uncommitted.
Implementation, final task, and merge SHAs are pending supervisor action.
Exact-HEAD A2 review and the required KTX kernel and KIX protocol workflow run
IDs, statuses and conclusions are pending a published head. Post-merge
verification is inapplicable at the builder handoff.
