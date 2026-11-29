# Capital refund and credit read checkpoints builder validation

| Task input | Baseline and delivery |
| --- | --- |
| `plan-capital-refund-credit-read-checkpoints` | Supplied node specification and design from planner run `1795850668`. The node has no repository task document or issue. |
| Cached `origin/main` and starting branch HEAD | Both `0dbd8d84359d47b6cde2c0cde070cee74e964fd8` on `agent/kix-plan-capital-refund-credit-read-checkpoints`. The supervisor prohibited fetching, so remote freshness is unverified. |
| Implementation and final head | Worktree delivery for the supervisor. Commit SHAs are pending. |
| A2 review | Pending non-author review of the supervisor's delivery commit. |
| KTX kernel verification | Exact-head run ID, status and conclusion pending supervisor delivery. |
| KIX protocol verification | Exact-head run ID, status and conclusion pending supervisor delivery. |
| Merge and post-merge CI | Pending supervisor delivery and user authorization. |

## Changed paths

- `docs/README.md`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`
- `reference/credit_advance_f04/fixtures/capital_refund_credit_read_checkpoints_vectors_v1.json`
- `reference/credit_advance_f04/test_capital_companion_evidence_index.py`
- `reference/credit_advance_f04/test_capital_refund_credit_read_checkpoints.py`
- `validation/2026-11-28-plan-capital-refund-credit-read-checkpoints/README.md`

## Coverage before implementation

Capital test names below are in `reference/credit_advance_f04/`. The generic
host coverage is in `integration_gate/test_http_gate.py`.

| Predicate | Existing coverage | New evidence |
| --- | --- | --- |
| Refund and repayment arithmetic and frozen claim on fresh forks | Sufficient on the write side in `CapitalRefundVersusRepaymentTests.test_refund_versus_repayment`. | The read replay verifies the original branch receipts and both snapshots, then checks the amounts and frozen face through the read results. |
| Complete local-call envelopes and non-mutation | Partial. `ReadQueryHostTests.test_each_query_matches_the_live_view_and_does_not_mutate` covers generic requests and live views. | `CapitalRefundCreditReadCheckpointTests.test_complete_read_envelopes` checks nine pinned goldens against live reads and the source views. It validates each request against the catalogue and compares canonical state and exported journals around every read. |
| Per-machine positions and swapped branch responses | No coverage for these branches at the published read boundary. | The live replay checks owning-machine accepted counts. Detached response swaps exercise all three queries. The unchanged frozen claim requires the credit position to distinguish its branches. |
| Index navigation and read-model qualification | Partial. The index checks existing pack membership and references. The transport map records the profile with no grants and semantic HOLD. | The index verifies the new fixture pins, replay symbol, guide heading, ordered checkpoint, request and response references, and six response fields. Detached controls exercise crossed pointers and a missing response field. The replay checks the published binding for each query. |

## Observed reads

| Checkpoint | Refund outstanding (fixture KRW) | Credit outstanding (fixture KRW) | Settlement entries | Credit entries |
| --- | ---: | ---: | ---: | ---: |
| Common | 4,000 | 10,000 | 5 | 4 |
| Mock acceptance of 1,500 | 2,500 | 10,000 | 6 | 4 |
| Repayment note of 1,500 | 4,000 | 8,500 | 5 | 5 |

These counts are machine-local. Both forks preserve the frozen credit claim
and original offer face. The examples retain `read-model-reference-1`,
`grants: "none"` and `HOLD_SEMANTIC`. External `kix-capital` acceptance is
`UNVERIFIED`. Product limits are `UNDETERMINED` with Astra, and legal
responsibility is `UNDETERMINED` with the User and legal counsel.

## Local commands and results

Commands ran from the repository root. The Python suites and document checks
used 3.12.15, and the runtime architecture checks used the host's Python
3.13.5. Bytecode writes were disabled. SDK verification used Node 24.22.1
and Rust used the pinned 1.98.1 toolchain.

| Command | Actual result |
| --- | --- |
| `python3.12 -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p test_capital_refund_credit_read_checkpoints.py` | PASS, 2 tests, including the three response-swap controls. |
| `python3.12 -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p test_capital_refund_versus_repayment.py` | PASS, 1 test. |
| `python3.12 -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p test_capital_companion_evidence_index.py` | PASS, 24 tests. The index resolves 24 families, 493 entries, 132 supplemental observations and 12 supporting entries. |
| `python3.12 -m unittest integration_gate.test_http_gate.ReadQueryHostTests` | PASS, 1 in-process test. |
| `python3.12 -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04` | PASS, 345 tests. |
| `python3.12 -m unittest discover -s reference/settlement_f01_f03 -t reference/settlement_f01_f03` | PASS, 225 tests. |
| `python3.12 -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission` | PASS, 1,112 tests, including existing loopback tests. |
| `python3.12 -m unittest discover -s reference/ai_delegation -t reference/ai_delegation` | PASS, 182 tests. |
| `python3.12 -m unittest discover -s reference/token_reward -t reference/token_reward` | PASS, 397 tests. |
| `python3.12 -m unittest discover -s reference/provider_facts -t reference/provider_facts` | PASS, 86 tests. |
| `python3.12 -m unittest discover -s reference/payment_effects -t reference/payment_effects` | PASS, 28 tests. |
| `python3.12 -m unittest discover -s reference/economics -t reference/economics` | PASS, 99 tests. |
| `python3.12 -m unittest integration_gate.test_offline_limits` | PASS, 19 tests. |
| `python3.12 scripts/check_docs_index.py` and `--self-test` | PASS, 491 scanned documents and 7 negative controls. |
| `python3.12 scripts/check_ci_test_discovery.py` and `--self-test` | PASS, 39 F04 test files discovered and 18 negative controls. |
| `python3.12 scripts/check_read_model_source_map.py` and `--self-test` | PASS, 13 query rows and 133 anchors. |
| `python3.12 scripts/check_openapi_contract.py` and `--self-test` | PASS, 94 commands and matching contract pin. |
| `python3.12 scripts/check_integration_gate_openapi.py` and `--self-test` | PASS, 94 commands and matching gate pin. |
| `python3.12 scripts/check_sdk_client.py` and `--self-test` | PASS, 94 commands and matching SDK source pin. |
| `npm --prefix sdk run verify-compat` | PASS, profile `read-model-reference-1` verified. |
| `npm --prefix sdk run conformance` | PASS, 33 tests. |
| `python3 scripts/verify_runtime_architecture.py` | PASS, declaration and dependency gate. |
| `python3 scripts/test_runtime_architecture.py` | PASS, 7 tests. |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | PASS. |
| `cargo test --manifest-path runtime/Cargo.toml -p kix-kernel --locked --offline` | Exit 101 before compilation. The workspace resolver could not find offline `duckdb` for `kix-analytics-audit`. |
| `cargo clippy --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --locked --offline -- -D warnings` | Exit 101 for the same offline workspace dependency. |
| `cargo tree --manifest-path runtime/Cargo.toml -p kix-kernel --edges normal --locked --offline` | Exit 101 for the same offline workspace dependency. |
| `python3.12 scripts/check_cargo_offline_cache.py --require` | Found 16 of 378 registry archives in the default cache. |
| `cargo generate-lockfile --manifest-path "$manifest" --offline`, `diff -qr` for both copied crates, and a Python 3.12 TOML comparison | PASS. In the isolated workspace below, both source trees and both lock entries matched the repository. |
| `cargo test --manifest-path "$manifest" --workspace --locked --offline` | PASS for both crates in the isolated workspace. |
| `cargo clippy --manifest-path "$manifest" --workspace --all-targets --locked --offline -- -D warnings` | PASS for both crates in the isolated workspace. |
| `cargo tree --manifest-path "$manifest" -p kix-kernel --edges normal --locked --offline` | PASS, with only the local `kix-types` dependency. |
| `git rev-parse HEAD origin/main` before and after | Both local refs resolved to the task base shown above. |
| `git diff --check`, `git diff --no-index --check /dev/null <new-file>` for each new file, and `git diff --exit-code HEAD --` restricted to protected sources, task documents, and CI | No whitespace findings or protected-path differences. |
| `git hash-object` on both locked files before and after | PASS. Kernel `69564b166f0c27f9af5d8422f0a466b18d74c20f`. Quarantine test `b607996c83a119c349f1cc90469ac1ba82764e20`. |
| `find reference/v0.3-rc1 -type f -print0 \| sort -z \| xargs -0 -r sha256sum`, then `cmp` on the before/after inventories | PASS. 108 paths and digests matched. Inventory SHA-256 `45ec1688d8af35fe409e17a59980d80754704731b67420fb7c1bdbed9618193b`. |
| `sha256sum` on the predecessor and new fixtures, and `git hash-object` on the new fixture | PASS. The predecessor SHA-256 is `72b637b7e7209e36303fe4faa890c2339263ef3ae02e256d7e7c6410aef2a5e4`. The new fixture pins match the companion index. |

## Deviations and limits

- The direct `docs/README.md` link lets the workflow's document checker discover
  this validation record.
- For the isolated Cargo checks, `$manifest` was
  `.local/refund-credit-read-kernel.diG6qL/runtime/Cargo.toml`. It contained
  byte-identical copies of `kix-kernel` and its sole dependency, `kix-types`,
  with resolver 2 and the matching lock entries. The full Rust workspace
  remains unverified locally.
- The published read behavior matched the pinned checkpoints. The task exposed
  no contract violations or new contract-undefined behavior.
- Evidence covers synthetic calls and repository regression checks. Production
  execution, real funds or providers, public endpoints, chain deployment,
  durability, and independent consumer behavior are outside the evidence.
  The supervisor's exact-head CI and A2 review remain the delivery gates.
