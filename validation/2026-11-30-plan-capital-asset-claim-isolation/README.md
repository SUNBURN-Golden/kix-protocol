# Capital asset claim isolation builder evidence

Task `plan-capital-asset-claim-isolation` was supplied in the supervisor's
node brief and design plan from planner run `1795960743`. The brief is the
task input for this session. The node has no issue or `docs/tasks/` document.
The observed local `origin/main` and starting task HEAD both identify
`d7a92570bea2a81fd576d30297121e38fbc26d8d`. The branch is
`agent/kix-plan-capital-asset-claim-isolation`. The delivery consists of the
working-tree changes. Implementation, final task and merge commit SHAs are
pending supervisor publication.

## Coverage

| Requirement | Prior coverage | New replay evidence |
| --- | --- | --- |
| Two capture identities and amounts on one order | Partial. `MultiAssetTest.test_token_capture_admission_works` and `test_krw_group_settles_independently` in `reference/economics/test_multi_asset.py` cover the captures on separate session runs. | Both stored capture keys include the order, group and leg. The replay joins their admission receipts and confirmed completions with 10,000 `fiat/KRW` atoms and 500 `synthetic/fixture-token` atoms. |
| Token settlement refusal on populated credit state | Partial. `MultiAssetTest.test_token_settlement_refused_krw_only` covers the refusal without F04 state. | The refusal leaves the token settlement ID null and the same public economics and F04 snapshots byte-identical, including the KRW claim and the four accepted credit entries. |
| Frozen claim and shared exposure | Partial. `CapitalSplitCaptureClaimTests.test_split_capture_claim` traces a bound draw. `SharedExposureContractTests.test_all_scenarios_replay_to_expected` verifies observer arithmetic. | The offer journal holds the literal committed KRW claim and the binding uses its settlement ID. F04 freezes a 10,000 KRW face. Shared exposure contains only `advance-p-1`, with 6,000 KRW drawn, outstanding and reserved, zero repaid, and 4,000 KRW residual. |
| Mixed-unit control | Uncovered. | A detached observer report sums the confirmed amounts and reports 10,500 KRW. The same face check that accepts the genuine report rejects it against the committed 10,000 KRW claim. |
| Replay and discovery | Partial. `test_capital_companion_evidence_index.py` already resolves and verifies other packs. | The new vector replays byte-for-byte. Both case and result pointers, the replay symbol and the guide heading resolve. Swapping the valid result pointers fails association validation. The inventory is 26 packs, 490 entries, 146 supplemental observations and 12 supporting entries. |

## Source pins and protected bytes

