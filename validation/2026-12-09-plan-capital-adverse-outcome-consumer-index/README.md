# plan-capital-adverse-outcome-consumer-index — builder evidence

**Node:** `plan-capital-adverse-outcome-consumer-index` · **Date:** 2026-12-09 ·
**State:** builder-complete; supervisor owns commit, push, PR and exact-head CI

## Basis

- Observed `origin/main` and base commit: `a427d3013fb1c716b4076352eeb34d7ef9659c11`.
- Node worktree branch: `agent/kix-plan-capital-adverse-outcome-consumer-index`.
- No implementation commit is created by the builder; the supervisor records the
  exact implementation/final head SHA after committing this worktree.
- The task document is the node plan supplied to the builder session. No
  `docs/tasks/` document, contract, fixture, SDK byte or policy value was edited.

## Deliverable

A non-normative navigation index for `kix-capital` over every caller-visible
refusal and adverse outcome already recorded in the merged Capital packs:

- `docs/status/CAPITAL_ADVERSE_OUTCOME_INDEX_V1.json` — 8 families, 95 outcomes
  (87 refusals and 8 reconcile gaps), 20 distinct refusal codes, 27 pins; every
  outcome `NOT_BOUND` with the existing owner/blocker and `repair: "NONE"`.
- `docs/status/CAPITAL_ADVERSE_OUTCOME_INDEX_V1.md` — human-readable mirror with
  the derived code set, family tables, per-outcome pointers, recovery route
  universe, owner register and non-claims.
- `scripts/check_capital_adverse_outcome_index.py` — stdlib-only checker with
  `--self-test` (25 negative controls).
- `.github/workflows/protocol.yml` — exactly the two checker invocations added
  to the existing `Stdlib offline document checks` run block.
- `docs/README.md` — one validation-index section linking the mirror, record,
  companion index, fact-binding matrix and this evidence file.

No read, route, command, fixture, catalogue or policy value is added. No
existing record's status changes.

## Changed paths

```
.github/workflows/protocol.yml
docs/README.md
docs/status/CAPITAL_ADVERSE_OUTCOME_INDEX_V1.json          (new)
docs/status/CAPITAL_ADVERSE_OUTCOME_INDEX_V1.md            (new)
scripts/check_capital_adverse_outcome_index.py             (new)
validation/2026-12-09-plan-capital-adverse-outcome-consumer-index/README.md (new)
```

No change under `docs/contracts/`, `reference/credit_advance_f04/fixtures/`,
`reference/v0.3-rc1/`, `sdk/`, `runtime/`, `.aiops/` or `docs/tasks/`.

## Locked blobs (AGENTS.md §4)

Before: `runtime/crates/kix-kernel/src/lib.rs` =
`69564b166f0c27f9af5d8422f0a466b18d74c20f`;
`runtime/crates/kix-kernel/tests/quarantine_capacity.rs` =
`b607996c83a119c349f1cc90469ac1ba82764e20`.

After: both values unchanged (`git hash-object`, see the command table).

## Existing coverage first (AGENTS.md §7)

- **Sufficiently covered:** the merged companion index pins and validates every
  family pointer (`reference/credit_advance_f04/test_capital_companion_evidence_index.py`);
  the eight in-scope replay tests already establish the refusal errors, the
  reconcile-gap `within_tolerance: false` observations and the
  input/no-mutation/observation-only predicates. The fact-binding matrix
  already records the owner/blocker rows. The transport index already records
  the three point-read rows and the `get_operation_recovery` row. This node
  reuses those artefacts read-only rather than re-testing the economic replays.
- **Partially covered:** no artifact navigates the caller-visible refusal and
  adverse-outcome history as one consumer-facing set, and none records which
  outcomes are `BOUND` to a published read or recovery route. This is the
  node's gap.
- **Not covered:** a totality/pin/forbidden-recovery checker for that
  navigation. `scripts/check_capital_adverse_outcome_index.py` covers it
  without a new fixture.

## Derivation the checker enforces

