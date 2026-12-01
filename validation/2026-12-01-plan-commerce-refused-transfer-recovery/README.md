# Refused resale transfer and later receipt recovery

Task `plan-commerce-refused-transfer-recovery` uses the supervisor-supplied node
specification and design from planner run `1796122755` as its task document.
The referenced planner log path was unavailable locally. The task has no issue
or separate file under `docs/tasks/`. The worktree HEAD and local `origin/main`
both resolved to `33e07b99ea01664d653ba5b506c83e5a4f0e3d41` at entry. Remote
freshness is unverified under the supervisor's network restriction.

## Coverage

| Requirement | Existing coverage | Added coverage |
|---|---|---|
| One refusal dispatch, with caller `UNKNOWN` or `SETTLEMENT_NOT_COMMITTED` depending on delivery | Sufficient at the FSM boundary in `CommerceWithheldResaleRefusalTests.test_delivery_controls_the_caller_observation`. Partial for the routed gate history. | The socket-free gate replay compares both caller records and producer evidence against pinned historical cases 2 and 0, respectively. |
| Withheld branch stays read-only and seller sees version 1 | Partial in the historical refusal test, which checks the producer's FSM views. The published recovery and holder reads on this history lacked coverage. | The replay requests A-1's cut and checks HTTP 200 with bare `UNKNOWN`, then reads `issue-A` as `buyer-A` at version 1. |
| Later settlement and transfer keep the original write outcomes | The journey fixture pins the refusal and both complete write receipts at steps 22–24. `CommerceGateDispatchTests.test_transfer_recovery_and_holder` covers a different transfer in the market fixture. | The control gate delivers A-1's refusal, then checks the complete settlement commit and acceptance receipts and their respective single settlement and resale journal appends. |
| A-1 remains unknown after A-2 transfers the same right | Absent for the combined history. | Both explicit lookups use the same live cut from A-2. A-1 returns bare `UNKNOWN`. A-2's recovered receipt matches the complete write reply and step 24. `buyer-B` reads `issue-A` at version 2. |
| Read integrity and reference binding | Partial in the preceding transfer recovery replay and index association controls for other histories. | The replay checks six routed reads for zero write dispatches, zero journal appends and identical business state across five FSMs. The index validates two new read pairs. Detached controls with fresh in-memory pins reject a receipt swap, a receipt in place of the refusal, and the commit receipt in place of the recovered transfer. |

The replay is `CommerceGateDispatchTests.test_refused_transfer_recovery` in
`integration_gate/test_offline_limits.py`. Index coverage is in
`CommerceCompanionEvidenceIndexTests.test_complete_index` and
`test_refused_transfer_recovery_associations` in
`reference/booking_resale_admission/test_commerce_companion_evidence_index.py`.

## Verification

Python checks used 3.12.15. SDK checks used Node 24.22.1. Rust checks used the
workflow-pinned Cargo 1.98.1. Commands ran from the repository root unless
otherwise stated.

