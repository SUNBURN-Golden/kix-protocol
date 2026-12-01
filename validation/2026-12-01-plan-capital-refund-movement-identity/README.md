# Capital refund movement identity

Task `plan-capital-refund-movement-identity` uses the node specification and
design plan supplied in the builder request as its task document. The node is
from planner run `1796122755` and depends on
`plan-capital-split-refund-movements`.

The starting branch was `agent/kix-plan-capital-refund-movement-identity`.
The starting HEAD, observed cached `origin/main` and planner base all equal
`e79c8242b249a6330c628709db03c26bb6df8c2d`. The supervisor required offline
work, so remote freshness is unverified.

## Coverage and evidence

| Requirement | Existing coverage | Added evidence |
| --- | --- | --- |
| Full mock acceptance and frozen F04 draws | Sufficient. `CapitalSplitRefundMovementsTests.test_split_refund_movements` covers the draw, intent and acceptance checkpoints. | Each history reproduces those three pinned checkpoints byte for byte. The first five checkpoints also match across the two new histories. |
| Count cash by movement identity | Sufficient at the effect layer. `SessionExecutionTests.test_status_before_funds_and_duplicate_observations` covers reminting the source for one movement. Partial at the composed layer, where the split replay uses 4,000 and 6,000 KRW. | A fresh source reports an equal 5,000 KRW amount in both histories. Reusing the movement yields `duplicate=true`, 5,000 KRW in funds and applied amounts, and `OUTCOME_UNKNOWN`. Changing the movement yields 10,000 KRW in both amounts and `DONE`. |
| Retain F03 acceptance and frozen F04 credit after either outcome | Partial. The split replay checks the frozen claim and exposure through two distinct movements. | At each cut the two histories preserve the frozen claim, advance views, journal and shared exposure. After acceptance, F03 keeps 10,000 KRW accepted and `external_return_closed=false`. The advances retain 6,000 and 4,000 KRW outstanding on one claim with zero repaid. |
| Detect double-counted duplicate funds | Uncovered for this composition. | The control retains the duplicate receipt and forces `DONE` with 10,000 KRW in funds and applied amounts. The reused checkpoint assertion rejects it. |
| Discover results by source and movement ID | Uncovered for this family. The companion index already validates ordered checkpoints. | The index adds two case entries and twelve checkpoint pointers, including four with source and movement IDs. Controls reject crossed final result references and a mislabeled movement ID. |