- **`capital_refusal`** (51): each companion entry's `result_ref`
  (`#/cases/{i}/expected_error`) must be exactly `{type, code}`. Predicate
  `INPUT_UNCHANGED`, grounded in
  `CapitalRefusalVectorTests.test_rejections_match_and_preserve_inputs`
  (`canonical(...) == before` in `finally`).
- **Operation-replay, terminal-capacity, pre-draw-terminal, refund-identity**
  (36): each entry whose `result_ref` resolves to `{error: {type, code}}` is a
  refusal. Predicate `NO_MUTATION`, grounded in each family's replay test
  (`test_duplicates_preserve_current_state` /
  `test_refusals_preserve_public_state` and the `same(previous, current)`
  receipt checks). Same-key accepted replays retain the first receipt with
  `duplicate=true`, `applied=null`; those success rows are not enumerated.
- **Freshness, offsetting-claim-gap, shared-exposure-completeness** (8): each
  companion entry/observation reference is scanned for a nested object with
  `within_tolerance == false` and a non-zero numeric `variance`;
  `mutates_state == false` is required. Predicate `OBSERVATION_ONLY`. A target
  reached by both an entry and an observation is enumerated once at the first
  companion reference.
- **Owner/blocker** is read from the pinned fact-binding matrix:
  `capital_refusal` V01–V18 → `/facts/3/undetermined/0`, E01–E33 →
  `/facts/5/undetermined/0`; operation-replay and terminal-capacity →
  `/facts/4/undetermined/0`; pre-draw-terminal → `/facts/3/undetermined/0`;
  refund-identity → `/facts/1/undetermined/1`; the three gap families →
  `/facts/7/undetermined/0`. The checker requires the recorded owner and
  blocker to equal that row.
- **Recovery.** Every outcome is `NOT_BOUND` with `repair: "NONE"`. A
  `NOT_BOUND` recovery may not carry `action`, `binding`, `binding_ref`,
  `command`, `fallback`, `grants`, `manifest_sha256`, `method`, `path`,
  `profile_revision`, `query`, `reads`, `replacement`, `route` or
  `substitute`. A `BOUND` recovery (supported, unused) must resolve to one
  route in the recorded universe and one existing `BOUND` cell in the matrix.
- **Routes.** The universe is exactly the three `read-model-reference-1` point
  reads (`get_settlement`, `get_credit_advance`, `get_credit_claim`; `POST
  /x-kix-contract-only/local-call`, `grants: "none"`, `HOLD_SEMANTIC`) and the
  `commerce-resale-read-transport-1` `get_operation_recovery` route (`POST
  /x-kix-contract-only/read/get_operation_recovery`, `grants: "local fixture
  resale reads only"`, `retry_granted: false` for `ACCEPTED`, `CUT_AVAILABLE`
  and `UNKNOWN`, `capital_substitute: false`). Every `binding_ref` resolves to
  exactly one transport-index row whose query, method, path and grants agree;
  no other read or route is accepted.
- **Pins.** 27 files: the companion index, fact-binding matrix, transport
  index, `READ_MODEL_QUERIES.md`, the contract-only and integration-gate
  OpenAPI documents, and every in-scope family `input.path`, `output.path` and
  `replay_test.path` (de-duplicated when input and output are the same file).
  Each is recomputed as raw-byte `sha256` and Git blob id.

`NOT_BOUND` here is structural: no published read returns a refusal code or a
reconcile gap and no published Capital recovery route exists. The record does
not upgrade the three point reads' state retrievability (already adjudicated in
`CAPITAL_FACT_BINDING_MATRIX_V1.json`) into observation mapping, and it does not
reinterpret `get_operation_recovery` as a Capital substitute.

## Commands actually run and results

