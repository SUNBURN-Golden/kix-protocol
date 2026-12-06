# Read-profile verifier argument validation

The task input for `plan-producer-read-revision-selection` is the supervisor-supplied node specification and design from planner run `1796582029`. The node has no issue or document under `docs/tasks/`. Branch `agent/kix-plan-producer-read-revision-selection` and the cached `origin/main` both started at `e789e60768e6d2c7b592c0d8e24b5869de4c9c01`, matching the design base. The supervisor's offline instruction superseded the fetch step in AGENTS.md §1.

## Coverage

| Requirement | Prior coverage | Verification |
|---|---|---|
| All four matching forms identify the selected bundle. | Partial. The vendored test already passed both expectations together. | The same test adds neither expectation, kind alone, and revision alone on each intact read bundle, with exact verdict assertions for all four forms. |
| The other read revision, wrong kind, and missing manifest fail. | Partial. The mixed-input vectors checked wrong expectations with both flags supplied. The missing-manifest diagnostic had only a source citation. | Both read bundles now reject the other revision alone, `BOOTSTRAP` alone, and omission of `--manifest`. |
| One JSON verdict and byte preservation. | Sufficient. The vendored test checked exit, stdout, stderr and a full tree snapshot. | Reused both checks for each additional invocation. |
| Grants stay attached to their published transports. | Sufficient. `published read binding lookup` checks the indexed profiles, dispositions and request keys. | Reran the test with the detached verifier cases. |

## Observed verdicts

Both published bundles declare `SEMANTIC_CONFORMANCE`. The test copied each indexed integration-gate input into the path named by its manifest. Node 24 ran the copied verifier with an empty `PATH`, filesystem access restricted to the temporary bundle, and child processes disabled. Every invocation produced one LF-terminated JSON verdict, empty stderr and an identical before/after file inventory and byte snapshot. The test checked each manifest's raw SHA-256 and its adjacent digest sidecar before copying it. [Verifier contract §4](../../docs/contracts/sdk/COMPATIBILITY_MANIFEST_V1.md#4-최소-검증기) · [C4-CLI evidence](../../docs/status/SDK_COMPAT_MANIFEST_EVIDENCE_MAP.md#2-map) · [SDK conformance test](../../sdk/conformance/conformance.test.mjs).

| Published revision | Manifest SHA-256 | Published disposition |
|---|---|---|
| `read-model-reference-1` | `3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8` | `grants: "none"` and `HOLD_SEMANTIC` for the 94-action catalogue. Its ten point queries use `POST /x-kix-contract-only/local-call`. |
| `commerce-resale-read-transport-1` | `a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe` | `grants: "local fixture resale reads only"` for the six indexed `POST /x-kix-contract-only/read/<query>` routes. |

In the matrix, `M` is the path to the copied manifest, `K` is `SEMANTIC_CONFORMANCE`, and `R` is the selected bundle's revision. Every success returned exactly `ok: true`, `manifest_sha256` with the selected digest above, `profile_kind: "SEMANTIC_CONFORMANCE"`, and `profile_revision` with the selected revision. Each failure returned exactly `ok: false` and an `errors` array with the listed sole diagnostic.

| Arguments after the verifier path | Exit on each bundle | Verdict |
|---|---|---|
| `--manifest M` | 0 | Success with the selected bundle's identity. |
| `--manifest M --expect-kind K` | 0 | Success with the selected bundle's identity. |
| `--manifest M --expect-revision R` | 0 | Success with the selected bundle's identity. |
| `--manifest M --expect-kind K --expect-revision R` | 0 | Success with the selected bundle's identity. |
| `--manifest M --expect-revision <other published read revision>` | 1 | `profile_revision mismatch` in both directions. |
| `--manifest M --expect-kind BOOTSTRAP` | 1 | `profile_kind mismatch`. |
| No arguments | 1 | `--manifest is required`. |

The cases revealed no contract violation. The exact negative diagnostic strings characterize the current CLI under AGENTS.md §8 B. Section 4 specifies a nonzero exit and a one-line JSON verdict for a mismatch.

## Consumer lookup

1. Pass the bundle's manifest path with `--manifest`. Supply the optional kind and revision expectations to check known values.
2. Require exit 0 and `ok: true`. Match the verdict's `manifest_sha256` and `profile_revision` to the intended entry in the published index. Both profiles have the same kind.
3. Resolve the binding by `(manifest_sha256, method, path, query)` and use that binding's grant. For `get_settlement`, the local-call binding carries `none` and the dedicated resale binding carries `local fixture resale reads only`. [Published read bindings](../../docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json).