[Vector pack](../../reference/credit_advance_f04/fixtures/capital_refund_movement_identity_vectors_v1.json) · [Field guide](../../docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-refund-movement-identity) · [Companion index](../../docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#refund-movement-identity)

## Changed paths

- `docs/README.md`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`
- `reference/credit_advance_f04/fixtures/capital_refund_movement_identity_vectors_v1.json`
- `reference/credit_advance_f04/test_capital_companion_evidence_index.py`
- `reference/credit_advance_f04/test_capital_refund_movement_identity.py`
- `validation/2026-12-01-plan-capital-refund-movement-identity/README.md`

## Commands and results

Python checks used Python 3.12.15 with `PYTHONPATH=.` and
`PYTHONDONTWRITEBYTECODE=1` from the repository root. `f04` is
`reference/credit_advance_f04`. Cargo and rustc were 1.98.1.

| Command | Actual result |
| --- | --- |
| `git status --short --branch`, `git rev-parse HEAD refs/remotes/origin/main` and `git branch --show-current` | Clean start. Both SHAs matched the planner base on the expected branch. |
| `sha256sum reference/credit_advance_f04/fixtures/capital_split_refund_movements_vectors_v1.json` | Matched the predecessor pin `5fcc038e3723778d1f043474d695c405a918a331c419790d7027df66cfd540bd`. |
| Inline `PYTHONPATH=.:reference/credit_advance_f04 PYTHONDONTWRITEBYTECODE=1 python3.12 -` running `_replay` and `_assert_checkpoint_semantics`, then writing the vector with `canonical` and appending the family with `_pin` and `_expected_associations` | Both final effects matched the literal assertions. The original index round-tripped byte for byte before append. The new vector has SHA-256 `41eb8250950bd3dd93f198db6ca60653feff6da46777c5358a46c02fcb188144` and Git blob `12872cfc955251522fb41e0ec7d530ddb505007f`. |
| `python3.12 -m unittest discover -s "$f04" -t "$f04" -p "test_capital_${name}.py"` for `refund_movement_identity`, `split_refund_movements` and `companion_evidence_index` | 2, 2 and 33 passed, respectively. The index contains 33 families, 509 entries, 175 observations and 12 supporting entries. |
| `python3.12 -m unittest reference.payment_effects.test_payment_effect_session.SessionExecutionTests.test_status_before_funds_and_duplicate_observations` | 1 passed. |
| `python3.12 -m unittest discover -s "reference/$suite" -t "reference/$suite"` for all eight protocol workflow suites | 2,508 passed. Settlement 225, booking/resale/admission 1,121, F04 370, AI delegation 182, token reward 397, provider facts 86, payment effects 28 and Economics 99. |
| Inline `python3.12 -u -` executing the `Stdlib offline document checks` run block in `.github/workflows/protocol.yml` | 68 commands exited 0, including the docs index, test discovery, credit evidence and settlement evidence checkers and their self-tests. The standalone loopback host probe was skipped. Its self-test passed. |
| `python3.12 scripts/check_openapi_contract.py`, `python3.12 scripts/check_integration_gate_openapi.py` and `python3.12 scripts/check_sdk_client.py`, each plain and with `--self-test` | All six exited 0. |
| `python3.12 -m unittest integration_gate.test_offline_limits` | 36 passed. |
| `python3.12 scripts/verify_runtime_architecture.py` and `python3.12 scripts/test_runtime_architecture.py` | Architecture gate and all seven regressions passed. |
| `python3.12 scripts/check_cargo_offline_cache.py --require` | Exit 1. The cache contains 16 of 378 locked registry archives. |
| `cargo fmt --all -- --check` in `runtime/` | Exit 0. |
| `cargo test -p kix-kernel --locked --offline`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings`, `cargo tree -p kix-kernel --edges normal --locked --offline`, `cargo test --workspace --locked --offline` and `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` in `runtime/` | All five exited 101 before compilation. Offline workspace resolution could not find `duckdb` for `kix-analytics-audit`. |
| Inline `python3.12 -u -` with `diff -qr`, `cargo generate-lockfile --offline` and comparison against the original `Cargo.lock` | All six copied crate trees and six lock entries matched the originals. |
| The same five Cargo commands in the temporary workspace, with `--quiet` on the test commands | 139 kernel tests and 332 workspace tests passed. Both Clippy checks passed. `cargo tree` showed `kix-types` as the sole normal kernel dependency. The temporary workspace was removed. |
| `sha256sum Cargo.lock crates/kix-kernel/src/lib.rs crates/kix-kernel/tests/transitions.rs` in `runtime/` | Exit 0. Recorded the source digests used by the KTX workflow. |
| `git hash-object` and `git rev-parse HEAD:<path>` for the locked files and `find reference/v0.3-rc1 -type f -print0` sorted and hashed with `sha256sum` | Both kernel blobs matched the pins at the start and matched the pins and HEAD after verification. The sorted 108-file manifest matched the starting digest. |
| `git diff --check`, protected-path `git diff --exit-code HEAD`, `git status --short --untracked-files=all`, and inline `python3.12 -B -` comparing the inventory and original index bytes | Five modified files and three new files match this record and pass whitespace checks. Removing the appended family reproduces the original index bytes. The protected paths match HEAD. |
| Final `python3.12 scripts/check_docs_index.py` | Exit 0 after the validation record was complete. |

## Protected bytes

| Path | Verified identity |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/**` | Sorted SHA-256 manifest `45ec1688d8af35fe409e17a59980d80754704731b67420fb7c1bdbed9618193b` |

## Deviations and remaining gates

The supervisor's offline rule superseded `git fetch origin main`. The Rust
fallback used byte-verified copies of `kix-types`, `kix-feature-semantics`,
`kix-feature-ir`, `kix-kernel`, `kix-kernel-v5` and `kix-delegated-exec`.
Full-workspace Rust verification, hosted bootstrap, standalone loopback,
local-chain, Move and ZK verification did not run to completion in this
session. The eight reference suites ran as listed in the protocol workflow,
including the booking suite's synthetic local HTTP coverage.

Implementation and final task commit SHAs are pending supervisor publication.
Hosted exact-head KTX kernel and KIX protocol run IDs, statuses and conclusions
and A2 non-author review are pending. Merge SHA and post-merge CI do not apply
to this worktree delivery.

The builder found zero explicit contract violations and zero new
contract-undefined characterizations. This source-informed Class B evidence
covers local synthetic effects. Live
money and provider operations, durability, distributed fencing, chain
finality, legal compliance and production readiness are outside the evidence
scope. External `kix-capital` acceptance remains `UNVERIFIED`. The shared
exposure mapping and refund component remain `NOT_BOUND` and `repair=NONE`.
Product limits and repayment policy remain `UNDETERMINED` with Astra. Legal
responsibility remains `UNDETERMINED` with User/legal.
