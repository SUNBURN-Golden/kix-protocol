# Existing-subject read visibility pairs

Task `plan-producer-read-visibility-pairs` uses the supervisor-supplied node specification and design plan as its task document. The local planner record `planner_1796280889_codex0.last.md` contains the objective and acceptance criteria. Branch `agent/kix-plan-producer-read-visibility-pairs` and cached `origin/main` both started at the planned base `206ddaee19ab2f1478f000055a120c1b09112fa4`. Remote freshness is unverified under the supervisor's no-network rule.

## Coverage and replay

| Requirement | Existing coverage | Builder evidence |
| --- | --- | --- |
| Allowed and denied actors on known subjects | Partial. `ResaleReadTransportTests.test_bound_companion_visibility_freshness_and_nonmutation` covers scoped visibility, and `ReadQueryDigestTests.test_paired_read_query_digests` covers allowed inputs on both transports. | `ReadVisibilityPairTests.test_paired_read_visibility_on_existing_subjects` replays all 16 requests through `GateHandler.route()` and compares complete transport-specific replies. |
| Reject substitution of a local-call 200 for a scoped 404 | Gap. `ReadRefusalTests.test_paired_read_refusals_by_transport` swaps missing-subject refusals. | For each denied actor, the reply comparator rejects that actor's actual local-call 200 against the scoped 404 expectation for the same query and fixture subject. |
| Preserve the five FSM journals | Partial. The scoped visibility regression checks state across its own batch of reads. | Every request compares canonical state and complete exported journal contents immediately before and after the route call for reservation, resale, admission, settlement and credit. |
| Identify and publish all observations | Partial. `published read binding lookup` pins the two profiles and the index. | `paired read visibility on existing subjects` resolves all 16 unique identities through the published index and pinned fixture, checks the handoff link, and checks companion exclusion from both manifests and profiles. |
| Preserve profile dispositions | Sufficient. `published read binding lookup` checks the two grants, local `HOLD_SEMANTIC`, and seven pending `NOT_BOUND` rows. | Both profile verifiers pass against their published gate inputs, and the protected-byte checks cover all five manifests and sidecars. |

One socket-free gate replays the manifest-pinned qualified market setup and the bound companion through settlement commit and transfer acceptance. The allowed scoped reads establish the transferred listing, version-2 right held by `buyer-2`, matching current presentation, and committed settlement with `trade_id=list-1`. Each denied scoped read immediately follows its allowed pair's two observations on the same gate. Both presentation actors use version 2 and holder label `buyer-2`.

| Query | Allowed fixture row / actor | Denied fixture row / actor | Scoped selector | Local-call selector |
| --- | --- | --- | --- | --- |
| `get_listing` | `holder-listing` / `buyer-2` | `listing-unauthorized` / `outsider` | `listing_id=list-1` | `body.listing_id=list-1` |
| `get_right` | `right-holder` / `buyer-2` | `right-former-holder` / `buyer-1` | `right_id=issue-1` | `body.right_id=issue-1` |
| `get_presentation` | `presentation-current` / `buyer-2` | `presentation-unauthorized` / `buyer-1` | `right_id=issue-1` | `body.right_id=issue-1` |
| `get_settlement` | `settlement-organizer` / `organizer` | `settlement-seller-denied` / `buyer-1` | `listing_id=list-1` | `body.settlement_id=settle-read-1` |

All four allowed scoped requests return HTTP 200. All four denied scoped requests return exactly HTTP 404 with `{"error":"NOT_FOUND","rejected":true}`. Each of the eight local calls independently returns HTTP 200 with its own `query`, `result`, `query_digest` and `accepted_through`. The vector records each full request and status/body pair. Only scoped generation and token values use `<process-local>`. The replay validates the live 32- and 64-character lowercase hex values before comparing the complete reply. [Visibility vectors](../../sdk/conformance/vectors/commerce-read-visibility-pairs.vectors.json) · [Published binding index](../../docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json) · [Read handoff](../../docs/status/COMMERCE_RESALE_READ_TRANSPORT.md)

The scoped behavior matches the fixture visibility decision. The local-call results characterize fixture behavior under `HOLD_SEMANTIC` with `grants: "none"`. The scoped resale grant is `local fixture resale reads only`. Product visibility and privacy policy remain `UNDETERMINED`, the seven pending product reads remain `NOT_BOUND`, and external Commerce acceptance is `UNVERIFIED`. No contract violation or new undefined fixture behavior was found. The evidence is limited to in-memory fixture replay and the local checks below. Production behavior, persistence and independent review are unverified. [Read model contract](../../docs/contracts/READ_MODEL_QUERIES.md) · [Resale read decision](../../docs/decisions/COMMERCE_RESALE_READ_TRANSPORT.md)

## Local commands and results

Python 3.12.15, Node 24.22.1, npm 11.21.1 and Rust 1.98.1. Both workflows select full verification for the gate and SDK test paths.

