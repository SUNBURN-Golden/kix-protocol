# Local Commerce credential boundary verification

Node `plan-commerce-local-credential-boundary`, A2 floor, 2026-12-24.
The supervisor supplied the node and design inline. There is no task issue or
node document under `docs/tasks/`. The branch is
`agent/kix-plan-commerce-local-credential-boundary`. Cached `origin/main`,
initial HEAD and builder exit HEAD all resolve to
`901f3bbf48fcc22d6a0f23ddc6e8ceb302379428`. The supervisor reserved network
and publication actions, so no fetch occurred. Remote freshness is unverified.

## Added files

- [Machine-readable boundary and source pins](../../docs/status/COMMERCE_LOCAL_CREDENTIAL_BOUNDARY_V1.json)
- [Consumer guide](../../docs/status/COMMERCE_LOCAL_CREDENTIAL_BOUNDARY_V1.md)
- [Static consistency tests](../../reference/booking_resale_admission/test_commerce_local_credential_boundary.py)
- `validation/2026-12-24-plan-commerce-local-credential-boundary/README.md`

## Coverage before this change

Paths for the local suites start at `reference/booking_resale_admission/`.
The record lists the exact methods and file revisions for each state.

| Requirement | Prior coverage | Evidence and added checks |
|---|---|---|
| Pending and handoff | Sufficient locally | `test_transfer_session.py` covers inconsistent or unavailable views and preservation of original issuance. The pre-handoff view omits the venue flag and exposes a null right. |
| Reissue, authorization, single consumption | Sufficient locally | `test_transferred_admission.py` covers one credential, immutable first results, current holder, expiry, mismatch and two gates. |
| Legacy stale outcomes and separate facts | Sufficient behavior, partial navigation | `test_admission_fsm.py::AdmissionFsmTests.test_transfer_then_entry_rejects_both_presentations`, credential read vectors and the integration fixture test below. New checks follow distinct temporal inputs and outcomes, compare both stale refusals and verify zero consumption. |
| Published reads and V2 gaps | Partial | Existing map and SDK checks cover the two profiles. New checks join all four tuples and keep the four local facts unbound. |
| False promotions and routes in this record | Uncovered | Detached mutations exercise venue, SDK, grant, route, manifest, state, type, retry and write fallback errors. |
| Source pins and labels | Partial | The new validator checks source bytes, symbols and pointers. A separate local check confirmed the eleven status labels. |

## Commands and outcomes

Invoked from the repository root unless indicated, with
`PYTHONDONTWRITEBYTECODE=1` and `CARGO_NET_OFFLINE=true`. Counts overlap.
The two full Python suite outputs were piped through `tail -10` with pipefail.

| Command | Result |
|---|---|
| `git status --short --branch`, `git rev-parse origin/main HEAD` | Initially clean, same SHA above |
| In `reference/booking_resale_admission`, `python3 -m unittest test_commerce_local_credential_boundary test_transfer_session test_transferred_admission test_admission_fsm test_commerce_credential_read_after_resale_vectors test_commerce_companion_evidence_index` | 89 passed |
| `python3 scripts/check_commerce_consumer_interface_map.py` and same with `--self-test` | Both passed |
| `python3 scripts/check_resale_read_sdk_boundary.py` and same with `--self-test` | Both passed |
| `python3 scripts/check_openapi_contract.py` and same with `--self-test` | Both passed |
| `python3 scripts/check_integration_gate_openapi.py` and same with `--self-test` | Both passed |
| `python3 -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_resale_entry_evidence` | 1 passed |
| `python3 -B -m unittest discover -s reference/booking_resale_admission -p test_commerce_local_credential_boundary.py` | 3 passed |
| `python3 scripts/verify_runtime_architecture.py` and `python3 scripts/test_runtime_architecture.py` | Gate passed and 7 tests passed |
| `python3 -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission` | 1,193 passed |
| `python3 -m unittest integration_gate.test_offline_limits` | 89 passed |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Full workspace passed |
| `cargo test --manifest-path runtime/Cargo.toml -p kix-kernel --locked` | Workspace resolution blocked, isolated rerun passed 139 tests |
| `cargo clippy --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --locked -- -D warnings` | Workspace resolution blocked, isolated rerun passed |
| `cargo tree --manifest-path runtime/Cargo.toml -p kix-kernel --edges normal --locked` | Workspace resolution blocked, isolated rerun showed only kix-types 0.0.0 |
| `sha256sum runtime/Cargo.lock runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/transitions.rs` | Completed |
| `git diff --exit-code HEAD` and `git status --short -uall` | No tracked changes, four additions listed above |

Cargo lacked the offline crates.io index entry for `duckdb` required by
`kix-analytics-audit`. A Python temporary directory inside the worktree held
copies of `runtime/crates/kix-kernel` and `runtime/crates/kix-types`, each
checked with `diff -qr`. The temporary resolver-2 workspace included only
those members and the original lock header and their two package entries.
The three blocked commands ran there unchanged. The temporary directory was
removed on context exit. Full workspace dependency resolution remains unverified.

## Preservation and limits

Before and after work, `git hash-object` returned the required blobs for
`runtime/crates/kix-kernel/src/lib.rs` (`69564b166f0c27f9af5d8422f0a466b18d74c20f`)
and `runtime/crates/kix-kernel/tests/quarantine_capacity.rs`
(`b607996c83a119c349f1cc90469ac1ba82764e20`). A Python check compared
`git ls-tree -r HEAD reference/v0.3-rc1` with each working file's Git blob
(tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`) and verified B01–B05,
R01–R05 and P03 remain `설계중` in `docs/status/ORIGINAL_32_STATUS.md`.

No contract violation found. V2 consumer exposure and future policy remain
undefined. No parked entry journey, external app acceptance, venue execution,
production behavior or independent review was tested. Changes remain
uncommitted. There is no implementation commit, final delivery SHA, KTX or
KIX exact-head CI result, merge or post-merge evidence in this session.
