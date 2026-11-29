# Paired Commerce read query digests

The task input for `plan-producer-read-query-digests` is the supervisor-supplied node specification and design plan from planner run `1795940984`. There is no issue or task document under `docs/tasks/`. The branch `agent/kix-plan-producer-read-query-digests` and cached `origin/main` both started at `20b1af05f6b0a99d1c797f4b75329c10624de585`, matching the planned base. The supervisor's offline instruction takes precedence over the fetch step in AGENTS.md §1.

The companion fixture uses the tuple `(manifest_sha256, method, path, query)`. Each row includes the complete request, the exact UTF-8 preimage in lowercase hex and the expected SHA-256. Both profiles use recursively sorted keys and compact JSON for these requests. Local-call hashes `{action, body}`. The resale route hashes `{query, input: request}`, including `actor`. These are observations of the two published profiles. The general read-model contract leaves its digest algorithm unspecified. [Companion fixture](../../sdk/conformance/vectors/commerce-read-query-digests.vectors.json) · [Published binding index](../../docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json) · [Read-model contract](../../docs/contracts/READ_MODEL_QUERIES.md)

## Coverage

| Requirement | Existing coverage | Evidence added here |
|---|---|---|
| Reproduce all eight digests from full request keys and exact preimages | Uncovered. The SDK's `published read binding lookup` pins the transport keys. | `paired read query digests` derives the eight keys from the published index, rejects duplicate keys and independently reconstructs the bytes and hashes in Node. It also checks that the companion stays outside the two manifests' vector lists. |
| Match both successful gate envelopes for each query | Partial. `ReadQueryLoopbackTests.test_admission_path_then_all_point_queries` checks local-call reads. `ResaleReadTransportTests.test_bound_companion_visibility_freshness_and_nonmutation` checks the resale fixture sequence and route reads. | `ReadQueryDigestTests.test_paired_read_query_digests` replays the published post-transfer setup, checks its two declared refusals and compares the eight recorded digests with socket-free gate dispatch results. Each returns HTTP 200 and `REFERENCE_IN_MEMORY`. |
| Reject swapped pairs | Uncovered for digests. | The Node test changes only `query_digest` to the other transport's digest and checks for a digest mismatch in both directions for all four names. |
| Preserve the grants and seven pending reads | Sufficient. The SDK's `published read binding lookup` and `vendored producer manifests return one verdict without changing files` verify the pins and read dispositions. | The existing tests passed. Local-call retains `grants: "none"` and `HOLD_SEMANTIC`. Resale retains `local fixture resale reads only`. All seven pending product reads retain `NOT_BOUND`. |

## Digest comparisons

Each of the eight values below reproduced in Node and matched its gate response. Each swapped value failed the Node digest comparison. The gate replay used the successful resale rows `holder-listing`, `right-holder`, `presentation-current` and `settlement-organizer`. It checked the setup refusals `SETTLEMENT_BINDING_CONFLICT` and `SETTLEMENT_NOT_COMMITTED`. Process-local watermark tokens are excluded from the fixture. [Replay inputs](../../reference/read_model/vectors/resale-read-transport.json) · [Gate regression](../../integration_gate/test_offline_limits.py) · [Node regression](../../sdk/conformance/conformance.test.mjs)

| Query | Local-call digest | Resale route digest |
|---|---|---|
| `get_listing` | `9fcda6a009ba0b491f1c9eae48d03dfa84e85ab9e1276532ccc8518772eb3959` | `232e64dced0c105054e014cb00c0820a4433504abadf450eac1b6974fa073731` |
| `get_right` | `4cbb8b09f3c7c788111b37c6cc8d38b2e2e6806e2b0e2fca15bd391ae9f5f05d` | `f39d5ed858d87e96ea787dc662cede4562189f8887aaffcd414ab563bc4d2dbc` |
| `get_presentation` | `5ceb3ebc021b327af621d16b6f06f898dbebf7f2710d7edff03da686529aee42` | `c9a947ce0b50299962f0e7b4189d36f3674820b1c4ad8be0591111ed3eb8283f` |
| `get_settlement` | `060dadc8aed79b2efef08c00837ad15c020d99080809d2832c4173b8666e276d` | `73b702ffad18ba7578afeaacfc5ca3fb64f1732e849fd67dcd17faba74f7760c` |

The local-call settlement request names `settlement_id: "settle-read-1"` and returns it in `result`. The resale route names `listing_id: "list-1"` with `actor: "organizer"` and returns the same settlement ID in `body`.

## Local verification

Node 24.22.1, npm 11.21.1, Python 3.12.15 and Rust 1.98.1. The SDK and gate test paths select full verification in the repository workflows.