| Command | Result |
| --- | --- |
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.ReadVisibilityPairTests` | Passed on both runs. One test replayed all 16 reads and exercised four reply substitutions. |
| `node --test --test-name-pattern='paired read visibility on existing subjects\|published read binding lookup' sdk/conformance/conformance.test.mjs` | Initial run passed the binding lookup and failed the new test because it looked for a grant in the manifest. After checking the grant in the pinned profile, both focused tests passed. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 49 passed. |
| `npm --prefix sdk run conformance` | 48 passed. |
| `npm --prefix sdk run verify-compat` | `ok: true`, `SEMANTIC_CONFORMANCE` for `read-model-reference-1`, using the archived integration OpenAPI. |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | `ok: true`, `SEMANTIC_CONFORMANCE` for `commerce-resale-read-transport-1`, using the published integration OpenAPI. |
| `python3.12 -B scripts/<check>.py`, plain and with `--self-test`, for `check_docs_index`, `check_ci_test_discovery`, `check_openapi_contract`, `check_integration_gate_openapi` and `check_sdk_client` | All ten passed. The docs index reported 535 paths, with 500 indexed and 35 allowlisted. The OpenAPI and SDK checks verified the 94-command catalogue. |
| Commands in the **Stdlib offline document checks** workflow block with `python3.12 -B`, omitting the plain loopback host probe | 66 of 68 passed on the first run. `scripts/check_status_register.py` and its `--self-test` initially found duplicate paths in the temporary Rust workspace. Both passed after the workspace was removed. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B -m unittest discover -s "reference/$suite" -t "reference/$suite"` for the workflow reference suites | `settlement_f01_f03` passed 225 tests. Interrupted the extended discovery run during `booking_resale_admission` (exit 130) after it exercised local loopback fixtures. The remaining discovery suites were skipped. |
| `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=reference/booking_resale_admission python3.12 -B -m unittest test_commerce_bound_resale_vectors test_read_model_fixtures test_resale_fsm test_resale_rejection_atomicity` | 147 passed. The initial package-qualified invocation failed to import the bound resale vectors' sibling test module. The rerun used the reference suite's discovery module path. |
| `python3.12 -B scripts/verify_commerce.py --report <temp>/commerce.json` and `python3.12 -B scripts/verify_canonical.py --report <temp>/canonical.json` | Both reported `PASS`. Temporary reports were removed. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture check and all seven tests passed. |
| `cargo fmt --all -- --check` from `runtime/` | Passed. |
| `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings` and `cargo tree --offline --locked -p kix-kernel --edges normal` from `runtime/` | Each exited 101 during workspace resolution. The offline index lacks `duckdb` required by `kix-analytics-audit`. |
| `cargo test --offline --locked --workspace` and `cargo clippy --offline --locked --workspace --all-targets -- -D warnings` from `runtime/` | Both exited 101 at the same dependency resolution step. |
| `python3.12 -B scripts/check_cargo_offline_cache.py` | Exit 0, with 16 of 378 locked registry archives present. |
| The same five Cargo test, Clippy and tree commands in a temporary six-crate workspace | All passed. The kernel passed 139 tests, the temporary workspace passed 332, and the kernel's sole normal dependency was `kix-types`. `diff -qr` verified all six crate copies. The temporary manifest and lock omitted `kix-analytics-audit` and `kix-bcs1`. |
| `git rev-parse`, `git hash-object --no-filters`, `git ls-tree -rz`, byte comparisons using `git cat-file blob`, and direct SHA-256 sidecar comparisons | Base and HEAD matched the supplied SHA. Locked blobs, frozen reference paths and all five manifests and sidecars matched before and after. |
| `git diff --check HEAD`, protected-path diff, staged diff, and `git status --porcelain=v1 --untracked-files=all --ignored` | Six intended worktree paths, with no staged changes or generated files. Both added files have final newlines and no trailing whitespace. |

## Protected paths and delivery

| Path | Verified bytes |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f`. |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20`. |
| `reference/v0.3-rc1/` | All 108 paths and raw file bytes match Git tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`. |
| `sdk/compat/manifests/` | All five manifests and their sidecars match the base bytes. Each SHA-256 agrees with its sidecar. `read-model-reference-1` is `3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8`. `commerce-resale-read-transport-1` is `a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe`. |

Changed paths

- `docs/README.md`
- `docs/status/COMMERCE_RESALE_READ_TRANSPORT.md`
- `integration_gate/test_offline_limits.py`
- `sdk/conformance/conformance.test.mjs`
- `sdk/conformance/vectors/commerce-read-visibility-pairs.vectors.json`
- `validation/2026-12-03-plan-producer-read-visibility-pairs/README.md`

Implementation and final task commit SHAs are pending supervisor delivery. Non-author A2 review and the exact-head KTX kernel and KIX protocol verification workflows are pending, with no run IDs, statuses, or conclusions available. Merge and post-merge evidence are inapplicable at this stage.

The full Rust workspace remains unverified due to the offline dependency cache. The separate HTTP gate and readiness workflow step, online bootstrap, Move, proving, storage and disposable-chain jobs were outside this local run.
