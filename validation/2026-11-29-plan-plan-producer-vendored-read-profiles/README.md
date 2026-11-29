# Detached verification of published read profiles

The task input for `plan-plan-producer-vendored-read-profiles` is the supervisor-supplied node specification and design plan from planner run `1795917605`. The node has no issue or task document under `docs/tasks/`.

The initial HEAD of `agent/kix-plan-plan-producer-vendored-read-profiles` and cached `origin/main` both resolved to `0dbd8d84359d47b6cde2c0cde070cee74e964fd8`, matching the planned base. The supervisor's offline rule took precedence over the fetch step in AGENTS.md §1.

## Coverage and results

| Requirement | Existing coverage | Builder evidence |
|---|---|---|
| Complete file bundle returns one verdict pinned to the transport index | Partial. `published read binding lookup` verifies both read profiles with checkout access. `vendored producer manifests return one verdict without changing files` covered only the bootstrap and older Commerce fixture profiles in detached bundles. | The extended test selects one index row per revision, compares the raw manifest and adjacent sidecar with the index pin, then copies all manifest-listed vector files and verifier inputs. The child can access only the temporary bundle and runs with an empty `PATH` directory and no subprocess permission. |
| Gate swap refuses in both directions | Partial. `mixed-input vectors and the committed manifest` checks the resale gate against the point-query manifest with checkout access. | Each bundle refuses when the other profile's gate replaces the gate at the path declared in the manifest. |
| Missing bound vector refuses in each bundle | Uncovered for these detached read profiles. | Each bundle refuses after restoring its gate and removing one manifest-listed vector file. |
| Verification preserves file bytes | Partial. The existing detached test snapshots the historical cases. | All six new invocations compare the full inventory, entry types and file bytes before and after verification. |
| Existing read dispositions | Sufficient. `published read binding lookup` checks each binding by manifest digest, method, path and query. | The same test passed for all ten local-call point queries with `grants: "none"` and `HOLD_SEMANTIC`, all six resale routes with `local fixture resale reads only`, and all seven pending product reads with `NOT_BOUND`. |

The point-query bundle uses the archived gate at `sdk/compat/inputs/integration-gate.read-model-reference-1.openapi.json`. The resale bundle uses `docs/contracts/openapi/kix-protocol.integration-gate.openapi.json`. Both place the selected gate bytes at the path declared in their manifest. Each invocation produced one LF-terminated JSON verdict and empty stderr. [Transport index](../../docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json) · [Conformance test](../../sdk/conformance/conformance.test.mjs)

| Revision | Bundle | Exit | Verdict |
|---|---|---|---|
| `read-model-reference-1` | Complete | 0 | `ok: true`, `SEMANTIC_CONFORMANCE`, digest `3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8` |
| `read-model-reference-1` | Resale gate | 1 | Sole error `integration_gate bytes drift` |
| `read-model-reference-1` | Missing `mixed-input` vector | 1 | Sole error `mixed-input unreadable: <absolute copied vector path>` |
| `commerce-resale-read-transport-1` | Complete | 0 | `ok: true`, `SEMANTIC_CONFORMANCE`, digest `a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe` |
| `commerce-resale-read-transport-1` | Archived point-query gate | 1 | Sole error `integration_gate bytes drift` |
| `commerce-resale-read-transport-1` | Missing `resale-read-transport` vector | 1 | Sole error `resale-read-transport unreadable: <absolute copied vector path>` |

## Local verification

Node 24.22.1, npm 11.21.1, Python 3.12.15 and Rust 1.98.1. The SDK test path selects full verification in both workflows. The local checks used offline dependencies.

