# Builder validation for plan-commerce-closed-resale-ticket

The supervisor-supplied planner node and design plan are the task inputs. The
node has no GitHub issue or repository task document. Cached `origin/main` and
`agent/kix-plan-commerce-closed-resale-ticket` HEAD both resolve to
`255d6fd1be13d9f3ed3f0c36944ef615deb94141`, the design base. The implementation
is in the worktree. The implementation and final task commit SHAs, A2
non-author review, and exact-head KTX kernel and KIX protocol CI are pending
supervisor delivery. A merge SHA and post-merge CI become applicable after an
authorized merge.

## Exact-head evidence

| Workflow | Run ID | Status | Conclusion |
|---|---|---|---|
| KTX kernel verification | Pending supervisor delivery | Pending | Pending |
| KIX protocol verification | Pending supervisor delivery | Pending | Pending |

## Coverage

| Requirement | Existing coverage | Added evidence |
|---|---|---|
| Closure retains transfer identity and the buyer's version-2 right | Partial. `ResaleFsmTests.test_transfer_is_idempotent_and_does_not_reissue_a_credential` covers direct closure. `CommerceGateDispatchTests.test_resale_entry_evidence` covers the buyer's version-2 presentation before closure. | `CommerceGateDispatchTests.test_closed_resale_ticket` checks both listing and right responses on published routes. The listing changes from `TRANSFERRED` to terminal `CLOSED` with `transfer-1`; both right reads match the original transfer receipt. |
| Venue credential stays stale for the buyer | Partial. `CommerceGateDispatchTests.test_resale_entry_evidence` covers the version-1 credential and `STALE_VERSION` before closure. | Both venue responses match the original adoption and show `fresh=false`, `STALE_VERSION` for the buyer's version-2 presentation. |
| Closure appends one resale entry and zero admission entries | Uncovered for this routed sequence. | The close appends a single `close` entry for `list-1` with key `close-list-1`. Admission, reservation, settlement, and credit append zero. All six reads preserve the state and accepted journals of all five machines. |
| Separate write receipts and correct transport bindings | Partial. `CommerceTemporalVectorTests.test_complete_output_bytes_and_references` pins the original history and `CommerceCompanionEvidenceIndexTests.test_complete_index` covers the existing index. | The socket-free test compares all 13 source receipts and six complete response envelopes. `test_complete_index` validates rows 58 and 59, the response pointers, separate source receipts, and each manifest/profile binding and grant. |
| False credential reissue control | Uncovered for closure. | `CommerceCompanionEvidenceIndexTests.test_closed_resale_ticket_rejects_credential_reissue` changes the post-close credential to buyer version 2, marks the presentation fresh, and recomputes both fixture pins. The validator rejects the credential result and accepts the genuine index. |

## Source identities and preservation

| Artifact | SHA-256 | Git blob |
|---|---|---|
| Temporal inputs | `e4908638e90776c4dec9e95ed934faf74b6a81d354e54ce49bfc60706d0114e2` | `2d97cc52314624e903e06d26b5c5b56d746221a5` |
| Temporal receipts | `95151db08cf216973c879c4603bb300d9207119570c41aa62e325d12472c004d` | `7e8a2e075e08503346b237c04e28463036f38f2e` |
| Read binding by transport | `53a1a038087148ce72700251c0d56685b03d97dd2b1b36e3e0ded8dcccb88280` | `335ff159a2b9f23b9c63536075e10767180e887e` |
| Closed resale ticket fixture | `540af82789f8f2e5a4da963714e152f0e999c9b5266e1aec276cd50b5ab08290` | `d1a4e8e6400c71f149398a3ff14e2cddcb2eb744` |

| Protected path | Identity before and after |
|---|---|
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | Git tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`, 108 byte-verified files |

The original source case still includes the two `STALE_VERSION` authorization
refusals at steps 13 and 14. The index append preserves the existing 58 read
pairs and all 19 write packs covering 438 steps byte for byte.

## Changed paths

- `docs/README.md`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md`
- `integration_gate/test_offline_limits.py`
- `reference/booking_resale_admission/fixtures/commerce_closed_resale_ticket_v1.json`
- `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`
- `validation/2026-12-05-plan-commerce-closed-resale-ticket/README.md`

## Commands and results

Python 3.12.15, Node 24.22.1, Cargo 1.98.1 and Rust 1.98.1 ran locally.
`$bra` is `reference/booking_resale_admission`. `$scratch` is
`/tmp/kix-closed-resale-rust.m1fI5c`. Cargo commands ran from `runtime/`
or the temporary copy's `runtime/` as indicated.