| Command | Result |
|---|---|
| `node --test --test-name-pattern='paired read query digests\|published read binding lookup\|vendored producer manifests' sdk/conformance/conformance.test.mjs` | First run passed 2 and failed 1 because Node appended a diff to the assertion message for the swapped digest. The assertion now checks the message prefix and both digest values. Rerun passed all 3. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits.ReadQueryDigestTests` | Passed on both runs. The test compared all eight responses. |
| `node --input-type=module -` with Node's built-in `crypto` and `Buffer.from(hash_input_utf8_hex, "hex")` | Rehashed the decoded bytes directly. All eight digests matched. |
| `npm --prefix sdk run conformance` | 34 passed. |
| `npm --prefix sdk run verify-compat` | Passed with `ok: true`, `SEMANTIC_CONFORMANCE`, `read-model-reference-1` and the indexed digest `3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8`. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B -m unittest integration_gate.test_offline_limits` | 21 passed. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B -m unittest integration_gate.test_http_gate readiness.test_faults` | 156 passed. The command emitted a `ResourceWarning` about an unclosed text wrapper. |
| `python3.12 -B scripts/check_docs_index.py`, `scripts/check_sdk_client.py`, `scripts/check_openapi_contract.py`, and `scripts/check_integration_gate_openapi.py`, each plain and with `--self-test` | All 8 passed. Both OpenAPI checks verified the 94-command catalogue. |
| `python3.12 -B scripts/check_sdk_client.py --verify-source` | Passed. The producer commit, tree and inputs matched. |
| All commands in the **Stdlib offline document checks** run block of [protocol.yml](../../.github/workflows/protocol.yml), using `python3.12 -B` | 69 of 69 passed. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B -m unittest discover -s "reference/$suite" -t "reference/$suite"` for the eight offline reference suites in `protocol.yml` | All eight passed, 2,473 tests total. `settlement_f01_f03` 225, `booking_resale_admission` 1,112, `credit_advance_f04` 344, `ai_delegation` 182, `token_reward` 397, `provider_facts` 86, `payment_effects` 28 and `economics` 99. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B scripts/verify_commerce.py --report "$report_dir/commerce.json"` and the same invocation of `scripts/verify_canonical.py --report "$report_dir/canonical.json"` | Both passed with reports in a temporary directory. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture gate and all 7 tests passed. |
| `cargo fmt --all -- --check` from `runtime/` | Passed. |
| `cargo test --offline <scope> --locked` and `cargo clippy --offline <scope> --all-targets --locked -- -D warnings`, each from `runtime/` with `-p kix-kernel` and `--workspace` | All four exited 101 resolving `duckdb`, a dependency of `kix-analytics-audit`. |
| `cargo tree --offline -p kix-kernel --edges normal --locked` from `runtime/` | Exit 101 resolving the same dependency. |
| `python3.12 -B scripts/check_cargo_offline_cache.py` | Exit 0. Only 16 of 378 registry archives were present. |
| The same five offline Cargo test, Clippy and tree commands from a temporary six-crate workspace | 139 kernel tests and 332 subset workspace tests passed. Both Clippy checks passed and the tree showed `kix-types` as the kernel's sole normal dependency. `diff -qr` verified the copied crate bytes. The subset used the original lock entries for its members and excluded `kix-analytics-audit` and `kix-bcs1`. |
| `git rev-parse origin/main HEAD`, `git hash-object --no-filters` on both kernel locks, and raw inventory and byte comparisons using `git ls-tree -r -z origin/main` and `git cat-file blob` for the frozen reference | Branch HEAD and cached main match the planned base. Both lock pins and all 108 frozen paths and files matched before and after editing. |
| `git diff --check HEAD`, scoped `git diff --exit-code HEAD` on protected paths and published inputs, and `git status --porcelain=v1 --untracked-files=all --ignored` | Passed. The worktree has the five changed paths below. A Python comparison also checked whitespace, final newlines and the eight digests in the new files. |

## Protected paths and delivery

| Path | Verified against cached `origin/main` before and after implementation |
|---|---|
| `runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | All 108 file paths and raw bytes match tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`. |

Changed paths

- `sdk/conformance/vectors/commerce-read-query-digests.vectors.json`
- `sdk/conformance/conformance.test.mjs`
- `integration_gate/test_offline_limits.py`
- `docs/README.md`
- `validation/2026-11-29-plan-producer-read-query-digests/README.md`

The supervisor owns commit and GitHub delivery. The implementation, final task and merge commit SHAs are pending. Non-author A2 review and exact-head KTX kernel verification and KIX protocol verification are pending delivery. There are no exact-head run IDs, statuses or conclusions to report. Post-merge verification is pending a merge.

The digest comparisons found no contract violations. The two hash inputs characterize the published profiles where the general contract leaves the algorithm unspecified. Product policy, legal, privacy, accounting and provider facts remain `UNDETERMINED`. External Commerce acceptance remains `UNVERIFIED`. The local evidence covers fixture behavior. Full-workspace Rust coverage remains incomplete, and hosted workflow bootstrap, Move, circuit and proving, storage probes, disposable-chain execution and production behavior were outside this local verification.
