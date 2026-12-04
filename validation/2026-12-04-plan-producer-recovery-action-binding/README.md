# Recovery action binding builder validation

## Task and base

Node `plan-producer-recovery-action-binding` has audit floor `A2` and depends
on `plan-producer-recovery-source-cuts` and
`plan-producer-settlement-read-phases`. The supplied brief and design from
planner run `1796358676` are the task document. The local planner record is
`/workspace/kix-run/logs/planner_1796358676_codex0.last.md`.

Branch `agent/kix-plan-producer-recovery-action-binding`, cached
`origin/main`, and the design base resolve to
`2433a302fead995c3691b00a67fb3dea7f4f606b`. The supervisor's local-only
instruction precluded fetching, so remote freshness is unverified. The
implementation is in the uncommitted worktree.

## Coverage and observed results

| Requirement | Existing coverage | Builder evidence |
| --- | --- | --- |
| Recover each first receipt after settlement commits | Partial. `SettlementReadPhaseTests.test_paired_settlement_read_phases` checks the phase progression, and `ResaleReadTransportTests.test_bound_companion_visibility_freshness_and_nonmutation` recovers the commit receipt by operation ID. Capture recovery after commit and both trace selectors were missing for this fixture. | `RecoveryActionBindingTests.test_published_recovery_action_binding` saves both full first receipts at journal positions 3 and 4. All four matching lookups return HTTP 200, echo the live cut, and match the saved canonical UTF-8 receipt bytes, including each receipt's phase. |
| Cross only the typed subject action | Missing. `RecoverySourceCutsTests.test_published_recovery_source_cuts` crosses the source of the cut while holding the subject fixed. | Each paired request is identical after removing `subject.action`. All four crossed lookups return HTTP 200 with exactly `{"status":"UNKNOWN","retry_granted":false}`. Both request forms and all replies validate against the pinned operation schemas. |
| Preserve journal and state | Partial. The existing source-cuts replay checks read-only dispatch across resale and settlement. | The single cut request and all eight lookups report `journalDecision=read_only`. Each preserves canonical state and full journals of reservation, resale, settlement, admission, and credit. |
| Verify publication and grant boundaries | Sufficient for the existing inventory. SDK `published read binding lookup` and `Commerce grant lookup` check the published bindings and grant limits. | SDK `published recovery action binding companion binding` resolves the unique route tuple, verifies the manifest, OpenAPI and fixture bytes and pointers, enumerates the eight expected lookup rows, and checks that the companion sits outside the manifest and profile vector lists. |

[Socket-free tests](../../integration_gate/test_offline_limits.py) ·
[Commit recovery test](../../integration_gate/test_http_gate.py) ·
[SDK conformance](../../sdk/conformance/conformance.test.mjs) ·
[Companion vector](../../sdk/conformance/vectors/commerce-recovery-action-binding.vectors.json)

The observed behavior matched the pinned contract. The replay found no contract
violation or contract-undefined behavior. Evidence applies to the in-memory
fixture gate and its grant of `local fixture resale reads only`. Unsupported
surfaces retain `HOLD_SEMANTIC`. The seven pending reads retain `NOT_BOUND`.
Durable recovery, write qualification, external Commerce acceptance and
production execution are outside the evidence. Legal, privacy and accounting
effects, provider facts and economic finality remain `UNDETERMINED`.

## Local verification

Toolchain versions were Python 3.12.15, Node 24.22.1, npm 11.21.1, and
Rust and Cargo 1.98.1. The two targeted tests ran before the full suites.

