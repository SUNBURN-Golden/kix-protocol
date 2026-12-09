# Plan producer read-profile multi-fault verifier precedence — builder validation

Task: `plan-plan-producer-read-profile-multifault-pr` (supervisor session
specification is the immutable task input; there is no issue and no node
document under `docs/tasks/`). Integration step 1 evidence only.

## Base and head

- Branch: `agent/kix-plan-plan-producer-read-profile-multifault-pr`.
- Observed `origin/main` = worktree base = `git rev-parse HEAD`:
  `f37f0856d69f5faa93b04f65a2014b84fb597754`.
  `git fetch origin main` was not run: this session is restricted to the
  isolated worktree with no network action; the local `origin/main` ref equals
  the worktree HEAD. This is the only deviation from AGENTS.md §1.
- Implementation head: pending the supervisor's commit on
  `agent/kix-plan-plan-producer-read-profile-multifault-pr`; the work tree is
  based on `f37f0856…` and no commit, push or GitHub action was performed here.
- Locked blobs (AGENTS.md §4), verified with `git hash-object --no-filters`:
  - `runtime/crates/kix-kernel/src/lib.rs` = `69564b166f0c27f9af5d8422f0a466b18d74c20f` (required)
  - `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` = `b607996c83a119c349f1cc90469ac1ba82764e20` (required)
  Both matched before and after the change; neither file was edited.

## Changed paths

- `sdk/conformance/vectors/manifest-verifier-negative.vectors.json` — added a
  `multiFaultCases` array inside each existing `readProfiles` entry. All 78
  `cases`, both 36-case `readProfiles[].cases` arrays, the top-level `expect`
  and `verifier`/`profile` values are byte-identical; re-encoding canonically
  was proved to recover the original bytes after deleting only the new key.
- `sdk/conformance/conformance.test.mjs` — added `applyMultiFaultCase(...)`
  beside `applyProfileCase(...)` and one revision-parameterized test.
- `docs/status/SDK_COMPAT_MANIFEST_EVIDENCE_MAP.md` — §1 multi-fault sentence
  and the new test citation on `C4-CHECK-ORDER`, `C4-FAIL-CLOSED-EXIT` and
  `C4-JSON-ONE-LINE`. Counts line and all statuses unchanged.
- `docs/README.md` — location-only index entry linking this record.
- `sdk/README.md` — documentation-only accuracy update: the negative-vector
  section now also names the three two-fault cases and their regression.
- `validation/2026-12-09-plan-plan-producer-read-profile-multifault-pr/README.md` — this record.

No verifier, manifest, profile, sidecar, OpenAPI, generated SDK, catalogue,
`.aiops/`, `docs/tasks/`, `reference/v0.3-rc1/**` or locked-kernel byte changed.

## Existing coverage and the new gap

- `manifest-v1 verifier negative vectors reject exactly one fault each` covers
  the 78 single-fault `bootstrap-2` cases.
- `manifest-v1 verifier negative vectors reject revision-specific faults for
  both published read profiles` covers 36 single-fault cases for each of
  `read-model-reference-1` and `commerce-resale-read-transport-1`.
- `manifest verifier reports failures in contract order` covers the §4 stage
  order for a bootstrap-2 two-fault terminal mutation.
- Gap addressed: no published read revision had a corpus case with two
  simultaneous faults, so the failure of an early check could not be shown to
  preserve the later check on those tuples, nor could the §4 diagnostic
  precedence be exercised across the profile-byte and OpenAPI-adjacent checks.

New test:
`manifest-v1 verifier rejects two simultaneous faults with diagnostic
precedence on both published read profiles`.

It reads the live transport index
`docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json`, matches each
`readProfiles` target by `expect.revision`, asserts `kind =
SEMANTIC_CONFORMANCE`, the pinned `manifest_sha256` and `profile_grants`, and
`SEMANTIC_GRANTS[revision]`. For each revision it copies the pinned fixtures to
a temporary root, verifies the pristine tuple exits 0, then applies three
two-fault mutants and requires exit 1, `ok=false`, exactly one JSON line, empty
stderr and the exact error set. `precedence` entries are located in the
verifier's emitted order (never sorted) and must be strictly increasing. The
expected first-vector diagnostic is re-derived from the pinned manifest
(`canonical-encoding` for `read-model-reference-1`, `resale-read-transport` for
`commerce-resale-read-transport-1`). The pristine tuple must exit 0 again after
the loop and `digestSnapshot()` must be unchanged.

Added cases (three per revision):