| Command | Result |
|---|---|
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.CommerceGateDispatchTests.test_refused_transfer_recovery` | Exit 0 on both runs. The final run passed both histories and six socket-free reads. |
| `PYTHONPATH="$bra" python3.12 -B -m unittest -v test_commerce_withheld_resale_refusal test_commerce_companion_evidence_index`, with `bra=reference/booking_resale_admission` | Exit 0. 28 tests passed, including the three new detached association controls. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B -m unittest integration_gate.test_offline_limits` | Exit 0. 36 tests passed. |
| `python3.12 -B - "$bra"` using `unittest.defaultTestLoader.discover(root, top_level_dir=root)`, excluding `test_commerce*` for the separate run and the single loopback test | Exit 0. The remaining 890 tests passed. The excluded loopback test was `test_admission_fsm.AdmissionFsmTests.test_loopback_rejects_fsm_names_and_matches_published_admit`. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p 'test_commerce*.py'` | Exit 0. 230 tests passed, including the final companion index. |
| `python3.12 -B scripts/$check.py` and the same with `--self-test` for `check_docs_index`, `check_ci_test_discovery`, `check_openapi_contract`, `check_integration_gate_openapi`, `check_integration_gate_contract_evidence_map` and `check_sdk_client` | All exit 0. The docs index reached this record. Test discovery reached both edited suites. Both OpenAPI checks covered 94 commands. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Both exit 0. The architecture check and seven tests passed. |
| `npm --prefix sdk run conformance` | Exit 0. 41 tests passed. |
| `npm --prefix sdk run verify-compat` | Exit 0. Verified `read-model-reference-1`. |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | Exit 0. Verified the published resale read profile. |
| `cargo fmt --all -- --check` from `runtime/` | Exit 0. |
| `cargo test -p kix-kernel --locked`, `cargo clippy -p kix-kernel --all-targets --locked -- -D warnings`, `cargo tree -p kix-kernel --edges normal --locked`, `cargo test --workspace --locked`, and `cargo clippy --workspace --all-targets --locked -- -D warnings` from `runtime/` with `CARGO_NET_OFFLINE=true` | Each exited 101 during dependency resolution. The local index lacks `duckdb`, required by the unchanged `kix-analytics-audit` crate. |
| `diff -qr` on copies of `kix-kernel` and `kix-types`, `cargo generate-lockfile --offline --manifest-path "$scratch/Cargo.toml"`, and a Python `tomllib` comparison with `runtime/Cargo.lock` | All exit 0. The scratch crates were byte-identical and used the same lockfile version and package entries as the originals. |
| `cargo test --offline --manifest-path "$scratch/Cargo.toml" -p kix-kernel --locked`, `cargo clippy --offline --manifest-path "$scratch/Cargo.toml" -p kix-kernel --all-targets --locked -- -D warnings`, and `cargo tree --offline --manifest-path "$scratch/Cargo.toml" -p kix-kernel --edges normal --locked` | All exit 0. The kernel suite and Clippy passed. The kernel's normal dependency tree contained only `kix-types`. |

The supervisor's network restriction excluded the loopback HTTP and readiness
jobs. Move, chain and ZK jobs were outside this patch's local verification
scope. The offline kernel fallback leaves full Rust workspace verification to
CI.

## Preservation

| Command | Result |
|---|---|
| `git status --short --branch` and `git rev-parse HEAD origin/main` | Branch `agent/kix-plan-commerce-refused-transfer-recovery`. Both references resolved to `33e07b99ea01664d653ba5b506c83e5a4f0e3d41` before and after work. |
| `git hash-object runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Before and after, the blobs were `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20`, respectively. |
| `git rev-parse HEAD:reference/v0.3-rc1`, `git ls-files --others -- reference/v0.3-rc1` and Python byte comparison using `git ls-tree -rz` and `git cat-file blob` | The reference tree was `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`. All 108 files matched HEAD byte for byte. The tree had zero untracked files. |
| Python comparison with `git show HEAD:docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json` | All 19 write packs with 438 entries and all 16 prior read pairs match HEAD. The two added pairs cover six reads. |
| `git diff --exit-code HEAD -- .aiops docs/tasks .github/workflows runtime reference/v0.3-rc1` and `git diff --check` | Both exit 0. |
| Python trailing-whitespace and final-newline check on files from `git ls-files --others --exclude-standard -z` | Exit 0 for both new files. |

## Changed paths

- `docs/README.md`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md`
- `integration_gate/test_offline_limits.py`
- `reference/booking_resale_admission/fixtures/commerce_refused_transfer_recovery_v1.json`
- `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`
- `validation/2026-12-01-plan-commerce-refused-transfer-recovery/README.md`

## Scope

The replay found no explicit contract violation or contract-undefined
behavior. Evidence is source-informed and process-local. External Commerce
acceptance is `UNVERIFIED`. Product policy, provider facts, legal and
accounting effects, and economic finality are `UNDETERMINED`. The replay
does not establish cross-process durability, live provider behavior,
real-funds execution, chain finality or production readiness.

The delivery is an uncommitted patch. Implementation, final task and merge
commit SHAs are unavailable. A2 non-author review and exact-head KTX and KIX
CI are pending supervisor publication. Both workflows have no run ID, status
or conclusion for this patch. Post-merge verification is inapplicable.
