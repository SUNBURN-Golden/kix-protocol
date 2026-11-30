# Capital refund effect checkpoints

Task `plan-capital-refund-effect-checkpoints` uses the node envelope and
read-only design plan supplied in the builder request. The node has no task
issue or `docs/tasks/` file. The request cites planner run `1795991176` and
the dependencies `plan-economics-credit-consumer-vectors` and
`plan-capital-payout-exposure`.

The starting branch was `agent/kix-plan-capital-refund-effect-checkpoints`.
The worktree HEAD and cached `origin/main` both resolved to
`a26347d47caae44e1c39e0fb5eb6a7a871e2d76d`. The planner baseline
`233d8f9b84fccb551dc4b1006bf89cd298fa6983` is two commits behind.
The Economics and F04 directories and Capital JSON index have identical
bytes across that delta. The supervisor's offline instruction supersedes
the startup fetch, so remote freshness is unverified.

## Existing coverage and new evidence

| Requirement | Prior coverage | Evidence added |
| --- | --- | --- |
| Draw the two advances and send a full cash refund intent | Sufficient. `reference/economics/test_refunds.py::RefundTest.test_full_refund_reclassifies_and_reverses` and `reference/credit_advance_f04/test_economics_credit_consumer_vectors.py::EconomicsCreditConsumerTests.test_public_snapshot_bytes_and_pins`. | The composed replay matches the pinned draw receipts, post-draw snapshots and full refund receipt and settlement. |
| Observe F03 acceptance and cash effect completion in either order | Partial. `RefundTest.test_refund_acceptance_observed` checks mock F03 acceptance, `reference/payment_effects/test_payment_effect_session.py::SessionExecutionTests.test_status_before_funds_and_duplicate_observations` checks the cash effect, and `reference/credit_advance_f04/test_capital_payout_exposure.py::CapitalPayoutExposureTests.test_payout_exposure` applies cash observations to a payout. | Both full-refund intermediate states and final agreement are checked against literal amounts. A detached control exchanges both checkpoint payloads with their labels preserved. |
| Hold the frozen F04 claim and exposure through every observation | Partial. `EconomicsCreditConsumerTests.test_frozen_credit_bytes_survive_all_economics_actions` covers F03 acceptance, and `CapitalPayoutExposureTests.test_payout_completion_booked_as_repayment_fails` covers a payout. | Each checkpoint compares the claim, advance views, journal, digest and exposure with the post-draw state. A detached 6,000 KRW mock repayment appends a ninth entry and reduces outstanding exposure to 4,000 KRW. The frozen-credit check rejects it. |
| Discover pinned case and checkpoint associations | Uncovered for this pair of histories. The payout pack already exercises ordered associations. | The index resolves two cases and ten new checkpoint pointers. Controls exchange resolvable pointers and reorder checkpoints in a rehashed pack. |

The `acceptance_first` checkpoint has zero F03 refund outstanding while
the cash effect is `OUTCOME_UNKNOWN` with zero applied. The `effect_first`
checkpoint has 10,000 KRW applied to the effect at `DONE` while 10,000 KRW
of F03 mock refund remains outstanding. At the end of both histories F03
has accepted 10,000 KRW, with zero refund outstanding and 10,000 KRW of PG
adjustment outstanding. Both effects have 10,000 KRW confirmed, observed
and applied. Confirmed settlement cash stays 10,000 KRW and
`external_return_closed=false`. The draw balances remain 6,000 and
4,000 KRW outstanding, with zero repaid and zero residual capacity.
[Field guide](../../docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-refund-effect-checkpoints)

## Changed paths

