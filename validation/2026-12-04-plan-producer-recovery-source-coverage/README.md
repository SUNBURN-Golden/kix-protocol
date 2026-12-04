# Recovery source coverage builder validation

## Task and base

Node `plan-producer-recovery-source-coverage` has audit floor `A2` and depends on
`plan-producer-recovery-action-binding` and `plan-commerce-admission-read-after-loss`.
The supplied brief and design from planner run `1796376160` are the task input.
The local planner record is `/workspace/kix-run/logs/planner_1796376160_codex0.last.md`.

Branch `agent/kix-plan-producer-recovery-source-coverage`, cached `origin/main`,
and the design base resolve to `1bd1d62758313d00cb3ec890a01b1056060de155`.
The supervisor's local-only instruction precluded fetching, so remote freshness
is unverified. The implementation is in the uncommitted worktree.

## Coverage and observed results

| Requirement | Existing coverage | Builder evidence |
| --- | --- | --- |
| Resolve the published route and verify its grant | Sufficient for the published inventory. SDK `published read binding lookup` and `Commerce grant lookup` cover route identity and grant boundaries. | SDK `published recovery source coverage companion binding` resolves the unique binding on all four fields, verifies manifest, OpenAPI, and fixture bytes and pointers, and checks that both published vector lists omit the companion. |
| Accept the five writes with distinct identifiers | Partial. `RecoverySourceCutsTests.test_published_recovery_source_cuts` replays the clock write, `RecoveryActionBindingTests.test_published_recovery_action_binding` replays capture, and `CommerceGateDispatchTests.test_admission_read_after_loss` replays issue and consume. The credit lifecycle fixture supplies the offer and approval. | Each target returns HTTP 200 and a first, nonduplicate receipt with the expected applied operation. The replay checks the journal append for each target, including both the admission and reservation entries for consume and the credit entry keyed by `advance_id`. |
| Recover independently by operation and trace ID | The full matrix was uncovered. The source cuts and action binding companions cover positive recovery, and admission read-after-loss covers one cut refusal by operation ID. | Ten cut requests and ten lookups use one selector at a time and the original actor and typed subject. Four cut requests yield `CUT_AVAILABLE`. Their four lookups echo the submitted cut and return the exact first receipt as compared in canonical UTF-8. Reservation, admission, and credit each yield bare `UNKNOWN` for both selectors on both request forms, including use of a resale cut already proven by a successful recovery on this gate. All 20 requests and responses validate against the published operation schemas. Every response has `retry_granted: false`. |
| Preserve state and all five journals | Partial. The action binding and admission read-after-loss replays cover preservation for their selected reads. | `RecoverySourceCoverageTests.test_published_recovery_source_coverage` compares a fresh snapshot before and after each of the 20 reads, including full journal contents and canonical state. Every routed read reports `journalDecision=read_only`. |

[Companion vector](../../sdk/conformance/vectors/commerce-recovery-source-coverage.vectors.json) ·
[Offline gate replay](../../integration_gate/test_offline_limits.py) ·
[SDK conformance](../../sdk/conformance/conformance.test.mjs) ·
[Consumer handoff](../../docs/status/COMMERCE_RESALE_READ_TRANSPORT.md)

The replay matched the pinned recovery contract and found no undefined behavior
or contract violation. Evidence applies to the in-memory gate and the grant
`local fixture resale reads only`. Durable and cross-process recovery, write
qualification, Commerce rollout, and production execution are outside this
evidence. Legal, privacy, accounting, provider facts, and economic finality
remain `UNDETERMINED`.

## Local verification

Toolchains were Python 3.12.15, Node 24.22.1, npm 11.21.1, and Rust and Cargo
1.98.1. The focused tests ran before the full gate and SDK suites.