| Command | Actual result |
| --- | --- |
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.RecoveryActionBindingTests` | Passed. Four writes, one cut request, and eight lookups. |
| `node --test --test-name-pattern='published recovery action binding companion binding' sdk/conformance/conformance.test.mjs` | One test passed. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 53 passed. |
| `npm --prefix sdk run conformance` | 49 passed, including the read binding and Commerce grant checks. |
| `npm --prefix sdk run verify-compat` | `ok: true` for `read-model-reference-1` using its archived gate input. |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | `ok: true` at SHA-256 `a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe`. |
| `python3.12 -B scripts/check_integration_gate_openapi.py` and the same command with `--self-test` | Both passed. The integration catalogue has 94 commands. |
| `python3.12 -B scripts/check_openapi_contract.py` and the same command with `--self-test` | Both passed. |
| `python3.12 -B scripts/check_sdk_client.py` and the same command with `--self-test` | Both passed. |
| `python3.12 -B scripts/check_docs_index.py` and the same command with `--self-test` | Both passed. Scanned 540 files, with 505 indexed and 35 allowlisted. |
| `python3.12 -B scripts/check_ci_test_discovery.py` and the same command with `--self-test` | Both passed. The protocol workflow reaches the socket-free module. |
| `python3.12 -B scripts/check_read_model_source_map.py` and the same command with `--self-test` | Both passed. |
| `python3.12 -B scripts/check_producer_qualification_tuple.py` and the same command with `--self-test` | Both passed. |
| `python3.12 -B -m unittest discover -s reference/settlement_f01_f03 -t reference/settlement_f01_f03` | 225 passed. |
| `python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission -p test_commerce_bound_resale_vectors.py` | 12 passed. |
| `python3.12 -B scripts/verify_commerce.py --report <temporary>/commerce.json` | `PASS`, zero external calls. |
| `python3.12 -B scripts/verify_canonical.py --report <temporary>/canonical.json` | `PASS`. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture check passed and 7 tests passed. |
| `cargo fmt --all -- --check` in `runtime/` | Passed. |
| `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, and `cargo tree --offline --locked -p kix-kernel --edges normal` in `runtime/` | Each exited 101 at the offline dependency resolution error below. |
| `cargo test --offline --locked --workspace` and `cargo clippy --offline --locked --workspace --all-targets -- -D warnings` in `runtime/` | Both exited 101 at the same resolution error. |
| `git archive HEAD runtime/crates/kix-kernel runtime/crates/kix-types`, `cargo generate-lockfile --offline`, and `cargo fmt --all -- --check` in the temporary kernel workspace | All 19 copied files and both package lock records matched the source workspace. Formatting passed. |
| The same three kernel Cargo commands in the temporary workspace | 139 kernel tests passed, Clippy passed, and the normal dependency tree contained only `kix-types` below `kix-kernel`. |
| `git rev-parse HEAD origin/main HEAD:reference/v0.3-rc1`, `git hash-object --no-filters` for both locked files, and raw byte comparison using `git ls-tree` and `git show` | The base, locked blobs, frozen reference, and published transport artifacts matched the pinned values. |
| `git diff --check HEAD`, `git diff --exit-code HEAD` for the protected paths, and `git status --short --branch --untracked-files=all` | No whitespace errors or protected-path changes. The worktree contains only the six task paths below. |

The original workspace reported this error for each offline Cargo failure.

```text
error: no matching package named `duckdb` found
location searched: crates.io index
required by package `kix-analytics-audit v0.1.0 (/workspace/kix-run/wt/plan-producer-recovery-action-binding/runtime/crates/kix-analytics-audit)`
note: offline mode (via `--offline`) can sometimes cause surprising resolution failures
help: if this error is too confusing you may wish to retry without `--offline`
```

## Protected inputs and changed paths

| Path | Before and after |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | Blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | Tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`. All 108 files matched `HEAD` byte for byte. |

- [Companion vector](../../sdk/conformance/vectors/commerce-recovery-action-binding.vectors.json)
- [Socket-free gate tests](../../integration_gate/test_offline_limits.py)
- [SDK conformance tests](../../sdk/conformance/conformance.test.mjs)
- [Read transport handoff](../../docs/status/COMMERCE_RESALE_READ_TRANSPORT.md)
- [Documentation index](../../docs/README.md)
- `validation/2026-12-04-plan-producer-recovery-action-binding/README.md`

## Deviations and delivery evidence

The fixture replay follows the supplied design. The cached base was used under
the local-only instruction. The offline dependency gap limited Rust workspace
evidence to formatting, the architecture checks, and the isolated kernel run.
The protocol check covered the touched paths with in-process dispatch. Socket
HTTP tests, hosted workflows, CLI bootstrap, storage, Move, ZK, and Sui checks
were outside local verification.

The initial and final Git `HEAD` both equal
`2433a302fead995c3691b00a67fb3dea7f4f606b`. Implementation and final task
commit SHAs are pending supervisor action. Non-author A2 review and both
exact-head CI gates, KTX kernel verification and KIX protocol verification,
are pending a published head. Run IDs, statuses, and conclusions are
unavailable at builder handoff. Merge SHA, merge-commit lock verification,
and post-merge CI are inapplicable at this stage.
