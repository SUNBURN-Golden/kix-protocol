# Unicode presentation read digest validation

The task input for `plan-plan-producer-unicode-read-digests` is the supervisor-supplied node specification and design plan from planner run `1796550886`. The branch `agent/kix-plan-plan-producer-unicode-read-digests` and cached `origin/main` started at `5d2c4df799d5dd124ba0cac8f8735503e3823528`, matching the planned base. The supervisor's offline instruction superseded the fetch step in AGENTS.md §1.

## Coverage

| Requirement | Prior coverage | Verification |
|---|---|---|
| Bind exact UTF-8 hash input and digest to each published request | Partial. The SDK's `paired read query digests` pinned the ASCII control on both routes. | The new SDK test resolves the manifest digest, method, path and query. It requires one row per label and binding, compares each request to the preceding control with just the label replaced, and compares the full canonical byte stream and SHA-256 with the vector. The earlier swapped-transport controls still run. |
| Preserve the distinction between canonically equivalent labels | Uncovered for `get_presentation`. | The SDK checks the exact code points and NFC equivalence. It normalizes the label on detached request copies, reproduces the NFC digest for both copies, and verifies that the ordinary digest assertion rejects this digest for each original NFD request. |
| Return the comparison result and append zero journal entries | Partial. The published `presentation-current` fixture covers the matching control, and the resale transport fixture covers read nonmutation. | The gate regression replays the pinned setup through transfer acceptance and dispatches all six requests through the HTTP handler with sockets disabled. It checks the observations and compares each machine's canonical state and complete journal before and after each request. |
| Preserve the published grant boundaries | Sufficient. The SDK's `published read binding lookup` and `vendored producer manifests return one verdict without changing files` exercise the bindings and manifest verification. | Local-call has `grants: "none"` and `HOLD_SEMANTIC`. The dedicated route has `local fixture resale reads only`. All seven pending product reads have status `NOT_BOUND`. The SDK also checks that the companion is absent from both manifests' vector lists. |

## Observed outcomes

The fixture's actor is `buyer-2` for all six requests. The observations echo the submitted label and identify `buyer-2` as the current holder of `issue-1` at version 2. Each returned HTTP 200 and `REFERENCE_IN_MEMORY`. The SDK and gate produced the digests below, with zero journal entries appended per read. [Companion vectors](../../sdk/conformance/vectors/commerce-unicode-read-digests.vectors.json) · [Pinned resale replay](../../reference/read_model/vectors/resale-read-transport.json) · [Published read bindings](../../docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json)

| Case | Label and UTF-8 hex | Transport | SHA-256 | `matches_current_right` | Journal delta |
|---|---|---|---|---|---|
| `current` | `buyer-2`, `62757965722d32` | Local-call | `5ceb3ebc021b327af621d16b6f06f898dbebf7f2710d7edff03da686529aee42` | true | 0 |
| `current` | `buyer-2`, `62757965722d32` | Dedicated | `c9a947ce0b50299962f0e7b4189d36f3674820b1c4ad8be0591111ed3eb8283f` | true | 0 |
| `hangul-nfc` | U+AC00, `eab080` | Local-call | `1628e34957d6ea8e56e63c9f1ad0844f5f885e16eef88089dd6ac3793a46075a` | false | 0 |
| `hangul-nfc` | U+AC00, `eab080` | Dedicated | `5de6fafeb59f58b28e7d683a376e9f3f26e563037e05458eaa84443b07fe5937` | false | 0 |
| `hangul-nfd` | U+1100 U+1161, `e18480e185a1` | Local-call | `24beb169f131626dc8b14b2f8e7434763e16c7570c1b3bee9e7a87c979443c65` | false | 0 |
| `hangul-nfd` | U+1100 U+1161, `e18480e185a1` | Dedicated | `e7039fb97996b3f68a1b97dd51968399139e0fe63dff236e75648832a8614e1a` | false | 0 |

The contract defines the comparison against the current holder and leaves the general digest algorithm unspecified. The pinned byte streams characterize the two published fixture profiles under AGENTS.md §8 classification B. Product identity-normalization policy remains unspecified. External Commerce acceptance remains `UNVERIFIED`. [Read-model contract](../../docs/contracts/READ_MODEL_QUERIES.md)

## Local verification

Node 24.22.1, npm 11.21.1, Python 3.12.15 and Rust 1.98.1. The changed SDK and gate test paths select full verification in both workflows. [Protocol workflow](../../.github/workflows/protocol.yml) · [Kernel workflow](../../.github/workflows/ktx-kernel.yml)