| Command | Actual result |
| --- | --- |
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.RecoverySourceCoverageTests` | Passed. The replay checked five target writes, ten cut requests, and ten lookups. |
| `node --test --test-name-pattern='published recovery source coverage companion binding' sdk/conformance/conformance.test.mjs` | Initially failed because the strict manifest parser rejects whitespace in pretty-printed vectors. Using the existing companion convention of JSON parsing fixed it. One test passed on rerun. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 55 passed. |
| `npm --prefix sdk run conformance` | 50 passed. |
| `npm --prefix sdk run verify-compat` | `ok: true` for `read-model-reference-1`. |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | `ok: true` at SHA-256 `a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe`. |
| `python3.12 -B scripts/check_integration_gate_openapi.py` and with `--self-test` | Both passed. The catalogue has 94 commands. |
| `python3.12 -B scripts/check_openapi_contract.py` and with `--self-test` | Both passed. |
| `python3.12 -B scripts/check_sdk_client.py` and with `--self-test` | Both passed. |
| `python3.12 -B scripts/check_docs_index.py` and with `--self-test` | Both passed. Scanned 543 files, with 508 indexed and 35 allowlisted. |
| `python3.12 -B scripts/check_ci_test_discovery.py` and with `--self-test` | Both passed. Protocol CI reaches the offline gate module. |
| `python3.12 -B scripts/check_read_model_source_map.py` and with `--self-test` | Both passed. |
| `python3.12 -B scripts/check_producer_qualification_tuple.py` and with `--self-test` | Both passed. |
| `python3.12 -B -m unittest discover -s "reference/$suite" -t "reference/$suite"` for the eight CI reference suites | All passed. `settlement_f01_f03` 225, `booking_resale_admission` 1,132, `credit_advance_f04` 388, `ai_delegation` 182, `token_reward` 397, `provider_facts` 86, `payment_effects` 28, and `economics` 99. |
| `python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission -p test_commerce_bound_resale_vectors.py` | 12 passed. |
| `python3.12 -B -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p test_credit_fsm.py` | 14 passed. |
| `python3.12 -B scripts/verify_commerce.py --report /tmp/kix-recovery-coverage-reports.g3QNiO/commerce.json` | `PASS`, zero external calls. |
| `python3.12 -B scripts/verify_canonical.py --report /tmp/kix-recovery-coverage-reports.g3QNiO/canonical.json` | `PASS`. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture verifier passed and seven tests passed. |
| `cargo fmt --all -- --check` in `runtime/` | Passed. |
| `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, and `cargo tree --offline --locked -p kix-kernel --edges normal` in `runtime/` | Each exited 101. Cargo could not resolve `duckdb` for `kix-analytics-audit` in the offline cache. |
| `cargo test --offline --locked --workspace` and `cargo clippy --offline --locked --workspace --all-targets -- -D warnings` in `runtime/` | Both exited 101 at the same cache miss. |
| `git archive HEAD runtime/crates/kix-kernel runtime/crates/kix-types` and `cargo +1.98.1 generate-lockfile --offline` in a temporary workspace containing the two archived crates | All 19 archived files matched the working copies. Both package records in the temporary lockfile matched the repository lockfile. |
| `cargo +1.98.1 test --offline --locked -p kix-kernel`, `cargo +1.98.1 clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, `cargo +1.98.1 fmt --all -- --check`, and `cargo +1.98.1 tree --offline --locked -p kix-kernel --edges normal` in the temporary workspace | 139 kernel tests passed. Clippy and format checks passed. The normal dependency tree contains only `kix-types` below `kix-kernel`. |
| `git rev-parse HEAD origin/main HEAD:reference/v0.3-rc1`, `git hash-object --no-filters` on both locked files, and raw byte comparison using `git ls-tree` and `git show` | The base, locked blobs, frozen reference, manifests, profiles, binding index, and integration OpenAPI matched. |
| `git diff --check HEAD`, `git diff --no-index --check /dev/null <new file>` for both new files, `git diff --exit-code HEAD` on protected paths, and `git status --short --branch --untracked-files=all` | No whitespace errors or protected-path changes. The worktree contains only the six task paths below. |

## Protected inputs and changed paths

| Path | Before and after |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | Blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | Tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`. All 108 tracked files matched `HEAD` byte for byte. |

- [Companion vector](../../sdk/conformance/vectors/commerce-recovery-source-coverage.vectors.json)
- [Socket-free gate tests](../../integration_gate/test_offline_limits.py)
- [SDK conformance tests](../../sdk/conformance/conformance.test.mjs)
- [Read transport handoff](../../docs/status/COMMERCE_RESALE_READ_TRANSPORT.md)
- [Documentation index](../../docs/README.md)
- `validation/2026-12-04-plan-producer-recovery-source-coverage/README.md`

## Deviations and delivery evidence

The fixture replay follows the supplied design. The offline cache gap limited
Rust workspace evidence to formatting, architecture checks, and the isolated
kernel run. The broader booking and admission reference discovery run exercised
one existing loopback-only admission test. The companion replay ran with
sockets disabled. The reference test subprocesses generated 74 ignored Python
bytecode files, which were removed after the suites finished. CLI bootstrap,
storage continuity, Move, ZK, and Sui checks were outside local verification.

Initial and final Git `HEAD` both equal
`1bd1d62758313d00cb3ec890a01b1056060de155`. Implementation and final task
commit SHAs are pending supervisor action. Both exact-head CI workflows
(KTX kernel verification and KIX protocol verification) and non-author A2
review are pending a published head. Exact-head run IDs, statuses, and
conclusions are unavailable. Merge SHA, merge-commit lock verification, and
post-merge CI are inapplicable at builder handoff.
