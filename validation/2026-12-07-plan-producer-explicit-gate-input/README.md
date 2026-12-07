# Explicit integration-gate input for published read profiles

The task input for `plan-producer-explicit-gate-input` is the supervisor-supplied node specification and design. The objective and acceptance match planner run `1796609282` in `planner_1796609282_codex0.last.md`. The node has no issue or task document under `docs/tasks/`. Branch `agent/kix-plan-producer-explicit-gate-input` and cached `origin/main` began at `78b3e6ebb129712e94af5b9b5eab2af51f6687db`, the design base. The supervisor's offline instruction superseded the fetch step in AGENTS.md §1.

## Coverage

| Requirement | Prior coverage | Verification |
|---|---|---|
| The matching explicit gate takes precedence over a swapped default for each manifest. | Partial. Checkout invocations passed explicit inputs. The detached test verified a matching default and rejected a swapped default. | Added a matching explicit copy against each swapped default. The success verdict pins the exact manifest digest and revision. |
| The selected wrong or missing gate fails with a matching default. | Partial for wrong bytes. The checkout matrix tested a wrong explicit gate for the local-call revision. An absent explicit gate with a matching default had no detached coverage. | Added both failures in each detached bundle. |
| Every invocation emits one JSON verdict and preserves the bundle bytes. | Sufficient. The detached test checked exit, stdout, stderr and full tree snapshots. | Reused these assertions for the six added invocations, including both explicit copies in the expected inventory. |
| Grants stay attached to their published transports. | Sufficient. `published read binding lookup` checks the indexed dispositions, request keys and all seven pending reads. | Reran the existing lookup test with the detached cases. |

## Observed verdicts