| Command | Result |
|---|---|
| `node --test --test-name-pattern='vendored producer manifests\|published read binding lookup' sdk/conformance/conformance.test.mjs` | 2 passed. |
| `npm --prefix sdk run conformance` | 33 passed, including the historical detached cases and both new profiles. |
| `npm --prefix sdk run verify-compat` | Passed with the indexed `read-model-reference-1` digest. |
| `python3.12 -B scripts/check_sdk_client.py`, with no flag, `--self-test` and `--verify-source` | All three passed. The 94-action catalogue pin and producer source objects matched. |
| All Python commands in the **Stdlib offline document checks** step of `.github/workflows/protocol.yml`, invoked with `python3.12 -B` | All 69 passed, including the SDK compatibility evidence map and docs index checks. Those two also passed in a separate run with their self-tests. |
| `python3.12 -B -m unittest integration_gate.test_http_gate readiness.test_faults` and `python3.12 -B -m unittest integration_gate.test_offline_limits` | 156 and 19 passed, respectively. The repeat with `PYTHONDONTWRITEBYTECODE=1` also passed after cleanup of test-generated bytecode caches. |
| `python3.12 -B scripts/check_openapi_contract.py` and `python3.12 -B scripts/check_integration_gate_openapi.py`, each with and without `--self-test` | All four passed. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B -m unittest discover -s "reference/$suite" -t "reference/$suite"` for the eight offline reference suites in `protocol.yml` | All eight passed, 2,471 tests total. `settlement_f01_f03` 225, `booking_resale_admission` 1,112, `credit_advance_f04` 342, `ai_delegation` 182, `token_reward` 397, `provider_facts` 86, `payment_effects` 28, and `economics` 99. |
| `python3.12 -B scripts/verify_commerce.py --report "$report_dir/commerce.json"` and `python3.12 -B scripts/verify_canonical.py --report "$report_dir/canonical.json"` | Both calculation checks passed with temporary reports. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture gate and all 7 regression tests passed. |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Passed. |
| `cargo test --offline --manifest-path runtime/Cargo.toml <scope> --locked` and `cargo clippy --offline --manifest-path runtime/Cargo.toml <scope> --all-targets --locked -- -D warnings`, each with `-p kix-kernel` and `--workspace` | All four exited 101 during resolution because `duckdb` was unavailable offline. |
| `cargo tree --offline --manifest-path runtime/Cargo.toml -p kix-kernel --edges normal --locked` | Exit 101 for the same dependency. |
| `python3.12 -B scripts/check_cargo_offline_cache.py` | 16 of 378 registry archives present, 362 missing. |
| `cargo test --offline --manifest-path <subset>/runtime/Cargo.toml <scope> --locked` and `cargo clippy --offline --manifest-path <subset>/runtime/Cargo.toml <scope> --all-targets --locked -- -D warnings`, each with `-p kix-kernel` and `--workspace` | 139 kernel tests and 332 workspace tests passed. Both Clippy checks passed. The temporary workspace used six crates with only workspace dependencies and their original lock entries. `diff -qr` confirmed the copied crate bytes, and the temporary workspace was removed. |
| `cargo tree --offline --manifest-path <subset>/runtime/Cargo.toml -p kix-kernel --edges normal --locked` | Passed. The kernel's only normal dependency was `kix-types`. |
| `git hash-object` before editing and `git hash-object --no-filters` after editing on both kernel locks | Both matched the pins below. |
| `git rev-parse HEAD:reference/v0.3-rc1`, raw blob comparisons against `git ls-tree -r -z HEAD -- reference/v0.3-rc1`, and `git diff --exit-code HEAD` scoped to protected paths and published inputs | The tree pin and all 108 frozen files matched before and after. The final inventory had no extra files. The scoped diff was empty. |
| `git diff --check HEAD`, a Python whitespace and final-LF check on this new record, and `git status --short --ignored --untracked-files=all` | Whitespace checks passed. The worktree contained exactly the three changed paths below. |

## Protected files and delivery

| Protected path | Verified pin |
|---|---|
| `runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | Tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`, 108 files. |

Changed paths are `sdk/conformance/conformance.test.mjs`, `docs/README.md`, and this validation record. The supervisor owns commit and delivery. Implementation and final task commit SHAs are pending. Exact-head KTX kernel verification and KIX protocol verification have no run ID, status or conclusion for this worktree patch. Non-author A2 review and post-merge verification are pending delivery.

The read-profile cases exposed no contract violations or contract-undefined behavior. The local Cargo subset excludes `kix-analytics-audit` and `kix-bcs1`. Hosted CI and the workflow bootstrap, rights-scale runtime, Move, storage probe, disposable-chain and proving stages remain unverified here. Product policy, legal, privacy, accounting and provider facts remain `UNDETERMINED`. External Commerce acceptance remains `UNVERIFIED`. The evidence covers offline file verification and existing fixture behavior.
