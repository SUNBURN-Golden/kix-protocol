# Read readiness refusals by transport

Task `plan-producer-read-readiness-refusals` uses the supervisor-supplied node specification and design as the task document. The objective and acceptance criteria match planner run 1796270697 at `/workspace/kix-run/logs/planner_1796270697_codex0.last.md`. Branch `agent/kix-plan-producer-read-readiness-refusals` and cached `origin/main` started at `bdee604bdbb4e5537dbe21a533142599ea62056f`, the stated base. The supervisor's offline rule precluded the §1 fetch, so upstream freshness is unverified.

## Coverage

| Requirement | Existing coverage | Evidence added |
|---|---|---|
| Complete binding keys and grants | Partial. SDK `published read binding lookup` verifies the index and profile pins. | SDK `published read readiness refusals by transport` checks all 16 keys, 12 distinct query names and one row per profile for each of the four shared names. It checks both published grants, local `HOLD_SEMANTIC`, manifest digests, and companion exclusion from both manifests and profiles. |
| Schema-valid requests receive an exact HTTP 422 | Partial. `ReadQueryLoopbackTests.test_readiness_directory_refuses_reads_without_touching_the_journal` covers `get_show`, and `ResaleReadTransportTests.test_read_transport_limits_and_browser_scope` covers the resale `get_listing` route. `CommerceReadinessTests.test_all_listed_actions_refused` covers 28 writes. | `ReadReadinessRefusalTests.test_all_published_reads_refused` checks every indexed request schema, runs both real parsers through `GateHandler.route()`, checks dispatch arguments, and compares the complete reply with the vector and literal refusal. |
| Reader calls, appends and journal bytes | Partial. The `get_show` loopback case compares journal bytes. The write matrix spies on the FSM call and append. | The read matrix checks both reader spies and the append spy after each refusal. All have zero calls. Each journal image matches the original bytes and every observation has `journalDecision: not_attempted`. |
| One in-memory control per transport | Partial. `ReadQueryDigestTests.test_paired_read_query_digests` establishes successful sample inputs. | `ReadReadinessRefusalTests.test_in_memory_controls_reach_read_handlers` replays the bound resale setup and dispatches both `get_listing` requests from the readiness vector. Both return HTTP 200 in `REFERENCE_IN_MEMORY` mode and call their own reader exactly once with the expected arguments. |

Each vector row contains the full request and HTTP 422 with exactly `{"error":"READINESS_FSM_REFUSED","rejected":true}`. The local-call settlement subject is `body.settlement_id`, and the resale subject is `listing_id`. The recovery request takes its actor, subject and trace from the resale replay fixture and sets `request_cut: true`. [Readiness refusal vectors](../../sdk/conformance/vectors/commerce-read-readiness-refusals.vectors.json) · [Published bindings](../../docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json) · [Read handoff](../../docs/status/COMMERCE_RESALE_READ_TRANSPORT.md)

The replay found zero contract violations and zero contract-undefined cases. The seven pending product reads retain `NOT_BOUND`. Product visibility, pagination policy, retention and external legal or provider facts remain `UNDETERMINED`. This evidence is limited to local fixtures. Production behavior, provider execution, distributed durability and external Commerce acceptance are unverified.

## Commands and results

Environment used Python 3.12.15, Node 24.22.1, npm 11.21.1 and Rust 1.98.1. Both workflow classifiers select full verification for the gate and SDK paths.

