# Commerce market reads after a buyer-hold release replay

Node `plan-plan-commerce-release-replay-market-read` uses the supplied planner
envelope and design plan from planner run `1796140505` as its task document.
The node has no issue or repository task document. The starting worktree HEAD
and cached `origin/main` both pointed to
`9d8aedce0057d9b89d02bfce5a088f83e02888a7`, matching the planner base.

## Coverage

| Requirement | Existing coverage | Builder evidence |
|---|---|---|
| Wrong-buyer refusal, release, fresh hold, duplicate receipt, payment and explicit transfer | Sufficient for write behavior. `CommerceResaleBuyerReleaseVectorTests.test_complete_output_bytes_and_references`, `test_release_and_replay_preserve_the_correct_current_hold`, and `test_payment_and_transfer_remain_explicit` already cover the source history. | The routed replay starts with the complete 16-step source history and compares each write outcome, including the HTTP 422 refusal and the original receipt returned at replay. |
| Page availability, seller's current detail and journal preservation | Partially covered. `ListingPageSchemaTests.test_published_listing_page_schema` checks page shape, signed watermark and no append on another history. | Ten routed reads on one gate compare the published OpenAPI, exact page and detail bodies, query digests, signed watermarks and all five canonical states and accepted journals. The resale journal counts are 5, 6, 6, 7 and 8. |
| Receipt-to-read links and stale-detail control | Uncovered for the buyer-release pack. | The companion index appends positions 18–22. Its detached control substitutes the first `LISTED` receipt body at replay, recomputes the fixture pins and fails the `get_listing` checkpoint content comparison. |
| Unlisted write contexts and missing product reads | Sufficient. SDK conformance's `Commerce grant lookup` and `published read binding lookup` cover the exact qualifications and all seven pending product rows. | The existing tests passed. Unlisted write contexts retain `HOLD_SEMANTIC` and the seven product reads retain `NOT_BOUND`. |

[Write history tests](../../reference/booking_resale_admission/test_commerce_resale_buyer_release_vectors.py) ·
[Socket-free gate replay](../../integration_gate/test_offline_limits.py) ·
[Companion index tests](../../reference/booking_resale_admission/test_commerce_companion_evidence_index.py) ·
[SDK conformance](../../sdk/conformance/conformance.test.mjs)