| Case | Mutations | Exact diagnostics (emitted order) |
|---|---|---|
| `profile-digest-and-contract-only-sha-drift` | `profile_sha256` → 64 zeros; `contract.contract_only.sha256` → 64 zeros | `profile bytes drift`, `contract_only bytes drift`, `catalogue openapi binding drift` |
| `grants-promotion-and-vector-digest-drift` | profile `grants` → `full semantic conformance` (manifest re-sealed); `vectors.0.sha256` → 64 zeros | `SEMANTIC_CONFORMANCE grants drift`, `profile and manifest vectors differ`, `vector bytes drift: <first vector name>` |
| `profile-digest-and-integration-gate-sha-drift` | `profile_sha256` → 64 zeros; `contract.integration_gate.sha256` → 64 zeros | `profile bytes drift`, `integration_gate bytes drift` |

Precedence asserted: profile bytes before `catalogue openapi binding drift`
(case 1) and before `integration_gate bytes drift` (case 3); grants before the
vector diagnostic (case 2). This is the merged verifier's present behavior;
`sdk/compat/verify_compat.mjs` was not edited and no diagnostic was added,
removed or reordered.

## Commands actually run and actual results

| Command | Result |
|---|---|
| `node --test --test-name-pattern='…' sdk/conformance/conformance.test.mjs` (new test only) | pass 1, fail 0 |
| `node --test --test-name-pattern='…three negative-vector tests…' sdk/conformance/conformance.test.mjs` | pass 3, fail 0; single-fault and read-profile suites still pass |
| `npm --prefix sdk run conformance` | tests 64, pass 64, fail 0 (suite includes the new test) |
| `npm --prefix sdk run verify-compat` | exit 0; `{"ok":true,"manifest_sha256":"3b4b8daf…","profile_kind":"SEMANTIC_CONFORMANCE","profile_revision":"read-model-reference-1"}` |
| `python3 scripts/check_sdk_client.py` | exit 0; `sdk client pin ok: commands=94 node=24.22.1 …` |
| `python3 scripts/check_sdk_client.py --self-test` | exit 0; `self-test: pass` |
| `python3 scripts/check_sdk_compat_manifest_evidence_map.py` | exit 0; `Counts: rows=51 COVERED=42 PARTIAL=8 NOT_COVERED=1` |
| `python3 scripts/check_sdk_compat_manifest_evidence_map.py --self-test` | exit 0; pass (100 negative fixtures) |
| `python3 scripts/check_ci_checker_wiring.py` | exit 0; `scripts=46 plain=45 self_test=46 …` |
| `python3 scripts/check_ci_checker_wiring.py --self-test` | exit 0; pass (13 negative controls) |
| `python3 scripts/check_docs_index.py` | exit 0; scanned=607 indexed=572 allowlisted=35 |
| `python3 scripts/check_docs_index.py --self-test` | exit 0; pass |
| `python3 scripts/check_ci_test_discovery.py` | exit 0; `reference_suites=9 node_tests=8 modules=4 excluded=3` |
| `python3 scripts/check_ci_test_discovery.py --self-test` | exit 0; pass (18 negative controls) |
| `git diff --exit-code -- sdk/compat sdk/src sdk/generated sdk/generate docs/contracts/openapi docs/status/PRODUCER_QUALIFICATION_TUPLE_V1.md .aiops docs/tasks reference/v0.3-rc1 runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | exit 0 (no output) |
| `find reference/v0.3-rc1 -type f -print0 \| sort -z \| xargs -0 sha256sum \| sha256sum` | `45ec1688d8af35fe409e17a59980d80754704731b67420fb7c1bdbed9618193b` (tree untouched; `git status` clean for the path) |
| `git hash-object --no-filters runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `git hash-object --no-filters runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` |

Node was 24.22.1 (`toolchains.json` requires major 24); Python was 3.13.5. The
commands were offline and used no production runtime, storage engine, network,
Sui testnet/mainnet, funds, provider/bank/KYC call or secret.

KTX workspace verification was not run in this session: no Rust path changed,
and the KTX workflow is the supervisor's exact-head responsibility. No local
result is reported as hosted CI.

## Contract classification

- No AGENTS.md §8 class C contract violation was found.
- No new class B characterization is introduced. The multi-fault cases pin the
  present verifier behavior; the `extension_profile` question stays
  `UNDETERMINED`, and no semantics were inferred or changed.

## Non-claims and remaining uncertainty

- The corpus adds only verifier negative evidence. It supplies no semantic
  conformance, N/N−1, production, audit or approval evidence, and changes no
  SD1 disposition, grant value, `semanticConsumerStatus`, or the
  `UNDETERMINED` `extension_profile` interpretation.
- Both published read revisions remain `HOLD_SEMANTIC` with their existing
  grants (`none` and `local fixture resale reads only`).
- Exact-head KTX and KIX CI, PR creation, review and merge are the supervisor's
  actions; nothing here claims them. Merge remains a human/supervisor decision
  under AGENTS.md §12.
- The new cases pin present verifier behavior. They do not assert that the
  current diagnostic strings or order are normative beyond the merged contract
  and the existing order regression.
