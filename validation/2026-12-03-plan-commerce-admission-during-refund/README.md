# Commerce admission during partial refund

## Build and source

- Node `plan-commerce-admission-during-refund`, from KIX planner run `1796263339`. The supplied node envelope and implementation plan are the task document for this session. The local plan is `/workspace/kix-run/plans/plan-commerce-admission-during-refund_plan.md`. The node has no issue or repository task document.
- Branch `agent/kix-plan-commerce-admission-during-refund`. Local `origin/main`, build base, and starting HEAD were all `bdee604bdbb4e5537dbe21a533142599ea62056f`. The supervisor prohibited remote operations, so this is the locally observed ref. The implementation is a worktree patch based on that SHA. The supervisor owns the delivery commit.
- The linked-refund source commit is `d9819ba48869a812595f6429b6c9d73992ab6b98`. The transport index source commit is `1baf2fd9e0fb142efd3f82d5927bf9239f2e2d73`. The read fixture verifies byte-level SHA-256 and Git blob pins for the linked input, linked outcomes, and published transport index at the build base.
[Read fixture and source pins](../../reference/booking_resale_admission/fixtures/commerce_admission_during_refund_v1.json)

## Coverage

| Requirement | Existing coverage | Delivery evidence |
|---|---|---|
| Separate payment and issuance receipts, cancellation refusal, partial acceptance and explicit admission transitions | Sufficient. `CommerceLinkedRefundVectorTests.test_complete_output_bytes_and_references`, `test_purchase_stages_and_partial_acceptance` and `test_explicit_authorization_and_consumption_preserve_settlement` cover the pinned 18-step mock history. [Linked-refund suite](../../reference/booking_resale_admission/test_commerce_linked_refund_vectors.py) | The socket-free replay compares all 18 dispatch outcomes with those sources and checks the payment and issuance stages. |
| Complete booking, settlement and admission replies at the five linked checkpoints, with zero read appends | Partial. Prior route coverage includes `CommerceGateDispatchTests.test_paid_expiry_reads`, `test_refund_receipt_recovery` and `test_admission_read_after_loss`. [Offline gate tests](../../integration_gate/test_offline_limits.py) | `CommerceGateDispatchTests.test_admission_during_refund` checks all six fields in each of 15 HTTP 200 replies, including the canonical query digest and source watermark. Every read preserves all five machine states and journals. The cancellation refusal also preserves those snapshots. |
| Companion lookup and write association for each new reply | Gap. The companion index validated the linked writes but had no rows for these reads. | The index validates five new entries, including exact response pointers and complete replies against the corresponding pinned write snapshots. `test_admission_during_refund_rejects_swapped_response_refs` shows that both crossed pointers resolve and validation rejects their association. [Companion index tests](../../reference/booking_resale_admission/test_commerce_companion_evidence_index.py) |