| Command | Result |
|---|---|
| `python3 -B scripts/check_capital_adverse_outcome_index.py` | exit 0 — `families=8 outcomes=95 refusals=87 gaps=8 codes=20 not_bound=95 bound=0 pins=27` |
| `python3 -B scripts/check_capital_adverse_outcome_index.py --self-test` | exit 0 — 25 negative controls detected; originals re-validated |
| `python3 -B scripts/check_ci_checker_wiring.py` | exit 0 — `scripts=46 plain=45 self_test=46 self_test_only=1 docs=26 citations=160` |
| `python3 -B scripts/check_ci_checker_wiring.py --self-test` | exit 0 — 13 negative controls |
| `python3 -B scripts/check_docs_index.py` | exit 0 — `scanned=606 indexed=571 allowlisted=35` |
| `python3 -B scripts/check_docs_index.py --self-test` | exit 0 — self-test pass |
| `python3 -B scripts/check_capital_fact_binding_matrix.py` | exit 0 — `families=55 facts=8 reads=3 cells=131 not_bound=23` |
| `python3 -B scripts/check_capital_fact_binding_matrix.py --self-test` | exit 0 — 14 negative controls |
| `python3 -B -m json.tool docs/status/CAPITAL_ADVERSE_OUTCOME_INDEX_V1.json >/dev/null` | exit 0 |
| `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p test_capital_refusal_vectors.py` | exit 0 — 6 tests OK |
| `... -p test_capital_operation_replay_vectors.py` | exit 0 — 10 tests OK |
| `... -p test_capital_terminal_capacity_vectors.py` | exit 0 — 10 tests OK |
| `... -p test_capital_predraw_terminal_vectors.py` | exit 0 — 9 tests OK |
| `... -p test_capital_refund_identity_vectors.py` | exit 0 — 4 tests OK |
| `... -p test_capital_reconcile_freshness_vectors.py` | exit 0 — 5 tests OK |
| `... -p test_capital_offsetting_claim_gaps.py` | exit 0 — 2 tests OK |
| `... -p test_capital_shared_exposure_reconcile_completeness.py` | exit 0 — 5 tests OK |
| `git hash-object runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `69564b16…20f`, `b607996c…e20` (unchanged) |
| `git diff --exit-code HEAD -- reference/v0.3-rc1 reference/credit_advance_f04/fixtures docs/contracts sdk .aiops docs/tasks` | exit 0 (no protected change) |
| `git diff --check` | exit 0 |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | exit 0 |
| Full extracted `Stdlib offline document checks` block from `.github/workflows/protocol.yml` (`bash -e`) | exit 0 — see below |

The 87 checker invocations were extracted verbatim from the `run: |` block of
`Stdlib offline document checks` in `.github/workflows/protocol.yml`, written
to a temporary script, and run in order as
`PYTHONDONTWRITEBYTECODE=1 bash -e /tmp/stdlib_block.sh` (the GitHub Actions
default shell behaviour). Result: `BLOCK_EXIT=0` (3082 lines of output, no
checker failure). The same block was also run once after the checker was
finalised.

## What the checker rejects (self-test classes)

A detached negative control is required for each class, and the untouched
original record and freshly re-read pins are validated again at the end:

missing outcome; duplicate outcome id; duplicate companion pointer; crossed
companion pointer; crossed `result_ref`; refusal mapped to a success; refusal
mapped to a write command; `NOT_BOUND` with a binding; `NOT_BOUND` with a
fallback; invented route; invented read; `BOUND` invented read; stale pin
digest; refusal code-set drift; predicate drift; owner drift; blocker drift;
counts drift; injected semantic claim; first-result rule drift; pack reference
drift; missing family; recovery status drift; outcome kind drift.

## Non-claims

- Non-normative discovery only; no protocol interface, client or execution
  authority.
- Source-informed Class B synthetic evidence is not clean-room verification or
  A2 non-author review.
- External `kix-capital` acceptance remains `UNVERIFIED`; no consumer was
  invoked.
- Product limits remain `UNDETERMINED`—Astra; legal responsibility
  `UNDETERMINED`—User/legal.
- Every enumerated outcome is `NOT_BOUND` with `repair=NONE`; no substitute is
  claimed.
- The only published recovery route, `get_operation_recovery`, is a Commerce
  resale read, not a Capital credit recovery.
- No real funds, real PG/bank/KYC, public endpoints, Sui testnet/mainnet,
  secrets or production runtime were used.
- Local checks do not establish exact-head hosted KTX/KIX CI, independent
  review or production readiness.