## Local verification

Node 24.22.1, npm 11.21.1, Python 3.12.15 and Rust 1.98.1. Both workflow classifiers select full verification for the SDK test path. [Protocol workflow](../../.github/workflows/protocol.yml) · [Kernel workflow](../../.github/workflows/ktx-kernel.yml).

| Command | Result |
|---|---|
| `git status --short --branch` and `git rev-parse refs/remotes/origin/main HEAD` | Worktree started clean. Both refs matched the design base, and HEAD still identifies that base at handoff. |
| `node --test --test-name-pattern='vendored producer manifests\|published read binding lookup' sdk/conformance/conformance.test.mjs` | Both focused tests passed, including the 14 intact-bundle invocations above. |
| `npm --prefix sdk run conformance` | 58 passed. |
| `npm --prefix sdk run verify-compat` | Exit 0 and one verifier verdict with `ok: true`, `SEMANTIC_CONFORMANCE`, and the pinned `read-model-reference-1` digest and revision. |
| `python3.12 -B scripts/<checker>.py` and the same with `--self-test`, for `check_sdk_client`, `check_sdk_compat_manifest_evidence_map`, `check_evidence_map_rollup` and `check_docs_index` | All eight passed. The manifest map and rollup record 51 rows, with 28 covered, 22 partial and one uncovered. |
| `python3.12 -B scripts/check_sdk_client.py --verify-source` | Producer commit, tree and input bytes matched. |
| The `Stdlib offline document checks` run block from `protocol.yml`, using `python3.12 -B` | 69 of 69 invocations passed. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture gate and all seven tests passed. |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Passed. |
| `cargo test --offline --manifest-path runtime/Cargo.toml <scope> --locked` and `cargo clippy --offline --manifest-path runtime/Cargo.toml <scope> --all-targets --locked -- -D warnings`, with `<scope>` set to `-p kix-kernel` and `--workspace` | All four exited 101 resolving the uncached `duckdb` dependency of `kix-analytics-audit`. |
| `cargo tree --offline --manifest-path runtime/Cargo.toml -p kix-kernel --edges normal --locked` | Exit 101 for the same dependency. |
| Same five Cargo test, Clippy and tree commands with `--manifest-path <temporary-copy>/runtime/Cargo.toml` | 139 kernel tests and 332 subset workspace tests passed. Both Clippy invocations passed. The kernel's sole normal dependency was `kix-types`. |
| `git hash-object --no-filters` on both kernel locks, plus `git rev-parse HEAD:reference/v0.3-rc1`, raw blob comparisons with `git ls-tree -rz HEAD` and `git cat-file blob`, and SHA-256 of both manifests | The pins below, 108 frozen files, 17 files under `sdk/compat`, both sidecars, the published read binding index and both indexed gate inputs matched before and after. |
| `git diff --exit-code HEAD --` scoped to protected paths and published inputs, `git diff --check HEAD`, `git status --porcelain=v1 --ignored --untracked-files=all` and a Python whitespace and final-LF check on this new record | Checks passed. The status contained exactly the five paths below. |

The Rust fallback retained the six crates with only local dependencies and their original lock entries in a temporary workspace. `diff -qr` compared each copied crate before and after the commands. The fallback excluded `kix-analytics-audit` and `kix-bcs1`. Full workspace verification requires a populated cache or hosted CI.

## Protected files and delivery

| Protected path | Verified pin |
|---|---|
| `runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | Tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`. |

Changed paths

- `sdk/conformance/conformance.test.mjs`
- `docs/status/SDK_COMPAT_MANIFEST_EVIDENCE_MAP.md`
- `docs/status/EVIDENCE_MAP_ROLLUP.md`
- `docs/README.md`
- `validation/2026-12-07-plan-producer-read-revision-selection/README.md`

The supervisor owns commits and GitHub delivery. Implementation, final task and merge commit SHAs are pending. Exact-head KTX kernel verification and KIX protocol verification have no run IDs, statuses or conclusions for the uncommitted patch. Non-author A2 review and hosted CI follow delivery. Post-merge checks follow an authorized merge.

This evidence covers offline bundle verification and the published read binding lookup. The workflow bootstrap, storage probes, Move, disposable-chain and proving stages are outside this local verification. Semantic qualification, N/N−1, external Commerce acceptance and production behavior remain unverified. Product policy, legal, privacy, accounting and provider facts remain `UNDETERMINED`.