| Path | Identity |
| --- | --- |
| `reference/economics/fixtures/multi_asset_order.json` | SHA-256 `8e153cee07c18ba497c4dae2787e3868b6977295c77e38ab6eb429c3c3e54fc2` |
| `reference/credit_advance_f04/fixtures/economics_credit_consumer_v1.json` | SHA-256 `19af14b0a788a7d82cc5afce7f0f3a41e28ee0b15409442580ecaec5995eb098` |
| `reference/credit_advance_f04/fixtures/capital_asset_claim_isolation_vectors_v1.json` | SHA-256 `feeb6559b64b93f8670ab591ab3fdded635e8b03cf5f7e7f606cfd5a0c28c6a2`, Git blob `2c749018b7c19f2bc8684ed0b845a2208a5e66be` |
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/**` | 108-file SHA-256 manifest, digest `45ec1688d8af35fe409e17a59980d80754704731b67420fb7c1bdbed9618193b` |

## Changed paths

- [Vector](../../reference/credit_advance_f04/fixtures/capital_asset_claim_isolation_vectors_v1.json)
- [Replay and mixed-unit control](../../reference/credit_advance_f04/test_capital_asset_claim_isolation.py)
- [Companion index JSON](../../docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json)
- [Companion index verifier](../../reference/credit_advance_f04/test_capital_companion_evidence_index.py)
- [Companion index guide](../../docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md)
- [Consumer field guide](../../docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-asset-claim-isolation)
- [Documentation index](../../docs/README.md)
- `validation/2026-11-30-plan-capital-asset-claim-isolation/README.md`

## Commands and results

Python checks used Python 3.12.15, `-B`, `PYTHONPATH=.` and
`PYTHONDONTWRITEBYTECODE=1`. Rust checks used Cargo and rustc 1.98.1.

| Command | Result |
| --- | --- |
| `git status --short --branch`, `git rev-parse --verify origin/main`, `git rev-parse --verify HEAD` | Started with a clean task branch. Both refs matched the planner base. |
| `sha256sum` on the two source fixtures and new vector, and `git hash-object` on the vector | Matched the recorded pins. The inline `python3.12 -B -` generation used `_replay()` and `canonical()` and wrote 54,142 bytes. |
| `python3.12 -B -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p test_capital_asset_claim_isolation.py` | The first run caught an incorrect expected completion timestamp and an optional settlement flag that the test treated as required. Both assertions were corrected. Two tests passed on rerun, including the detached 10,500 KRW control. |
| Same F04 discovery with `-p test_capital_companion_evidence_index.py` | 26 tests passed, including the crossed-result control. |
| `python3.12 -B -m unittest discover -s "reference/$suite" -t "reference/$suite" --quiet` for the eight protocol reference suites | First attempt stopped at a timeout in the existing F04 subprocess-client test. Discovery with `-p test_credit_client.py` passed 15 tests. The full rerun passed 2,481 tests with Economics 99, F04 350, Settlement 225, Booking/Resale/Admission 1,114, AI Delegation 182, Token Reward 397, Provider Facts 86 and Payment Effects 28. |
| Inline `python3.12 -B -` executing the **Stdlib offline document checks** block of `.github/workflows/protocol.yml` with Python 3.12, excluding the plain loopback host probe | 68 commands passed. This includes `check_docs_index.py`, `check_ci_test_discovery.py` and `check_credit_evidence_map.py` plain and with `--self-test`, and the simulated loopback self-test. Discovery reached all 41 F04 test files. |
| `python3.12 -B scripts/check_openapi_contract.py` and `python3.12 -B scripts/check_integration_gate_openapi.py`, each plain and with `--self-test` | All four passed. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 24 tests passed. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture gate and seven tests passed. |
| `python3.12 -B scripts/check_cargo_offline_cache.py --require` | Exit 1. 16 of 378 required registry archives were present. |
| `cargo fmt --all -- --check` in `runtime/` | Passed. |
| `cargo test -p kix-kernel --locked --offline`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings`, `cargo tree -p kix-kernel --edges normal --locked --offline`, `cargo test --workspace --locked --offline`, `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` in `runtime/` | Each exited 101 before compilation. The workspace resolver could not find `duckdb` for `kix-analytics-audit` offline. |
| `sha256sum runtime/Cargo.lock runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/transitions.rs` | Captured all three KTX source digests. |
| Inline `python3.12 -B -u -` copying six local crate trees into a temporary workspace with their original lockfile entries and using `diff -qr` | All six trees matched byte-for-byte. The temporary workspace was removed after verification. |
| Same offline Cargo test, Clippy and dependency-tree commands in the temporary workspace, with `--quiet` on the two test commands | 139 kernel tests passed. The six-crate workspace passed 332 tests including the kernel. Both Clippy checks passed, and `kix-types` was the kernel's sole normal dependency. |
| `git hash-object` on both locked files before and after, `git rev-parse HEAD:<path>` on both, and SHA-256 manifests of `reference/v0.3-rc1` | Both locked blobs matched HEAD and the prescribed pins. The 108-file frozen manifest matched the initial digest. |
| `git diff --check`, `git diff --exit-code HEAD` on protected paths, `git status --short --untracked-files=all` and an inline `python3.12 -B -` comparison against `git show HEAD:docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json` | Exactly eight changed paths. Protected paths matched HEAD. The previous index bytes matched outside the appended pack. |

## Deviations and review gates

The supervisor's offline instruction superseded the startup fetch. The
local refs matched the supplied base. The closest offline workflow checks
covered the touched reference and docs paths. The prescribed booking suite
ran its existing synthetic local loopback tests. The plain host probe,
dependency bootstrap, Move and ZK suites, localnet and storage probes
were outside this run. The full Cargo workspace could not resolve offline.
The temporary substitute checked `kix-types`, `kix-feature-semantics`,
`kix-feature-ir`, `kix-kernel`, `kix-kernel-v5` and `kix-delegated-exec`.

No explicit contract violation or
new contract-undefined behavior was observed. This is source-informed
Class B evidence limited to synthetic, in-memory execution. FX, token
valuation, real funds, external providers, public endpoints, Sui
testnet/mainnet, production runtime, production readiness, durability,
bank exactly-once, chain finality and legal compliance were outside the
local verification scope.

External `kix-capital` acceptance remains `UNVERIFIED`. Product limits and
credit terms remain `UNDETERMINED` with Astra, and legal responsibility
remains `UNDETERMINED` with the User and legal counsel. Non-author A2
review and exact-head KTX and KIX protocol CI are outstanding. There are
no run IDs, statuses or conclusions for a final task head. Post-merge
checks are pending an authorized merge.