| Command | Result |
|---|---|
| `python3.12 -B -` with the exact UTF-8 templates and `hashlib.sha256` | Confirmed the six design digests and wrote the pinned vector rows. |
| `node --test --test-name-pattern='unicode presentation read digests\|paired read query digests\|published read binding lookup\|vendored producer manifests' sdk/conformance/conformance.test.mjs` | 4 passed, including the NFC-normalization control on both transports. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits.ReadQueryDigestTests` | 2 passed, including the six Unicode companion reads. |
| `npm --prefix sdk run conformance` | 58 passed. |
| `npm --prefix sdk run verify-compat` | Passed with `ok: true`, `SEMANTIC_CONFORMANCE` and the pinned `read-model-reference-1` digest. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 71 passed. |
| `python3.12 -B scripts/<checker>.py` and the same with `--self-test` for `check_sdk_client`, `check_openapi_contract`, `check_integration_gate_openapi` and `check_docs_index` | All 8 passed. The OpenAPI checks verified the 94-command catalogue. |
| `python3.12 -B scripts/check_sdk_client.py --verify-source` | Producer commit, tree and input bytes matched. |
| **Stdlib offline document checks** run block from `protocol.yml`, using `python3.12 -B` | 69 of 69 passed. The Cargo cache inventory reported 16 of 378 registry archives present. |
| `python3.12 -B -m unittest discover -s "reference/$suite" -t "reference/$suite"` for the eight reference suites in `protocol.yml` | All eight passed, 2,570 tests total. Settlement 225, booking/resale/admission 1,141, credit 412, AI delegation 182, token/reward 397, provider facts 86, payment effects 28, economics 99. The existing booking/resale/admission suite exercised its localhost fixture. Test subprocesses emitted Python caches because `-B` applied only to the parent interpreter. |
| `python3.12 -B scripts/verify_commerce.py --report "$report_dir/commerce.json"` and `python3.12 -B scripts/verify_canonical.py --report "$report_dir/canonical.json"` | Both passed with reports written to a temporary directory. The Commerce report recorded zero external calls. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture gate and all 7 tests passed. |
| `cargo fmt --all -- --check` from `runtime/` | Passed. |
| `cargo test --offline <scope> --locked` and `cargo clippy --offline <scope> --all-targets --locked -- -D warnings`, each from `runtime/` with `-p kix-kernel` and `--workspace` | Each exited 101 resolving `duckdb`, a dependency of `kix-analytics-audit`. |
| `cargo tree --offline -p kix-kernel --edges normal --locked` from `runtime/` | Exit 101 resolving the same dependency. |
| Same five offline Cargo test, Clippy and tree commands in a temporary six-crate workspace | 139 kernel tests and 332 subset workspace tests passed. Both Clippy checks passed. The kernel's sole normal dependency was `kix-types`. The subset reused the original lock entries for its members. `diff -qr` verified the copied crate files. The subset excluded `kix-analytics-audit` and `kix-bcs1`. |
| `git rev-parse HEAD origin/main HEAD:reference/v0.3-rc1`, `git hash-object` on the two locks, and raw frozen-path comparisons with `git ls-tree -r -z HEAD` and `git cat-file blob` | Base and branch HEAD matched the plan. Both locked blobs and all 108 frozen files matched byte for byte. The first post-test inventory found five generated Python caches in the frozen directory. Removed all 74 generated caches with a scoped `python3.12 -B -` cleanup and repeated the inventory successfully. |
| `git diff --check HEAD`, `git diff --exit-code HEAD -- <protected paths>`, and `git status --porcelain=v1 --untracked-files=all --ignored` | Whitespace and protected-path checks passed. The five paths listed below account for the worktree changes. A Python check covered whitespace in the two new files and rehashed the six stored byte sequences. |

## Protected paths and delivery

| Path | Verified before and after implementation |
|---|---|
| `runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | All 108 paths and raw bytes match tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`. |

Changed paths

- `sdk/conformance/vectors/commerce-unicode-read-digests.vectors.json`
- `sdk/conformance/conformance.test.mjs`
- `integration_gate/test_offline_limits.py`
- `docs/README.md`
- `validation/2026-12-06-plan-plan-producer-unicode-read-digests/README.md`

The supervisor owns commits and GitHub delivery. The implementation, final task and merge commit SHAs are pending. Exact-head KTX kernel verification and KIX protocol verification have no run IDs, statuses or conclusions for this uncommitted worktree. Non-author A2 review and hosted checks follow delivery. Post-merge checks are pending an authorized merge.

The fixture results revealed zero contract violations. The local evidence covers the SDK, socket-free dispatch and the checks listed above. Full Rust workspace verification awaits a populated cache or hosted CI. The standalone loopback HTTP suite, hosted workflow bootstrap, Move and proving, storage probes, disposable-chain journeys, and production behavior are outside this verification.
