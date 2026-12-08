# Lost delisting receipt and venue eligibility

Task `plan-commerce-lost-delisting-receipt` uses the supplied builder brief
and design plan as its task document. The planner's source is run
`1796641128`. The worktree branch is `agent/kix-plan-commerce-lost-delisting-receipt`.
The task started at the cached `origin/main` and task HEAD
`71575238aed132feaced9aba29cfabf819e63a72`. Delivery is the local worktree
patch. A2 non-author review and exact-head KTX kernel and KIX protocol CI
are pending supervisor publication. There are no delivery or merge SHAs
or CI run IDs yet.

## Coverage

| Requirement | Existing coverage | Added evidence |
|---|---|---|
| Market visibility and venue eligibility around cancellation | Sufficient in `CommerceGateDispatchTests.test_entry_after_delisting` in [test_offline_limits.py](../../integration_gate/test_offline_limits.py). | Reuses the same complete market and venue replies after the recovery reads. |
| One lost write attempt, initial `UNKNOWN`, and recovery using the original writer and the live cut | Partial. `CommerceGateDispatchTests.test_resale_payment_recovery` covers the procedure for a payment write. | `CommerceGateDispatchTests.test_lost_delisting_receipt` covers both cancellation loss points with zero retries and `retry_granted=false`. |
| Exact cancellation receipt paired with current market and venue results | Uncovered. | The replay checks the full live cut and the recovered canonical UTF-8 receipt against the withheld receipt and the pinned step-12 result. |
| All seven reads preserve the five machine states and journals | Partial. The two parent replays cover their own reads. | The new replay compares snapshots around every routed read. Only the accepted cancel appends `cancel_listing` to the resale journal. |
| Discover both histories with their route-specific grants | Uncovered. | `test_complete_index` resolves both entries. Detached controls reject the later authorization receipt and a locked credential paired with the empty page. [Companion-index tests](../../reference/booking_resale_admission/test_commerce_companion_evidence_index.py) |

The resale and admission journals contain 3 and 2 entries after loss before
dispatch, and 4 and 2 after loss after acceptance. Both retain the same
`ELIGIBLE` credential with null admission and consume IDs. The fixture
stops before the next authorization.
[Fixture](../../reference/booking_resale_admission/fixtures/commerce_lost_delisting_receipt_v1.json) ·
[Indexed histories and grants](../../docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#lost-delisting-reply-and-venue-eligibility)

## Worktree evidence

| Protected path | Identity verified before and after |
|---|---|
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | Git tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` |

The patch changes these seven paths.

- `reference/booking_resale_admission/fixtures/commerce_lost_delisting_receipt_v1.json`
- `integration_gate/test_offline_limits.py`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`
- `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/README.md`
- `validation/2026-12-08-plan-commerce-lost-delisting-receipt/README.md`

## Local commands and results

Python verification used `PYTHONPATH=.`, `PYTHONDONTWRITEBYTECODE=1`
and `-B`. In the commands below, `$bra` is
`reference/booking_resale_admission`.

| Command | Observed result |
|---|---|
| `git status --short --branch`, `git rev-parse HEAD refs/remotes/origin/main`, `git ls-tree HEAD reference/v0.3-rc1`, and `git hash-object` on the two locked files | Initially clean. Both refs matched the supplied base. The locked blobs and frozen tree matched the identities above. |
| Inline `python3.12 -B -` reading the parent checkpoint, recovery and binding fixtures | Wrote the new fixture, computed its SHA-256 and Git blob ID, and appended companion read pairs 87 and 88. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_lost_delisting_receipt` | 1 passed, including both histories and their seven reads. The initial run and final rerun passed. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p test_commerce_companion_evidence_index.py` | An initial tool session lost its completion result. The rerun passed all 53 tests, including the two negative controls. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 77 passed. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p 'test_commerce*.py'` | 256 passed. |
| Inline `python3.12 -B -` using `unittest.defaultTestLoader.discover(bra, top_level_dir=bra)` with a socket audit guard | 890 additional tests passed. Excluded the already-run Commerce modules and `AdmissionFsmTests.test_loopback_rejects_fsm_names_and_matches_published_admit`. |
| `python3.12 -B scripts/<check>.py` and the same with `--self-test` for `check_docs_index`, `check_ci_test_discovery`, `check_openapi_contract`, `check_integration_gate_openapi`, `check_read_model_source_map`, `check_bra_evidence_map`, `check_integration_gate_contract_evidence_map`, and `check_ci_checker_wiring` | All 16 invocations passed. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture check passed and 7 tests passed. |
| `python3.12 -B scripts/verify_commerce.py --report "$report_dir/commerce.json"` using a temporary directory | `PASS`, `CALCULATION_ONLY`, zero external calls. |
| From `runtime/`, `cargo fmt --all -- --check` | Passed. |
| From `runtime/`, `cargo test -p kix-kernel --locked --offline`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings`, `cargo tree -p kix-kernel --edges normal --locked --offline`, `cargo test --workspace --locked --offline`, and `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` | All five exited 101 because the local crates.io cache lacks `duckdb`, which `kix-analytics-audit` requires. |
| In a temporary workspace, `diff -qr` on both copied crates, `cargo generate-lockfile --offline`, and an inline Python lockfile comparison, followed by the same kernel test, Clippy, and tree commands | Source copies and both lockfile package records matched. All 139 kernel tests passed, Clippy passed with warnings denied, and `kix-types` was the sole normal dependency. |
| `git diff --check`, `git diff HEAD --exit-code -- .aiops docs/tasks .github/workflows runtime reference/v0.3-rc1`, `git status --short --branch --untracked-files=all`, ref/blob/tree checks, and inline Python byte, mode and index preservation checks | Verified the seven task paths, both locked blobs, all 108 frozen files, the 87 prior read pairs, 19 write packs with 438 steps, and the new fixture pins. |

## Deviations and limits

The supervisor's offline rule superseded the startup fetch. Cached
`origin/main` and task HEAD matched the supplied base. Remote freshness,
loopback HTTP and dependency downloads were outside the local verification.
The isolated kernel checks provide local KTX evidence. Full runtime
workspace testing and Clippy remain unverified because the dependency
cache is incomplete.

The replay is source-informed and in-memory. Contract violations and
contract-undefined behavior observed in the replay were both zero.
Product policy, provider facts, privacy, legal and accounting effects, and
economic finality are `UNDETERMINED`. External Commerce acceptance is
`UNVERIFIED`. Real funds, provider services, chain finality, production
behavior and distributed durability were outside the verification.
