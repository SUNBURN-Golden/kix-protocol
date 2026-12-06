# Capital sibling draw reads builder validation

Task `plan-capital-sibling-draw-reads` uses the supervisor-supplied node and
design plan from planner run `1796517506` as its task document. The node has no
issue or file under `docs/tasks/`. The task branch is
`agent/kix-plan-capital-sibling-draw-reads`. Its starting HEAD and the local
`refs/remotes/origin/main` both resolve to
`edd0222f80776df8121cf8f86b9cfa38702e0e50`. The supervisor prohibits network
actions, so the base comparison uses the local tracking ref.

The implementation is a worktree patch. The supervisor owns the implementation
commit, final task head, publication, and any GitHub actions. Exact-head KTX
kernel and KIX protocol CI have no run IDs or results for this patch. A2
non-author review and exact-head CI remain outstanding, and there is no merge
commit or post-merge CI.

## Coverage and acceptance

| Requirement | Existing coverage | Gap addressed here |
| --- | --- | --- |
| P1 mutation history and direct credit views | Sufficient in `test_capital_predraw_terminal_vectors.py` through `test_terminal_receipt_replay`, `test_predraw_notes_and_claim_observation` and `test_capacity_and_late_cancel`. | Replay the same setup and steps through one socket-free gate. Match successes, duplicate receipts and refusals against the P1 goldens. |
| Routed F04 results at the two cuts | Partial. The direct P1 snapshots and published transport bindings describe the expected views and query routes. | Capture four local calls per cut. Check the binding tuple, schemas, full replies, refused claim, query digests and watermarks. |
| Zero append, including the refused read | Partial. `integration_gate/test_offline_limits.py` exercises socket-free routed reads. | Check all five canonical states and exported journals before and after each P1 read. The credit watermark moves from 7 to 8 across the single draw. |
| Exposure and reservation projection | Partial. P1 checks direct arithmetic and the shared-exposure observer on C. | Validate the projection against the routed observations. Independently reject exposure on all three frozen siblings and a triple-counted reservation. |
| Capital discovery and semantic hold | Partial. The transport already publishes both bindings and the profile hold. Capital's index already points to the direct P1 history. | Resolve the profile's `HOLD_SEMANTIC`, index two new cases and ten observations, and reject exchanged A/B references even when both outstanding amounts are zero. |

Before `draw-c`, all advance exposure is zero and the claim call returns
HTTP 422 `UNKNOWN_CLAIM`. Afterward, the rejected and cancelled siblings
retain null draw IDs and zero exposure. Only `adv-p1-c` owns `draw-p1-c`
with 100,000 KRW drawn and outstanding. The projection counts one frozen
claim with 100,000 KRW open, 100,000 KRW reserved and zero unreserved.
[Capital companion index](../../docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#sibling-draw-reads)

## Changed paths

- `reference/credit_advance_f04/fixtures/capital_sibling_draw_reads_vectors_v1.json`
- `reference/credit_advance_f04/test_capital_sibling_draw_reads.py`
- `reference/credit_advance_f04/test_capital_companion_evidence_index.py`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`
- `docs/README.md`
- `validation/2026-12-06-plan-capital-sibling-draw-reads/README.md`

## Protected bytes and evidence limits

| Protected path | Base identity |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | Tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` |

The two locked Git blobs matched before and after implementation. All 108
reference files matched the base tree byte for byte after implementation.

The socket-free replay is Class B synthetic evidence. External Capital
acceptance remains `UNVERIFIED`. Product limits and netting remain
`UNDETERMINED` with Astra. Legal responsibility remains `UNDETERMINED`
with User/legal. The task exercised no real funds, provider calls, production
runtime, public endpoints or chain networks. No contract violations or new
contract-undefined behavior surfaced in the two cuts.

## Command evidence

Local runs used Python 3.13.5, Node 24.22.1, npm 11.21.1 and Rust 1.98.1.
The three narrow suites ran before the broader CI equivalents.

| Command | Observed result |
| --- | --- |
| `git status --short --branch`, `git branch --show-current`, `git rev-parse HEAD refs/remotes/origin/main` | Clean starting worktree on the task branch. Local base and starting and ending HEAD resolve to the SHA above. |
| `git hash-object runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Both protected blob IDs matched before and after. |
| `git diff --exit-code HEAD -- reference/v0.3-rc1 .aiops docs/tasks .github/workflows` and a Python blob-by-blob check using `git ls-tree -rz` on the base | No tracked difference in those paths. 108 reference working copies matched the base blobs. |
| `python3 -B -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p test_capital_sibling_draw_reads.py` | 3 passed, also on the initial replay-only run. |
| `python3 -B -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p test_capital_predraw_terminal_vectors.py` | 9 passed. |
| `python3 -B -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p test_capital_companion_evidence_index.py` | 46 passed. Inventory is 46 families, 535 entries, 335 observations and 12 supporting entries. |
| `python3 -B -m unittest integration_gate.test_offline_limits` | 68 passed. |
| `python3 -B -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04` | 408 passed. |
| `node --test --test-name-pattern='published read binding lookup' sdk/conformance/conformance.test.mjs` | 1 passed. |
| `npm --prefix sdk run verify-compat` | Passed for `read-model-reference-1`, SHA-256 `3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8`. The replay independently checks `HOLD_SEMANTIC` on the transport index profile. |
| `python3 -B scripts/check_sdk_client.py`, with and without `--self-test` | Both passed. |
| `npm --prefix sdk run conformance` | 56 passed. |
| `python3 -B scripts/check_openapi_contract.py` and `python3 -B scripts/check_integration_gate_openapi.py`, each with and without `--self-test` | All four passed. |
| `.github/workflows/protocol.yml` → `Stdlib offline document checks` run block, extracted and executed with `python3 -B` | 68/68 executed commands passed, including the docs index, test discovery, read-model source map and credit evidence map plus their self-tests. The live loopback host probe was skipped. |
| `python3 -B scripts/verify_runtime_architecture.py` and `python3 -B scripts/test_runtime_architecture.py` | Architecture check passed. 7 architecture tests passed. |
| `cargo fmt --all -- --check` from `runtime/` | Passed. |
| `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, and `cargo tree --offline --locked -p kix-kernel --edges normal` from `runtime/` | Each exited 101 during workspace resolution. The local crates.io index lacks `duckdb` for `kix-analytics-audit`. |
| `cargo generate-lockfile --offline` in an isolated workspace containing byte copies of `kix-kernel` and `kix-types` | Passed. Both package records matched the corresponding entries in `runtime/Cargo.lock`. |
| Same kernel `cargo test`, `cargo clippy`, and `cargo tree` invocations in that isolated workspace | 139 tests passed, Clippy passed, and the normal dependency tree reported only `kix-types` below `kix-kernel`. |
| `git diff --check` | Passed. |

## Deviations and outstanding checks

- The supervisor's network restriction takes precedence over the startup
  fetch and the live loopback host probe. The offline loopback self-test is
  the local substitute for that probe. The live HTTP/readiness step and
  unrelated Move, chain, storage and ZK jobs were outside the local checks.
- The kernel dependency cache blocked the three original workspace commands.
  The isolated workspace reused the repository's kernel and type sources and
  checked their lock records. Full Rust workspace tests and Clippy were
  outside this reference-only patch.
- External Capital acceptance, A2 non-author review, and exact-head KTX and
  KIX CI remain outstanding.