| Command | Result |
|---|---|
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.ReadReadinessRefusalTests` | Both tests passed on the initial and final runs. |
| `node --test --test-name-pattern='published read readiness refusals by transport' sdk/conformance/conformance.test.mjs` | Passed on the initial and final runs. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 47 passed on the initial and final runs. |
| `npm --prefix sdk run conformance` | 47 passed on the initial and final runs. |
| `npm --prefix sdk run verify-compat` | `ok: true` for `read-model-reference-1` at `3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8`, using the archived integration OpenAPI. |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | `ok: true` for the resale profile at `a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe`. |
| `python3.12 -B scripts/check_openapi_contract.py`, `scripts/check_integration_gate_openapi.py`, and `scripts/check_sdk_client.py`, each plain and with `--self-test` | All six passed. The checkers verified the 94-command catalogue. |
| `python3.12 -B` harness running the **Stdlib offline document checks** block in `protocol.yml` | 67 passed. Both invocations of the loopback host probe were excluded. |
| `python3.12 -B scripts/check_docs_index.py` and `python3.12 -B scripts/check_ci_test_discovery.py`, each plain and with `--self-test` | All four passed. The checkers reported 532 scanned paths and confirmed discovery of the socket-free gate suite. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B -m unittest readiness.test_faults` | 98 passed. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B -m unittest discover -s "reference/$suite" -t "reference/$suite"`, starting with `settlement_f01_f03` then `booking_resale_admission` | 225 settlement tests passed. Full booking/resale discovery was interrupted after several minutes with no terminal test result, exit 130. It exercised local loopback fixtures before interruption. |
| `PYTHONDONTWRITEBYTECODE=1 timeout --foreground 30s python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission -k commerce_bound_resale_vectors -k commerce_credential_read_after_resale_vectors` | 14 passed. |
| `PYTHONDONTWRITEBYTECODE=1 timeout --foreground 30s python3.12 -B -m unittest discover -s "reference/$suite" -t "reference/$suite"`, for the six remaining reference suites in `protocol.yml` | `ai_delegation` passed 182, `provider_facts` 86, `payment_effects` 28, and `economics` 99. `credit_advance_f04` and `token_reward` timed out at exit 124. A token reward subprocess reported a broken pipe during timeout cleanup. |
| `python3.12 -B scripts/verify_commerce.py --report <temporary>/commerce.json` and `python3.12 -B scripts/verify_canonical.py --report <temporary>/canonical.json` | Both exited 0. Reports were temporary. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture checker and all seven tests passed. |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Passed. |
| `cargo test --manifest-path runtime/Cargo.toml -p kix-kernel --locked --offline`, `cargo clippy --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --locked --offline -- -D warnings`, and `cargo tree --manifest-path runtime/Cargo.toml -p kix-kernel --edges normal --locked --offline` | Each exited 101 at dependency resolution. The offline index lacks `duckdb`, required by workspace member `kix-analytics-audit`. |
| `cargo test --manifest-path runtime/Cargo.toml --workspace --locked --offline` and `cargo clippy --manifest-path runtime/Cargo.toml --workspace --all-targets --locked --offline -- -D warnings` | Both exited 101 at the same dependency resolution step. |
| `python3.12 -B scripts/check_cargo_offline_cache.py`, summarized with Python JSON parsing | 16 of 378 locked archives cached. An earlier summary pipeline had a quoting error and was corrected. |
| `diff -qr` for each copied crate, `cargo generate-lockfile --offline`, and `cargo fmt --all -- --check` in a temporary two-crate kernel workspace | Passed. The `kix-kernel` and `kix-types` copies and both lock records matched the source workspace. |
| `cargo test --offline --locked -p kix-kernel --quiet`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, and `cargo tree --offline --locked -p kix-kernel --edges normal` in the temporary workspace | 139 tests passed, Clippy passed, and the only normal dependency was `kix-types`. |
| `git rev-parse`, `git hash-object --no-filters`, `git ls-tree -rz` and raw byte comparison against `git cat-file blob` | Both refs were at the stated base. The locked blobs matched and all 108 frozen files matched their Git tree. |
| `git diff --check HEAD`, `git diff --exit-code --cached`, and `git diff --exit-code HEAD --` for protected paths | Passed. The worktree has zero staged changes and the protected paths match the base. |

## Protected paths and delivery

| Path | Verified before and after |
|---|---|
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | All 108 paths and raw file bytes match Git tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`. |

Changed paths

- `docs/README.md`
- `docs/status/COMMERCE_RESALE_READ_TRANSPORT.md`
- `integration_gate/test_offline_limits.py`
- `sdk/conformance/conformance.test.mjs`
- `sdk/conformance/vectors/commerce-read-readiness-refusals.vectors.json`
- `validation/2026-12-03-plan-producer-read-readiness-refusals/README.md`

The design listed five delivery paths. The existing docs index checker requires a direct index link for each validation README, so `docs/README.md` carries the sixth change. The Rust fallback verifies the isolated kernel and leaves full-workspace verification pending. Hosted workflow bootstrap, the separate HTTP integration-gate suite, Move, proving, storage probes and disposable-chain jobs are outside this local run.

The implementation and final task commit SHAs await supervisor delivery. Non-author A2 review and exact-head KTX kernel and KIX protocol workflow run IDs, statuses and conclusions are pending. Merge and post-merge CI are inapplicable to this builder handoff.
