# Validation record — `plan-commerce-consumer-interface-map`

## Task and basis

- Task ID: `plan-commerce-consumer-interface-map` (no GitHub issue and no file under `docs/tasks/`; source: KIX planner run `1796722115`, loop-proposed node not in `.aiops/program.json`).
- Branch: `agent/kix-plan-commerce-consumer-interface-map`.
- Observed local `origin/main` and base commit: `5440f8d6900906a2026bb2a58694d724ed814854` (cached local refs; `git fetch origin main` was not run under the supervisor no-network rule, so remote freshness is unverified).
- Delivery state: local worktree patch only (no commit, push, PR, issue, comment, tag, branch mutation, or merge performed; A2 non-author review and exact-head hosted CI are pending supervisor publication).

## Scope and deliverables

This node delivers a non-normative, builder-authored consumer interface map joining six existing Commerce records without modifying any contract, catalogue, manifest, profile, vector, fixture, SDK output, or locked kernel file:

- `docs/status/COMMERCE_CONSUMER_INTERFACE_MAP_V1.json` (new): machine-readable consumer interface map (`record_schema_version: "kix-commerce-consumer-interface-map/1"`, `normative: false`) joining:
  - the 84-command write catalogue (40 core + 44 FSM: 28 `SEMANTIC_CONFORMANCE` fixture actions under `commerce-fixture-8ba7f6c-1` and 56 `HOLD_SEMANTIC` actions under historical `bootstrap-2`);
  - the live `read-model-reference-1` 94-action catalogue (40 core + 44 FSM + 10 point queries; `grants: "none"`, `HOLD_SEMANTIC`);
  - the 13 owner-decided reads (11 `BOUND` resolved uniquely by `(manifest_sha256, method, path, query)` with published grant; 2 `NOT_BOUND` owned by Astra: `list_shows`, `list_bookings`);
  - the six `commerce-resale-read-transport-1` routes (5 data routes plus `get_operation_recovery`, which sits outside the 13 owner-decided reads and carries `retry_granted: false` across `ACCEPTED`, `CUT_AVAILABLE`, and `UNKNOWN`);
  - the seven pending Commerce product screen reads (`NOT_BOUND`, owner Product/Protocol);
  - the 19 write pack families (438 entries) and 89 indexed read pairs from `COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`;
  - the missing-read rule forbidding any `NOT_BOUND` read from resolving to a write command, another transport, or a fallback.
- `docs/status/COMMERCE_CONSUMER_INTERFACE_MAP_V1.md` (new): human-readable companion map.
- `scripts/check_commerce_consumer_interface_map.py` (new): stdlib-only checker (reusing `integration_gate.catalogue.load_catalogue` and `git_blob_id`) with plain mode and `--self-test` (41 negative controls).
- `.github/workflows/protocol.yml` (modified): adds exactly two lines (plain and `--self-test`) to the **Stdlib offline document checks** step.
- `docs/README.md` (modified): indexes the new map `.md`, `.json`, and this validation record under **Consumer surface boundaries**.
- `validation/2026-12-08-plan-commerce-consumer-interface-map/README.md` (new): this evidence record.

## Protected paths and locked blobs