| Command | Observed result |
|---|---|
| `git status --short --branch` and `git rev-parse HEAD origin/main` | Clean starting worktree. Both refs matched the design base at startup and final verification. |
| `PYTHONPATH=. python3.12 -B /tmp/kix_closed_resale_capture.py` | Matched 13 source receipts and captured one close receipt and six HTTP 200 responses. Appended two index rows. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_closed_resale_ticket` | 1 passed. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p test_commerce_companion_evidence_index.py -k closed_resale_ticket` | 1 passed, including the rejection after repinning the detached fixture. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B -m unittest integration_gate.test_offline_limits` | 62 passed. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p test_commerce_companion_evidence_index.py` | 42 passed, including full index validation. |
| `PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1 python3.12 -B /tmp/kix_closed_resale_reference_checks.py` | Discovered 1,136 tests. All 1,093 remaining tests passed after deselecting the 42 separately run index tests and one loopback listener test. The discovery runner rejects socket bind, connect, and name lookup. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B -m unittest readiness.test_faults` | 98 passed. |
| `python3.12 -B` with each of `scripts/check_docs_index.py`, `scripts/check_ci_test_discovery.py`, `scripts/check_openapi_contract.py`, `scripts/check_integration_gate_openapi.py`, `scripts/check_status_register.py`, `scripts/check_producer_qualification_tuple.py`, `scripts/check_read_model_source_map.py`, `scripts/check_bra_evidence_map.py`, `scripts/check_integration_gate_contract_evidence_map.py`, `validation/2026-11-10-plan-commerce-consumer-binding-index/check_consumer_binding_index.py`, and `scripts/check_sdk_client.py`, each also with `--self-test` | All 22 invocations passed. |
| `npm --prefix sdk run conformance` and `npm --prefix sdk run verify-compat` with `npm_config_offline=true` | 53 conformance tests passed. Compatibility verified `read-model-reference-1`. |
| `python3.12 -B scripts/verify_commerce.py --report /tmp/kix_closed_resale_commerce.json` and `python3.12 -B scripts/verify_canonical.py --report /tmp/kix_closed_resale_canonical.json` | Both reported PASS. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture gate passed and all 7 tests passed. |
| `python3.12 -B scripts/check_cargo_offline_cache.py --require` | Exit 1. The cache provided 16 of 378 locked registry archives. |
| `cargo fmt --all -- --check` | Passed in the original workspace. |
| `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, `cargo tree --offline --locked -p kix-kernel --edges normal`, `cargo test --offline --locked --workspace`, and `cargo clippy --offline --locked --workspace --all-targets -- -D warnings` | All five original-workspace invocations exited 101 during offline dependency resolution. The missing index entry was `duckdb`, required by `kix-analytics-audit`. |
| `diff -qr` on each copied crate, then `cargo generate-lockfile --offline` from `$scratch/runtime` | All six crate copies matched and lockfile generation passed. |
| The same five Cargo test, Clippy, and dependency commands from `$scratch/runtime` | All passed. The kernel passed 139 tests across 9 targets and has one normal dependency, `kix-types`. The temporary workspace passed 332 tests across 43 targets. Both Clippy runs passed with warnings denied. |
| `sha256sum` and `git hash-object` on the four source artifacts above, `git hash-object` on both locked files, and `git rev-parse HEAD:reference/v0.3-rc1` | All matched the identities above. |
| `python3.12 -B /tmp/kix_closed_resale_verify_paths.py` | Verified both locked blobs, all 108 frozen file bytes, three pinned inputs, 19 unchanged write packs, 58 unchanged prior rows, and both new fixture pins. |
| `git diff --check`, `git diff --exit-code HEAD -- .aiops docs/tasks .github/workflows reference/v0.3-rc1 runtime`, and `git status --short --untracked-files=all` | Whitespace and protected-path checks passed. Seven task paths appear in the worktree. |

## Deviations

- The supervisor's network restriction takes precedence over a startup fetch.
  Cached `origin/main` matches the stated base. Remote freshness is unverified.
- The reference suite ran in two parts. The network restriction excluded
  `AdmissionFsmTests.test_loopback_rejects_fsm_names_and_matches_published_admit`
  and the separate `integration_gate.test_http_gate` module. The socket-free
  gate suite and readiness fault suite passed.
- The closest offline Rust equivalent used a temporary six-crate workspace
  without `kix-analytics-audit` and `kix-bcs1`. The original workspace passed
  formatting, and its exact dependency-resolved test and Clippy runs remain
  unverified. Hosted KTX and KIX exact-head runs and A2 non-author review
  remain delivery gates.

## Scope

The fixture covers source-informed, in-memory behavior. No contract violation
or contract-undefined characterization was found in the tested sequence.
Provider verification, live funds, production authentication and venue
operation, durable storage, and chain execution are outside this evidence.
External Commerce acceptance is `UNVERIFIED`. Production visibility,
privacy, provider facts, legal and accounting effects, and economic finality
remain `UNDETERMINED`.

[Checkpoint responses, bindings and receipts](../../docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#buyer-ticket-and-venue-credential-after-resale-closure)