Both manifests declare `docs/contracts/openapi/kix-protocol.integration-gate.openapi.json`. Before swapping the default, the test confirms the declared path and checks the raw SHA-256 and Git blob ID of the indexed source against its manifest. The test copies the two gate files to distinct paths at the root of each detached fixture. Every added invocation passes an absolute `--integration-gate-input` path along with `--manifest`, `--expect-kind SEMANTIC_CONFORMANCE` and the matching `--expect-revision`. Node runs the copied verifier with an empty `PATH`, filesystem access restricted to the temporary root and child processes disabled. [Minimum verifier contract](../../docs/contracts/sdk/COMPATIBILITY_MANIFEST_V1.md#4-최소-검증기) · [Detached test](../../sdk/conformance/conformance.test.mjs).

| Gate bytes | Published source | Raw SHA-256 |
|---|---|---|
| Local-call gate | `sdk/compat/inputs/integration-gate.read-model-reference-1.openapi.json` | `773abae8a27666e9c16467826a9bc4de3e42f8c9256ae4edc908dcfa774ffaa5` |
| Resale gate | `docs/contracts/openapi/kix-protocol.integration-gate.openapi.json` | `47bd95d249019adfe6cd04ccb52fd751e3279e5fa0fff658f1b8fd1bb66e3dbc` |

Each invocation produced one LF-terminated JSON verdict and empty stderr. All six input snapshots matched the expected file inventory and bytes, and each output snapshot matched its input. In the table, gate names identify the raw bytes above and `<root>` represents the absolute temporary fixture root in the unreadable-input verdict. The before/after snapshot also confirmed that the selected missing file stayed absent.

| Manifest revision | Default bytes | Explicit selection at fixture root | Exit | Exact verdict with the root placeholder |
|---|---|---|---|---|
| `read-model-reference-1` | Resale gate | `integration-gate.read-model-reference-1.openapi.json` (local-call gate) | 0 | `{"ok":true,"manifest_sha256":"3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8","profile_kind":"SEMANTIC_CONFORMANCE","profile_revision":"read-model-reference-1"}` |
| `read-model-reference-1` | Local-call gate | `integration-gate.commerce-resale-read-transport-1.openapi.json` (resale gate) | 1 | `{"ok":false,"errors":["integration_gate bytes drift"]}` |
| `read-model-reference-1` | Local-call gate | `integration-gate.missing.openapi.json` (absent) | 1 | `{"ok":false,"errors":["integration_gate unreadable: <root>/integration-gate.missing.openapi.json"]}` |
| `commerce-resale-read-transport-1` | Local-call gate | `integration-gate.commerce-resale-read-transport-1.openapi.json` (resale gate) | 0 | `{"ok":true,"manifest_sha256":"a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe","profile_kind":"SEMANTIC_CONFORMANCE","profile_revision":"commerce-resale-read-transport-1"}` |
| `commerce-resale-read-transport-1` | Resale gate | `integration-gate.read-model-reference-1.openapi.json` (local-call gate) | 1 | `{"ok":false,"errors":["integration_gate bytes drift"]}` |
| `commerce-resale-read-transport-1` | Resale gate | `integration-gate.missing.openapi.json` (absent) | 1 | `{"ok":false,"errors":["integration_gate unreadable: <root>/integration-gate.missing.openapi.json"]}` |

The selected explicit bytes determined the gate check in both directions. Section 4 defines one JSON line, nonzero exit on verification mismatch and read-only verification. Override precedence and the exact negative diagnostics characterize current CLI behavior under AGENTS.md §8 B. The matrix revealed no contract violation.

The lookup test confirmed ten local-call reads with `grants: "none"` and profile status `HOLD_SEMANTIC`, and six dedicated routes with `local fixture resale reads only`. Product search, Product detail, Variant selector, Bid and ask quotes, Offers, Trade history and Price series all retain `NOT_BOUND`. [Published transport bindings](../../docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json).

## Local verification

Node 24.22.1, npm 11.21.1, Python 3.12.15 and Rust 1.98.1. The SDK test path selects full verification in both workflow classifiers. [Protocol workflow](../../.github/workflows/protocol.yml) · [Kernel workflow](../../.github/workflows/ktx-kernel.yml).

| Command | Observed result |
|---|---|
| `git status --short --branch` and `git rev-parse HEAD refs/remotes/origin/main` | Clean at start. Both refs matched the stated base. |
| `node --test --test-name-pattern='vendored producer manifests\|published read binding lookup' sdk/conformance/conformance.test.mjs` | 2 passed, including the six added invocations. |
| `npm --prefix sdk run conformance` | 59 passed. |
| `npm --prefix sdk run verify-compat` | Exit 0. One verifier verdict with `ok: true`, the pinned local-call digest, kind `SEMANTIC_CONFORMANCE` and revision `read-model-reference-1`. |
| `python3.12 -B scripts/check_sdk_client.py` and the same command with `--self-test` and `--verify-source` | All three passed. The 94-command SDK pin and the producer commit, tree and input bytes matched. |
| `python3.12 -B scripts/check_openapi_contract.py` and `python3.12 -B scripts/check_integration_gate_openapi.py`, each with and without `--self-test` | All four passed. |
| `Stdlib offline document checks` from `protocol.yml`, using `python3.12 -B` | 69 of 69 invocations passed. `check_docs_index.py` and its self-test also passed after the evidence record was complete. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture gate and all seven tests passed. |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Passed. |
| `cargo test --offline --manifest-path runtime/Cargo.toml -p kix-kernel --locked` | Exit 101 during resolution of the uncached `duckdb` dependency of `kix-analytics-audit`. |
| `cargo clippy --offline --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --locked -- -D warnings` | Exit 101 for the same dependency. |
| `cargo tree --offline --manifest-path runtime/Cargo.toml -p kix-kernel --edges normal --locked` | Exit 101 for the same dependency. |
| `cargo test --offline --manifest-path runtime/Cargo.toml --workspace --locked` | Exit 101 for the same dependency. |
| `cargo clippy --offline --manifest-path runtime/Cargo.toml --workspace --all-targets --locked -- -D warnings` | Exit 101 for the same dependency. |
| Same five Cargo test, Clippy and tree commands with `--manifest-path <temporary-copy>/runtime/Cargo.toml` | 139 kernel tests and 332 subset workspace tests passed. Both Clippy invocations passed. The kernel's sole normal dependency was `kix-types`. `diff -qr` matched all six copied crates to their sources. |
| `git hash-object --no-filters` on the locks, `git rev-parse HEAD:reference/v0.3-rc1`, and raw comparisons using `git ls-tree -rz HEAD` and `git cat-file blob` | Matched before and after. Raw comparisons covered the two locks, all 108 frozen files, all 17 `sdk/compat` files including the manifests and sidecars, the published resale gate and the transport binding index. |
| `git diff --check HEAD`, `git diff --exit-code HEAD` excluding the approved tracked paths, `git status --porcelain=v1 --ignored --untracked-files=all`, and a Python whitespace and final-LF check on this record | Passed. The three paths below account for the complete worktree status. |

The offline Rust fallback used the six local-only crates and their original lock entries in a temporary workspace. The fallback excludes `kix-analytics-audit` and `kix-bcs1`. Full workspace verification remains pending a populated cache or hosted CI. Local verification covered the SDK path, document checks, OpenAPI pins and offline Rust boundary checks. Workflow bootstrap, storage probes, Move, disposable-chain and proving stages were outside the local run.

## Protected inputs and delivery

| Protected input | Verified pin |
|---|---|
| `runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | Tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` with 108 files. |

Changed paths

- `sdk/conformance/conformance.test.mjs`
- `docs/README.md`
- `validation/2026-12-07-plan-producer-explicit-gate-input/README.md`

The supervisor owns commits and GitHub delivery. HEAD still identifies the base above. The implementation, final task and merge commit SHAs are pending. Exact-head KTX kernel verification and KIX protocol verification have no run IDs, statuses or conclusions for the uncommitted patch. Non-author A2 review, exact-head CI and any post-merge checks remain delivery gates.

Semantic qualification, external Commerce acceptance, production behavior and real provider or chain outcomes are outside this evidence. Product policy stays `UNDETERMINED`.
