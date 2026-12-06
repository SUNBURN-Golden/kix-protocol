# Commerce resale payment checkpoint replay

Task `plan-commerce-resale-payment-checkpoints` uses the supplied node brief and
design from planner run `1796535350`. The replay and evidence are for
`kix-commerce-apps` and are non-normative.
[Checkpoint evidence](../../docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#booking-and-listing-at-the-resale-payment-checkpoints)

## Coverage

| Acceptance item | Existing coverage | Evidence for this node |
|---|---|---|
| Payment-reference refusal, distinct resale payment, explicit transfer | Sufficient for write behavior. `CommercePaymentRefScopeVectorTests.test_refusal_payment_and_transfer_are_separate` covers the source history. | `CommerceGateDispatchTests.test_resale_payment_checkpoints` replays all 16 source writes and checks both reads at each of the three cuts. |
| Original booking and current holder on the same gate | Partial. `test_cross_show_payment_reads` reads the original booking at the later `payment-2` step. `test_release_replay_market_reads` covers listing detail in a different history. | The six complete replies match the issuance reservation and the listing receipt applicable at each cut. The gate checks both digests, the reservation and resale watermarks, and all five states and journals around the refusal and reads. |
| Indexed checkpoint responses, source outcomes and published grants | Partial. `CommerceCompanionEvidenceIndexTests.test_complete_index` checks the existing companion associations. | The three appended pairs resolve both read bindings, all checkpoint inputs and write outcomes, and all six HTTP 200 responses. The booking grant is `none` with `HOLD_SEMANTIC`. The listing grant is `local fixture resale reads only`. |
| Later transfer response substituted at the payment checkpoint | Uncovered. | `test_resale_payment_checkpoints_reject_transfer_response_at_payment` recomputes all three detached fixture pins and verifies a failure on the payment checkpoint's receipt association. The original index validates. |

## Provenance and delivery

- Starting branch HEAD and cached `origin/main` both resolve to
  `ba8cb2ca34e66ad8a2bc66cfaf1c94e3cc45aa1c`. The supervisor's network
  restriction precludes a fresh remote observation. The supplied brief is the
  task input. The planner log path was unavailable in the worktree environment.
- Worktree delivery under supervisor control. A2 non-author review, exact-head
  KTX and KIX CI, and merge verification are pending.
- The read evidence is source-informed. Product policy, provider facts, legal
  and accounting effects, and economic finality are `UNDETERMINED`.
  External Commerce acceptance is `UNVERIFIED`.

## Changed paths

- `docs/README.md`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md`
- `integration_gate/test_offline_limits.py`
- `reference/booking_resale_admission/fixtures/commerce_resale_payment_checkpoints_v1.json`
- `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`
- `validation/2026-12-06-plan-commerce-resale-payment-checkpoints/README.md`

## Protected identities

| Path | Identity before and after |
|---|---|
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | Git tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` |

The preservation check hashes every file in the frozen reference tree and
verifies the original companion index bytes through the first 70 read pairs
and all 19 write packs with 438 steps. It checks the source and new fixture
pins and resolves the new documentation links and JSON pointers.

## Local commands and results

Python 3.12.15 and Cargo 1.98.1 ran locally. The Python test runs used
`PYTHONPATH=.`. In the commands below, `$bra` is
`reference/booking_resale_admission`.

| Command | Observed result |
|---|---|
| `git status --short --branch`, `git rev-parse HEAD refs/remotes/origin/main`, `git rev-parse HEAD:reference/v0.3-rc1`, and `git hash-object` on both locked files | Clean starting branch. Both refs matched the stated design base, and the protected identities matched. |
| Inline `PYTHONPATH=. python3.12 -B -` using the socket guard and gate replay helpers | Replayed all 16 commands against original outcomes and captured six HTTP 200 responses. The first index append stopped at the render-preservation assertion. The follow-up appended three rows while preserving the original bytes. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_resale_payment_checkpoints` | 1 passed. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p test_commerce_payment_ref_scope_vectors.py` | 3 passed. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p test_commerce_companion_evidence_index.py` | 47 passed, including the detached transfer-response control. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 70 passed. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p 'test_commerce*.py'` | 250 passed. |
| Inline `python3.12 -B -` using `unittest` discovery in `$bra` and selecting the complement of `test_commerce*.py` | 890 passed. The complement excluded `AdmissionFsmTests.test_loopback_rejects_fsm_names_and_matches_published_admit`. |
| `python3.12 -B -m unittest discover -s "reference/$suite" -t "reference/$suite"` | `settlement_f01_f03` 225, `credit_advance_f04` 408, `ai_delegation` 182, `token_reward` 397, `provider_facts` 86, `payment_effects` 28, and `economics` 99 passed. |
| `python3.12 -B -m unittest readiness.test_faults` | 98 passed. |
| `python3.12 -B scripts/<check>.py` and the same with `--self-test`, for `check_docs_index`, `check_ci_test_discovery`, `check_read_model_source_map`, `check_openapi_contract`, `check_integration_gate_openapi`, `check_bra_evidence_map`, `check_integration_gate_contract_evidence_map`, and `check_ci_checker_wiring` | All 16 invocations passed. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture check passed. 7 architecture tests passed. |
| From `runtime/`, `cargo fmt --all -- --check` | Passed. |
| From `runtime/`, `cargo test -p kix-kernel --locked --offline`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings`, `cargo tree -p kix-kernel --edges normal --locked --offline`, `cargo test --workspace --locked --offline`, and `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` | All five exited 101 during offline dependency resolution. The local crates.io index lacks `duckdb` required by `kix-analytics-audit`. |
| Inline `python3.12 -B -` using `diff -qr` on the temporary kernel and types copies, `cargo generate-lockfile --offline`, and the same kernel test, Clippy, and tree commands | Both copies and dependency lock entries matched the originals. 139 kernel tests passed, Clippy passed with warnings denied, and the kernel's normal dependency tree contained only `kix-types`. |
| `git diff --check`, `git diff HEAD --exit-code -- .aiops docs/tasks .github/workflows reference/v0.3-rc1 runtime`, `git status --short --untracked-files=all`, and inline `python3.12 -B -` hashing protected files and checking index preservation | Seven task paths, no whitespace errors, and tracked protected bytes matched. The first scan found five test-generated bytecode files in the frozen directory. The final scan passed after the bytecode cleanup. |

## Deviations and remaining gates

- The supervisor's network restriction precluded the startup fetch, the
  live loopback checks, and network-dependent CI setup. Local verification
  covered the relevant socket-free paths. Chain, ZK, provider, real-funds,
  and production execution are outside this evidence.
- Full-workspace Rust test and Clippy results remain unverified. The offline
  fallback verified the kernel and its dependency in a temporary workspace.
- Contract violations and contract-undefined behavior observed in this replay
  were both zero. A2 review is pending. KTX kernel verification and KIX
  protocol verification each await a supervisor-created final HEAD, with
  run IDs, statuses, and conclusions pending. Post-merge verification
  becomes applicable after an authorized merge.