- `docs/README.md`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`
- `reference/credit_advance_f04/fixtures/capital_refund_effect_checkpoints_vectors_v1.json`
- `reference/credit_advance_f04/test_capital_companion_evidence_index.py`
- `reference/credit_advance_f04/test_capital_refund_effect_checkpoints.py`
- `validation/2026-11-30-plan-capital-refund-effect-checkpoints/README.md`

## Commands and results

Python checks ran from the repository root with Python 3.12.15,
`PYTHONPATH=.` and `PYTHONDONTWRITEBYTECODE=1`. Cargo and rustc were 1.98.1.
In the table, `f04=reference/credit_advance_f04` and `econ=reference/economics`.

| Command | Actual result |
| --- | --- |
| `git status --short --branch`, `git rev-parse HEAD refs/remotes/origin/main`, `git rev-list --left-right --count 233d8f9b84fccb551dc4b1006bf89cd298fa6983...HEAD` and `git diff --exit-code` across the two baselines for the Economics/F04 directories and Capital JSON index | Initial worktree clean. Local refs matched. Planner delta 0/2. The three compared paths matched across that delta. |
| Inline `python3.12 -` calling the replay, semantic checks and pinned source comparison, then writing canonical JSON | First attempt exposed an incorrect effect-ID lookup. The corrected assertion uses the public view's `request.effectId`. Rerun passed and wrote both cases. |
| Inline `python3.12 -` appending the new family using the index verifier's association and pin helpers | Wrote two case associations and ten ordered checkpoint pointers. |
| `python3.12 -m unittest discover -s "$f04" -t "$f04" -p test_capital_refund_effect_checkpoints.py` | 3 passed, including the two detached semantic controls. |
| `python3.12 -m unittest discover -s "$econ" -t "$econ" -p test_refunds.py` | 10 passed. |
| `python3.12 -m unittest discover -s "$f04" -t "$f04" -p test_capital_companion_evidence_index.py` | 27 passed. The index resolves 27 packs, 492 entries, 156 supplemental observations and 12 supporting entries. |
| `python3.12 -m unittest discover -s "reference/$suite" -t "reference/$suite" --quiet` for the eight protocol workflow suites | All 2,486 passed. Settlement 225, booking/resale/admission 1,115, F04 354, AI delegation 182, token reward 397, provider facts 86, payment effects 28 and Economics 99. |
| Repeat the focused replay and `python3.12 -m unittest discover -s "$f04" -t "$f04" --quiet` after the portable path adjustment | All 3 focused tests and all 354 F04 tests passed again. The canonical fixture bytes matched. |
| Inline `python3.12 -` reading the **Stdlib offline document checks** block in `.github/workflows/protocol.yml` and invoking each checker with Python 3.12, with the standalone loopback host probe skipped | 68 passed. This includes `check_docs_index.py`, `check_ci_test_discovery.py`, `check_settlement_evidence_map.py` and `check_credit_evidence_map.py` plain and with `--self-test`. |
| `python3.12 scripts/check_openapi_contract.py` and `python3.12 scripts/check_integration_gate_openapi.py`, each plain and with `--self-test` | All four passed. |
| `python3.12 -m unittest integration_gate.test_offline_limits` | 25 passed. |
| `python3.12 scripts/verify_runtime_architecture.py` and `python3.12 scripts/test_runtime_architecture.py` | Architecture gate and all 7 tests passed. |
| `python3.12 scripts/check_cargo_offline_cache.py --require` | Exit 1. The offline cache has 16 of 378 registry archives. |
| `cargo fmt --all -- --check` from `runtime/` | Passed. |
| `cargo test -p kix-kernel --locked --offline`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings`, `cargo tree -p kix-kernel --edges normal --locked --offline`, `cargo test --workspace --locked --offline` and `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` from `runtime/` | Each exited 101 before compilation. Offline workspace resolution lacks `duckdb` for `kix-analytics-audit`. |
| Inline `python3.12 -` with `TemporaryDirectory`, six local-only workspace members, original lockfile entries and `diff -qr` on each copied crate | All crate trees matched byte for byte. The temporary workspace was cleaned up after verification. |
| `cargo test -p kix-kernel --locked --offline --quiet`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings` and `cargo tree -p kix-kernel --edges normal --locked --offline` in the temporary workspace | 139 kernel tests passed. Clippy passed. The kernel's only normal dependency was `kix-types`. |
| `cargo test --workspace --locked --offline --quiet` and `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` in the temporary workspace | 332 tests passed, including the kernel. Clippy passed across the six copied crates. |
| `sha256sum runtime/Cargo.lock runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/transitions.rs` | Captured the three KTX source digests. |
| `git hash-object` and `git rev-parse HEAD:<path>` for the two locked kernel files, and `find reference/v0.3-rc1 -type f -print0 \| sort -z \| xargs -0 sha256sum \| sha256sum` | Both locked blob IDs and the 108-file manifest matched before and after work. |
| `sha256sum` on the three source artifacts and new vector, and `git hash-object` on the new vector | All SHA-256 pins and the vector's Git blob matched. |
| Inline `python3.12 -B -` comparing the JSON index with `git show HEAD:docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json` | The previous index serialized to its original bytes after removing the appended family. |
| Final plain reruns of `check_docs_index.py`, `check_ci_test_discovery.py`, `check_settlement_evidence_map.py` and `check_credit_evidence_map.py` | All passed. |
| `git diff --check`, `git diff --exit-code HEAD` on the protected paths, `git status --short --untracked-files=all` and inline `python3.12 -B -` comparing tracked and untracked paths with the changed-path list | Verified eight changed paths and clean whitespace. The protected paths matched HEAD. |

## Protected bytes

| Path | Identity |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/**` | Sorted SHA-256 manifest for 108 files `45ec1688d8af35fe409e17a59980d80754704731b67420fb7c1bdbed9618193b` |

## Deviations and remaining gates

The replay follows the supplied design. It serializes source paths with
forward slashes for portability and reads the effect ID at
`effect.request.effectId` in the public view.

The full Cargo workspace was unavailable offline. The temporary workspace
covered `kix-types`, `kix-feature-semantics`, `kix-feature-ir`, `kix-kernel`,
`kix-kernel-v5` and `kix-delegated-exec` using their original source bytes.
The document checks skip the standalone loopback host probe and run its
simulated self-test. The booking/resale/admission discovery includes its
existing synthetic loopback test.

The builder found zero explicit contract violations and zero new
contract-undefined characterizations. The evidence covers local, in-memory
synthetic transitions at Class B. Live provider calls, funds execution,
durability, distributed fencing, chain finality, legal compliance and
production readiness are outside the verification scope. External Capital
acceptance is `UNVERIFIED`. The mapping and refund component are
`NOT_BOUND`, with `repair=NONE`. Product limits and repayment policy
remain `UNDETERMINED` with Astra and legal responsibility remains
`UNDETERMINED` with the User and legal counsel.

The supervisor owns the implementation and final task commits. Both
commit SHAs and all hosted exact-head KTX/KIX run IDs, statuses and
conclusions are pending. A2 non-author review is a separate delivery gate.
Merge SHA and post-merge CI are inapplicable to this worktree delivery.