The linked read rows preserve the original 438 write associations across 19
packs and bring the read entry count to 41. The mock acceptance leaves 2,500
fixture KRW outstanding alongside 10,001 confirmed cash. Authorization and
consumption preserve those values. At consumption the current admission
view has `admission_id=null` and `consume_id="consume-1"`, as captured by the
pinned fixture. [Checkpoint table](../../docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#booking-refund-balance-and-admission-checkpoints)

## Changed paths

- `docs/README.md`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md`
- `integration_gate/test_offline_limits.py`
- `reference/booking_resale_admission/fixtures/commerce_admission_during_refund_v1.json`
- `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`
- `validation/2026-12-03-plan-commerce-admission-during-refund/README.md`

## Verification

Commands run from the repository root with Python 3.12.15, Node 24.22.1 and
Rust 1.98.1.

| Command | Result |
|---|---|
| `git status --short --branch`, `git rev-parse HEAD`, `git rev-parse --verify origin/main` | Clean task branch at session start. Both refs resolved to the build base above. |
| `python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission -p test_commerce_linked_refund_vectors.py` | 5 passed, including the complete receipt and reference test. |
| `python3.12 -B -` (inline fixture capture through `_route_read`) | First attempt hit the dedicated read-route scheduler assertion. Capture then used the shared local-call scheduler inline as planned. All 15 routed replies matched the pinned results and preserved the five snapshots. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_admission_during_refund` | 1 passed. The initial assertion incorrectly carried `admit-1` into the consumed view. The pinned fixture and routed reply agree on `null` at that checkpoint. |
| `python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission -p test_commerce_companion_evidence_index.py` | 32 passed. |
| Same companion-index command with `-k admission_during_refund` | 1 passed. Both swapped admission references resolved, and the validator rejected the swap. |
| `python3.12 -B scripts/check_docs_index.py` | Passed, 532 scanned, 497 indexed, 35 allowlisted. |
| `python3.12 -B scripts/check_docs_index.py --self-test` | Passed. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 46 passed. |
| `python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission` | 1,126 passed. |
| `python3.12 -B scripts/check_openapi_contract.py` and the same command with `--self-test` | Both passed. The contract checker reported 94 commands. |
| `python3.12 -B scripts/check_integration_gate_openapi.py` and the same command with `--self-test` | Both passed. The gate checker reported 94 commands. |
| `node --test --test-name-pattern='published read binding lookup\|Commerce grant lookup' sdk/conformance/conformance.test.mjs` | 16 passed. |
| Every Python command in `Stdlib offline document checks` in `.github/workflows/protocol.yml`, with `python3.12 -B` in place of `python3` | 68 passed. The plain `scripts/check_loopback_host.py` socket probe was skipped and its socket-free self-test passed. [Workflow command list](../../.github/workflows/protocol.yml#L203) |
| `python3.12 -B scripts/verify_runtime_architecture.py` | Architecture and dependency check passed. |
| `python3.12 -B scripts/test_runtime_architecture.py` | 7 passed. |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Passed. |
| `cargo test --offline --manifest-path runtime/Cargo.toml -p kix-kernel --locked` | Workspace resolution exited 101. The offline registry lacks `duckdb`, required by `kix-analytics-audit`. Isolated run passed, see below. |
| `cargo clippy --offline --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --locked -- -D warnings` | Workspace resolution exited 101 for the same dependency. Isolated run passed. |
| `cargo test --offline --manifest-path runtime/Cargo.toml --workspace --locked` | Workspace resolution exited 101 for the same dependency. |
| `cargo clippy --offline --manifest-path runtime/Cargo.toml --workspace --all-targets --locked -- -D warnings` | Workspace resolution exited 101 for the same dependency. |
| `cargo tree --offline --manifest-path runtime/Cargo.toml -p kix-kernel --edges normal --locked` | Workspace resolution exited 101 for the same dependency. Isolated run passed. |
| `git hash-object runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Both locks matched before and after implementation. |
| `git diff --exit-code origin/main -- reference/v0.3-rc1` and an inline `python3.12 -B -` byte comparison against `git show <base>:<path>` | All 108 frozen reference files matched the build base byte for byte. The same check verified both locked files and the append-only companion index change. |
| `git diff --check` | Passed. |

The full reference test command used `-B` on the parent Python invocation.
Test subprocesses created five ignored bytecode files under
`reference/v0.3-rc1/__pycache__`. An inline `python3.12 -B -` cleanup removed
those five generated files with `Path.unlink` and the empty directory with
`Path.rmdir`. The byte comparison and ignored-file inventory passed after
cleanup.

The isolated Cargo check copied `runtime/crates/kix-kernel` and
`runtime/crates/kix-types` into a temporary two-crate workspace under
`.local/`. From that directory, `cargo generate-lockfile --offline --manifest-path runtime/Cargo.toml`
passed, and the same three kernel commands in the table returned 139 tests
passed, clean Clippy, and a dependency tree containing only `kix-types`.
Full-workspace Cargo test and Clippy remain unverified.

| Locked path | Before and after Git blob |
|---|---|
| `runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` |

## Scope and delivery limits

The evidence is source-informed and covers local fixture behavior. The
`read-model-reference-1` profile retains `grants="none"` and
`HOLD_SEMANTIC`. The historical consumer index's 13 reads and the transport
index's seven pending product reads retain `NOT_BOUND`. External Commerce
acceptance remains `UNVERIFIED`. Compensation policy, legal refund liability,
provider facts and accounting treatment remain `UNDETERMINED`. The replay
found no contract violation or new undefined behavior requiring a decision.

Verification was limited to the affected suites and offline equivalents in the
plan. The standalone HTTP/readiness, bootstrap, Move, ZK and storage workflow
stages were outside this verification. The new replay denies sockets. The
requested booking/resale/admission suite includes a pre-existing loopback-only
HTTP test. Testing used synthetic fixture money and local references.

The supervisor owns the final commit and publication. Exact-head KTX and KIX
CI have no run IDs, status or conclusion for this worktree patch. Non-author A2
review is pending. There is no merge commit or post-merge verification.