| Path | Identity (before and after) | Status |
| --- | --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` | Unchanged (verified before and after) |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` | Unchanged (verified before and after) |
| `reference/v0.3-rc1/` | Git tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` | Unchanged (`git diff` empty) |
| Contracts, catalogues, manifests, profiles, vectors, joined status records | Unmodified | Unchanged (`git diff` empty) |

## Existing coverage mapping (AGENTS.md §7)

| Task requirement | Existing coverage classification | Existing citation / added gap coverage |
| --- | --- | --- |
| 13 owner-decided read names (11 BOUND, 2 NOT_BOUND), 7 product reads NOT_BOUND, `get_operation_recovery` outside the 13 | Sufficiently covered individually | `scripts/check_read_name_coverage.py` + `COMMERCE_READ_NAME_COVERAGE_V1.json` (retained untouched and re-verified) |
| 19 write pack families and 89 indexed read pairs | Sufficiently covered individually | `reference/booking_resale_admission/test_commerce_companion_evidence_index.py` (53 tests, retained untouched and re-verified) |
| 84 write commands (`COMMERCE_CONSUMER_BINDING_INDEX_V1.json`) and 94/40/44/10 live read-model delta (`PRODUCER_TUPLE_DELTA_V1.json`) | Partially covered (separate records, not joined with the 28 `SEMANTIC_CONFORMANCE` fixture actions, request/response refs, and missing-read rule in one consumer map) | Added `COMMERCE_CONSUMER_INTERFACE_MAP_V1.{json,md}` and `scripts/check_commerce_consumer_interface_map.py` joining all six records without modifying them |
| Cross-surface refusal of duplicates, missing entries, cross-transport swaps, write-as-read substitutions, status promotions, and broken JSON-Pointer refs across the consolidated map | Not covered | Added 41 detached negative controls in `scripts/check_commerce_consumer_interface_map.py --self-test` |
| CI wiring and docs index coverage | Sufficiently covered by repo gates | Wired two lines in `.github/workflows/protocol.yml` and indexed in `docs/README.md`; verified with `check_ci_checker_wiring.py` and `check_docs_index.py` |

## Commands run and actual results

All verification commands were run locally in the worktree (Python 3.12, `PYTHONDONTWRITEBYTECODE=1` for unittest suites).

| Command | Actual result |
| --- | --- |
| `python3 scripts/check_commerce_consumer_interface_map.py` | Exit 0 (`write=84(core=40,fsm=44,semantic=28,hold=56) read_model=94(40/44/10) owner_reads=13(bound=11,not_bound=2) resale_routes=6(data=5,recovery=1) product_reads=7(not_bound=7) packs=19 read_pairs=89`) |
| `python3 scripts/check_commerce_consumer_interface_map.py --self-test` | Exit 0 (`self-test: pass (41 negative controls)`) |
| `python3 scripts/check_read_name_coverage.py` and `--self-test` | Exit 0 both (`owner_decided=13 bound=11 not_bound=2 product_reads=7 product_not_bound=7 outside=1`; 29 negative controls) |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission -p 'test_commerce_companion_evidence_index.py'` | Exit 0 (`Ran 53 tests in 179.544s`, `OK`) |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission` | Exit 0 (`Ran 1158 tests in 355.533s`, `OK`) |
| `python3 scripts/check_ci_checker_wiring.py` and `--self-test` | Exit 0 both (`scripts=42 plain=41 self_test=42 self_test_only=1 docs=25 citations=153`; 13 negative controls) |
| `python3 scripts/check_docs_index.py` and `--self-test` | Exit 0 both (verified on final working tree after adding this record) |
| Full **Stdlib offline document checks** block from `.github/workflows/protocol.yml` | Exit 0 across all wired checkers (plain and `--self-test`, plus `check_stage5_host.py --self-test`) |
| `git hash-object runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Both locked blobs match before and after work |
| `git diff --stat` over `reference/v0.3-rc1`, `docs/contracts`, `sdk/compat`, and joined `docs/status/` records | Empty (zero changes to protected or joined source files) |

## Contract discrepancies and characterizations

- Explicit contract violations found: **none**.
- Contract-undefined characterizations observed (AGENTS.md §8 B):
  - `reference/v0.3-rc1/protocol_contract.json` declares JSON schemas for the 40 core commands without a single `subject_field` attribute; the map records `request_subject: null` for core commands rather than inventing subject-field semantics.
  - Core and FSM local-call write responses are not schemaed in the pinned OpenAPI documents; the map records their existing pinned references with `response_schema_status: "OBSERVED_KEYS_ONLY"` (core) and `"DESCRIBED_ONLY"` (FSM).
  - The authoritative transport index and integration-gate OpenAPI publish exactly six `/x-kix-contract-only/read/<query>` routes total, one of which is `get_operation_recovery`; the map records `route_count: 6`, `data_route_count: 5`, `recovery_route_count: 1` with `recovery_route` singled out, inventing no seventh route.

## Non-claims and remaining uncertainty

- This record and the interface map are non-normative, builder-authored navigation only; they are not an independent A2 review, Astra audit, or User approval.
- `SEMANTIC_CONFORMANCE` applies strictly to the 28 listed actions at their listed fixture steps, contexts, and expected outcomes under `commerce-fixture-8ba7f6c-1`; the other 56 write actions and all 94 `read-model-reference-1` actions remain `HOLD_SEMANTIC`.
- `list_shows`, `list_bookings` (owner Astra) and the seven Commerce product screen needs (owner Product/Protocol) remain `NOT_BOUND`; no policy value, visibility, pagination, sort key, or product identity is decided here.
- External `kix-commerce-apps` acceptance remains `UNVERIFIED`.
- SD1 remains User-owned and `OPEN`.
- Hosted exact-head KTX kernel and KIX protocol CI have not yet run on a delivery commit; Rust `ktx-kernel` and Sui localnet / ZK jobs were not run locally because no Rust, Move, or ZK paths were touched.
- No production readiness, durability, distributed fencing, real funds, real PG/bank/KYC calls, public endpoints, Sui testnet/mainnet, chain finality, N/N-1 compatibility, or capability-grade promotion is claimed.