The first release makes `list-1` visible. The fresh `hold-2` removes it from
the page, which stays empty after the original release replays. At replay the
duplicate receipt reports `LISTED` with `applied=null`, and the seller's fresh
detail shows `BUY_HELD` under `hold-2`. Payment shows `PAYMENT_NOTED` with
seller `buyer-1` still holding `issue-1` at version 1. Explicit transfer shows
`TRANSFERRED` to `buyer-2` at version 2. Both fresh routes return HTTP 200 with
the `local fixture resale reads only` grant. The fixture uses
`<process-local>` for watermark generation and token. The replay authenticates
both values on the same gate.
[Checkpoint lookup](../../docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#resale-buyer-hold-release)

## Local evidence

Commands ran from the repository root unless stated. The reference discovery
command uses the same directory for `-s` and `-t`.

| Command | Result |
|---|---|
| `python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_release_replay_market_reads` | Passed on both runs, with 16 write outcomes and 10 socket-free reads per run. |
| `python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission -p test_commerce_companion_evidence_index.py` | 28 passed, including the stale-detail control. |
| Same discovery with `-p test_commerce_resale_buyer_release_vectors.py` | 3 passed. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 38 passed. |
| `python3.12 -B -m unittest discover -s "reference/$suite" -t "reference/$suite"` for the eight workflow suites | Passed across settlement 225, booking/resale/admission 1,122, credit 370, AI delegation 182, token reward 397, provider facts 86, payment effects 28 and economics 99. The first provider facts run exited 1 on a 10-second synthetic CLI timeout. The single case and full provider suite passed on rerun, and the last two suites then passed. |
| `PYTHONPATH=reference/provider_facts python3.12 -B -m unittest test_payment_lookup_cli.PaymentLookupCliTests.test_invalid_entire_configuration_precedes_all_lookup_and_binding` | The timed-out case passed in isolation. |
| `npm --prefix sdk run conformance` | 42 passed, including the published read binding and Commerce grant lookups. |
| `npm --prefix sdk run verify-compat` | Verified `read-model-reference-1`. |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | Verified `commerce-resale-read-transport-1` at SHA-256 `a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe`. |
| `python3.12 -B` on the [workflow's stdlib offline document checks](../../.github/workflows/protocol.yml#L203), excluding the plain loopback probe, plus `scripts/check_openapi_contract.py`, `scripts/check_integration_gate_openapi.py` and `scripts/check_sdk_client.py` both plain and with `--self-test` | All 74 invocations passed. The docs index scanned 521 records and indexed 486, with 35 allowlisted. The Cargo preflight found 16 of 378 locked archives. |
| `python3.12 -B scripts/verify_commerce.py --report <temporary-report>` and `python3.12 -B scripts/verify_canonical.py --report <temporary-report>` | Both passed. Commerce verification reported zero external calls. |
| `python3 -B scripts/verify_runtime_architecture.py` and `python3 -B scripts/test_runtime_architecture.py` | Architecture check and seven tests passed. |
| `cargo fmt --all -- --check` in `runtime/` | Passed. |
| `cargo test --offline --locked -p kix-kernel --quiet`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, `cargo tree --offline --locked -p kix-kernel --edges normal`, `cargo test --offline --locked --workspace --quiet`, and `cargo clippy --offline --locked --workspace --all-targets -- -D warnings` in `runtime/` | Each exited 101 during workspace resolution because the offline index lacks `duckdb` for `kix-analytics-audit`. |
| `python3.12 -Bu -` temporary workspace script with `diff -qr`, `cargo generate-lockfile --offline` and a `tomllib` comparison | All six crate trees, package entries and the lockfile version matched their originals. |
| Same five Cargo commands in that temporary workspace | 139 kernel tests and 332 subset workspace tests passed. Both Clippy checks passed and the kernel's only normal dependency was `kix-types`. |
| `sha256sum runtime/Cargo.lock runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/transitions.rs` | Exit 0 with all three KTX source digests. |

## Preservation and delivery

| Path | Git object |
|---|---|
| `runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` |

`git rev-parse`, `git hash-object --no-filters` and the protected-path
`git diff --exit-code HEAD` confirmed the starting refs and both locked
blobs. The initial final inventory found ignored Python bytecode emitted by
reference test subprocesses. Cleanup removed the generated bytecode and scratch
Rust output. A raw-byte check using `git ls-tree -rz` and `git cat-file blob`
then matched all 108 frozen files to HEAD, with zero extra files in that tree.
The raw index comparison preserved the 19 write packs, their 438 entries and
all 18 prior read pairs. Only five read pairs were appended.
`git diff --check HEAD` and the new-file whitespace checks passed.

Changed paths

- `docs/README.md`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md`
- `integration_gate/test_offline_limits.py`
- `reference/booking_resale_admission/fixtures/commerce_release_replay_market_reads_v1.json`
- `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`
- `validation/2026-12-02-plan-plan-commerce-release-replay-market-read/README.md`

The supervisor's network restriction superseded the startup fetch. The supplied
plan was available in the session and the named planner log directory was
absent locally. The full booking/resale/admission suite included its existing
synthetic loopback test. The dedicated HTTP/readiness job and loopback host
probe, dependency bootstrap, storage probes, chain, Move and ZK jobs were
outside this verification run. The offline Rust fallback covered `kix-types`,
`kix-feature-semantics`, `kix-feature-ir`, `kix-kernel`, `kix-kernel-v5` and
`kix-delegated-exec`. Full Rust workspace checks remain pending.

The replay surfaced zero contract violations and zero contract-undefined
characterizations. This source-informed evidence covers synthetic in-memory
execution. Product policy, provider facts, legal and accounting effects, and
economic finality remain `UNDETERMINED`. External Commerce acceptance remains
`UNVERIFIED`. Live funds, provider services, public endpoints, production
runtime, chain finality and distributed durability are outside the evidence.

The builder delivered an uncommitted worktree. Implementation and final task
commit SHAs and merge commit SHA are pending supervisor action. Non-author
review and exact-head KTX kernel verification and KIX protocol verification
remain pending, with run IDs, statuses and conclusions unavailable in this
session. Post-merge CI is inapplicable at this stage.
