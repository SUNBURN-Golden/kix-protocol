# KIX 문서 색인

**현행 개발계획 정본은 [DEVELOPMENT_PLAN.md](DEVELOPMENT_PLAN.md) 하나입니다.** 현재 승인·금지·진행 순서는 §1·§5, 4단계 backend 비교는 §9를 따릅니다. 이 색인은 별도의 승인 문서가 아닙니다.

**[루트 README](../README.md)의 역할:** 프로젝트와 현재 기준·잠금·금지·읽는 순서를 안내하는 최초 입구.
**이 `docs/README.md`의 역할:** 같은 정본 아래 계약·검증·보존 자료의 위치를 안내하는 색인.

## 현재 문서 — 이 순서로 읽기

1. [DEVELOPMENT_PLAN.md](DEVELOPMENT_PLAN.md) — 현재 계획·승인 범위.
2. [기준 commit·태그 표](status/BASELINES.md) — 현재 main, 고정 R1 태그, PR 검토 SHA, #11 실험을 구분. [main 상태 정합 기록](status/MAIN_STATE_20260928.md) — 2026-09-25~27 병합 범위, hosted CI 공백, D-1~D-3 결정 전 사실. [프로그램 결정 D-1~D-3](decisions/PROGRAM_DECISIONS_20260928.md) — 2026-09-28 #73 병합으로 승인. Track K/P, Wave 게이트, readiness 저널 한도, 유지되는 잠금과 해제 조건.
3. [모델 1 결정](decisions/AUTHORITY_MODEL_1.md) — 체인 권위 / 오프체인 위임 실행. R2·(a) 착수 승인이 아님.
4. [수명 계약 초안](contracts/STATE_LIFECYCLE.md), [열린 입력·답할 주체](contracts/FIRST_BATCH_OPEN_INPUTS.md), [담당자 질문서](status/FIRST_BATCH_OWNER_QUESTION_SHEETS_KO.md)(위치만. 회신·정책 결정이 아니다), [세 묶음 결정 시트](status/ASTRA_DECISION_SHEETS_KO.md)(위치만. 결정·채택·회신이 아니다), [두 번째 묶음 결정 시트](status/ASTRA_DECISION_SHEETS_RS_STAGE5_KO.md)(위치만. 결정·채택·회신이 아니다), [열린 사용자 결정 원장(2026-10-22)](status/OPEN_USER_DECISIONS_20261022.md)(위치만. 결정·채택·회신이 아니다), [10월 23일 소유자 정지 보충 기록](status/OPEN_USER_DECISIONS_20261023_ADDENDUM.md)(네 정지의 출처·질문·인계 근거만. 선택·처분·재개 결정이 아니다), [10월 23일 열린 결정 마감 보충 기록](status/OPEN_USER_DECISIONS_20261023_CLOSURE.md)(#269 기준 병합으로 해소된 네 정지와 남은 다섯 항목. 선택·노드 상태 변경이 아니다), [10월 25일 열린 결정 마감 후속 기록](status/OPEN_USER_DECISIONS_20261025_CLOSURE.md)(#282 기준. #274로 해소된 A3 포함 다섯 해소, 남은 네 항목. 선택·노드 상태 변경이 아니다), [10월 26일 AI 위임 검사 순서 정지 보충 기록](status/OPEN_USER_DECISIONS_20261026_ADDENDUM.md)(출처·소유자·선택지별 영향 목록만. 선택·수정·노드 상태 변경이 아니다), [RS-4 L2 결정 선택지별 영향 목록](status/RS4_L2_DECISION_IMPACT_INVENTORY.md)(선택지별 사실만. 선택·값·노드 상태 변경이 아니다).
5. [계약 불변식·비교 모델의 한계](contracts/CONTRACT_INVARIANTS.md), [첫 묶음 실행 근거](../validation/2026-09-16-first-batch/README.md).
6. [측정 계약](contracts/PERFORMANCE_MEASUREMENT.md), [고정 smoke 조건](contracts/PERFORMANCE_BASELINE_V4.md)(역사적 debug 논리 서명, 제품 p99 아님), [Task 004 장치 메모](../validation/2026-09-25-task-004-perf-measurement/README.md).
7. [잠금의 실제 CI 경로](status/LOCK_ENFORCEMENT.md), [위생 목록 — 실행 금지](CODE_HYGIENE_BACKLOG.md).
8. [원래 32개 항목](status/ORIGINAL_32_STATUS.md), [M 제외 부분 앵커](status/PARTIAL_ANCHOR_COUNTS.md), [#11 태그 보존](status/PR11_PRESERVATION.md).
9. [범위 편입 결정 기록(2026-09-29)](decisions/TOKEN_LAYER_AND_RIGHTS_SCALE_SCOPE_20260929.md) — #79 사용자 병합(`5cf4168`)으로 승인. 선택적 자체 토큰 계층과 확장형 권리·재고·검표 계층. 당시 설계·계획 문서화 한정이며 후속 조건부 범위는 [프로그램 로드맵 R-1~R-11](decisions/PROGRAM_ROADMAP_20260930.md)을 따른다. D-1~D-3의 잠금·해제 조건은 유지하며 범위 승인과 실행 시작을 분리한다. [개발계획 §18](DEVELOPMENT_PLAN.md#18-2026-09-29--선택적-자체-토큰-계층과-확장형-권리재고검표-계층의-범위-편입).
10. [.aiops/program.json](../.aiops/program.json) — 현재 노드 입력·canonical 의존성. [감사·병합 판정 표](aiops/PROGRAM_ASTRA_DELEGATION.md), [pending catalogue](decisions/PROGRAM_ROADMAP_20260930_PENDING.json), [확대 후보](aiops/PROGRAM_EXPANSION_20261002_KO.md) — 외부 선행·별도 채택·release 결정을 완료로 간주하지 않는다. 후보 집계 반영은 별도 채택 뒤 개발계획 §17에 따른다.

## Consumer surface boundaries

[Non-normative consumer surface inventory](status/CONSUMER_SURFACE_BOUNDARY_MAP.md)
distinguishes HTTP/SDK, commerce calculations, ticket sessions and reward/pool/
supply/collateral tools, with source citations, prerequisites and replay limits.
Pool references do not deduplicate accepted calls; synthetic observations are not
authenticated facts. Unsupported bindings remain NOT_BOUND and semantic SDK
consumers HOLD. [Builder validation and remaining delivery gates](../validation/2026-11-10-audit29-consumer-surface-boundary-map/README.md).

The [machine-readable consumer binding
index](status/COMMERCE_CONSUMER_BINDING_INDEX_V1.json) binds all 84 published
commands and the 13 read names to their pins, statuses and offline journey
evidence. BOOTSTRAP is not consumer acceptance; reads stay `NOT_BOUND`,
semantic SDK consumption stays `HOLD_SEMANTIC`, external `kix-commerce-apps`
expectations are `UNVERIFIED` and SD1 stays User-owned and `OPEN`.
[Builder validation and actual local results](../validation/2026-11-10-plan-commerce-consumer-binding-index/README.md).

The published read binding companion indexes the ten local-call point queries and
six resale fixture routes by manifest digest, method, path and query. Builder
validation records the offline lookup checks and grant boundaries.
[Published read bindings](status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json) ·
[Lookup validation](../validation/2026-11-28-plan-producer-read-binding-by-transport/README.md) ·
[Detached bundle validation](../validation/2026-11-29-plan-plan-producer-vendored-read-profiles/README.md) ·
[Verifier argument validation](../validation/2026-12-07-plan-producer-read-revision-selection/README.md) ·
[Explicit gate input validation](../validation/2026-12-07-plan-producer-explicit-gate-input/README.md).

The non-normative read-name coverage register accounts for all 13 owner-decided
read names (11 bound across `read-model-reference-1` and
`commerce-resale-read-transport-1`; `list_shows` and `list_bookings` `NOT_BOUND`
pending Astra decisions), notes `get_operation_recovery` as outside the 13, and
records the seven product screen needs as `NOT_BOUND` pending Product/Protocol
decisions.
[Read-name coverage record](status/COMMERCE_READ_NAME_COVERAGE_V1.md) ·
[Read-name coverage register](status/COMMERCE_READ_NAME_COVERAGE_V1.json).

The non-normative Commerce consumer interface map joins, without modifying, the
84-command write catalogue (28 `SEMANTIC_CONFORMANCE` fixture actions, 56
`HOLD_SEMANTIC`), the live `read-model-reference-1` 94-action catalogue (40
core, 44 FSM, 10 point queries; `grants: "none"`, `HOLD_SEMANTIC`), the 13
owner-decided reads (11 `BOUND`, 2 `NOT_BOUND`), the six
`commerce-resale-read-transport-1` routes (5 data routes plus
`get_operation_recovery` with `retry_granted: false`), the seven product screen
reads (`NOT_BOUND`), the 19 write pack families and 89 indexed read pairs, and
the missing-read rule refusing write-as-read substitution, cross-transport
swaps, or fallback. External `kix-commerce-apps` acceptance remains
`UNVERIFIED`.
[Commerce consumer interface map](status/COMMERCE_CONSUMER_INTERFACE_MAP_V1.md) ·
[Commerce consumer interface map JSON](status/COMMERCE_CONSUMER_INTERFACE_MAP_V1.json) ·
[Builder validation](../validation/2026-12-08-plan-commerce-consumer-interface-map/README.md).

The non-normative consumer read registry consistency join re-derives all 25
shared read adjudications (16 `BOUND`, 9 `NOT_BOUND`) from the four consumer
read records and resolves each only by its exact
`(manifest_sha256, method, path, query)` tuple against the single transport
index and the two pinned manifests and profiles. It requires the same
disposition, grant, stated request subject, and unbound owner, with blocker
clause sets non-empty and pairwise nested (the existing `list_shows` /
`list_bookings` wording variance is preserved, not reconciled). No status,
grant, binding, vector, contract, SDK, manifest, profile, `reference/**`,
`.aiops`, `docs/tasks` or locked kernel byte changes.
[Join record](status/CONSUMER_READ_REGISTRY_CONSISTENCY_V1.md) ·
[Join JSON](status/CONSUMER_READ_REGISTRY_CONSISTENCY_V1.json) ·
[Checker](../scripts/check_consumer_read_registry_consistency.py) ·
[Builder validation](../validation/2026-12-09-plan-producer-consumer-read-registry-consiste/README.md).

The four shared read names have paired fixture requests with the exact UTF-8
bytes each transport hashes.
[Query digest vectors](../sdk/conformance/vectors/commerce-read-query-digests.vectors.json) ·
[Query digest validation](../validation/2026-11-29-plan-producer-read-query-digests/README.md)

The crossed-envelope companion sends each of those eight requests unchanged to
both routes for its query. The eight intended calls return HTTP 200. The eight
crossed calls return HTTP 400 before dispatch.
[Crossed-envelope vectors](../sdk/conformance/vectors/commerce-crossed-read-envelopes.vectors.json) ·
[Crossed-envelope validation](../validation/2026-12-07-plan-producer-crossed-read-envelopes/README.md)

The presentation companion pins distinct UTF-8 digests for canonically equivalent
Hangul labels on both transports and checks the holder comparison against the
same transferred fixture right.
[Unicode digest vectors](../sdk/conformance/vectors/commerce-unicode-read-digests.vectors.json) ·
[Unicode digest validation](../validation/2026-12-06-plan-plan-producer-unicode-read-digests/README.md)

The missing-subject requests pin the complete refusal replies and verify zero
journal appends across both transports.
[Read refusal validation](../validation/2026-12-01-plan-producer-read-refusals-by-transport/README.md)

The readiness refusal companion covers all 16 published read bindings and
checks the journal bytes after each refusal.
[Readiness refusal validation](../validation/2026-12-03-plan-producer-read-readiness-refusals/README.md)

The recovery companion checks all 16 identity and watermark combinations and an
explicit false cut request against the pinned OpenAPI and socket-free resale gate.
[Recovery request-shape vectors](../sdk/conformance/vectors/commerce-recovery-request-shapes.vectors.json) ·
[Recovery request-shape validation](../validation/2026-11-30-plan-producer-recovery-request-shapes/README.md)

The recovery response companion checks three genuine replay replies and seven
detached single-field variants against the pinned OpenAPI response branches.
[Recovery response-shape validation](../validation/2026-11-30-plan-producer-recovery-response-shapes/README.md)

The recovery retention companion checks the published 128-receipt limit on one
socket-free gate. After write 129, both selectors for receipt 1 return bare
`UNKNOWN`, and the same cut still recovers receipts 2 and 129.
[Recovery retention vectors](../sdk/conformance/vectors/commerce-recovery-retention-boundary.vectors.json) ·
[Recovery retention validation](../validation/2026-12-01-plan-producer-recovery-retention-boundary/README.md)

The recovery identity companion checks the published 2,048-identity index limit
on one socket-free gate. Write 1,025 is accepted with its own receipt and a
covering `list_open_listings` cut, yet both selectors return bare `UNKNOWN`
because the full index has no entries for its identities. The same cut recovers
the exact first receipt of write 1,024 through either selector.
[Recovery identity-limit vectors](../sdk/conformance/vectors/commerce-recovery-identity-limit.vectors.json) ·
[Recovery identity-limit validation](../validation/2026-12-02-plan-plan-producer-recovery-identity-limit/README.md)

The single-identifier conflict companion verifies that only the untouched
original identifier can recover the first receipt after a conflicting write.
[Single-identifier conflict validation](../validation/2026-12-02-plan-producer-recovery-single-id-conflict/README.md)

The recovery generation companion verifies that matching identifiers on two
in-memory gates recover each gate's own first receipt with a local cut. An
exchanged cut returns bare `UNKNOWN` at the same journal position and clock.
[Recovery generation vectors](../sdk/conformance/vectors/commerce-recovery-generation.vectors.json) ·
[Recovery generation validation](../validation/2026-12-03-plan-plan-producer-recovery-generation/README.md)

The recovery selector identity companion crosses the same two identifier
strings in two accepted writes on one gate. Each selector recovers its own
first receipt when the submitted cut covers that write.
[Recovery selector identity vectors](../sdk/conformance/vectors/commerce-recovery-selector-identity.vectors.json) ·
[Recovery selector identity validation](../validation/2026-12-03-plan-producer-recovery-selector-identity/README.md)

The recovery source cuts companion checks first-receipt recovery on one gate
with resale and settlement watermarks at position 1 in the same generation.
Both selectors recover the first receipt with its source's cut and return
bare `UNKNOWN` with the other source's cut.
[Recovery source cuts vectors](../sdk/conformance/vectors/commerce-recovery-source-cuts.vectors.json) ·
[Recovery source cuts validation](../validation/2026-12-03-plan-producer-recovery-source-cuts/README.md)

The recovery action binding companion uses one post-commit settlement cut for
both writes. Each selector recovers the original `CAPTURED` or `COMMITTED`
receipt with its matching action and returns bare `UNKNOWN` with the crossed action.
[Recovery action binding vectors](../sdk/conformance/vectors/commerce-recovery-action-binding.vectors.json) ·
[Recovery action binding validation](../validation/2026-12-04-plan-producer-recovery-action-binding/README.md)

The read recovery isolation companion checks that successful and refused
settlement point reads preserve recovery of the first commit receipt by both
original identifiers. Identifiers supplied only to point reads return bare
`UNKNOWN` for that commit.
[Read recovery isolation vectors](../sdk/conformance/vectors/commerce-read-recovery-isolation.vectors.json) ·
[Read recovery isolation validation](../validation/2026-12-05-plan-producer-read-recovery-isolation/README.md)

The recovery source coverage companion checks both selectors on five
successful writes. Resale and settlement recover their first receipts.
Reservation, admission, and credit return bare `UNKNOWN` for a cut request
and with a live resale cut. All 20 reads preserve all five journals.
[Recovery source coverage vectors](../sdk/conformance/vectors/commerce-recovery-source-coverage.vectors.json) ·
[Recovery source coverage validation](../validation/2026-12-04-plan-producer-recovery-source-coverage/README.md)

The resale point response companion validates complete listing, right,
presentation and settlement replies against their pinned OpenAPI schemas.
[Point response vectors](../sdk/conformance/vectors/commerce-resale-point-responses.vectors.json) ·
[Point response validation](../validation/2026-11-30-plan-producer-resale-point-responses/README.md)

The settlement read phase companion pairs organizer reads by settlement ID
and by listing ID before binding, after binding, after capture, and after commit.
[Settlement read phase vectors](../sdk/conformance/vectors/commerce-settlement-read-phases.vectors.json) ·
[Settlement read phase validation](../validation/2026-12-04-plan-producer-settlement-read-phases/README.md)

The settlement subject collision companion checks which committed claim each
route selects when both requests supply the literal `list-1`.
[Settlement subject collision vectors](../sdk/conformance/vectors/commerce-settlement-subject-collision.vectors.json) ·
[Settlement subject collision validation](../validation/2026-12-06-plan-producer-settlement-subject-collision/README.md)

The settlement trade binding companion checks each of the three identifiers
in the qualified resale exception and the ordinary listing and trade ID match.
[Settlement trade binding vectors](../sdk/conformance/vectors/commerce-settlement-trade-binding.vectors.json) ·
[Settlement trade binding validation](../validation/2026-12-06-plan-producer-settlement-trade-binding/README.md)

The cross-transport watermark companion shows where consumers can reuse each
`accepted_through` returned by the two committed settlement reads.
[Cross-transport watermark vectors](../sdk/conformance/vectors/commerce-cross-transport-watermarks.vectors.json) ·
[Cross-transport watermark validation](../validation/2026-12-04-plan-producer-cross-transport-watermarks/README.md)

The resale point watermark companion checks current and earlier cuts, wrong-source
cuts, and same-position cuts from a second gate across the four published point reads.
[Point watermark vectors](../sdk/conformance/vectors/commerce-resale-point-watermarks.vectors.json) ·
[Point watermark validation](../validation/2026-12-01-plan-producer-point-read-watermarks/README.md)

The settlement watermark refusal pair submits the same genuine, altered, and
truncated cut to the settlement view and first-receipt recovery routes on one gate.
[Watermark refusal pair vectors](../sdk/conformance/vectors/commerce-watermark-refusal-pair.vectors.json) ·
[Watermark refusal pair validation](../validation/2026-12-05-plan-producer-watermark-refusal-pair/README.md)

The open-listings page companion checks that the new listing appears before the
buyer hold and that the page is empty after transfer. Both replies carry their
process-local watermarks. Detached replies check the 100-entry boundary and
the exact summary fields.
[Open-listings page vectors](../sdk/conformance/vectors/commerce-listing-page-schema.vectors.json) ·
[Open-listings page validation](../validation/2026-12-01-plan-producer-listing-page-schema/README.md)

The default listing page companion checks omitted and explicit limits at 20 and
21 accepted listings across two fixture shows, with IDs that sort in reverse
write order. [Default listing page vectors](../sdk/conformance/vectors/commerce-default-listing-page.vectors.json) ·
[Default listing page validation](../validation/2026-12-05-plan-producer-default-listing-page/README.md)

The filtered listing pages companion checks that buyer-held and cancelled rows
are skipped before the page limit. It uses the first page's live cursor to read
the remaining listing at the same resale snapshot.
[Filtered listing pages vectors](../sdk/conformance/vectors/commerce-filtered-listing-pages.vectors.json) ·
[Filtered listing pages validation](../validation/2026-12-06-plan-producer-filtered-listing-pages/README.md)

The listing page watermark companion checks which captured minimum cuts permit
the current page and which return HTTP 422 on the published resale route.
[Listing page watermark vectors](../sdk/conformance/vectors/commerce-listing-page-watermarks.vectors.json) ·
[Listing page watermark validation](../validation/2026-12-27-plan-producer-listing-page-watermarks/README.md)

[Consumer-binding CI wiring and local verification](../validation/2026-11-13-plan-consumer-binding-ci-guard/README.md)
records the existing checker's plain and self-test invocations in the unguarded
stdlib document-check step, including documentation-only and same-tree skips.
This identity guard does not qualify semantic consumption or close SD1.

The TypeScript SDK and the socket-free Python gate parser exercise the same
Commerce requests against the `bootstrap-2` schema. [Commerce envelope
conformance and builder evidence](../validation/2026-11-20-plan-bootstrap-commerce-envelope-conformance/README.md).

## BOOTSTRAP producer-qualification tuple

[Non-normative identity record](status/PRODUCER_QUALIFICATION_TUPLE_V1.md)
pins the current 84-command contract-only OpenAPI tuple (40 core + 44 FSM),
both OpenAPI documents, the generated SDK catalogue, generator, toolchain,
`bootstrap-2` profile/manifest/sidecar and conformance vectors, and maps every
command to its core/FSM source and gate route. The 13 owner-decided read names
stay `NOT_BOUND` because `read-model-reference` is not merged. Semantic SDK
consumption stays `HOLD_SEMANTIC`. The tuple records SD1 as `OPEN` with the
User. The record asserts identity only and makes no semantic, N/N-1,
production, audit or User approval claim.
[Builder evidence and actual local results](../validation/2026-11-10-plan-producer-qualification-tuple-bundle/README.md).
[HOLD and non-normative negative-control coverage and validation](../validation/2026-11-16-plan-producer-hold-negative-controls/README.md)
extends the checker's detached self-tests while preserving validation semantics
and all qualification statuses.
[Candidate read-query association coverage and local validation](../validation/2026-11-17-plan-producer-read-association-check/README.md)
derives ownership and kind from pinned fixture bodies and rejects coordinated
path/digest rebinding, preserving all qualification statuses and SD1 ownership.
[November SD1 verifier evidence and local validation](../validation/2026-11-19-plan-producer-sd1-evidence-handoff/README.md)
links the October stop, JunTae's authorization, the checked-in verifier and the §4 regression.
[Offline producer manifest verdicts and local validation](../validation/2026-11-20-plan-offline-manifest-verdicts/README.md)
covers the exact JSON verdicts and file preservation for Bootstrap-2 and the Commerce fixture manifest without Git access.
[Paired FSM extension digest verdicts](../validation/2026-11-25-plan-producer-extension-order-evidence/README.md)
records the observed diagnostic order for both revisions and JunTae's open §4 interpretation.
[Canonical producer manifest byte boundaries and local validation](../validation/2026-11-20-plan-producer-canonical-byte-edges/README.md)
covers Unicode key order, string escaping, safe-integer bounds and the parser's container depth limit.

## Local supply reconciliation

[Reusable subprocess client and explicit console mode](../reference/token_reward/README.md#reusable-supply-subprocess-client)
and [both-mode transcripts and builder validation](../validation/2026-11-10-plan-local-supply-live-console/README.md)
connect confirmed local requests to one CLI child per calculation, preserving
complete replies and fencing transport uncertainty. Synthetic calculation only;
policy remains UNDETERMINED — Astra/User. No runtime or capability-grade change.

[Terminal console usage](../reference/token_reward/README.md#local-supply-console)
and [file-free console transcripts and builder evidence](../validation/2026-11-09-plan-plan-local-supply-console/README.md)
cover explicit event composition, separately confirmed reporting and comparison
against the returned report. Synthetic calculation only; policy remains
UNDETERMINED — Astra/User, with non-author exact-head review and KTX/KIX CI pending.

[Usage](../reference/token_reward/README.md#local-supply-reconciliation) and
[builder evidence with file/stdin transcripts](../validation/2026-11-09-plan-local-supply-reconciliation-tool/README.md)
expose synthetic event reporting and supplied-report reconciliation through the
unchanged model. Reported alarms and `stop_payout` execute no action. Supply
policy and operational responses remain UNDETERMINED — Astra/User; no protocol
command, capability-grade change or runtime activation is implied.

## Local collateral assessment

[Calculator usage](../reference/token_reward/README.md#local-collateral-assessment)
and [builder evidence with CLI transcripts](../validation/2026-11-08-plan-local-collateral-assessment-tool/README.md)
cover the existing synthetic U2/TK-12 recognition calculation through JSON and
guided local input. No collateral adequacy, loan or legal approval is determined.
Asset selection, collateral ratios and legal enforceability remain unresolved;
capability grades, protocol commands and runtime activation are unchanged.

## Local commerce calculation console

[Bundle/leg structure guide](../reference/booking_resale_admission/README.md#revising-bundle-structure-and-payment-legs)
and [builder evidence](../validation/2026-11-10-plan-local-cart-structure-editor/README.md)
cover ordered insertion/removal/moves, complete leg replacement and separate
confirmed repricing/replanning/refund proposals. CALCULATION_ONLY;
executionAuthorized=false. Product policy remains UNDETERMINED — Astra/User;
legal/accounting treatment UNDETERMINED — User/designated advisers. Independent
review and exact-head CI remain required; no capability or stage-6 promotion.

[Draft editor evidence](../validation/2026-11-10-plan-local-commerce-draft-editor/README.md)
and the [draft editing guide](../reference/booking_resale_admission/README.md#editing-a-quote-request-draft)
cover ordered positional replacement, explicit version/expiry and separate
recalculation through the frozen driver. CALCULATION_ONLY; product policy remains
UNDETERMINED — Astra/User; no execution authority or stage-6 scope change.

[Exact decimal-entry evidence](../validation/2026-11-10-plan-local-commerce-decimal-entry/README.md)
and the [console guide](../reference/booking_resale_admission/README.md#exact-decimal-entry)
cover explicitly selected decimal quote and payment-leg inputs, caller-supplied
asset metadata, exact atom previews and separate calculation consent. Calculation-only;
product policy remains UNDETERMINED — Astra/User and capability grades are unchanged.

[Guided refund line picker evidence](../validation/2026-11-09-plan-local-refund-line-picker/README.md)
and the [console guide](../reference/booking_resale_admission/README.md#commerce-calculation-console)
cover returned quote rows, exact atom strings, literal ID selection and separate
refund calculation confirmation. Explicit JSON selection remains available.
Calculation-only; refund policy remains UNDETERMINED — Astra/User and
legal/accounting treatment UNDETERMINED — User/designated advisers; grades unchanged.

[Guided bundle quote composition evidence](../validation/2026-11-09-plan-plan-local-bundle-quote-composer/README.md)
and the [console guide](../reference/booking_resale_admission/README.md#commerce-calculation-console)
cover explicit multi-line synthetic quotes with ordered discounts, guided payment
legs and original-route refund proposals. Calculation-only; policy remains
UNDETERMINED and capability grades are unchanged.

[Guided split-payment entry evidence](../validation/2026-11-08-plan-local-split-payment-entry/README.md)
and the [extended console guide](../reference/booking_resale_admission/README.md#commerce-calculation-console)
cover explicit synthetic leg composition, preview and separate submission.
Calculation usability only; capability grades and policy decisions are unchanged.

[Console guide](../reference/booking_resale_admission/README.md#commerce-calculation-console)
and [builder evidence](../validation/2026-11-08-plan-plan-local-commerce-calculation-console/README.md)
cover explicit synthetic quote, payment-plan and selected-line reversal calculations
through the unchanged local driver. No booking, settlement or execution authority.

## Local reward subprocess client

[Fixture-free guided opening balances](../reference/token_reward/README.md#fixture-free-guided-reward-initialization)
and [builder coverage, transcripts and offline checks](../validation/2026-11-10-plan-local-reward-guided-init/README.md)
cover explicit five-pool input, complete preview/confirmation and a startup-only
input acknowledgement before business requests. Synthetic scenarios only; no
funding, token issuance or policy values. Review and exact-head CI remain pending.

[Reward client guide](../reference/token_reward/README.md#live-subprocess-client)
and [2026-11-06 builder evidence](../validation/2026-11-06-plan-local-reward-stdio-client/README.md)
cover one explicitly launched synthetic in-memory child, response-derived reads
and transport fencing. No policy decision, activation or independent review is implied.

## 계약 전용 OpenAPI

[계약 전용 OpenAPI](contracts/openapi/README.md)는 `reference/v0.3-rc1/protocol_contract.json`의 로컬 호출 명령과 FSM `REPLAYABLE` 명령을 담은 OpenAPI 3.1 핀이다. 그 핀은 라이브 서버를 선언하지 않고, 운영 엔드포인트도 없다. 같은 84개 명령과 같은 로컬 호출 경로를 루프백에서 부르는 비운영 통합 관문이 따로 있다. 공개 호스트·실 PG·KYC·공연장·은행 연동이 아니며, 로컬 HTTP 성공은 운영 승인이 아니다. 선택적 로컬 파일 저널과 재시작 재생은 [준비 런타임 경계](contracts/READINESS_RUNTIME.md)에 적는다. 그 저장은 프로토콜 정본이 아니고, 공개 배치·운영 적합·외부 연동의 승인이 아니다.

`reference/v0.1/KIX_프로토콜_통합명세_v0.1.md` §9.1의 “HTTP 서버·OpenAPI 서비스는 아직 없다”는 그 명세를 쓰던 시점의 기록이다. 그 파일은 당시 패키지 해시에 묶인 역사 증거라 본문을 고치지 않았다. 예매·리셀·검표 목과 신용 목의 “HTTP 서버는 없다”는 각 목 함수에 대한 설명으로 그대로 둔다.

비운영 TypeScript 0.x 클라이언트는 [sdk/README.md](../sdk/README.md)에 있고, 계약 전용 OpenAPI에서 다시 생성한다. manifest-v1과 BOOTSTRAP profile은 [contracts/sdk/COMPATIBILITY_MANIFEST_V1.md](contracts/sdk/COMPATIBILITY_MANIFEST_V1.md)가 정한다. 이 산출물은 안정 1.0·공개 배포·운영 적합이 아니다.

## 청사진 색인 — 설계 제안, 승인·구현 아님

아래 두 청사진은 2026-09-29 범위 편입([결정 기록](decisions/TOKEN_LAYER_AND_RIGHTS_SCALE_SCOPE_20260929.md))의 설계 제안이다. 구현·배포·발행을 승인하지 않으며, 후속 작업 정의는 작업문서가 아니다.

| 청사진 | 다루는 것 | 상태 |
|---|---|---|
| [선택적 자체 토큰 발행·운영 계층](blueprints/optional-native-token-v1/README.md) | 용도별 채택 평가, 필수 불변식, Sui 표준 대조, 공급·분배, 경제적 연결, 권한, 거래 결합, 활성화 단계, TIX 자료 등급 | 구체 설계·구현 미완료 |
| [확장형 권리·재고·검표 계층](blueprints/rights-scale-v1/README.md) | 16슬롯 변경 영향 지도, 구조 대안 비교와 권고, 필수 안전 조건, ZK 현재성 설계, 검증 규모 계획 | 설계 제안. 16슬롯 참조 프로파일은 회귀 기준으로 보존 |

닫힌 미병합 [PR #35](https://github.com/BeautifulMind-JT/kix-protocol/pull/35)의 금융·플랫폼 청사진은 이 색인의 항목이 아니다. 역사적 설계 자료로만 참고한다.

## 2026-10-08 병합 문서 색인 — 초안·결정 초안·ADR

이 절은 문서의 위치만 안내한다. 승인 문서가 아니며, 확정 조건은 그 문서가 정한다.

| 문서 | 다루는 것 | 상태(문서가 스스로 적은 대로) |
|---|---|---|
| [어댑터 전송·이벤트·결제·operation 정체성](contracts/ADAPTER_EVENT_IDENTITY.md) | 전송·원문 증거·이벤트·결제·경제 operation의 묶음 | 계약 초안 0.1. 구현·schema·wire 아님 |
| [조회·목록 쿼리](contracts/READ_MODEL_QUERIES.md) | 상거래 표면의 조회·목록 의미 | 초안 0.1. 와이어 본문·카탈로그 삽입 없음 |
| [AI 위임 권한](contracts/AI_DELEGATION_AUTHORITY.md) | 조회·제안·실행 권한. 오프라인 목의 술어 | 초안 0.1. 실행을 켜지 않음. 목은 `reference/ai_delegation/`. [§0·§7 후속 검증](../validation/2026-10-26-plan-aid-contract-map-partial-closure/README.md). [§7 검사 순서 소유자 결정 위치 기록(2026-11-18)](decisions/AI_DELEGATION_CHECK_ORDER_OWNER_DECISION_20261118.md)(위치만. 새 결정이 아니다) |
| [1차 발행 가격·수수료](contracts/MOVE_PRIMARY_ISSUANCE_PRICE_FEE.md) | 1차 발행의 구조·바인딩·산술·사건 의미 | 초안 0.1. 가격·수수료 값은 정하지 않음 |
| [확장 권리 프로파일](contracts/RIGHTS_SCALE_PROFILE.md) | 확장 프로파일 계약 | 0.2 (초안). 미검토·미측정 |
| [RS-0 결정 기록](decisions/RIGHTS_SCALE_RS0_DECISION_20261008.md) | 권리 확장의 객체·재고 권위 | 결정 초안. 확정 조건은 그 문서가 정한다 |
| [RS-1 착수 권한 기록](decisions/RIGHTS_SCALE_RS1_AUTHORIZATION_20261013.md) | RS-1 공개 경로의 초안 0.1 기준 구현 착수 | owner 결정 기록. 구현 착수 권한만 적으며 프로파일 초안 상태는 바꾸지 않음 |
| [RS-1 owner 답변 원문](decisions/archive/rs-1.decision_answer.md) | RS-1 착수 권한 기록 §4가 보존하는 owner 답변 원문 | 그 문서가 스스로 적은 대로: "Appended verbatim from the task input." RS-1 병합(#180) 후 이동; Astra 게이트 기록은 이 트리에 없음. 보존 규칙(§2)에 따라 아카이브에 있으며 내용 불변 |
| [루프백 관문의 브라우저 접근](decisions/GATE_BROWSER_ACCESS_DECISION_20261008.md) | 브라우저가 루프백 관문에 닿는 방식의 비교 | "채택 제안"(그 문서의 표현). 관문 코드 변경 없음 |
| [I12 절단 증명](decisions/CUT_PROOF_I12_20261008.md) | C_g/H_g 절단, 옛 작성자 차단, 미발행 약정 보존 | 증명 초안, 사용자 병합 때에만 효력. I12는 미완결 |
| [ADR-0002](adr/0002-token-layer-scope-and-limits.md) | 선택적 자체 토큰 계층의 범위·한계 | ADR (제안 기록). 범위·한계 기록이며 잠금 해제 아님 |
| [토스 수단 확장 검토](reviews/TOSS_METHOD_EXPANSION_REVIEW.md) | 토스 내 간편결제·가상계좌의 차이 | 문서 전용 검토 (2026-10-05) |
| [공개 엔드포인트 준비 계획](operations/PUBLIC_ENDPOINT_READINESS_PLAN.md) | 공개 운영 엔드포인트를 열기 전의 조건 | 문서 전용 계획. 공개 엔드포인트 잠금 닫힘 유지 |
| [현재 capability register](status/CURRENT_CAPABILITY_REGISTER.md) | 경로별 근거 색인 | 행별 위치 동기화 기준: TL·catalogue·SDK `eb14da2a6c5b5366cd4aed855bd453dcb4d79a42`(2026-10-09), TL-3 onchain·TL-4 `5e20a467160148ad5c2debfe357dfb8da084a30a`(2026-10-09), 비-TL 잔여 행 `3ce6e4975b7f439d67482451bb47a22c940add26`(2026-10-12), TL-L/TL-5 `aba875635f682bb9914e0dee016ced58e130cc04`(2026-10-13), K2·RS-1·RS-2·RS-3a·RS-3b·EV-V5/EV-DELEG/EV-RS `ced0e2f42c0491753db91acf87bd61574eb37ce4`(2026-10-14), RS-4 `ea867668696d6b1114a443d0fe4e840d96b948f6`(2026-10-16), RS-0·RS-5 / testnet keys·P AI delegation `aca49f6e5498291c1f221185df1ee5cdbf333342`(2026-10-16), EV-SET·EV-CREDIT·EV-IR·EV-BRA·F04·P Wave5 credit `244595db1524cbb1a01148baa07d6d28cd1b8dc6`(2026-10-17), EV-READY `08b317e5096893432116e41c8312697793500cfe`(2026-10-18), EV-BRA·EV-V5·EV-READY·RS-0·RS-3a·RS-3b·RS-4·TL-3 offchain·TL-4와 RS/TL evidence-map 안내·checker 목록 `01a86f66f1a2a0de98ae00f89e49d45ec07ec8da`(2026-10-20), EV-SET·EV-READY·EV-V5·K1·K2·K5·P AI delegation·RS-4·TL-3 offchain·protocol read projection evidence와 evidence-map 안내·checker 목록 `a114b5bd67164dd1264bc4ad838566809b5bc0b4`(2026-10-21), EV-RS·EV-READY·EV-V5·EV-BCS와 evidence-map 안내·checker 목록 `f6558996c611f74b88c60928f5b285c553303c14`(2026-10-22), RS-4·K5·EV-RS와 evidence-map 안내·checker 목록 `2393988eeca984f12f0819ac56b6870be1a5832f`(2026-10-23), EV-READY·EV-BRA·EV-SET·EV-CREDIT·RS-4와 checker 목록 `c7b470fc39ad6f6aa6ad59c18b5595cde41a7200`(2026-10-23), EV-RS·TL-3 offchain `7327a00a68ef6efa81a795173af5e4572ccd90ef`(2026-10-24), EV-BRA·EV-SET·EV-CREDIT·TL-3 offchain·P AI delegation `d6a6a10f3f5fbaf31f54ad676a9b5e36c0e3d313`(2026-10-25). 그 외 행은 2026-10-06 `2554173` 스냅샷 |

[현재 capability register](status/CURRENT_CAPABILITY_REGISTER.md)의 위치 동기화 기준은 행별로 다르다. TL·catalogue·SDK 행은 `eb14da2a6c5b5366cd4aed855bd453dcb4d79a42`(2026-10-09), TL-3 onchain·TL-4 행은 `5e20a467160148ad5c2debfe357dfb8da084a30a`(2026-10-09), 비-TL 잔여 행은 `3ce6e4975b7f439d67482451bb47a22c940add26`(2026-10-12), TL-L/TL-5 행은 `aba875635f682bb9914e0dee016ced58e130cc04`(2026-10-13), K2·RS-1·RS-2·RS-3a·RS-3b와 새 EV-V5·EV-DELEG·EV-RS 행은 `ced0e2f42c0491753db91acf87bd61574eb37ce4`(2026-10-14) 기준이고, RS-4 L1→L2→L3 행은 `ea867668696d6b1114a443d0fe4e840d96b948f6`(2026-10-16) 기준이고, RS-0·RS-5 / testnet keys·P AI delegation 행은 `aca49f6e5498291c1f221185df1ee5cdbf333342`(2026-10-16) 기준이고, EV-SET·EV-CREDIT·EV-IR·EV-BRA·F04·P Wave5 credit 행은 `244595db1524cbb1a01148baa07d6d28cd1b8dc6`(2026-10-17) 기준이고, EV-READY 행은 `08b317e5096893432116e41c8312697793500cfe`(2026-10-18) 기준이고, EV-BRA·EV-V5·EV-READY·RS-0·RS-3a·RS-3b·RS-4·TL-3 offchain·TL-4 행과 RS/TL evidence-map 안내·checker 목록은 `01a86f66f1a2a0de98ae00f89e49d45ec07ec8da`(2026-10-20) 기준이고, EV-SET·EV-READY·EV-V5·K1·K2·K5·P AI delegation·RS-4·TL-3 offchain·protocol read projection evidence 행과 evidence-map 안내·checker 목록은 `a114b5bd67164dd1264bc4ad838566809b5bc0b4`(2026-10-21) 기준이고, EV-RS·EV-READY·EV-V5·EV-BCS 행과 evidence-map 안내·checker 목록은 `f6558996c611f74b88c60928f5b285c553303c14`(2026-10-22) 기준이고, RS-4·K5·EV-RS 행과 evidence-map 안내·checker 목록은 `2393988eeca984f12f0819ac56b6870be1a5832f`(2026-10-23) 기준이고, EV-READY·EV-BRA·EV-SET·EV-CREDIT·RS-4와 checker 목록은 `c7b470fc39ad6f6aa6ad59c18b5595cde41a7200`(2026-10-23) 기준이고, EV-RS·TL-3 offchain 행은 `7327a00a68ef6efa81a795173af5e4572ccd90ef`(2026-10-24) 기준이다. EV-BRA·EV-SET·EV-CREDIT·TL-3 offchain·P AI delegation 행은 `d6a6a10f3f5fbaf31f54ad676a9b5e36c0e3d313`(2026-10-25) 기준이다. 나머지는 2026-10-06 `2554173` 스냅샷이다.

같은 날짜의 검증 기록:

- [k-stage4-local-exploration](../validation/2026-10-08-k-stage4-local-exploration/README.md) — 탐색 자료, 제품 SLO·backend 채택·우열 아님. 비교표 정본은 개발계획 §9.
- [ai-delegation-contract-mock](../validation/2026-10-08-ai-delegation-contract-mock/README.md) — 오프라인 목 시험 기록.
- [k1-adapter-event-identity](../validation/2026-10-08-k1-adapter-event-identity/README.md) — 초안 증거 기록.
- [k1-evidence-close](../validation/2026-10-08-k1-evidence-close/README.md) — 첫 묶음 통합 검토·증거 마감 기록. 수명 입력 반영과 고정 환경 성능 반복은 미완결로 둔다.

## 2026-10-09 병합 문서 색인 — 계약·결정·기록

이 절은 문서의 위치만 안내한다. 승인 문서가 아니며, 확정 조건은 그 문서가 정한다.

| 문서 | 다루는 것 | 상태(문서가 스스로 적은 대로) |
|---|---|---|
| [v5 crate 설계 결정](decisions/STAGE2_V5_CRATE_DESIGN_DECISION_20261008.md) | 종결·슬롯 해제·기록 회수·review 해제·색인을 잠금 v4 밖에 둘 새 crate | 설계 결정 제안. 사용자 병합 때에만 효력. 구현 없음 |
| [백엔드 채택 결정 제안](decisions/BACKEND_ADOPTION_PROPOSAL_20261009.md) | 5단계에 쓸 로컬·비운영 backend, 또는 아직 없음 | 결정 제안, 사용자 병합 때에만 효력, 구현 없음 |
| [통합 (a) 잔여 공수 재산정](decisions/INTEGRATION_A_REESTIMATE_20261009.md) | PR #11 저널 통합 (a)의 잔여 계획 인일. 대상은 잠금 v4, 계획된 v5 crate, 5단계 로컬 PostgreSQL | 추정 기록. 결정이 아님. (a)·R2·저널·저장을 승인하지 않음 |
| [통합 (a) 결정 제안](decisions/INTEGRATION_A_DECISION_PROPOSAL_20261009.md) | PR #11 저널 통합 (a)를 지금 할지, 한다면 잠금 v4·v5 프레임 저널·v5와 로컬 PostgreSQL 중 어디인지 | 결정 제안, 사용자 병합 때에만 효력, 구현 없음. 문장 수정 없이 병합하면 DEFERRED |
| [OpenAPI 카탈로그 승격 — 소유자 결정 위치 기록](decisions/OPENAPI_CATALOGUE_PROMOTION_OWNER_DECISION_20261009.md) | 2026-10-09 소유자 결정(JunTae)이 인용되는 위치와 네 항목의 산출물 포인터 | 상태: 위치 기록. 결정을 새로 만들지 않는다. 검토됨으로 표시하지 않는다. |
| [정산·예매/리셀/검표·F04 정책 심화 — 소유자 결정 위치 기록](decisions/POLICY_DEEPENING_OWNER_DECISION_20261009.md) | 2026-10-09 소유자 결정(JunTae)이 정산(L0/W0/R0/S0/T0/B0/P0), 예매·리셀·검표(선택지 A), F04(선택지 A) 계약에서 인용되는 위치 | 상태: 위치 기록. 결정을 새로 만들지 않는다. 검토됨으로 표시하지 않는다. |
| [F04 실자금 해제 조건](decisions/F04_REAL_FUNDS_LIFT_CRITERIA_20261009.md) | 실제 여신 잠금을 풀자는 제안이 갖춰야 할 조건 목록(법률·자본·위험·운영·승인) | Status: proposed. This is a User decision document. It takes effect only when the User merges it …. 조건 목록 채택은 해제가 아니며 잠금은 그대로다 |
| [토스 sandbox 적합성 계획](operations/TOSS_SANDBOX_CONFORMANCE_PLAN.md) | 실 PG 호출 전에 필요한 Toss sandbox 적합성 증거의 시험 사례, 필요한 토스 답변, 증거 기록 위치 | 문서 전용 계획. 호출·자격 증명 없음. sandbox 증거는 실자금 잠금을 열지 않음 |

같은 날짜의 검증 기록:

- [k-a-reestimate](../validation/2026-10-09-k-a-reestimate/README.md) — 2026-10-09 통합 (a) 잔여 공수 재산정 기록. 계획용 추정이며 착수 승인이 아니다.
- [k-a-integration-decision](../validation/2026-10-09-k-a-integration-decision/README.md) — 2026-10-09 통합 (a) 결정 제안 기록. 권고는 실행하지 않음. 사용자 병합 때에만 효력.
- [openapi-catalogue-promotion](../validation/2026-10-09-openapi-catalogue-promotion/README.md) — Evidence for the contract-only catalogue promotion of the 44 FSM `REPLAYABLE` commands.
- [read-model-reference](../validation/2026-10-09-read-model-reference/README.md) — Point-query catalogue, loopback, and SDK evidence.
- [audit2-gate-browser-access-test-determinism](../validation/2026-10-09-audit2-gate-browser-access-test-determinism/README.md) — Test harness only.
- [k2-retention-proposal](../validation/2026-10-09-k2-retention-proposal/README.md) — Document only. No code, no new tests, no duration numbers, no new protocol command.
- [toss-sandbox-conformance-plan](../validation/2026-10-09-toss-sandbox-conformance-plan/README.md) — Document only. No Toss call, no credential, no new test, no new protocol command.
- [k-stage4-adoption-decision](../validation/2026-10-09-k-stage4-adoption-decision/README.md) — Document only. No code, no new tests, no backend implementation, no second comparison table, no SLO or cost numbers.
- [ci-wire-token-reward-suite](../validation/2026-10-09-ci-wire-token-reward-suite/README.md) — No new tests and no policy values. No independent verification of TK-4, TK-7, TK-8, TK-12, or V6.
- [tl-4-token-layer-verification](../validation/2026-10-09-tl-4-token-layer-verification/README.md) — No independent verification. No production endpoint, public host, real payment, KYC, bank, or venue call. No Sui testnet or mainnet. … It does not close the blueprint TL-4 acceptance line that asks for independent verification of TK-1 through TK-9 with no open blockers.
- [f04-real-funds-lift-criteria](../validation/2026-10-09-f04-real-funds-lift-criteria/README.md) — Document only. No code, no new tests, no policy numbers, no new protocol command.
- [audit3-openapi-promotion-owner-decision-record](../validation/2026-10-09-audit3-openapi-promotion-owner-decision-record/README.md) — Pointer record only. No new authorisation, no contract edit, no code, no new protocol command.
- [tl-5-decision](../validation/2026-10-09-tl-5-decision/README.md) — Document only. No code, no new tests, no policy numbers, no new protocol command. Criteria for testnet, mainnet, and issuance. They stay locked. The recommendation is not acted on.

## 2026-10-09 병합 문서 색인 — 토큰 계층(TL)

이 절은 문서의 위치만 안내한다. 승인 문서가 아니며, 확정 조건은 그 문서가 정한다.

| 문서 | 다루는 것 | 상태(문서가 스스로 적은 대로) |
|---|---|---|
| [토큰 역할·공급 (TL-0)](contracts/TOKEN_ROLE_AND_SUPPLY.md) | 역할 등급, 표현 선택지, 공급 술어 | 상태: 제안. 효력은 사용자가 이 문서를 병합할 때에만 생긴다 (로드맵 §1). |
| [토큰 가격원 기록](decisions/TL_PRICE_SOURCE_NOT_NEEDED_20261009.md) | 가격원이 이 권고 아래 필요하지 않다는 기록 | 상태: 기록. 가격원 계약의 초안이 아니다. |
| [토큰 권한·수명 (TL-1)](contracts/TOKEN_AUTHORITY_AND_LIFECYCLE.md) | 권한 분리, 키 사건, 정지·업그레이드 수명 | 상태: 제안. 효력은 사용자가 이 문서를 병합할 때에만 생긴다 (로드맵 §1). |
| [ADR-0003](adr/0003-coin-tix-lock-localnet-re-ruling-request.md) | coin/TIX 잠금의 localnet 재결정 요청 | Status: proposed. This is a User decision document. … Writing this file does not lift the lock. |
| [TL-2는 열리지 않음](decisions/TL2_DOES_NOT_OPEN_20261009.md) | TL-2가 열리지 않는다는 기록 | 상태: 기록. 패키지가 아니다. |
| [token_reward 참조](../reference/token_reward/) | 보상–거래 결합의 오프라인 참조 술어 | Offline reference predicates for reward–transaction coupling. |
| [외부 검토 질문서](status/TOKEN_LEGAL_REVIEW_BRIEF_KO.md) | 법률·회계·세무·금융 질문서 | 상태: 질문서만이다. 전송하지 않았다. … 검토됨으로 표시하지 않는다. |
| [TL-3 on-chain은 열리지 않음](decisions/TL3_ONCHAIN_DOES_NOT_OPEN_20261009.md) | TL-3 온체인 부분이 열리지 않는다는 기록; Move 패키지·보상 기록 스키마 없음 | 상태: 기록. 패키지가 아니다. 효력은 사용자가 이 기록을 병합할 때에만 생긴다. 작성자가 빌더이므로 독립 검토가 아니고, 비작성자 exact-HEAD 검토가 아니다 … 검토됨으로 표시하지 않는다. |
| [TL-4 위협 모델](decisions/TL4_THREAT_MODEL_20261009.md) | 오프체인 토큰 계층의 위협 모델과 작성자 측 하네스; 패키지가 필요한 술어는 NOT VERIFIABLE | 상태: 기록, 작성자=빌더, 독립 검토 아님. 패키지가 아니다. 효력은 사용자가 이 기록을 병합할 때에만 생긴다. 작성자가 빌더이므로 독립 검토가 아니고, 비작성자 exact-HEAD 검토가 아니다 … 검토됨으로 표시하지 않는다. 자기 검토를 독립 PASS로 세지 않는다. |
| [TL-5 운영 활성화 결정 제안](decisions/TL5_ACTIVATION_DECISION_PROPOSAL_20261009.md) | testnet 배포, mainnet 배포, 발행의 조건 목록 | Status: proposed. This is a User decision document. It takes effect only when the User merges it. 조건 목록을 채택해도 활성화가 아니며 세 관문은 잠긴 채로 남는다. |

## 2026-10-13 색인 보정 — 위치 안내만

이 절은 문서의 위치만 안내한다. 승인 문서가 아니며, 확정 조건은 그 문서가 정한다.

| 문서 | 다루는 것 | 상태(문서가 스스로 적은 대로) |
|---|---|---|
| [RS-0 검토 자료 묶음](status/RS0_REVIEW_PACK.md) | RS-0 프로파일·결정 기록의 Astra 검토를 위한 명제·가정별 근거 대응표와 열린 항목 | 빌더 작성 검토 자료. 검토·수락·상태 변경·rs-1 해제 아님 |
| [정산 분배 F01–F03 목 계약](contracts/SETTLEMENT_DISTRIBUTION_F01_F03.md) | Wave 3 정산 mock 술어와 §7 정책 선택지 | 목 계약. F01·F02·F03·P04는 설계중 그대로. §7 권고 0.3 |
| [예매·리셀·검표 게이트 목 계약](contracts/BOOKING_RESALE_ADMISSION_GATES.md) | Wave 4 예매·리셀·검표 mock 술어와 수락 상태 기계 | 목 계약. B01–B05, R01–R05, P03은 설계중 그대로. §7 초안 0.2 |
| [여신·신용 선지급 F04 목 계약](contracts/CREDIT_ADVANCE_F04.md) | Wave 5 F04 mock 술어 | 목 계약. mock/sim only. F04·E06은 설계중 그대로 |
| [k-stage5-durable-tx 기록](../validation/2026-10-13-k-stage5-durable-tx/README.md) | 채택된 로컬·비운영 PostgreSQL 17.11 위 영속 거래·adapter inbox/outbox·항목별 webhook 정규화·예산의 `durable/` 계층 | 로컬 구현·acceptance 기록. 잠금 v4 밖, 운영 플래그 false 그대로. exact-head CI·비작성자 검토·사용자 병합 전이며 운영 준비를 주장하지 않음 |
| [조회 원천 지도](contracts/READ_MODEL_SOURCE_MAP.md) | 승인된 13개 조회 이름의 소스 표면·보존 술어·카탈로그 기작 | 입력 자료. 결정·구현·카탈로그 변경 없음 |
| [I12 검토 자료 묶음](status/I12_REVIEW_PACK.md) | 절단 증명의 명제 P1–P4·가정 A1–A10별 기존 근거 대응표 | 빌더 작성 검토 자료 묶음. 독립 검토·수락·상태 변경 아님. I12는 미완결 |

## 2026-10-13~15 병합 기록 색인 — 위치 안내만

이 절은 문서·기록의 위치만 안내한다. 승인 문서가 아니며, 확정 조건은 그 문서가 정한다.

| 기록 | 다루는 것 | 상태(기록이 스스로 적은 대로) |
|---|---|---|
| [k-stage2-v5-impl 기록](../validation/2026-10-13-k-stage2-v5-impl/README.md) | 잠금 v4 밖 새 in-memory v5 커널 slice | This record claims `merge-ready` for nothing; the node state is implementation complete locally, awaiting exact-head CI, non-author review, Astra's architecture audit and the user merge. |
| [rs-1-public-path 기록](../validation/2026-10-14-rs-1-public-path/README.md) | 확장 프로파일 공개 경로 Move 패키지·모델·localnet | `docs/contracts/RIGHTS_SCALE_PROFILE.md` stays draft (`초안`) until Astra review at the RS-1 ARCHITECTURE gate. |
| [rs-1-issuercap-probe 기록](../validation/2026-10-14-rs-1-issuercap-probe/README.md) | `IssuerCap` 동시 사용 직렬화 localnet 프로브 | This node records the measured fact; it does not pick an option, and the cap-split RS-C01 test remains closed until that choice is made. |
| [rs-2-private-path 기록](../validation/2026-10-14-rs-2-private-path/README.md) | 루트 규칙·depth-10 회로·Verifier·manifest v2 | **Everything here is a localnet fixture.** |
| [rs-3a-delegation-primitives 기록](../validation/2026-10-14-rs-3a-delegation-primitives/README.md) | 페이지 단위 grant·GrantControl·회수 cut | **Everything here is a localnet fixture.** |
| [rs-3b-delegated-exec 기록](../validation/2026-10-14-rs-3b-delegated-exec/README.md) | 페이지↔커널·GA 카운터 대응 in-memory crate | No delegated execution is enabled (`runtime/ARCHITECTURE.toml` keeps `delegated_execution_enabled = false` and the architecture verifier still passes). |
| [docs-index-check-validation-records 기록](../validation/2026-10-15-docs-index-check-validation-records/README.md) | `validation/*/README.md`의 색인 연결 검사 추가 | This record extends a checker and its allowlist only; it retroactively indexes no historical record, raises no evidence grade, and marks nothing reviewed or operational. |
| [rs-4-l1-load 기록](../validation/2026-10-15-rs-4-l1-load/README.md) | 1,024-slot 단계 부하 localnet 측정 — 공개·비공개·위임 경로 분리 | **Everything here is exploration data.** |
| [kix-kernel-v5](../runtime/crates/kix-kernel-v5/README.md) | 새 in-memory v5 커널 crate | It is not a durable service, a storage engine, or a production runtime. |
| [kix-delegated-exec](../runtime/crates/kix-delegated-exec/README.md) | 위임 실행 map crate | It is not a service, not a chain client, not a storage engine, and not a production runtime. |

## 2026-10-16 결정 제안 색인 — 위치 안내만

이 절은 문서의 위치만 안내한다. 승인 문서가 아니며, 확정 조건은 그 문서가 정한다.

| 문서 | 다루는 것 | 상태(문서가 스스로 적은 대로) |
|---|---|---|
| [Sui testnet 키 관리 결정 제안](decisions/TESTNET_KEY_MANAGEMENT_DECISION_PROPOSAL_20261016.md) | 장래 testnet 배포가 필요로 할 키 보관, 교체, 사고 대응, 운영 주체의 형태 | Status: proposed. This is a User decision document. It takes effect only when the User merges it. 키도 비밀도 만들지 않고 배포하지 않으며 testnet 잠금은 잠긴 채로 남는다. |
| [위임 실행 활성화 결정 제안](decisions/AI_DELEGATION_EXECUTION_DECISION_PROPOSAL_20261016.md) | 위임 실행을 언제, 어떤 선행조건·I11 한도·회수 보장으로 켤 수 있는지의 형태 | Status: proposed. This is a User decision document. It takes effect only when the User merges it. 위임 실행은 꺼진 채로 남고 한도·이름·기간 값은 비어 있다. |
| [AI 위임 계층 매트릭스](status/AI_DELEGATION_LAYER_MATRIX.md) | AI 위임 계약 §6의 DLG-01..DLG-36 각각에 대해 목 시험, 체인 grant, executor map, readiness wrap이 담은 것 | Builder-authored map, not a review or acceptance. 어느 계층도 충분하다고 평가하지 않으며 인용된 소스 밖의 실행·한도·회수 보장을 주장하지 않는다. |
| [RS 술어 증거 지도](status/RS_PREDICATE_EVIDENCE_MAP.md) ([검증 기록](../validation/2026-10-16-rs-predicate-evidence-map/README.md)) | 권리 확장 프로파일 §8의 RS-C01..RS-C17과 §9의 RR-1..RR-6 각각에 대해 지금 있는 Move 시험, Python 모델 시험, Rust 메모리 시험, localnet 기록 | Builder-authored map, not a review or acceptance. Astra 아키텍처 검토가 아니며 등급을 올리지 않고 운영 수는 0으로 남는다. 어떤 간극도 닫지 않는다. |
| [RS 영향표 증거 지도](status/RS_IM_EVIDENCE_MAP.md) ([검증 기록](../validation/2026-10-17-rs-im-evidence-map/README.md)) | 권리 확장 프로파일 §12의 영향표 IM-01..IM-30 각각에 대해 처리 단어(유지·변경·새 프로파일·손대지 않음)와 지금 있는 Move 시험, Python 모델 시험, Rust 시험, localnet 기록, 손대지 않은 파일의 증거 | Builder-authored map, not a review or acceptance. Astra 아키텍처 검토가 아니며 등급을 올리지 않고 운영 수는 0으로 남는다. 어떤 간극도 닫지 않는다. |
| [계약 오류 코드 커버리지](status/CONTRACT_ERROR_CODE_COVERAGE.md) ([검증 기록](../validation/2026-10-18-contract-error-code-coverage/README.md), [FSM 확장 기록](../validation/2026-10-19-bra-fsm-error-code-coverage/README.md), [예약 §9 기록](../validation/2026-10-23-bra-section9-error-code-coverage/README.md)) | 정산·예매/리셀/입장·F04·AI 위임 계약의 오류 코드 표 일곱 개(세 FSM 추가 표 포함)와 예약 §9 인라인 표의 승인된 10개 코드 각각에 대해 목·FSM이 던지는 자리와 그 코드를 이름으로 대는 시험 | Builder-authored map, not a review or acceptance. Astra 아키텍처 검토가 아니며 등급을 올리지 않고 운영 수는 0으로 남는다. 이름이 시험 본문에 있다는 것만 보이고 시험이 무엇을 단언하는지는 보이지 않는다. |

같은 날짜의 검증 기록:

- [testnet-key-management-decision](../validation/2026-10-16-testnet-key-management-decision/README.md) — Document only. No code, no new tests, no policy numbers, no new protocol command, no key. The recommendation is not acted on.
- [ai-delegation-execution-decision](../validation/2026-10-16-ai-delegation-execution-decision/README.md) — Document only. No code, no new tests, no policy values, no new protocol command. `delegated_execution_enabled` stays `false`. The recommendation is not acted on.
- [plan-register-index-sync-20261016](../validation/2026-10-16-plan-register-index-sync-20261016/README.md) — Location pointers only: no new approval, no decision text, no grade raise.
- [feature-ir-plan-limit-edge-tests](../validation/2026-10-16-feature-ir-plan-limit-edge-tests/README.md) — Characterization of the stated FeatureIR plan limits (1,024 stages, depth 64, 100,000 nodes): in-memory validator tests, not a wire, exporter, Polars/DuckDB or GPU result, and not a new budget or policy value.
- [audit7-plan-register-index-sync-20261016b](../validation/2026-10-16-audit7-plan-register-index-sync-20261016b/README.md) — Location pointers only: no new approval, no decision text, no grade raise.
- [audit7-docs-index-allowlist-prune](../validation/2026-10-16-audit7-docs-index-allowlist-prune/README.md) — This record removes four allowlist entries and adds one checker rule; it retroactively indexes nothing, raises no evidence grade, and marks nothing reviewed or operational.
- [ci-wire-i12-proof-ids-check](../validation/2026-10-16-ci-wire-i12-proof-ids-check/README.md) — This record raises no evidence grade, marks nothing reviewed or operational, and does not close I12.
- [delegation-layer-gap-matrix](../validation/2026-10-16-delegation-layer-gap-matrix/README.md) — Builder-authored map and stdlib checker; no binding designed, no command, flag, limit or value added, no layer graded sufficient, nothing enabled.
- [settlement-seeded-property-suite](../validation/2026-10-16-settlement-seeded-property-suite/README.md) — Builder-authored seeded property tests for the F01-F03 settlement mock and FSM; no mock or contract change, no grade change, no real payment.

## 2026-10-17 검증 기록 색인 — 위치 안내만

이 절은 기록의 위치만 안내한다. 승인 문서가 아니며, 각 기록의 효력은 그 기록이 스스로 적은 대로다.

- [booking-resale-admission-seeded-property](../validation/2026-10-17-booking-resale-admission-seeded-property/README.md) — Builder-authored seeded suite and owner-authorized legacy atomicity characterization (MOCK only; resumed 2026-10-23). No grade change or independent review.
- [credit-f04-seeded-property-suite](../validation/2026-10-17-credit-f04-seeded-property-suite/README.md) — Builder-authored seeded property tests for the F04 credit mock and FSM; MOCK only, no mock or contract change, no grade change, no real funds, not a regulated credit product.
- [feature-semantics-v1-edge-fixtures](../validation/2026-10-17-feature-semantics-v1-edge-fixtures/README.md) — Builder-authored scalar edge tests for kix-feature-semantics with a section-to-test map; in-memory helpers only, no src change, no grade change, no tolerance policy chosen.
- [readiness-journal-byte-sweep](../validation/2026-10-17-readiness-journal-byte-sweep/README.md) — Builder-authored byte-level tear and flip sweep of the local readiness journal; tests only, no store or contract change, no grade change, no durability or production claim.
- [booking-resale-adopt-issued-atomicity-fix](../validation/2026-10-17-booking-resale-adopt-issued-atomicity-fix/README.md) — Builder-authored all-or-nothing fix for adopt_issued in the resale and admission machines; no command, error code, field or policy change, no accepted-path change, no grade change, no durability or production claim.
- [audit8-plan-register-index-sync-20261017](../validation/2026-10-17-audit8-plan-register-index-sync-20261017/README.md) — Location pointers only: no new approval, no decision text, no grade raise.
- [ai-delegation-seeded-property-suite](../validation/2026-10-17-ai-delegation-seeded-property-suite/README.md) — Builder-authored seeded property tests for the AI delegation mock; MOCK only, no mock or contract change, no grade change, no AI service, no grant on chain, no execution.
- [delegated-exec-seeded-differential](../validation/2026-10-17-delegated-exec-seeded-differential/README.md) — Builder-authored seeded differential and invariant test for the in-memory delegated-execution map against bare page kernels; tests and record only, no src change, no grade change, in-memory only, delegated execution stays disabled.

## 2026-10-18 검증 기록 색인 — 위치 안내만

이 절은 기록의 위치만 안내한다. 승인 문서가 아니며, 각 기록의 효력은 그 기록이 스스로 적은 대로다.

- [readiness-crash-point-sweep](../validation/2026-10-18-readiness-crash-point-sweep/README.md) — Builder-authored command-level crash-point sweep (40 cases) of the readiness-wrapped FSM machines; tests and record only, no readiness source, format or contract change, no grade change, no power-loss, fsync or production claim.
- [audit8-rs-map-rs-c01-issuercap-open-cell](../validation/2026-10-18-audit8-rs-map-rs-c01-issuercap-open-cell/README.md) — Builder-authored wording fix in one cell of the RS predicate evidence map; no test, option choice, profile/register/checker change, no grade change.
- [audit8-readiness-conformance-sweep-limit-note](../validation/2026-10-18-audit8-readiness-conformance-sweep-limit-note/README.md) — Builder-authored wording in the readiness conformance doc and one register cell; no test, store, format or contract change, no classification decision, no grade change.
- [audit8-loop-node-canonical-crosswalk](../validation/2026-10-18-audit8-loop-node-canonical-crosswalk/README.md) — Builder-authored textual crosswalk of merged loop-proposed nodes to overlapping canonical `.aiops/program.json` nodes ([표](status/LOOP_NODE_CROSSWALK.md)); no counting decision, no test or code change, no grade change.

## 2026-10-19 검증 기록 색인 — 위치 안내만

이 절은 기록의 위치만 안내한다. 승인 문서가 아니며, 각 기록의 효력은 그 기록이 스스로 적은 대로다.

- [v5-lifecycle-seeded-model-test](../validation/2026-10-19-v5-lifecycle-seeded-model-test/README.md) — Builder-authored seeded model test for the v5-only lifecycle surface (terminate, holds, reclaim report); tests and record only, no src or contract change, no grade change, oracle not independent.
- [rs-model-gap-closure](../validation/2026-10-19-rs-model-gap-closure/README.md) — Builder-authored in-memory tests closing the Python/Rust-closable PARTIAL gaps of the RS predicate and IM evidence maps ([술어 지도](status/RS_PREDICATE_EVIDENCE_MAP.md), [영향표 지도](status/RS_IM_EVIDENCE_MAP.md)); tests, row/status/counts updates and record only, no profile/Move/vector/contract change, no grade change, operational count stays 0.
- [tl-predicate-evidence-map](../validation/2026-10-19-tl-predicate-evidence-map/README.md) — Builder-authored, checker-backed token-layer predicate evidence map ([TL predicate evidence map](status/TL_PREDICATE_EVIDENCE_MAP.md)); no independent verification, no package, no testnet/mainnet, no real funds, operational count stays 0.
- [bra-fsm-error-code-coverage](../validation/2026-10-19-bra-fsm-error-code-coverage/README.md) — Builder-authored extension of the contract error-code coverage map and checker to the three FSM-added tables (booking sections 10.8 and 11.6, F04 section 7.8) plus six tests for seven unasserted codes; no contract, mock, FSM or command change, no grade change.

## 2026-10-20 검증 기록 색인 — 위치 안내만

이 절은 기록의 위치만 안내한다. 승인 문서가 아니며, 각 기록의 효력은 그 기록이 스스로 적은 대로다.

- [plan-rs-grant-cut-order-tests](../validation/2026-10-20-plan-rs-grant-cut-order-tests/README.md) — Builder-authored Move tests ordering the grant cut against delegated paid issue and delegated-page admission consume in both serial orders ([술어 지도](status/RS_PREDICATE_EVIDENCE_MAP.md) rows RS-C06/RS-C07); tests, row text updates and record only, no profile/Move-source/vector/contract change, no grade change, operational count stays 0.
- [plan-register-index-sync-20261020](../validation/2026-10-20-plan-register-index-sync-20261020/README.md) — Location pointers only: no new approval, no decision text, no grade raise.
- [adapter-identity-evidence-map](../validation/2026-10-20-adapter-identity-evidence-map/README.md) — Builder-authored evidence map for [어댑터 정체성 계약](contracts/ADAPTER_EVENT_IDENTITY.md) §§2–4 ([지도](status/ADAPTER_IDENTITY_EVIDENCE_MAP.md)); map, checker and record only, no adapter code, no schema/domain id, no contract change, every open input stays UNDETERMINED.
- [token-reward-readiness-wrap](../validation/2026-10-20-token-reward-readiness-wrap/README.md) — Builder-authored local readiness journal wrap for the token-reward FSM plus restart/fault tests; wrap, registration, tests and record only, no FSM/contract/command change, `durable` and the truth/production labels stay false, `MOCK_TOKEN_REWARD_ONLY` provenance and no-real-payout non-claims unchanged.
- [v5-transition-evidence-map](../validation/2026-10-20-v5-transition-evidence-map/README.md) — Builder-authored per-transition evidence map from the lifecycle contract §§5–6 to the `kix-kernel-v5` test tree ([지도](status/V5_TRANSITION_EVIDENCE_MAP.md)); map, checker and record only, no src or contract change, stopped transitions stay STOPPED, no open input resolved, no grade change.

- [ai-delegation-wrap-conformance](../validation/2026-10-20-ai-delegation-wrap-conformance/README.md) — Builder-authored adapter conformance scenarios and six AI delegation crash-point cells; tests and record only, no wrap, journal or contract change, execution disabled and durable false, no grade change.
- [stage5-host-preflight-checker](../validation/2026-10-20-stage5-preflight/README.md) — Builder-authored stdlib-only read-only preflight checker (`scripts/check_stage5_host.py`) for the stage-5 pinned-host prerequisites named in the `k-stage5-durable-tx` DECISION_REQUIRED record; checker and record only, evidence preparation for option 1, no provisioning, no option selected, no acceptance run, no grade change.
- [token-reward-rejection-atomicity](../validation/2026-10-20-token-reward-rejection-atomicity/README.md) — Builder-authored rejection-atomicity audit for the token-reward FSM repeating the #219 reservation pattern; test module and record only, no FSM/contract/command change, deterministic rejections leave no trace against a control machine, late-fault seams recorded as class B characterizations, no grade change.
- [read-model-contract-fixture-prep](../validation/2026-10-20-read-model-contract-fixture-prep/README.md) — Builder-authored candidate fixture vectors for the 13 approved read-model queries ([fixture dir](../reference/read_model/)); generator, vectors, self-check and record only, no query implementation, no wire binding, no catalogue change — candidate evidence pending the `read-model-reference` merge, not conformance evidence.

## 2026-10-21 검증 기록 색인 — 위치 안내만

이 절은 기록의 위치만 안내한다. 승인 문서가 아니며, 각 기록의 효력은 그 기록이 스스로 적은 대로다.

- [v5-evidence-citation-guard](../validation/2026-10-21-v5-evidence-citation-guard/README.md) — Builder-authored checker regression fix for incomplete test citations in both v5 fixture columns; citation validity only, map statuses unchanged, no semantic coverage, independent review or lifecycle approval claim.
- [plan-rs-ptau-header-tests](../validation/2026-10-21-plan-rs-ptau-header-tests/README.md) — Source-informed phase-1 header parsing characterizations with synthetic buffers and dependency-free CI invocation; no complete PTAU validation, ceremony, cryptographic-verification or policy-value claim.
- [plan-rs-zk-encoding-regressions](../validation/2026-10-21-plan-rs-zk-encoding-regressions/README.md) — Source-informed public-byte encoder characterizations with fabricated coordinates and dependency-free CI invocation; no curve-membership, proof-validity, independent cryptographic-verification or policy-value claim.
- [plan-rs-manifest-offline-regressions](../validation/2026-10-21-plan-rs-manifest-offline-regressions/README.md) — Source-informed synthetic metadata regressions for existing manifest/key guards, with dependency-free CI invocation; no cryptographic verification, policy value, grade or operational-readiness claim.

- [settlement-multi-payee-refund-corpus](../validation/2026-10-21-settlement-multi-payee-refund-corpus/README.md) — Builder-authored seeded multi-payee refund corpus for the F01-F03 settlement mock and FSM; tests and record only, no mock, FSM or contract change, no grade change, no real payment.
- [plan-register-index-sync-20261021](../validation/2026-10-21-plan-register-index-sync-20261021/README.md) — Location pointers only: no new approval, no decision text, no grade raise.
- [reward-wrap-conformance](../validation/2026-10-21-reward-wrap-conformance/README.md) — Builder-authored adapter conformance scenarios and twelve reward crash-point cells; tests and record only, no wrap, journal or contract change, `durable` and the truth/production labels stay false, no grade change.
- [readiness-runtime-evidence-map](../validation/2026-10-21-readiness-runtime-evidence-map/README.md) — Builder-authored clause-to-fixture evidence map for [준비 런타임 경계](contracts/READINESS_RUNTIME.md) ([지도](status/READINESS_RUNTIME_EVIDENCE_MAP.md)); map, checker and record only, no readiness/gate/contract change, the three class-B items and six `보류` stay OPEN with their owners, no grade change, operational count stays 0.
- [readiness-checker-partial-fixture](../validation/2026-10-21-readiness-checker-partial-fixture/README.md) — Builder-authored checker regression correction: validated synthetic PARTIAL ownership fixture and complete self-tests on a zero-PARTIAL in-memory map; real map and all nine OPEN rows unchanged, at that record's base the receipt/audit node required owner-approved input revision, no grade change.
- [kix-types-boundary-fixtures](../validation/2026-10-21-kix-types-boundary-fixtures/README.md) — Builder-authored boundary fixtures for the kix-types constructors and edges; tests and record only, no src or contract change, no grade change, source-informed and not independent, no completeness claim.
- [astra-decision-sheets-rs-stage5](../validation/2026-10-21-astra-decision-sheets-rs-stage5/README.md) — Builder-authored second decision sheet ([시트](status/ASTRA_DECISION_SHEETS_RS_STAGE5_KO.md)) collecting the RS profile's named-but-unsheeted open items (IssuerCap choice, test-only fixture operational values, RS-C02 sentence 2, the stage-5 record's Astra items); document and record only, no value chosen, no contract, decision, program or source change, every cited value stays UNDETERMINED/DECISION_REQUIRED with its named owner, no grade change.
- [plan-rs-witness-offline-regressions](../validation/2026-10-21-plan-rs-witness-offline-regressions/README.md) — Synthetic public-event reconstruction regressions with injected object reads for RR-4 / IM-19; passes locally under Node 24 and, at that record's head, no workflow ran it (wired since; see the next entry), no new localnet/ZK result, no grade or operational-value change.
- [plan-rs-witness-ci-wiring](../validation/2026-10-21-plan-rs-witness-ci-wiring/README.md) — Subsequent CI-wiring record: the protocol rights-scale job explicitly invokes the existing offline witness-reconstruction suite under Node 24; local execution is recorded separately from pending exact-head CI, with no grade, gap, owner or operational-value change. The preceding entry describes the earlier snapshot.
- [plan-rs-spend-witness-offline-tests (2026-10-21)](../validation/2026-10-21-plan-rs-spend-witness-offline-tests/README.md) — Synthetic offline spendWitness construction regressions for IM-14/IM-15 and additive CI invocation within EV-RS; shared Poseidon, no circuit verification, independent cryptographic proof, RS-4 measurement or operational-value change.

## 2026-10-22 검증 기록 색인 — 위치 안내만

이 절은 기록의 위치만 안내한다. 승인 문서가 아니며, 각 기록의 효력은 그 기록이 스스로 적은 대로다.

- [plan-rs-offline-test-entrypoint](../validation/2026-10-22-plan-rs-offline-test-entrypoint/README.md) — Repair the offline package entry point to invoke all five existing suites; file-level and named-case results recorded separately, no tests, dependencies, workflows, policy values or qualification claims added.
- [plan-rs-admission-packet-offline-tests](../validation/2026-10-22-plan-rs-admission-packet-offline-tests/README.md) — Synthetic offline packet-construction and proof-wrapper rejection regressions through the unchanged admissionProof implementation; test-only dependency mocks, no cryptographic privacy, gate transport, localnet or complete IM-19 closure claim. Operational parameters remain UNDETERMINED with Astra as owner.
- [plan-rs-mint-wrapper-offline-tests](../validation/2026-10-22-plan-rs-mint-wrapper-offline-tests/README.md) — Synthetic offline mintNote construction and public-signal binding regressions for IM-14 and the mint-specific portion of IM-27; source-informed with shared Poseidon, no circuit validity, cryptographic independence or operational-readiness claim. Owner policy values remain UNDETERMINED with their existing owners.
- [plan-rs-verifier-binding-offline-tests](../validation/2026-10-22-plan-rs-verifier-binding-offline-tests/README.md) — Synthetic offline artifact-hash/pin and verifier-object binding regressions through the unchanged artifacts and checkVerifier (IM-17 / IM-27 evidence); in-memory file map, fake RPC and explicit Verifier.parse stub, so no decoder, actual-chain or operational-qualification claim. Operational parameters and the Verifier ID pin remain UNDETERMINED with their existing owners.
- [plan-register-index-sync-20261022](../validation/2026-10-22-plan-register-index-sync-20261022/README.md) — Location pointers only: no new approval, no decision text, no grade raise.
- [ci-wire-stage5-host-preflight-selftest](../validation/2026-10-22-ci-wire-stage5-host-preflight-selftest/README.md) — CI wiring of the stage-5 host preflight checker's `--self-test` into the unguarded stdlib step; the plain invocation is deliberately not wired because it would report the CI runner's host, which is not the pinned stage-5 host; workflow line, comment, register sentence and record only, no acceptance run, no provisioning, no option selected, no grade change.
- [rs4-load-host-conditions-recorder](../validation/2026-10-22-rs4-load-host-conditions-recorder/README.md) — Stdlib sampler and summarizer of dynamic host conditions (load average, MemAvailable, uptime, wall-clock gaps) for future RS-4 load runs, with synthetic-input tests and the procedure for attaching the summary to a record; not wired into the runner, no threshold or verdict, the acceptable load level stays UNDETERMINED (User); not a measurement, not an L2 attempt, not an option choice, no grade change.
- [rs-offline-suite-evidence-sync](../validation/2026-10-22-rs-offline-suite-evidence-sync/README.md) — Builder-authored citation sync: the eight CI-run offline Node suites cited by `.test.mjs::<node:test name>` in the [RS predicate map](status/RS_PREDICATE_EVIDENCE_MAP.md) and [RS impact-table map](status/RS_IM_EVIDENCE_MAP.md), both checkers extended to resolve such names (existence only); wording corrected where a sentence became false, no status change, no test, CI, contract or source change, no exact-head CI claim, no grade change.
- [open-user-decisions-ledger](../validation/2026-10-22-open-user-decisions-ledger/README.md) — Builder-authored in-repo ledger ([원장](status/OPEN_USER_DECISIONS_20261022.md)) of the five open `DECISION_REQUIRED` records (`k-stage5-durable-tx` host, `rs-4-l2` host, readiness negative-controls option A/B, readiness receipt/audit checker prerequisite, BRA seeded-property class C stop), one row each with owner, options and recommendation as its record states them plus HEAD-verified repo facts since; chooses no option, assigns no value, marks nothing reviewed, the owner must re-trigger a node outside the builder session; document and record only, no node state change, no grade change.

## 2026-10-23 검증 기록 색인 — 위치 안내만

이 절은 기록의 위치만 안내한다. 승인 문서가 아니며, 각 기록의 효력은 그 기록이 스스로 적은 대로다.

- [readiness-receipt-audit-tests](../validation/2026-10-23-readiness-receipt-audit-tests/README.md) — Deterministic loopback receipt replay, checksum-valid receipt mismatch, append-failure fencing and actual replayed/inactive/diverged audit tests; [readiness map](status/READINESS_RUNTIME_EVIDENCE_MAP.md) updates only REC-CORE-COMMIT and OBS-AUDIT, nine OPEN rows/owners preserved. Retains main's merged synthetic-PARTIAL checker self-test correction; no production-durability claim.

- [settlement-credit-rejection-atomicity](../validation/2026-10-23-settlement-credit-rejection-atomicity/README.md) — Builder-authored rejection-atomicity audit for the settlement and credit machines repeating the #219/#228 pattern; two test modules and a record only, no FSM/mock/contract/command change, deterministic rejections leave no trace against a control machine, late-fault seams recorded as class B characterizations, no grade change.

- [plan-register-index-sync-20261023](../validation/2026-10-23-plan-register-index-sync-20261023/README.md) — Location pointers only: no new approval, no decision text, no grade raise.

- [plan-rs-summary-arithmetic-tests](../validation/2026-10-23-plan-rs-summary-arithmetic-tests/README.md) — Synthetic offline RS-4 summary arithmetic and CSV regressions with fixed expected values; source-informed characterization only, no measurement, L2/L3 execution, performance claim or policy value change.

- [plan-readiness-migration-edge-tests](../validation/2026-10-23-plan-readiness-migration-edge-tests/README.md) — Offline explicit-migration predicate regressions: individual missing fields, strict false labels, invalid batch suffixes, nested preservation and copy isolation; tests and record only, no migration/contract/map/CI change, no grade or operational-readiness claim.

- [owner-stop-handoff-addendum](../validation/2026-10-23-owner-stop-handoff-addendum/README.md) — Document-only supplement for exactly four October 23 owner stops; attributed source reports and citation/preservation checks, no option selection, node disposition, provisioning or status change.

- [fsm-returned-data-isolation](../validation/2026-10-23-fsm-returned-data-isolation/README.md) — Builder-authored deterministic offline settlement/credit first-result replay regressions and source-informed view/journal copy-isolation characterizations; MOCK-only tests and record, no implementation or contract change, no grade increase.

- [bra-section9-error-code-coverage](../validation/2026-10-23-bra-section9-error-code-coverage/README.md) — Builder-authored BRA-RES9 coverage for ten reservation §9 inline codes under owner-approved Option (c); fixed exclusions for six pass-through codes already mapped under BRA/SET, existing tests cited, no contract/mock/FSM or checker taxonomy change, no grade change.

- [audit14-plan-register-index-sync](../validation/2026-10-23-audit14-plan-register-index-sync/README.md) — Location pointers only: no new approval, no decision text, no grade raise.

- #266 readiness negative controls — [CONFORMANCE.md §Negative controls (fault sensitivity)](../readiness/CONFORMANCE.md), [test_conformance_sensitivity.py](../readiness/test_conformance_sensitivity.py); no validation record exists for this merge.

- [audit14-open-decisions-closure](../validation/2026-10-23-audit14-open-decisions-closure/README.md) — Dated closure note at #269 for all nine ledger/supplement items: four resolved by merges #266–#269, five still open with unchanged owners/options by reference; no option selection or node state change.

- [audit14-loop-node-crosswalk-refresh](../validation/2026-10-23-audit14-loop-node-crosswalk-refresh/README.md) — [Loop-node crosswalk](status/LOOP_NODE_CROSSWALK.md) refreshed through #269 using its existing selection rule: 30 added rows and individual range accounting; canonical counting remains `DECISION_REQUIRED · Astra`, no node status change.

- [rs-map-gap-closure-batch-2](../validation/2026-10-23-rs-map-gap-closure-batch-2/README.md) — RS-C09 public-then-shield and IM-18 verifier continuity Move regressions; IM-19 source-informed gate-signature characterization. IM-18 becomes COVERED_MODEL_OR_MEMORY; no register grade or operational-value change.

## 2026-10-24 검증 기록 색인 — 위치 안내만

이 절은 기록의 위치만 안내한다. 승인 문서가 아니며, 각 기록의 효력은 그 기록이 스스로 적은 대로다.

- [resale-admission-rejection-atomicity](../validation/2026-10-24-resale-admission-rejection-atomicity/README.md) — Builder-authored offline per-code rejection/control/source comparisons and labeled fault/clock-skew characterizations; no FSM, contract, policy or grade change.

- [reward-snapshot-isolation](../validation/2026-10-24-reward-snapshot-isolation/README.md) — Builder-authored deterministic offline reward nested snapshot isolation and historical replay evidence; MOCK-only tests and record, no FSM/contract/register change, no grade increase.

- [plan-register-index-sync-20261024](../validation/2026-10-24-plan-register-index-sync/README.md) — Location pointers only: no new approval, no decision text, no grade raise.

- [plan-register-index-sync-20261025](../validation/2026-10-25-plan-register-index-sync-20261025/README.md) — Location pointers only: no new approval, no decision text, no grade raise; crosswalk refreshed through #280, canonical counting remains `DECISION_REQUIRED · Astra`.

- [bra-aid-returned-data-isolation](../validation/2026-10-24-bra-aid-returned-data-isolation/README.md) — Builder-authored offline BRA first-result replay and AI delegation current-record replay isolation tests; copy characterization only, no FSM/contract/policy change or grade increase.

- [aid-rejection-atomicity](../validation/2026-10-25-aid-rejection-atomicity/README.md) — Builder-authored offline per-code AI delegation full-state rejection, readiness journal restore and control-progress regressions; no mock, contract, execution or grade change.

- [restore-fingerprint-equivalence](../validation/2026-10-25-restore-fingerprint-equivalence/README.md) — Builder-authored offline omitted/default replay comparisons across journal restore in five reference suites; class A predicates and class B reward fingerprint characterization, no FSM/contract/policy change or grade increase.

- [plan-section5-quote-completeness](../validation/2026-10-25-plan-section5-quote-completeness/README.md) — Builder-authored re-quote of negation-stripped §5 adoption-quote cells as complete one-line clauses plus one preamble rule sentence; no status/effect column, register, crosswalk or record change, no grade change.

- [audit15-open-decisions-closure](../validation/2026-10-25-audit15-open-decisions-closure/README.md) — Dated follow-up closure at #282: A3 resolved by #274, A4 still open (no #276 disposition), no new stops in #274–#280; no option selection or node state change.

- [audit15-reference-test-sibling-path-guard](../validation/2026-10-25-audit15-reference-test-sibling-path-guard/README.md) — Sibling sys.path insertion moved to index 1 in three reference test modules plus stdlib import-origin guards; no FSM/mock/contract/CI change, no grade change.

- [settlement-contract-clause-evidence-map](../validation/2026-10-25-settlement-contract-clause-evidence-map/README.md) — Builder-authored clause-to-test map ([지도](status/SETTLEMENT_CONTRACT_EVIDENCE_MAP.md)) and stdlib citation checker; open policy values and owners preserved, no contract/mock/FSM or grade change.

- [bra-contract-clause-evidence-map](../validation/2026-10-25-bra-contract-clause-evidence-map/README.md) — Builder-authored clause-to-test map ([지도](status/BRA_CONTRACT_EVIDENCE_MAP.md)) and local stdlib citation checker; nine adopted open items keep UNDETERMINED values and named owners, currentness/routing gaps stay NOT_COVERED, no grade change.

- [credit-f04-contract-clause-evidence-map](../validation/2026-10-25-credit-f04-contract-clause-evidence-map/README.md) — Builder-authored clause-to-test map ([지도](status/CREDIT_F04_CONTRACT_EVIDENCE_MAP.md)) and local stdlib checker; five adopted open terms retain UNDETERMINED values and named owners, real-credit lock unchanged, no grade change.

- [plan-primary-fee-split-offline-differential](../validation/2026-10-25-plan-primary-fee-split-offline-differential/README.md) — Builder-authored PF-C01 price boundaries and PF-C02 golden/seeded offline split tests; frozen core comparison NOT_MADE, on-chain enforcement NOT_COVERED, policy values and enforcement location remain DECISION_REQUIRED · Astra, no grade change.

- [ci-wire-product-contract-evidence-checkers](../validation/2026-10-25-ci-wire-product-contract-evidence-checkers/README.md) — CI wiring of the settlement, BRA and credit F04 evidence-map checkers (plain and --self-test) into the unguarded stdlib step; workflow lines, register sentence and record only, no checker/map/contract change, no grade change.

- [plan-primary-price-fee-contract-clause-eviden](../validation/2026-10-25-plan-primary-price-fee-contract-clause-eviden/README.md) — Builder-authored clause-to-test map ([지도](status/PRIMARY_PRICE_FEE_CONTRACT_EVIDENCE_MAP.md)) with a CI-wired stdlib citation checker; on-chain gaps and all nine open items retain their owners, no policy or grade change.

- [plan-primary-fee-pf-c05-isolation-tests](../validation/2026-10-26-plan-primary-fee-pf-c05-isolation-tests/README.md) — Builder-authored offline primary/resale bps isolation tests; PF-C05 Python-only PARTIAL, on-chain NOT_COVERED, enforcement location remains DECISION_REQUIRED · Astra; no mock, FSM, contract, policy or grade change.

## 2026-10-25 병합 위치 — #281–#289 (위치 안내만)

이 표는 병합 커밋과 기록의 위치만 안내한다. 승인·등급 변경이 아니다.

| PR | 병합 커밋 | 기록 |
|---|---|---|
| #281 | `0db660a1085ca179c341c89129eeda763977b1fb` | [plan-register-index-sync-20261025](../validation/2026-10-25-plan-register-index-sync-20261025/README.md) |
| #282 | `ff88c441f36cde5b581ba29ce4c46ac47f22b218` | [plan-section5-quote-completeness](../validation/2026-10-25-plan-section5-quote-completeness/README.md) |
| #283 | `fe08e4134b2f2e58f48b636bdae7440d8cdb70dc` | [audit15-open-decisions-closure](../validation/2026-10-25-audit15-open-decisions-closure/README.md) · [마감 후속](status/OPEN_USER_DECISIONS_20261025_CLOSURE.md) |
| #284 | `590e544b3d097ba3de2fc573deae43b15bc39773` | [audit15-reference-test-sibling-path-guard](../validation/2026-10-25-audit15-reference-test-sibling-path-guard/README.md) |
| #285 | `c0fc5b4aed4da32284d9879ad21ef6b584db01d2` | [settlement-contract-clause-evidence-map](../validation/2026-10-25-settlement-contract-clause-evidence-map/README.md) · [지도](status/SETTLEMENT_CONTRACT_EVIDENCE_MAP.md) · `scripts/check_settlement_evidence_map.py` |
| #286 | `a329ec07ac52ec15bff6c48079115d81ace5ab67` | [bra-contract-clause-evidence-map](../validation/2026-10-25-bra-contract-clause-evidence-map/README.md) · [지도](status/BRA_CONTRACT_EVIDENCE_MAP.md) · `scripts/check_bra_evidence_map.py` |
| #287 | `53c16b226346f2df824f93a5756a080acd489ec1` | [credit-f04-contract-clause-evidence-map](../validation/2026-10-25-credit-f04-contract-clause-evidence-map/README.md) · [지도](status/CREDIT_F04_CONTRACT_EVIDENCE_MAP.md) · `scripts/check_credit_evidence_map.py` |
| #288 | `c7762c2724d5d28fd2e5e4f00cc5aae4f1f7908f` | [plan-primary-fee-split-offline-differential](../validation/2026-10-25-plan-primary-fee-split-offline-differential/README.md) · `reference/settlement_f01_f03/test_primary_fee_split.py` · `reference/booking_resale_admission/test_primary_price_binding.py` |
| #289 | `22df2e96d1a7de4d0de371a1f64776e80af9d999` | [ci-wire-product-contract-evidence-checkers](../validation/2026-10-25-ci-wire-product-contract-evidence-checkers/README.md) · [protocol.yml](../.github/workflows/protocol.yml) |

- [plan-register-index-crosswalk-sync](../validation/2026-10-25-plan-register-index-crosswalk-sync/README.md) — Location pointers only: no new approval, no decision text, no grade raise; crosswalk refreshed through #289, canonical counting remains `DECISION_REQUIRED · Astra`.

- [plan-product-contract-map-partial-closure](../validation/2026-10-25-product-contract-map-partial-closure/README.md) — Offline test-only gap closure in the settlement, BRA and F04 evidence maps; no policy or grade change.

## 2026-10-26 검증 기록 색인 — 위치 안내만

- [plan-plan-integration-gate-contract-clause-ev](../validation/2026-10-26-plan-integration-gate-contract-clause-ev/README.md) — Builder-authored integration-gate contract clause-to-test map ([지도](status/INTEGRATION_GATE_CONTRACT_EVIDENCE_MAP.md)) and CI-wired static stdlib checker; seeded journey differential stays an owned open gap, no HTTP tests, gate behavior, contract or grade change.

- [plan-plan-sdk-compat-manifest-clause-evidence](../validation/2026-10-26-plan-sdk-compat-manifest-clause-evidence/README.md) — Bootstrap manifest §§1–5 [clause-to-test map](status/SDK_COMPAT_MANIFEST_EVIDENCE_MAP.md), stdlib checker and owner-approved verifier regression for profile-hash precedence. [§4 검사 순서 소유자 결정 위치 기록(2026-11-18)](decisions/SDK_COMPAT_CHECK_ORDER_OWNER_DECISION_20261118.md)(위치만. 새 결정이 아니다).

- [plan-plan-feature-semantics-v1-evidence-map](../validation/2026-10-26-plan-feature-semantics-v1-evidence-map/README.md) — Builder-authored Feature Semantics v1 §§1–10 clause-to-test map ([지도](status/FEATURE_SEMANTICS_V1_EVIDENCE_MAP.md)) and stdlib citation checker; execution/backend conformance stays NOT_COVERED, class-B characterizations retained, no runtime, contract or grade change.

- [plan-plan-feature-ir-money-profile-precedence](../validation/2026-10-26-plan-feature-ir-money-profile-precedence-tests/README.md) — Public-API Fast64 identity-before-range, claimed-range boundary and cross-version non-inheritance regressions; S6-EXPORT-BOUNDARY and G9-4 remain PARTIAL, authentication stays open, no grade change.

- [plan-plan-feature-ir-validator-matrix-closure](../validation/2026-10-26-plan-feature-ir-validator-matrix-closure/README.md) — Public-API join-right identity/version, signed/unsigned division and aggregate empty-policy regression matrices; two maintainer-owned §10 rows covered, execution/conformance and other owners unchanged.

  - [2026-11-19 S4 follow-up](../validation/2026-11-19-plan-feature-aggregate-evidence-sync/README.md) — Both validators check empty policies for all five aggregates. Execution on empty and all-null datasets remains open.

- [plan-plan-rs4-l2-option-impact-inventory](../validation/2026-10-26-plan-rs4-l2-option-impact-inventory/README.md) — [RS-4 L2 결정 선택지별 영향 목록](status/RS4_L2_DECISION_IMPACT_INVENTORY.md): 트리 내 수락 문구·지도 행·L1 분모와 L2 미정 입력·후속 의존성만. 선택·값·측정·노드 상태 변경이 아니다.

- [plan-plan-bcs1-contract-clause-evidence-map](../validation/2026-10-26-plan-bcs1-contract-clause-evidence-map/README.md) — Builder-authored KIX-BCS1 clause-to-test map ([지도](status/BCS1_CONTRACT_EVIDENCE_MAP.md)) and stdlib citation/golden checker; existing tests only, S08 equality and boundary-corpus remain deferred, no contract or grade change.

- [plan-plan-bcs1-contract-bound-regressions](../validation/2026-10-26-plan-bcs1-contract-bound-regressions/README.md) — Six public-API KIX-BCS1 regressions and their contract and characterization evidence; fix round 1 syncs the BCS1 Counts copy in the [roll-up](status/EVIDENCE_MAP_ROLLUP.md).

- [plan-plan-contract-invariants-evidence-map](../validation/2026-10-26-plan-contract-invariants-evidence-map/README.md) — Builder-authored CONTRACT_INVARIANTS §§1–5 clause-to-test map ([지도](status/CONTRACT_INVARIANTS_EVIDENCE_MAP.md)), corpus/sensitivity boundaries and stdlib checker; source-informed and contract-path evidence separated, no new Rust tests, contract or grade change.

- [plan-plan-contract-invariants-inv3-sensitivit](../validation/2026-10-26-plan-contract-invariants-inv3-sensitivity/README.md) — Source-informed INV-3 corrupted-observer sensitivity and local negative control; F-B2 narrowed, INV-3 stays PARTIAL, no kernel, contract or grade change.

- [plan-plan-contract-invariants-f-b3-reply-asse](../validation/2026-10-27-plan-contract-invariants-f-b3-reply-assertions/README.md) — Source-informed expected replies for every non-reserve call in the unchanged kernel-only corpus and an in-memory negative control; S4-PROBES stays PARTIAL, no kernel, contract or grade change.

- [plan-plan-contract-invariants-s5-availability](../validation/2026-10-27-plan-contract-invariants-s5-availability/README.md) — Seven deterministic public-API availability examples for CONTRACT_INVARIANTS §5 safe-but-incorrect rejection; S5-SAFE-REJECT and S5-FINITE stay PARTIAL, class B boundary F-B5 recorded, no kernel, contract or grade change.
- [plan-plan-contract-invariants-s5-precedence-m](../validation/2026-10-27-plan-contract-invariants-s5-precedence/README.md) — Guard-pair error-precedence matrix and nineteen deterministic public-API pair tests for CONTRACT_INVARIANTS §5 wrong error precedence; S5-PRECEDENCE stays PARTIAL, class B pairs recorded as F-B6, no kernel, contract or grade change.

- [plan-plan-lifecycle-adr-clause-evidence-map](../validation/2026-10-26-plan-lifecycle-adr-clause-evidence-map/README.md) — Builder-authored lifecycle/ADR clause-to-test map ([지도](status/LIFECYCLE_ADR_CLAUSE_EVIDENCE_MAP.md)) and stdlib checker; source-informed and contract-path evidence separated, I09–I13 stay open, no new Rust tests or grade change.

- [plan-ai-delegation-contract-clause-evidence-m](../validation/2026-10-26-plan-ai-delegation-contract-clause-evidence-m/README.md) — Builder-authored clause-to-test map ([지도](status/AI_DELEGATION_CONTRACT_EVIDENCE_MAP.md)) with `scripts/check_ai_delegation_evidence_map.py` wired into the stdlib CI step; DLG evidence stays in the layer matrix, all eight open items retain their owners, execution stays disabled, no policy or grade change.

- [plan-plan-toss-card-profile-evidence-map](../validation/2026-10-26-plan-toss-card-profile-evidence-map/README.md) — Builder-authored Toss card profile §§1–9 clause-to-test map ([지도](status/PG_TOSS_CARD_PROFILE_EVIDENCE_MAP.md)) and stdlib checker; provider evidence remains open, no sandbox calls, contract or grade change.

- [plan-plan-performance-measurement-clause-evid](../validation/2026-10-26-plan-performance-measurement-clause-evid/README.md) — Builder-authored v4 performance clause-to-test map ([지도](status/PERFORMANCE_MEASUREMENT_EVIDENCE_MAP.md)) and stdlib checker; historical smoke counts remain historical, release probe NOT_RUN, product TPS/p99/failure-rate values UNDETERMINED (owner: User), no benchmark or grade change.

- [plan-plan-perf-harness-map-partial-closure](../validation/2026-10-26-plan-perf-harness-map-partial-closure/README.md) — Builder-authored public-API perf harness assertions and evidence-map updates; remaining observability gaps stay PARTIAL, release probe NOT_RUN, no benchmark or production claim.

- [plan-plan-open-decisions-addendum-20261026-ai](../validation/2026-10-26-plan-open-decisions-addendum-20261026-ai/README.md) — [AI 위임 검사 순서 정지 보충 기록](status/OPEN_USER_DECISIONS_20261026_ADDENDUM.md): 출처·소유자·선택지별 기계 수집 영향 목록만. 선택·수정·노드 상태 변경이 아니다.

- [plan-plan-ci-checker-wiring-guard](../validation/2026-10-26-plan-ci-checker-wiring-guard/README.md) — Stdlib guard that every checker is wired plain and `--self-test` (stage-5 self-test-only allowlisted) and every map-cited checker exists and runs; seven dated wiring amendments, no grade change.

- [plan-plan-open-decisions-addendum-bcs1-checke](../validation/2026-10-26-plan-open-decisions-addendum-bcs1-checke/README.md) — [BCS1 checker-scope stop addendum](status/OPEN_USER_DECISIONS_20261026_BCS1_ADDENDUM.md): attributed conflict facts and A/B/C impact inventory; no option selected, checker/map/test/source or node-state change.

- [plan-plan-open-decisions-addendum-20261026-sd](../validation/2026-10-26-plan-open-decisions-addendum-20261026-sd/README.md) — [SDK compatibility-manifest check-order stop addendum](status/OPEN_USER_DECISIONS_20261026_SDK_COMPAT_ADDENDUM.md): attributed class C finding, User owner and per-option artifact inventory; no option selected, SDK/contract/checker/test or node-state change.

- [plan-plan-integration-gate-map-offline-checke](../validation/2026-10-26-plan-integration-gate-map-offline-checke/README.md) — Offline README pin mirror, added-command/security/OPTIONS/public-host negatives and four integration-gate map row updates; no gate behavior, OpenAPI bytes or grade change.

- [plan-plan-integration-gate-map-offline-closur](../validation/2026-10-26-plan-integration-gate-map-offline-closur/README.md) — Offline default limits/port and pinned-source envelope/identifier assertions; two map gaps closed, limits/bind remain PARTIAL, no listener or gate behavior change.

- [plan-plan-evidence-map-rollup-check](../validation/2026-10-26-plan-evidence-map-rollup-check/README.md) — [증거 지도 롤업](status/EVIDENCE_MAP_ROLLUP.md) and stdlib consistency checker; index only, not a review, acceptance or grade; no map status, owner or grade change.

## 2026-10-27 검증 기록 색인 — 위치 안내만

- [plan-plan-cargo-offline-cache-preflight](../validation/2026-10-27-plan-cargo-offline-cache-preflight/README.md) — Stdlib read-only [Cargo archive cache report](../scripts/check_cargo_offline_cache.py), plain and synthetic self-test CI wiring; no provisioning, Cargo invocation, network access or offline-build guarantee.

- [plan-plan-loop-node-crosswalk-refresh-2026102](../validation/2026-10-27-plan-loop-node-crosswalk-refresh/README.md) — Append-only crosswalk through #323: nine selected records, 25 accounted merges, no absent PR numbers; canonical counting remains DECISION_REQUIRED · Astra.

- [plan-plan-plan-register-sync-20261027](../validation/2026-10-27-plan-register-sync-20261027/README.md) — DEVELOPMENT_PLAN §5의 #290–#322 first-parent 병합 위치와 register 열한 행·checker 목록 동기화; 완결 인용·전후 보존 대조, 등급·상태·소유자·열린 정지 변경 없음.

- [plan-plan-open-decisions-addendum-perf-probe-](../validation/2026-10-27-plan-open-decisions-addendum-perf-probe-pin/README.md) — [Perf-probe pin addendum](status/OPEN_USER_DECISIONS_20261027_PERF_PROBE_ADDENDUM.md): attributed LOCKED_EDGE stop/options, read-only blob inventory and #314–#321 facts; no option selected or node state changed.

- [plan-plan-open-decisions-closure-20261027](../validation/2026-10-27-plan-open-decisions-closure-20261027/README.md) — [열린 결정 마감 후속 기록](status/OPEN_USER_DECISIONS_20261027_CLOSURE.md): #290–#313의 저장소 사실과 열린 일곱 정지의 출처·소유자·선택지만. 선택·값·노드 상태 변경이 아니다.

- [plan-plan-perf-harness-map-json-csv-closure-2](../validation/2026-10-27-plan-perf-harness-map-json-csv-closure-2/README.md) — Builder-authored public-API perf harness assertions for top-level outcome JSON, CSV latency arithmetic, fixed-origin schedule, workload-report parameters and binding fields; six rows COVERED, M-REPLAYED/M-SERVICE-NS/M-ELAPSED/BD-FIELDS PARTIAL, release probe NOT_RUN, no benchmark or timing claim.

- [plan-plan-perf-harness-kernel-construction-co](../validation/2026-10-27-plan-perf-harness-kernel-construction-co/README.md) — Builder-authored perf probe kernel-construction counter; report JSON resets derived from the count with schema unchanged; B-ZERO-KERNEL-REBUILD COVERED, release probe NOT_RUN, no benchmark or timing claim.

- [plan-v5-kernel-only-contract-invariant-histor](../validation/2026-10-27-v5-kernel-only-contract-invariant-histories/README.md) — Source-informed seeded INV-1..INV-5 histories over kix-kernel-v5 public APIs, including terminate, hold and reclaim report, with no model or oracle and with per-predicate corrupted-view sensitivity; class B characterization, no class C found, no v5 source, contract, map status or grade change.

- [plan-ci-test-suite-discovery-guard](../validation/2026-10-27-plan-ci-test-suite-discovery-guard/README.md) — Stdlib guard that every offline reference suite, rights-scale node test and readiness/integration_gate test module is reached by a protocol.yml step directly, through a unittest discover suite list or through a TestCase import chain; v0.1, v0.2 and v0.3-rc1 excluded by name with written reasons; no workflow step, suite or test changed.

- [plan-plan-loopback-host-preflight](../validation/2026-10-27-plan-loopback-host-preflight/README.md) — Stdlib read-only [loopback host preflight](../scripts/check_loopback_host.py) (127.0.0.1 port 0, in-process and `-I -c` child) wired plain and `--self-test`; host-context evidence for the gate seeded-journey stop and CHK-HTTP-SUITE only — no host chosen, permission granted, gate test run or map status change.

- [plan-plan-class-b-characterization-index](../validation/2026-10-27-plan-class-b-characterization-index/README.md) — Builder-authored [class B characterization index](status/CLASS_B_CHARACTERIZATION_INDEX.md): one row per contract-undefined (AGENTS §8 B) characterization recorded in validation records and evidence maps, with verbatim quote, cited test, contract, owner and status, checked by a stdlib citation checker; not a review, decision, classification or recommendation.

- [plan-feature-ir-api-boundary-tests](../validation/2026-10-28-plan-feature-ir-api-boundary-tests/README.md) — External-consumer Fast64 privacy and typed-export compilation fixtures; S6-EXPORT-BOUNDARY remains PARTIAL, registry authentication open, no exporter or backend conformance claim.

- [plan-plan-validated-plan-borrow-tests](../validation/2026-10-28-plan-validated-plan-borrow-tests/README.md) — Source-informed ValidatedFeaturePlan construction, shared-accessor and borrow-boundary compilation fixtures; S10-CATALOG-AUTH remains PARTIAL, catalog authentication and backend admission open.

- [plan-feature-ir-empty-stage-tests](../validation/2026-10-28-plan-feature-ir-empty-stage-tests/README.md) — Public-API empty Project, GroupBy and Sort rejection characterizations with nonempty controls; source-informed class B evidence only, no validator, contract, backend or grade change.

- [plan-rs-profile-arithmetic-regressions](../validation/2026-10-28-plan-rs-profile-arithmetic-regressions/README.md) — Stdlib model creation-bps boundaries and recorded event-budget arithmetic; IM-01/IM-29 statuses and owners unchanged, operational MAX_BUNDLE_CHAIN UNDETERMINED, no PTB feasibility or policy selection.

- [plan-perf-replay-result-evidence](../validation/2026-10-28-plan-perf-replay-result-evidence/README.md) — Actual classified reserve replies retained outside service/call timing; complete Retry first-result equality and captured-result corruption sensitivity; M-REPLAYED COVERED, schemas unchanged, release probe NOT_RUN, no timing or independent-proof claim.

- [plan-perf-summary-arithmetic](../validation/2026-10-28-plan-perf-summary-arithmetic/README.md) — Builder-authored fixed p99 vectors, raw-CSV mixed/outcome summary reconciliation and synthetic integer goodput expectations; only M-MIXED-P99/M-OUTCOMES/M-GOODPUT become COVERED, apparatus scope only, release probe NOT_RUN, no benchmark, SLO or production claim.

## 역사 문서와 증거

[루트 역사 문서 목록](../README.md#6-역사-문서--현행-계획-아님)의 V24·V23·V2·BLUEPRINT·ROADMAP 등은 현행 계획이 아닙니다. 특히 V24의 자동 R2 진행은 현재 금지입니다. 역사 문서의 상단 경고 뒤 본문은 당시 기록으로 보존합니다.

[ADR-0001](adr/0001-ktx-authority-commit-recovery.md)의 안전 관계와 [보안 보완](PROTOCOL_HARDENING.md)·[저장 조사](STORAGE_INVESTIGATION.md)·[회귀 검증](RUNTIME_VALIDATION.md)은 근거별 범위로 읽습니다. 옛 계획의 승인 효력을 폐기했다고 안전 규칙이나 사건 기록을 삭제하지 않습니다.

모델 1·첫 묶음 승인은 backend 채택·커널 전환 완료·실금전 운영 승인과 다릅니다. 미정 항목, 두 잠금 blob, R2 금지, (a) 보류, 위생 일괄 금지는 유지합니다.

- [plan-plan-integration-gate-offline-gap-closur](../validation/2026-10-28-plan-integration-gate-offline-gap-closur/README.md) — Socket-guarded current OpenAPI byte pin/browser isolation, actor/action replay conflicts in Core and excluded wire-name dispatch regressions; three rows remain PARTIAL with HTTP/historical gaps, no gate behavior or grade change.

- [plan-plan-provider-fact-normalization-offlin](../validation/2026-10-28-plan-provider-fact-normalization-offline/README.md) — Dependency-free offline `reference/provider_facts/` normalization harness over synthetic Toss-shaped recorded documents: five-field PaymentRef, integer-KRW no-f64 parsing, ambiguous-timezone preservation, verified-only normalization, per-item SHA-256 evidence hash, one-payment cancels[] history and operation→payment conflict binding; MOCK/synthetic evidence only, four Toss-map and five adapter-map rows updated, all UNDETERMINED cells/owners unchanged.

- [plan-provider-evidence-summary-sync](../validation/2026-10-28-plan-provider-evidence-summary-sync/README.md) — Adapter §§3–4 summary and E01 pointer correction for the existing synthetic/offline provider harness (Analog, NOT Toss); no map-cell, count, owner, open-decision or capability-grade change.

- [plan-provider-cancel-boundary-tests](../validation/2026-10-28-plan-provider-cancel-boundary-tests/README.md) — Synthetic offline cancellation amount/status boundaries through document and JSON-text entry points, mixed-history rejection and retained valid facts/hashes; technical representation checks only (Analog, NOT Toss), no implementation, policy or evidence-grade change.

- [plan-provider-normalization-golden-vectors](../validation/2026-10-28-plan-provider-normalization-golden-vectors/README.md) — Source-informed literal synthetic facts, canonical UTF-8 bytes and SHA-256 vectors for payment/cancel, Korean text, raw timestamps and u128; formatting invariance and included-field sensitivity (Analog, NOT Toss), no operational encoding, contract or grade change.

- [plan-provider-structural-rejection-tests](../validation/2026-10-28-plan-provider-structural-rejection-tests/README.md) — Offline synthetic provider structural rejection regressions through public parsing/normalization entry points, unchanged inputs and retained valid histories/facts/hashes; source-informed characterizations (Analog, NOT Toss), no implementation, contract, policy or evidence-grade change.

- [plan-provider-binding-boundaries](../validation/2026-10-28-plan-provider-binding-boundaries/README.md) — Offline operation scope isolation and capture/reference rejection atomicity, preserving complete public binding/review/capture state; source-informed synthetic characterization (Analog, NOT Toss), no implementation, contract, policy or evidence-grade change.

- [plan-plan-contract-invariants-s5-residual-cha](../validation/2026-10-28-plan-contract-invariants-s5-residual-cha/README.md) — Five public-API class B residual characterizations for F-B5/F-B6 and a raw-byte F-B1 provenance pin; PARTIAL statuses/owners retained, LOCKED_EDGE owner decision unresolved, no availability or precedence-completeness claim.

- [plan-plan-perf-probe-other-outcome-tests](../validation/2026-10-28-plan-plan-perf-probe-other-outcome-tests/README.md) — Builder-authored nonzero other_error/other_observation probe fixtures, CSV/JSON reconciliation and M-OTHER coverage; ordinary workloads unchanged, release probe NOT_RUN, no timing, product SLO or A2 review claim.
- [plan-perf-timing-boundaries](../validation/2026-10-28-plan-perf-timing-boundaries/README.md) — Deterministic virtual-clock service/elapsed boundary fixtures, exact CSV/JSON and included-preparation negative control; both timing rows remain PARTIAL with host/I/O caveats, release probe NOT_RUN, no benchmark or product target claim.

- [plan-plan-readiness-mutation-guard-tests](../validation/2026-10-29-plan-plan-readiness-mutation-guard-tests/README.md) — Source-informed injected local-wrapper journal-rewrite and unjournaled-mutation guard characterizations, exception identity, fencing and committed-prefix recovery; no rollback, production-durability or backend-conformance proof, no grade change.

- [plan-readiness-writer-lock-lifecycle](../validation/2026-10-29-plan-readiness-writer-lock-lifecycle/README.md) — Offline cross-process writer refusal and explicit-close/failed-initialization lock cleanup regressions; supplemental JRN-SINGLE-WRITER citations only, statuses and open decisions unchanged.

- [plan-readiness-record-byte-boundaries](../validation/2026-10-29-plan-readiness-record-byte-boundaries/README.md) — Source-informed characterization of stamped JSON UTF-8 byte boundaries and oversized rejection atomicity/same-handle reuse; no implementation, product policy, evidence grade or recovery-decision change.

- [plan-plan-readiness-json-codec-regressions](../validation/2026-10-29-plan-plan-readiness-json-codec-regressions/README.md) — Source-informed complete-frame JSON rejection, serialization-error atomicity and literal canonical Unicode receipt-digest regressions; no implementation, contract, evidence grade or open-decision change.

- [plan-readiness-wrap-fault-sensitivity](../validation/2026-10-29-plan-readiness-wrap-fault-sensitivity/README.md) — Six persistent AI-delegation/reward recovery negative controls through unchanged conformance cases; intentional inner assertion failures with passing controls, no backend acceptance, independent verification or durability claim, no grade change.

- [plan-readiness-wrap-restore-rejections](../validation/2026-10-29-plan-readiness-wrap-restore-rejections/README.md) — Public-API malformed AI-delegation/reward wrapper journal rejection characterizations with exact errors, unchanged caller input and paired valid controls; class B only, no implementation, contract, grade or open-decision change.

- [plan-readiness-record-envelope-tests](../validation/2026-10-29-plan-readiness-record-envelope-tests/README.md) — Offline store envelope rejection with append preservation/reuse and complete checksum-valid frame refusal without rewriting; source-informed class B characterizations, no runtime, contract, grade or open-decision change.

- [plan-readiness-post-append-ack-loss](../validation/2026-10-29-plan-readiness-post-append-ack-loss/README.md) — Seven controlled in-process completed-append acknowledgement-loss regressions with retained-result replay and no extra append; no OS-crash, power-loss, external exactly-once, production durability or grade claim.

- [plan-local-payment-lookup-adapter](../validation/2026-10-30-plan-local-payment-lookup-adapter/README.md) — Internal operation-bound synthetic lookup service and deterministic fake; one-call normalization, zero-call scope rejection and unresolved failures with preserved evidence (Analog, NOT Toss); no authentication, provider conformance, durability, finality, payment-completion or grade change.

- [plan-local-payment-scope-router](../validation/2026-10-30-plan-local-payment-scope-router/README.md) — Internal immutable synthetic scope routing through existing operation/payment bindings; exact provider/account/environment selection, no fallback, retained normalized outputs and capture/review state (Analog, NOT Toss); no authentication, merchant authorization, persistence or runtime activation.

- [plan-local-payment-lookup-cli](../validation/2026-10-30-plan-local-payment-lookup-cli/README.md) — Reusable standard-library offline CLI for one operation-bound synthetic lookup from a fully validated local fixture; complete references, unchanged normalized facts/hashes, unresolved reasons and actual fake-call snapshots; no provider authentication, persistence, policy decision or runtime activation.

- [plan-local-settlement-statement-adapter](../validation/2026-10-31-plan-local-settlement-statement-adapter/README.md) — Internal synthetic statement source, immutable local recordings and explicit caller-selected commit/observe adapter over the unchanged settlement FSM; offline example requires fixture policy/order and separate distribution, with MOCK provenance and false execution/durability/finality flags. No product policy, protocol command or runtime activation.
- [plan-local-refund-acceptance-source](../validation/2026-10-31-plan-local-refund-acceptance-source/README.md) — Internal synthetic cancellation-acceptance source, immutable recordings and thin adapter over the unchanged settlement FSM; explicit refund obligation and separate observations preserve cash, open adjustment and partial-refund distribution blocking. No provider-history translation, product policy, new protocol command or runtime activation.

- [plan-local-admission-presentation-adapter](../validation/2026-10-31-plan-local-admission-presentation-adapter/README.md) — Internal synthetic presentation inputs, immutable recordings and separate explicit authorization/consume delegation to the existing bound admission FSM; mock-only replay and refusal evidence. No identity/currentness authority, reissuance, product policy, new protocol command or runtime activation.

- [Local admission session and CLI](../reference/booking_resale_admission/README.md#reusable-admission-session-and-jsonl-cli) · [plan-local-admission-session-cli evidence](../validation/2026-11-02-plan-local-admission-session-cli/README.md) — Explicit synthetic setup and JSONL requests through the actual local FSM graph; separate authorization/consume, first receipts/current views and unchanged refusal codes. Mock-only; no production policy or activation.

- [plan-local-resale-offer-source](../validation/2026-11-02-plan-local-resale-offer-source/README.md) — Synthetic immutable resale recordings and an explicit one-fetch listing adapter to the existing FSM, with actual-machine example and source-informed parity tests; R01/R05 remain partial/설계중, policy UNDETERMINED with existing owners, no payment/transfer handoff or production claim.

- [Local resale session and CLI](../reference/booking_resale_admission/README.md#reusable-resale-session-and-jsonl-cli) · [plan-local-resale-session-cli evidence](../validation/2026-11-02-plan-local-resale-session-cli/README.md) — Explicit synthetic setup and JSONL resale lifecycle through actual local FSMs; separate payment/binding/transfer, first receipts/current views and strict parsing, preserving UNBOUND and mock limitations. No policy, protocol command or runtime activation.

- [Shared local ticket operations desk](../reference/booking_resale_admission/README.md#shared-local-ticket-operations-desk) · [plan-local-ticket-operations-desk evidence](../validation/2026-11-02-plan-local-ticket-operations-desk/README.md) — One in-memory graph for explicit resale/admission operations, strict combined fixtures and ordering/replay transcripts. Mock-only; timing, authentication and reissuance remain UNDETERMINED; no runtime activation.

- [Local booking desk session and CLI](../reference/booking_resale_admission/README.md#local-booking-desk-session-and-jsonl-cli) · [plan-local-booking-desk-cli evidence](../validation/2026-11-02-plan-local-booking-desk-cli/README.md) — Explicit show registration and pre-payment holds/confirmation/cancellation through the unchanged reservation FSM; strict JSONL and synthetic transcripts, no payment/issuance handoff, policy decision or activation.

## 2026-11-02 로컬 보상 데스크 — 위치 안내만

- [F4 local reward desk usage](../reference/token_reward/README.md) — synthetic-only importable session and strict JSONL CLI over the unchanged reward FSM; no policy, approval or runtime activation.
- [plan-local-reward-desk evidence](../validation/2026-11-02-plan-local-reward-desk/README.md) — builder-authored local checks and deterministic transcripts; non-author exact-head review and KTX/KIX CI remain separate gates.
- [Guided local reward console](../reference/token_reward/README.md#guided-local-reward-console) · [2026-11-05 builder evidence](../validation/2026-11-05-plan-local-reward-console/README.md) — Fresh in-process F4 session, complete proposals and literal single-use confirmation, historical snapshots and explicit reads; no policy or FSM change, A2 non-author review and exact-head KTX/KIX CI pending.

- [Recorded payments in both local ticket desks](../reference/booking_resale_admission/README.md#recorded-payments-in-both-local-ticket-desks) · [plan-local-resale-payment-desk evidence](../validation/2026-11-02-plan-local-resale-payment-desk/README.md) — Strict synthetic payment recordings and explicit one-observation requests through standalone/shared desks; separate transfer/admission and unchanged STALE_VERSION refusals. No policy, provider authority, real funds or runtime activation.

- [Explicit reconciliation in local ticket desks](../reference/booking_resale_admission/README.md#explicit-reconciliation-in-local-ticket-desks) · [plan-local-ticket-desk-reconciliation evidence](../validation/2026-11-03-plan-local-ticket-desk-reconciliation/README.md) — Caller-directed delegation to existing FSM reconciliation, historical replay/current views and shared ownership-change refusals; process-local bookkeeping, no repair, durable recovery or activation.
- [Explicit local ticket fulfillment](../reference/booking_resale_admission/README.md#explicit-ticket-fulfillment-on-the-shared-desk) · [plan-local-ticket-fulfillment-desk evidence](../validation/2026-11-03-plan-local-ticket-fulfillment-desk/README.md) — Explicit synthetic binding, issuance and separate resale/admission adoption; source-informed local evidence with pending review/CI gates.
- [Source-backed issued ticket handoff](../reference/booking_resale_admission/README.md#source-backed-issued-ticket-handoff-on-the-shared-desk) · [plan-local-issued-ticket-handoff evidence](../validation/2026-11-03-plan-local-issued-ticket-handoff/README.md) — One caller-selected adoption from the same local booking/show records; separate explicit issuance and lifecycle requests, original buyer inputs, unchanged mock semantics; policy/legal effects UNDETERMINED, review and CI pending.
- [Booking on the shared local ticket desk](../reference/booking_resale_admission/README.md#booking-on-the-shared-desk) · [plan-plan-local-ticket-desk-booking-surface evidence](../validation/2026-11-03-plan-plan-local-ticket-desk-booking-surface/README.md) — Existing booking dispatcher over the shared reservation machine, explicit clock prerequisites, historical/current views and admission visibility; synthetic local evidence, no policy or capability-grade change.
- [Synthetic local resale payment source](../reference/booking_resale_admission/README.md#synthetic-local-resale-payment-source) · [plan-local-resale-payment-source evidence](../validation/2026-11-02-plan-local-resale-payment-source/README.md) — Immutable synthetic recordings, one-fetch payment observation adapter and explicit session payment/transfer requests; unchanged FSM semantics and mock flags. No provider authority, product policy, reservation handoff or runtime activation.

- [plan-plan-local-booking-quote-source](../validation/2026-11-03-plan-plan-local-booking-quote-source/README.md) — Builder-authored synthetic recorded-quote source, adapter and standalone booking CLI confirmation evidence; [interface and fixture guide](../reference/booking_resale_admission/README.md#synthetic-recorded-booking-quotes). No authenticated pricing, discount policy, payment handoff, protocol command, grade change or runtime activation.
- [Recorded booking quotes on the shared desk](../reference/booking_resale_admission/README.md#recorded-booking-quotes-on-the-shared-desk) · [plan-local-ticket-desk-quotes evidence](../validation/2026-11-03-plan-local-ticket-desk-quotes/README.md) — Optional recorded-quote adapter on the existing shared booking graph, explicit Python/JSONL composition and source refusal/replay evidence; synthetic in-memory only, pricing/discount/quote authority UNDETERMINED — Astra/User, no payment handoff or activation.
- [Locally calculated booking quotes](../reference/booking_resale_admission/README.md#locally-calculated-booking-quotes) · [plan-local-calculated-booking-quotes evidence](../validation/2026-11-03-plan-local-calculated-booking-quotes/README.md) — Opt-in single-line undiscounted KRW calculation source on both local desks; CALCULATION_ONLY, no authenticated quote authority, payment handoff or activation; pricing/discount/quote policy remains UNDETERMINED — Astra/User.
- [Request-time calculated booking confirmation](../reference/booking_resale_admission/README.md#request-time-calculated-booking-confirmation) · [plan-local-booking-calculation-inputs evidence](../validation/2026-11-04-plan-local-booking-calculation-inputs/README.md) — Complete request text on both local booking desks without startup quote recordings; calculator/confirmation composition only, CALCULATION_ONLY and MOCK_GATE_ONLY remain distinct; no authority decision, payment handoff or activation.
- [Calculation-only booking quote preview](../reference/booking_resale_admission/README.md#calculation-only-booking-quote-preview) · [plan-local-booking-quote-preview evidence](../validation/2026-11-04-plan-local-booking-quote-preview/README.md) — Complete unchanged quote on both local booking desks before explicit confirmation; no reservation access, mutation clock, key binding or source fetch; B03/B05 stay partial and quote authority remains undetermined.

- [Shared local ticket settlement controls](../reference/booking_resale_admission/README.md#explicit-settlement-controls-on-the-shared-ticket-desk) · [plan-local-ticket-settlement-controls evidence](../validation/2026-11-03-plan-local-ticket-settlement-controls/README.md) — Five explicit existing settlement selectors on the shared ticket graph; synthetic in-memory evidence, policy/legal treatment UNDETERMINED, pending review and CI.

- [Shared local ticket refund controls](../reference/booking_resale_admission/README.md#explicit-refund-controls-on-the-shared-ticket-desk) · [plan-plan-local-ticket-refund-controls evidence](../validation/2026-11-03-plan-plan-local-ticket-refund-controls/README.md) — Explicit refund obligations and synthetic recorded cancellation acceptance on the shared settlement machine; policy and liability UNDETERMINED, no automatic ticket effects or external return closure; pending review and CI.
- [Shared local ticket recorded statements and distribution](../reference/booking_resale_admission/README.md#recorded-statements-and-explicit-distribution-on-the-shared-ticket-desk) · [plan-local-ticket-statement-distribution evidence](../validation/2026-11-03-plan-local-ticket-statement-distribution/README.md) — Explicit recorded commit/later observation and caller-ordered distribution on the shared settlement; synthetic only, policy UNDETERMINED, independent review and exact-head CI pending.
- [Shared local settlement failure, cancellation and reconciliation](../reference/booking_resale_admission/README.md#settlement-failure-cancellation-and-reconciliation-on-the-shared-ticket-desk) · [plan-local-ticket-settlement-exceptions evidence](../validation/2026-11-03-plan-local-ticket-settlement-exceptions/README.md) — Explicit existing FSM controls with strict JSONL selectors; process-local reconciliation, no automatic ticket or external money effects; legal effects UNDETERMINED — User/legal; independent review and exact-head CI pending.
- [Initiating settlement from local ticket records](../reference/booking_resale_admission/README.md#initiating-settlement-from-local-ticket-records) · [plan-local-ticket-settlement-inputs evidence](../validation/2026-11-04-plan-local-ticket-settlement-inputs/README.md) — Explicit booking/resale source selection on the same in-memory graph; single source read and existing initiation call, manual/source replay parity and separate lifecycle requests; synthetic only, policy/legal treatment UNDETERMINED, non-author review and exact-head CI pending.
- [Request-time synthetic settlement facts](../reference/booking_resale_admission/README.md#request-time-synthetic-settlement-facts) · [plan-local-settlement-fact-inputs evidence](../validation/2026-11-04-plan-local-settlement-fact-inputs/README.md) — Complete local statement and cancellation acceptance fields without startup recordings; unchanged FSM replay/refusals, explicit distribution/refund steps, synthetic flags preserved; non-author review and exact-head CI pending.
- [Live local ticket subprocess client](../reference/booking_resale_admission/README.md#live-local-subprocess-client) · [plan-local-ticket-stdio-client evidence](../validation/2026-11-04-plan-local-ticket-stdio-client/README.md) — Explicit single-child JSONL exchanges, caller-directed requests and transport uncertainty fencing; synthetic/non-production only, review and exact-head CI pending.
- [Request-time local resale inputs](../reference/booking_resale_admission/README.md#request-time-resale-inputs) · [plan-local-resale-request-inputs evidence](../validation/2026-11-04-plan-local-resale-request-inputs/README.md) — Complete caller inputs through one existing FSM listing call, empty-offer file/stdin transcripts and explicit continuation; synthetic only, policy/legal effects UNDETERMINED, non-author review and exact-head CI pending.

- [Request-time local admission inputs](../reference/booking_resale_admission/README.md#request-time-admission-inputs) · [plan-local-admission-request-inputs evidence](../validation/2026-11-04-plan-local-admission-request-inputs/README.md) — Separate complete caller-input authorization/consumption on standalone and shared desks, empty-recording file/stdin transcripts and existing FSM checks/replay semantics; synthetic only, policy/legal effects UNDETERMINED, non-author review and exact-head CI pending.

## Guided local booking console evidence

- [Source-backed booking console usage](../reference/booking_resale_admission/README.md#source-backed-booking-confirmation-in-the-live-consoles) · [2026-11-10 builder evidence](../validation/2026-11-10-plan-plan-local-source-quote-console/README.md) — Optional recorded/calculated sources on one live local child, explicit confirmation/current views, historical replay, original refusals and terminal fencing. Policy UNDETERMINED — Astra/User; legal effects UNDETERMINED — User/legal; independent exact-head A2 review and KTX/KIX CI remain pending.

- [Guided local booking console usage](../reference/booking_resale_admission/README.md#guided-local-booking-console) — standard-library prompts over one local synthetic desk; calculation-only preview and explicit mock reservation confirmation.
- [2026-11-05 console builder validation](../validation/2026-11-05-plan-plan-local-booking-console/README.md) — coverage mapping, executed commands, protected-byte checks and pending non-author exact-head review/CI. This index grants no production or merge authority.

- [Guided local resale console usage](../reference/booking_resale_admission/README.md#guided-local-resale-console) · [2026-11-05 resale console builder evidence](../validation/2026-11-05-plan-plan-local-resale-console/README.md) — Standard-library prompts over one live synthetic ticket desk; separate listing/payment/ownership outcomes, explicit replay/current views and terminal uncertainty fencing. No policy or capability-grade change; independent exact-head review/CI pending.

- [Guided local admission console usage](../reference/booking_resale_admission/README.md#guided-local-admission-console) · [2026-11-05 admission console builder evidence](../validation/2026-11-05-plan-plan-local-admission-console/README.md) — One socket-free synthetic desk, separate explicit authorization/consumption, receipt snapshots versus current local observations, decline and terminal fencing. Timing/identity/legal policy remain UNDETERMINED; no grade change, independent exact-head review/CI pending.

- [Guided local settlement console usage](../reference/booking_resale_admission/README.md#guided-local-settlement-console) · [2026-11-05 settlement console builder evidence](../validation/2026-11-05-plan-plan-local-settlement-console/README.md) — One local synthetic desk, explicit statement/distribution/refund/acceptance selections, separate service cash/allocation/refund/PG-adjustment fields and historical/current views; policy/legal effects UNDETERMINED, independent exact-head review/CI pending.
- [Caller-entered settlement policy and distribution order](../reference/booking_resale_admission/README.md#caller-entered-policy-and-distribution-order) · [2026-11-08 composer builder evidence](../validation/2026-11-08-plan-local-settlement-input-composer/README.md) — Additive guided policy fields and ordered payees, raw-JSON parity and one request per explicit confirmation; synthetic P04/F01–F03 only, policy/legal treatment UNDETERMINED, exact-head review/CI pending.
- [Start synthetic settlements from booking/resale](../reference/booking_resale_admission/README.md#guided-local-settlement-console) · [2026-11-05 start-flow builder evidence](../validation/2026-11-05-plan-local-settlement-console-start/README.md) — Explicit source, identifiers, debtor, synthetic policy and keys; separate initiation/authorization/capture confirmations, source-owned amount/currency and continued statement/distribution/refund controls. No automatic ticket binding or payment observation; no capability grade change, policy/legal effects UNDETERMINED, exact-head review/CI pending.

- [Recorded offer/presentation console usage](../reference/booking_resale_admission/README.md#recorded-offers-and-presentations-in-the-ticket-console) · [2026-11-09 builder evidence](../validation/2026-11-09-plan-local-recorded-ticket-console/README.md) — Existing local recorded selectors with separate literal confirmation, explicit replay/current views and terminal fencing. Synthetic only; policy/legal effects remain UNDETERMINED, non-author exact-HEAD review and KTX/KIX checks pending.
- [Shared local ticket console usage](../reference/booking_resale_admission/README.md#shared-local-ticket-console) · [2026-11-05 shared console builder evidence](../validation/2026-11-05-plan-local-shared-ticket-console/README.md) — Booking/resale/admission/settlement navigation over one live synthetic desk, explicit current views, fresh booking previews on re-entry and session-wide terminal fencing. No policy or capability-grade change; non-author exact-head review and KTX/KIX CI pending.
- [Caller-entered synthetic resale console payments](../reference/booking_resale_admission/README.md#caller-entered-synthetic-resale-payments-in-the-shared-console) · [2026-11-06 payment input builder evidence](../validation/2026-11-06-plan-plan-local-resale-payment-console-inputs/README.md) — Explicit buyer/null, integer amount, reference and key over one shared child; separately selected settlement/transfer, original refusals/replay and terminal fencing. Policy UNDETERMINED — Astra/User; provider authentication UNDETERMINED — Toss/User; non-author exact-head review and CI pending.
- [Guided local ticket exception actions](../reference/booking_resale_admission/README.md#guided-local-ticket-exception-actions) · [2026-11-06 builder evidence](../validation/2026-11-06-plan-plan-local-ticket-exception-console/README.md) — Confirmed reconciliation on all four surfaces plus existing settlement fail/cancel; historical receipts, explicit current views and session fencing. Policy UNDETERMINED — Astra/User; legal/accounting effects UNDETERMINED — User/designated advisers; non-author exact-head A2 review and KTX/KIX CI pending.
- [Guided local fulfillment console](../reference/booking_resale_admission/README.md#guided-local-fulfillment-in-the-shared-console) · [2026-11-05 builder evidence](../validation/2026-11-05-plan-local-fulfillment-console/README.md) — Explicit synthetic paid-order binding/issuance, separate source-backed admission/resale adoptions, authorization and independently confirmed consumption on one local graph; historical receipts versus current views and session-wide fencing. No policy/capability-grade change; non-author exact-head review and KTX/KIX CI pending.

## 2026-11-05 로컬 신용 데스크 — 위치 안내만

- [F04 local credit desk usage](../reference/credit_advance_f04/README.md) — synthetic-only importable session and strict JSONL CLI over the unchanged credit FSM; optional real local settlement replay for the bound-draw COMMITTED gate; no policy, approval or runtime activation.
- [plan-local-credit-desk evidence](../validation/2026-11-05-plan-local-credit-desk/README.md) — builder-authored local checks and deterministic transcripts; non-author exact-head review and KTX/KIX CI remain separate gates.
- [Live local credit subprocess client](../reference/credit_advance_f04/README.md#live-local-subprocess-client) · [runnable example](../reference/credit_advance_f04/example_credit_client.py) · [plan-local-credit-stdio-client evidence](../validation/2026-11-06-plan-local-credit-stdio-client/README.md) — Explicit single-child JSONL exchanges, caller-directed requests and transport uncertainty fencing; synthetic/non-production only, non-author review and exact-head CI remain separate gates.

## 2026-11-05 로컬 AI 위임 데스크 — 위치 안내만

- [Local AI delegation desk usage](../reference/ai_delegation/README.md) — seven explicit session methods and a strict JSONL CLI over the unchanged synthetic mock; execution disabled, A5 check-order discrepancy retained with its owners, no policy or runtime activation.
- [plan-local-ai-delegation-desk evidence](../validation/2026-11-05-plan-local-ai-delegation-desk/README.md) — builder-authored coverage, executed commands and deterministic transcripts; A2 non-author exact-head review and KTX/KIX CI remain separate gates.

## 2026-11-05 위치 동기화 — observed main #398

고정 기준 cached `origin/main` `bca90b865442ba287b4aecf5ca6b5bde5d767a3a`; 원격 최신성은 fetch NOT_RUN으로 미검증이다. #290–#398의 104개 first-parent 병합 위치는 [개발계획 §5](DEVELOPMENT_PLAN.md#5-전체-단계), [capability register](status/CURRENT_CAPABILITY_REGISTER.md), [loop-node crosswalk](status/LOOP_NODE_CROSSWALK.md)에 연결한다. 기존 날짜별 집계·등급·소유자·열린 정지는 그대로다. 서로 다른 coverage 등급은 합산하지 않는다. 현재 source-map별 집계는 [roll-up](status/EVIDENCE_MAP_ROLLUP.md)과 아래 검증 기록의 실제 checker 출력으로 확인한다.

- [plan-register-index-sync-20261105](../validation/2026-11-05-plan-register-index-sync-20261105/README.md) — §5 추가 71행, register 16행의 fixture 위치·근거, crosswalk 추가 14행·56 nonmatch·5 absent 번호 및 실제 로컬 검증. 등급·상태·소유자·canonical 완료 변경 없음.

현재 index checker 집계(새 검증 기록 포함): **scanned=361, indexed=326, allowlisted=35**. 과거 집계는 당시 기준이며 바꾸지 않는다. 25개 계약의 roll-up은 textual index이며 다른 coverage 등급을 하나의 완료 수로 더하지 않는다.

## 2026-11-06 로컬 AI 위임 console — 위치 안내만

- [Console 사용법](../reference/ai_delegation/README.md#interactive-console) — 명시적 입력·preview·SUBMIT, 합성 grant/query/proposal/결정/회수와 현재 기록 replay. 실행·효과 플래그는 false다.
- [Console builder 검증 기록](../validation/2026-11-06-plan-plan-local-delegation-console/README.md) — 기존 coverage mapping, 실제 로컬 명령과 한계. 독립 A2 검토·exact-head CI·병합 승인이 아니며 A5의 class-C check-order 및 missing-grant 해석은 Astra/User 미해결 상태다.

이 기록 추가 후 로컬 index checker 집계: **scanned=362, indexed=327, allowlisted=35**. 위 집계는 각 기록 당시 기준으로 보존한다.

- [Guided local payment lookup console](../reference/provider_facts/README.md#guided-local-payment-lookup-console) · [2026-11-07 builder evidence](../validation/2026-11-07-plan-local-payment-lookup-console/README.md) — Explicit synthetic fixture, complete OperationRef preview and one confirmed local router lookup; no payment-completion decision or economic application. Provider authentication UNDETERMINED — Toss/User; non-author A2 exact-head review and KTX/KIX CI remain required.

- [Guided reward console subprocess mode](../reference/token_reward/README.md#guided-local-reward-console) · [2026-11-07 builder evidence](../validation/2026-11-07-plan-plan-local-reward-live-console/README.md) — One live synthetic local reward desk across confirmed actions and explicit reads; uncertainty stops submission, no retry/fallback, no policy, FSM or capability-grade change.
- [Reward identity and synthetic approval composer](../reference/token_reward/README.md#guided-local-reward-console) · [2026-11-08 builder evidence](../validation/2026-11-08-plan-local-reward-approval-composer/README.md) — Optional `:guided` entry with explicit evidence and prior-record omission; raw JSON and live local desk operations remain available. Caller assertions only; no approver provisioning, policy value or capability-grade change. Non-author exact-head review and required CI remain pending.
- [Reward source snapshot composer](../reference/token_reward/README.md#guided-local-reward-console) · [2026-11-09 builder evidence](../validation/2026-11-09-plan-local-reward-source-composer/README.md) — Explicit synthetic source phase, currency and finality flags with opaque additional JSON fields for observation, eligibility, cancellation and refund; no source-machine connection, policy default, FSM or capability-grade change. A2 non-author exact-head review and required KTX/KIX CI remain pending.

- [Reusable local delegation client and subprocess console](../reference/ai_delegation/README.md#reusable-local-subprocess-client) — standard-library JSONL child ownership, explicit confirmations, terminal transport fencing; execution disabled, A5 and policy/identity/legal owners unchanged.
- [Local delegation live console builder evidence](../validation/2026-11-07-plan-plan-local-delegation-live-console/README.md) — source-informed coverage, actual local checks, preservation and transcripts; no status promotion, A2 review or exact-head CI claim.

- [Guided delegation input composer builder evidence](../validation/2026-11-08-plan-local-delegation-input-composer/README.md) — optional guided composition, unchanged envelopes, local child parity and failure fencing; A5, policy owners, A2 review and exact-head CI gates remain unchanged.
- [Guided delegation registry initialization builder evidence](../validation/2026-11-10-plan-local-delegation-guided-init/README.md) — fixture-free confirmed startup, correlated acknowledgement and failure fencing; synthetic identities only, authority UNDETERMINED — Astra/User, A5 and exact-head review/CI gates unchanged.

- [Synthetic local pool accounting workbench](../reference/token_reward/README.md#local-pool-accounting-workbench) · [2026-11-09 pool workbench builder evidence](../validation/2026-11-09-plan-plan-local-pool-accounting-workbench/README.md) — Explicit five-pool initialization, direct model credit/spend/view, confirmed guided mutations and original refusals. Separate POINT_F4 process-local simulation; pool/funding/approval values UNDETERMINED — Astra/User, accounting/legal treatment UNDETERMINED — User/designated advisers; A2 non-author exact-head review and KTX/KIX CI pending.

- [Guided synthetic pool opening composer](../reference/token_reward/README.md#local-pool-accounting-workbench) · [2026-11-09 opening composer builder evidence](../validation/2026-11-09-plan-local-pool-opening-composer/README.md) — Optional explicit five-balance entry, shared initialization confirmation and unchanged process-local accounting; no funding or policy defaults. A2 non-author exact-final-head review and KTX/KIX CI remain pending.

- [Live synthetic pool client and subprocess console](../reference/token_reward/README.md#live-pool-subprocess-client) · [2026-11-09 live pool builder evidence](../validation/2026-11-09-plan-local-pool-live-console/README.md) — One persistent caller-initialized local child, confirmed mutations and explicit reads; complete synthetic envelopes, terminal uncertainty fencing and child cleanup. Pool/funding policy UNDETERMINED — Astra/User; accounting UNDETERMINED — User/designated advisers. A2 non-author exact-final-head review and KTX/KIX CI remain pending.

- [Guided live pool initialization](../reference/token_reward/README.md#live-pool-subprocess-client) · [2026-11-10 guided live builder evidence](../validation/2026-11-10-plan-local-pool-guided-live-init/README.md) — Confirmed five-balance initialization over stdin to one local child without an initialization fixture file; complete envelope parity and terminal initialization uncertainty cleanup. Funding policy UNDETERMINED — Astra/User; accounting UNDETERMINED — User/designated advisers. A2 non-author exact-final-head review and KTX/KIX CI remain delivery gates.

## 2026-11-10 로컬 결제 효과 데스크 — 위치 안내만

- [Synthetic local payment effect desk](../reference/payment_effects/README.md) — explicit synthetic fixture initialization of one private in-memory Core, the four already-published effect commands and detached selected views. `send_effect` is a local intent only; no provider, bank, chain or network transmission, pending Finance projection or new protocol command.
- [plan-plan-local-payment-effect-desk builder evidence](../validation/2026-11-10-plan-plan-local-payment-effect-desk/README.md) — real JSONL subprocess journeys, direct-Core parity, existing coverage mapping, actual local commands and protected-file preservation. Product values UNDETERMINED — Astra/User; provider facts UNDETERMINED — provider/User; legal/accounting treatment UNDETERMINED — User/designated advisers. Non-author exact-head review and KTX/KIX CI remain separate gates.

## 2026-11-10 Manifest-v1 verifier negative vectors — 위치 안내만

- [plan-manifest-verifier-negative-vector-comple builder evidence](../validation/2026-11-10-plan-manifest-verifier-negative-vector-comple/README.md) — a 56-case companion single-fault matrix over the manifest, `bootstrap-2` profile and sidecar, run by the SDK conformance harness against a temporary verifier root. Every case asserts the exact error set without ordering. Positive manifest/profile/sidecar/vector bytes and `verify_compat.mjs` are unchanged; SD1 stays OPEN, scope stays BOOTSTRAP, and no semantic or N/N-1 claim is added.

## 2026-11-10 audit #30 위치 동기화 — 위치 안내만

Bounded selection: 정확히 PR #426–#435이며, #399–#425와 #435 이후 범위는 이 절의 대상이 아니다. 이 절은 위치 안내만이며 canonical node 수락·완료·등급·상태·소유자·집계 변경이 아니다. 관측 base와 `origin/main`은 `bee3fc18281ca38204930d80a0e665b9575985d4`(merge #435)이다. Canonical counting은 계속 `DECISION_REQUIRED · Astra`다.

- [개발계획 §5 audit #30 보충](DEVELOPMENT_PLAN.md#2026-11-10-audit-30--bounded-current-tree-location-supplement)
- [capability register — Audit30 supplement](status/CURRENT_CAPABILITY_REGISTER.md#audit30-current-tree-supplement)
- [loop-node crosswalk §8](status/LOOP_NODE_CROSSWALK.md#8-audit30-current-tree-supplement)
- [audit #30 builder 검증 기록](../validation/2026-11-10-audit30-sync-nov10-location-tables/README.md) — 관측 SHA, first-parent merge mapping, 실제 로컬 checker 결과, locked blob 및 `reference/v0.3-rc1/**` 보존, 남은 전달 gate. 비작성자 검토·exact-head KTX/KIX CI·병합 승인이 아니다.

SD1(`OPEN`, owner User), A5, RS-4 L2(`FAILED_MEASUREMENT`/HOLD) 및 Stage-5 gate는 기존 조건과 소유자로 열린 채 남는다. 운영 capability 수 **0**, semantic consumers **HOLD**, unsupported bindings **NOT_BOUND**를 바꾸지 않는다.

## 2026-11-10 commerce journey end-to-end conformance — 위치 안내만

- The Commerce companion evidence index provides non-normative navigation across nineteen packs and 438 steps, with exact case/step/action associations, byte pins, resolvable outcomes and replay locations. Semantic consumption remains `HOLD_SEMANTIC`. The historical consumer index retains 13 `NOT_BOUND` reads, SD1 remains `OPEN` and User-owned, and external acceptance remains `UNVERIFIED`. [Index](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md) · [JSON](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json) · [Initial index validation](../validation/2026-11-17-plan-commerce-companion-evidence-index/README.md)
- The original booking and current holder replay follows `reserve-A` and `issue-A` across the pre-commit refusal, settlement commit and explicit resale acceptance. The booking keeps `buyer-A`, the primary payment reference and `issue-A` throughout. Only the explicit acceptance gives `buyer-B` the version-2 right. [Checkpoint matrix, bindings and source receipts](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#original-booking-and-current-holder-after-resale) · [Read fixture](../reference/booking_resale_admission/fixtures/commerce_original_booking_after_resale_v1.json) · [Builder validation](../validation/2026-12-03-plan-commerce-original-booking-after-resale/README.md)
- The credential read after resale pack pairs four complete `get_credential` envelopes with the existing write receipts. Listing locks the presentation, payment preserves the lock, and transfer makes version 1 stale at the same admission watermark. [Replay guide](../reference/booking_resale_admission/README.md#commerce-credential-read-after-resale-vectors) · [Builder validation](../validation/2026-11-28-plan-commerce-credential-read-after-resale/README.md)
- The resale buyer presentation and venue credential pair follows `issue-1` after transfer and admission adoption. The resale read matches `buyer-2` at version 2. The venue credential and the explicit authorization attempt both report `STALE_VERSION`. The companion index resolves each read to its own manifest and grant. [Read pair lookup](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#resale-buyer-presentation-and-venue-credential) · [Builder validation](../validation/2026-11-29-plan-commerce-resale-entry-evidence/README.md)
- A missing `authorize-B` reply leaves the caller at `UNKNOWN`. The venue sees `ELIGIBLE` before dispatch or `AUTHORIZED` after success. Both histories retain the active version-1 right without consumption. Operation recovery remains `NOT_BOUND`. [Read fixture](../reference/booking_resale_admission/fixtures/commerce_authorization_loss_reads_v1.json) · [Builder validation](../validation/2026-12-26-plan-plan-commerce-authorization-loss-reads/README.md)
- After a lost `consume-B` reply, the local admission point read shows `AUTHORIZED` at version 1 before dispatch and `CONSUMED` at version 2 after dispatch. The resale recovery route returns `UNKNOWN` with retry denied in both cases. [Read pair bindings and replay](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#admission-read-after-a-lost-consume-reply) · [Builder validation](../validation/2026-11-30-plan-commerce-admission-read-after-loss/README.md)
- The two-gate admission pack replays both presentation orders from `booking-admission/adopt-B`. In each order, the first gate consumes once and advances the right to version 2. The losing authorization and consume preserve all five accepted journals. [Replay guide](../reference/booking_resale_admission/README.md#commerce-two-gate-admission-vectors) · [Builder validation](../validation/2026-11-28-plan-commerce-two-gate-admission/README.md)
- Two separately paid tickets present the same admission ID. A holds `admit-A`. B receives `ADMISSION_BINDING_CONFLICT` and stays issued and eligible. A's consume advances only A to version 2. [Checkpoint results, bindings and focused replay](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#cross-ticket-admission-id) · [Fixture](../reference/booking_resale_admission/fixtures/commerce_cross_ticket_admission_id_v1.json) · [Builder validation](../validation/2026-12-04-plan-commerce-cross-ticket-admission-id/README.md)
- Two paid and authorized tickets present the same consume ID. A consumes once. B receives `CONSUME_BINDING_CONFLICT` and stays authorized at version 1. A separate replay consumes B once with a fresh consume ID. [Checkpoint results, bindings and focused replay](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#cross-ticket-consume-id) · [Fixture](../reference/booking_resale_admission/fixtures/commerce_cross_ticket_consume_v1.json) · [Builder validation](../validation/2026-12-05-plan-commerce-cross-ticket-consume/README.md)
- The cross-order issuance pack continues the pinned `payment-2` checkpoint in two fresh hosts. The reused ID leaves the second paid order unissued, while the distinct ID issues one right. Both preserve the version-2 resale holder and record zero admission consumptions. [Checkpoint, outcomes and replay](../reference/booking_resale_admission/README.md#commerce-cross-order-issuance-vectors) · [Builder validation](../validation/2026-11-28-plan-commerce-cross-order-issuance/README.md)
- After an issuance ID collision, `buyer-3` reads `reserve-2` as `PAYMENT_NOTED` with its slot still reserved and no right. With a distinct ID, `reserve-2` reads `ISSUED` with `issue-2`. In both branches, `buyer-2` reads `issue-1` at version 2 for `reserve-1`, and `buyer-3` receives 404 for `issue-1`. [Bindings and replay](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#reads-after-a-cross-order-issuance-id-collision) · [Companion JSON](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json) · [Builder validation](../validation/2026-12-03-plan-commerce-issuance-collision-reads/README.md)
- The admission journal pack restores the same historical state and reconciles with `matched: true` while ownership matches. After explicit transfer to `buyer-2` at version 2, both diagnostics return `STALE_VERSION` with zero new consumptions. [Replay guide](../reference/booking_resale_admission/README.md#commerce-admission-journal-after-transfer-vectors) · [Builder validation](../validation/2026-11-28-plan-commerce-admission-journal-after-transfe/README.md)
- The replacement admission pack records `GATE_MISMATCH` and `ADMISSION_REQUEST_MISMATCH` on the same replacement authorization. The matching pair consumes once, advances the right to version 2 and appends one entry to each bound journal. [Replay guide](../reference/booking_resale_admission/README.md#commerce-replacement-admission-binding-vectors) · [Builder validation](../validation/2026-11-27-plan-commerce-replaced-admission-binding/README.md)
- The socket-free booking and admission reads show `admit-1` at the original checkpoint and `admit-2` through replacement and both refused consumes. Only the final consume records `consume-2` and version 2. [Checkpoint reads and receipts](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#replacement-admission-binding) · [Builder validation](../validation/2026-12-03-plan-commerce-replacement-admission-reads/README.md)
- The same consume request succeeds one millisecond before fixture authorization expiry and returns `ADMISSION_EXPIRED` at expiry. Booking and admission read version 2 after the success and preserve version 1 with a null consume ID after the refusal. [Four checkpoints and receipts](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#admission-authorization-expiry-cutoff) · [Builder validation and replay](../validation/2026-12-06-plan-commerce-admission-expiry-cutoff/README.md)
- After expiry and resale transfer, the original key returns the first authorization receipt and a fresh version-1 consume returns `STALE_VERSION`. Detached test-harness observations show `buyer-2` at version 2, no accepted journal entries from either call, and no consumption. [Replay guide and command](../reference/booking_resale_admission/README.md#commerce-admission-replay-after-resale-vectors) · [Builder validation](../validation/2026-11-26-plan-commerce-admission-replay-after-resale/README.md)
- The resale buyer-hold release pack records `BUYER_MISMATCH`, a successful release to `LISTED`, and the historical release receipt while the current listing retains a fresh hold. Subsequent payment observation and explicit transfer have separate receipts. [Replay guide](../reference/booking_resale_admission/README.md#commerce-resale-buyer-hold-release-vectors) · [Builder validation](../validation/2026-11-20-plan-commerce-resale-buyer-release/README.md)
- Five market-page and seller-detail pairs follow the buyer-hold release through transfer. The page shows `list-1` after the first release and stays empty after `hold-2`, even when the duplicate release receipt reports `LISTED`. [Checkpoint lookup and replay](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#resale-buyer-hold-release) · [Builder validation](../validation/2026-12-02-plan-plan-commerce-release-replay-market-read/README.md)
- The fixture tuple conformance pack records the scoped mock semantic grant for 28 actions at `8ba7f6c`. [Consumer handoff](status/COMMERCE_FIXTURE_TUPLE_CONFORMANCE_V1.md) · [Builder validation](../validation/2026-11-20-kix-commerce-fixture-tuple-conformance/README.md)
- Six resale fixture reads have local integration routes and a separate consumer mapping for the 13 Commerce rows. [Fixture decision](decisions/COMMERCE_RESALE_READ_TRANSPORT.md) · [Consumer handoff](status/COMMERCE_RESALE_READ_TRANSPORT.md)
- With the readiness journal active, in-process dispatch refuses all 28 listed Commerce actions with HTTP status 422 and `READINESS_FSM_REFUSED`. The SDK selector returns `HOLD_SEMANTIC` for each refusal. [Gate evidence map](status/INTEGRATION_GATE_CONTRACT_EVIDENCE_MAP.md) · [Builder validation](../validation/2026-11-27-plan-producer-commerce-readiness-refusals/README.md)
- With the readiness journal disabled, socket-free gate replay checks the 56 first acceptances and seven listed business refusals against the pinned Commerce fixtures. [Builder validation](../validation/2026-11-27-plan-producer-gate-dispatch-outcomes/README.md)
- Socket-free gate replay with readiness disabled checks all 53 pinned Commerce controls, including 51 exact business refusals, one historical admission receipt and one schema rejection before dispatch. All five FSMs preserve their state and accepted journals for every control, and the SDK returns `HOLD_SEMANTIC` for all 53. [Builder validation](../validation/2026-11-28-plan-producer-gate-control-outcomes/README.md)
- The offline grant lookup cases identify the exact resale cancellation vector by envelope, ordered setup and typed outcome, and preserve `NOT_BOUND` for the reads and proposed recovery lookup. [Builder validation](../validation/2026-11-20-plan-producer-grant-selection-vectors/README.md)
- The Commerce nullable-field matrix checks 40 envelopes at the SDK and gate and records which exact requests select a listed vector. [Builder validation](../validation/2026-11-28-plan-producer-nullable-field-conformance/README.md)
- Five Commerce distribution-order cases replay the same committed settlement and check SDK and gate schema validation, settlement refusals, and exact grant selection. [Builder validation](../validation/2026-11-28-plan-producer-distribution-order-conformance/README.md)
- The paired admission lost-reply vectors record the same Commerce `UNKNOWN` observation for loss before and after dispatch. [Replay guide](../reference/booking_resale_admission/README.md#commerce-admission-lost-reply-vectors) · [Builder validation](../validation/2026-11-20-plan-commerce-admission-lost-reply/README.md)
- The paired resale transfer lost-reply vectors record the same Commerce `UNKNOWN` after a recorded mock payment, with producer evidence for both ownership outcomes. [Replay guide](../reference/booking_resale_admission/README.md#commerce-resale-transfer-lost-reply-vectors) · [Builder validation](../validation/2026-11-24-plan-commerce-transfer-lost-reply/README.md)
- The resale transfer recovery companion pairs the writer's recovery read with both buyers' holder reads. A drop before dispatch returns `UNKNOWN` and leaves `buyer-1` at version 1. Withholding the successful reply lets the writer recover the original receipt and `buyer-2` read version 2. The other buyer receives HTTP 404 in each history. [Bindings and socket-free replay](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#resale-transfer-receipt-recovery-and-holder-reads) · [Builder validation](../validation/2026-12-01-plan-commerce-transfer-recovery-and-holder/README.md)
- When two paid listings submit `transfer-A`, A transfers to `recipient-A` at version 2. B returns HTTP 422 `TRANSFER_BINDING_CONFLICT` and retains its own payment and seller `buyer-B` at version 1. [Checkpoint reads and write evidence](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#two-paid-listings-with-one-transfer-id) · [Builder validation](../validation/2026-12-05-plan-commerce-cross-listing-transfer-id/README.md)
- The pre-commit resale refusal fixture shows when Commerce sees `SETTLEMENT_NOT_COMMITTED` and when it sees `UNKNOWN` after the same request. [Consumer surface map](status/CONSUMER_SURFACE_BOUNDARY_MAP.md#scoped-commerce-fixture-qualification) · [Builder validation](../validation/2026-11-26-plan-commerce-withheld-resale-refusal/README.md)
- The refused transfer recovery companion follows `listing-A` on two fresh gates. A-1 returns bare `UNKNOWN` after the withheld refusal and again after A-2 succeeds on the delivered control. The control recovers the exact `accept-A` receipt and shows `buyer-B` at version 2. [Write outcomes, published reads and replay](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#refused-transfer-and-later-receipt-recovery) · [Builder validation](../validation/2026-12-01-plan-commerce-refused-transfer-recovery/README.md)
- The paired issuance lost-reply vectors record the same Commerce `UNKNOWN` after `payment-B`, with producer evidence for a paid reservation and an issued mock right. [Consumer handoff](status/COMMERCE_FIXTURE_TUPLE_CONFORMANCE_V1.md#consumer-handoff) · [Builder validation](../validation/2026-11-24-plan-commerce-issuance-lost-reply/README.md)
- After a lost `issue-B` reply, the booking read shows `PAYMENT_NOTED` when the request never reaches dispatch and `ISSUED` with right `issue-B` at version 1 when the success is withheld. Before venue adoption, both credential reads return HTTP 422 `UNKNOWN_RIGHT`. [Companion bindings and replay](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#issuance-reads-after-a-lost-reply) · [Builder validation](../validation/2026-11-30-plan-commerce-issuance-read-after-loss/README.md)
- The paired payment-observation lost-reply vectors record the same Commerce `UNKNOWN` with a `CONFIRMED` reservation before dispatch or `PAYMENT_NOTED` when the reply is withheld. [Consumer handoff](status/COMMERCE_FIXTURE_TUPLE_CONFORMANCE_V1.md#consumer-handoff) · [Builder validation](../validation/2026-11-25-plan-commerce-payment-observation-lost-reply/README.md)
- The booking and credential reads after a lost `payment-B` reply show whether the original payment reference is visible. Both credential reads return HTTP 422 `UNKNOWN_RIGHT`, and each read appends zero journal entries. [Companion bindings and replay](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#booking-reads-after-a-lost-payment-observation-reply) · [Builder validation](../validation/2026-12-01-plan-commerce-payment-loss-booking-reads/README.md)
- One `order-B` fixture follows the wrong primary amount, valid payment, issuance and the wrong adoption payment reference before successful adoption, authorization and consumption. After the adoption refusal, booking identifies `issue-B` and the venue returns `UNKNOWN_RIGHT`. [Six checkpoints, write evidence, read bindings and replay](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#order-b-payment-refusals-through-venue-entry) · [Builder validation](../validation/2026-12-06-plan-commerce-payment-to-entry-reads/README.md)
- The paired refund acceptance lost-reply vectors record the same Commerce `UNKNOWN` with 12,000 KRW outstanding before dispatch or 12,000 KRW accepted when the reply is withheld. [Consumer handoff](status/COMMERCE_FIXTURE_TUPLE_CONFORMANCE_V1.md#consumer-handoff) · [Builder validation](../validation/2026-11-25-plan-commerce-refund-acceptance-lost-reply/README.md)
- The refund receipt recovery replay pairs the two loss branches with the published recovery and settlement point reads. A drop before dispatch yields `UNKNOWN` with 12,000 KRW outstanding. A withheld successful reply yields `CUT_AVAILABLE` and then the complete first receipt, with 12,000 KRW accepted and zero outstanding. [Consumer handoff and socket-free replay](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#mock-refund-acceptance-receipt-recovery) · [Builder validation](../validation/2026-11-30-plan-commerce-refund-receipt-recovery/README.md)
- After a lost initial hold reply, Commerce records `UNKNOWN` in both histories. Before dispatch the booking read returns `UNKNOWN_RESERVATION` and slot 0 is `FREE`. After acceptance the booking is `HELD` and owns slot 0. [Paired reads and replay](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#booking-and-show-reads-after-a-lost-initial-hold-reply) · [Builder validation](../validation/2026-12-06-plan-commerce-initial-hold-loss/README.md)
- The paired reservation cancellation lost-reply fixture records the same Commerce `UNKNOWN` with slot 2 `RESERVED` before dispatch or `FREE` when the successful reply is withheld. [Fixture](../reference/booking_resale_admission/fixtures/commerce_cancel_lost_reply_v1.json) · [Replay](../reference/booking_resale_admission/test_commerce_cancel_lost_reply.py) · [Builder validation](../validation/2026-11-26-plan-commerce-cancel-lost-reply/README.md)
- The Commerce companion index links both complete booking and show replies for each lost cancellation branch. `reserve-C` is `CONFIRMED` and owns slot 2 before dispatch, and is `CANCELLED` with slot 2 `FREE` after dispatch. The caller stays `UNKNOWN` and receipt lookup stays `NOT_BOUND`. [Published bindings and replay](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#booking-and-show-reads-after-a-lost-cancellation-reply) · [Builder validation](../validation/2026-12-01-plan-commerce-cancel-loss-reads/README.md)
- The paired resale settlement commit fixture records the same Commerce `UNKNOWN` with settlement `CAPTURED` before dispatch or `COMMITTED` when the successful reply is withheld. Both histories end before transfer or distribution. [Fixture](../reference/booking_resale_admission/fixtures/commerce_resale_commit_lost_reply_v1.json) · [Replay](../reference/booking_resale_admission/test_commerce_resale_commit_lost_reply.py) · [Builder validation](../validation/2026-11-27-plan-commerce-resale-commit-lost-reply/README.md)
- The resale settlement commit recovery handoff uses the published local read to recover the complete first receipt after a successful commit went unacknowledged. Both callers start at `UNKNOWN`, and every recovery response denies retry. [Commerce companion evidence](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#resale-settlement-commit-recovery-handoff) · [Builder validation](../validation/2026-11-29-plan-plan-commerce-commit-recovery-handoff/README.md)
- The Commerce delivery evidence index links 17 cases to caller observations and producer evidence across eight delivery fixtures. [Index](status/COMMERCE_DELIVERY_EVIDENCE_INDEX_V1.json) · [Original index validation](../validation/2026-11-26-plan-commerce-delivery-evidence-index/README.md)
- The non-normative loss/recovery companion covers four loss histories. Initial hold stays `NOT_BOUND`. Resale payment, lost delisting and [resale buyer hold](../reference/booking_resale_admission/fixtures/commerce_buyer_hold_recovery_v1.json) use the published `get_operation_recovery` read under `commerce-resale-read-transport-1` with `retry_granted: false`, and every case stays `UNKNOWN` with zero follow-up calls. [Loss/recovery index](status/COMMERCE_LOSS_RECOVERY_INDEX_V1.json) · [Builder validation](../validation/2026-12-08-plan-plan-commerce-loss-recovery-index/README.md)
- [Resale buyer hold replay](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#recover-a-lost-resale-buyer-hold) compares a visible listing with a reserved listing after the same caller-visible loss. Both preserve seller ownership and grant zero retries. [Buyer hold validation](../validation/2026-12-22-plan-plan-commerce-buyer-hold-recovery/README.md)
- The show-scoped payment-reference pack records a same-show `PAYMENT_BINDING_CONFLICT`, a distinct payment before a separate transfer, and a second show's acceptance of the original reference in the same host. [Replay guide](../reference/booking_resale_admission/README.md#commerce-payment-reference-scope-vectors) · [Builder validation](../validation/2026-11-20-plan-commerce-payment-ref-scope/README.md)
- At `payment-2`, two `get_booking` calls with the same payment reference resolve `reserve-1` as issued on `show-1` and `reserve-2` as payment noted on `show-2`. [Responses and replay](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#show-scoped-payment-references) · [Builder validation](../validation/2026-12-05-plan-commerce-cross-show-payment-reads/README.md)
- The refused and accepted resale payment checkpoints both show `buyer-1` holding `issue-1` at version 1. The explicit transfer advances the listing to `buyer-2` at version 2, while all three booking replies retain the original purchase and issuance. [Checkpoint responses and write outcomes](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#booking-and-listing-at-the-resale-payment-checkpoints) · [Builder validation](../validation/2026-12-06-plan-commerce-resale-payment-checkpoints/README.md)
- After a lost resale payment reply, the original writer sees `UNKNOWN` before dispatch or recovers the exact first payment receipt after acceptance. The seller reads `LISTED` or `PAYMENT_NOTED` and holds `issue-1` at version 1 in both branches. [Recovery and seller reads](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#resale-payment-receipt-recovery-before-transfer) · [Builder validation](../validation/2026-12-07-plan-commerce-resale-payment-recovery/README.md)
- The competing resale buyer replay pairs three hold and payment refusals with the seller's listing read and the current holder's right read. The seller holds version 1 through the recipient's accepted payment, and the explicit transfer gives the recipient version 2. [Checkpoint responses and write outcomes](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#competing-resale-buyer) · [Builder validation](../validation/2026-12-07-plan-commerce-competing-resale-buyer/README.md)
- [Commerce settlement-bound resale refusal vectors](../reference/booking_resale_admission/README.md#commerce-settlement-bound-resale-refusal-vectors) · [builder evidence](../validation/2026-11-17-plan-commerce-bound-resale-refusals/README.md) — three source-informed portable histories: committed amount mismatch, failed settlement, and retained rejected transfer key after commitment followed by an explicit fresh-key transfer and accepted replay. Complete outcomes, source pins and detached five-machine diagnostics; every refusal preserves ownership/version and accepted journals. All 13 reads NOT_BOUND, semantic consumption HOLD_SEMANTIC, SD1 OPEN/User-owned; policy values UNDETERMINED with existing owners. A2 non-author exact-head review and KTX/KIX CI remain delivery gates.
- [Commerce settlement-bound issuance refusal vectors](../reference/booking_resale_admission/README.md#commerce-settlement-bound-issuance-refusal-vectors) · [builder evidence](../validation/2026-11-16-plan-commerce-bound-issuance-vectors/README.md) — two source-informed portable reservation histories through the unchanged in-process host: payment observation and explicit settlement binding, `SETTLEMENT_NOT_COMMITTED` refusals at AUTHORIZED and CAPTURED, an explicitly replayed original rejected key retaining its refusal after commit, a separate explicit fresh-key issuance, and a separate committed-gross amount mismatch (`SETTLEMENT_AMOUNT_MISMATCH`) preserving the paid reservation without creating a right. All five machines' snapshots, digests and journals are preserved around every refusal; rejected-key retention stays process-local. All 13 reads NOT_BOUND, semantic consumption HOLD_SEMANTIC, SD1 OPEN/User-owned; policy values UNDETERMINED with existing owners. A2 non-author exact-head review and KTX/KIX CI remain delivery gates.
- [Commerce resale/admission ordering vectors](../reference/booking_resale_admission/README.md#commerce-resale-and-admission-ordering-vectors) · [builder evidence](../validation/2026-11-16-plan-commerce-entry-resale-order-vectors/README.md) — two source-informed portable §11.4 histories with complete receipts, exact refusals, detached diagnostics and journals; cancellation requires later explicit authorization, authorization/consumption block resale. All 13 reads NOT_BOUND, semantic consumption HOLD_SEMANTIC, SD1 OPEN/User-owned; no consumer qualification. A2 non-author exact-head review and KTX/KIX CI remain delivery gates.
- After `consume-1`, the resale presentation still matches `buyer-1` at version 1, and the venue reports a consumed version-2 credential with `fresh=false` and `RIGHT_NOT_ACTIVE`. Both socket-free reads preserve the journals. [Bindings, receipts and replay](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#resale-presentation-and-venue-credential-after-consumption) · [Builder validation](../validation/2026-12-03-plan-commerce-presentation-after-consume/README.md)
- The market page drops `list-1` on cancellation, and the same `buyer-1` venue presentation becomes fresh with both credential IDs null. The later authorization supplies `admit-after`. [Paired checkpoints, bindings and replay](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#market-visibility-and-venue-credential-after-listing-cancellation) · [Builder validation](../validation/2026-12-04-plan-commerce-entry-after-delisting/README.md)
- After a lost delisting reply, recovery before dispatch returns `UNKNOWN`, with `list-1` still visible and the venue presentation locked. After acceptance, the seller recovers the exact cancellation receipt, the market page is empty, and the same venue presentation is fresh with null admission and consume IDs. [Both histories, route grants and replay](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#lost-delisting-reply-and-venue-eligibility) · [Builder validation](../validation/2026-12-08-plan-commerce-lost-delisting-receipt/README.md)
- A fork after cancellation relists the same version of `issue-1` as `list-2`. Only `list-2` appears on the market page, the seller can read both listing records, and the venue presentation returns `LISTING_LOCKED` with zero admissions. [Checkpoint responses, bindings and replay](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#active-listing-and-venue-credential-after-relisting) · [Builder validation](../validation/2026-12-04-plan-commerce-relisted-ticket-reads/README.md)
- Closing `list-1` retains `transfer-1` and the buyer's `issue-1` at version 2. The version-1 venue credential still returns `STALE_VERSION` for the buyer's version-2 presentation. [Checkpoint responses, bindings and replay](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#buyer-ticket-and-venue-credential-after-resale-closure) · [Builder validation](../validation/2026-12-05-plan-commerce-closed-resale-ticket/README.md)
- After closure, `buyer-2` sees an eligible version-2 ticket, while `reserve-1` still records `buyer-1` at version 1. The reservation-bound request for `list-2` returns HTTP 422 `NOT_HOLDER` and appends zero business journal entries. [Request, follow-up reads and separate receipts](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#buyers-relist-attempt-after-resale-closure) · [Builder validation](../validation/2026-12-06-plan-commerce-buyer-relist-after-close/README.md)
- [Historical Commerce receipt replay vectors](../validation/2026-11-15-plan-commerce-historical-receipt-vectors/README.md) — five source-informed in-process histories, canonical complete receipts/errors and explicit input/source pins. Replays retain first snapshots while current observations retain consumption, closure or refund state; no additional effects or journal append. Semantic consumption remains HOLD_SEMANTIC, 13 reads NOT_BOUND and SD1 OPEN/User-owned; A2 non-author exact-head review and KTX/KIX CI remain delivery gates.
- [Commerce expiry and stale-ownership vectors](../validation/2026-11-15-plan-commerce-temporal-vectors/README.md) — three source-informed in-process cases with complete ordered inputs, full receipt/refusal comparison and source pins. The 13 reads stay NOT_BOUND, SD1 stays OPEN/User-owned, and semantic consumption stays HOLD_SEMANTIC. Product time limits remain UNDETERMINED with Astra; review and exact-head CI remain delivery gates.
- Four booking and show read pairs follow the paid reservation from payment through expiry, refused issuance and refused cancellation. The booking retains its payment and slot 0 stays reserved without an issued right. [Checkpoint reads and replay](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#booking-and-show-reads-at-paid-reservation-expiry) · [Builder validation](../validation/2026-12-03-plan-plan-commerce-paid-expiry-reads/README.md)
- [Complete Commerce journey receipt vectors and local evidence](../validation/2026-11-13-plan-commerce-receipt-goldens/README.md) — 44 ordered in-process mock outcomes, full receipt byte comparison and source pins. The 13 reads stay NOT_BOUND, SD1 stays OPEN/User-owned, and semantic consumption stays HOLD_SEMANTIC. Independent exact-head review and CI remain delivery gates.
- [plan-commerce-journey-end-to-end-conformance builder evidence](../validation/2026-11-10-plan-commerce-journey-end-to-end-conformance/README.md) — one deterministic 44-step offline transcript through the published FSM catalogue on one show: reservation, primary payment observation, issuance, resale adoption/listing/transfer, admission, settlement distribution, cancellation/failure/refund and five adverse refusals. Command receipts are the only evidence; mock gate and mock settlement only, all funds/finality/production flags false, and the 13 read queries remain NOT_BOUND. Non-author exact-head review and KTX/KIX CI remain separate gates.

## 2026-11-10 settlement-to-credit boundary vectors — 위치 안내만

- [Cross-boundary settlement-to-credit vector pack](../reference/credit_advance_f04/README.md#cross-boundary-settlement-to-credit-vector-pack) · [builder evidence](../validation/2026-11-10-plan-settlement-credit-boundary-vectors/README.md) — six synthetic consumer-replay scenarios across the F01-F03 settlement to F04 credit boundary: literal captured/committed claim snapshots as the face with no derivation, frozen face and stable `view_claim`, refund obligation and partial acceptance with `funds_executed: false`, two advances sharing one exposure ledger with caller-supplied limits, and a reported reconciliation gap with no repair. Exact JSON vectors replay with a stdlib driver; no adapter, command, product policy, Finance design, funds or funds-finality claim. A2 non-author exact-head review and KTX/KIX CI remain separate gates.

## 2026-11-10 settlement variance contract — 위치 안내만

- [Settlement variance observation](../reference/credit_advance_f04/README.md#settlement-variance-observation-cr-capital-1110-1) · [builder evidence](../validation/2026-11-10-cr1110-settlement-variance-contract/README.md) — F04 §7.11 defines `variance = Σ settlement obligations[].outstanding − credit view_claim.open_face` over literal mock snapshots, with a required caller-supplied `tolerance` and no default. Non-zero or out-of-tolerance observations map to `NOT_BOUND` with repair `NONE`, fail-closed and without exposure authority; `cash_delta`/`recovery_delta` are diagnostic-only and the refund component is `NOT_BOUND`. Six canonical fixture scenarios plus a stdlib replay driver; no protocol command, FSM state, error-table entry, OpenAPI byte, product policy, funds or finality claim. A2 non-author exact-head review and KTX/KIX CI remain separate gates.

## 2026-11-11 shared exposure contract — 위치 안내만

- [Shared exposure observation](../reference/credit_advance_f04/README.md#shared-exposure-observation-cr-capital-1110-2) · [builder evidence](../validation/2026-11-11-cr1110-shared-exposure-contract/README.md) — F04 §7.12 defines the caller-grouped, observation-only aggregation of frozen `CreditMachine.view` snapshots sharing a debtor or pool label: advance-level exposure sums plus claim-level capacity counted once per distinct `claim_id`, with a required caller-supplied `limit` and no default. `within_limit` is inclusive and never an acceptance; the machine enforces only per-claim ceilings. Frozen faces are not recomputed and exposure moves only via the existing `draw`/`repay`/`close`/`default` transitions; the refund component is `NOT_BOUND`. Every observation maps to `NOT_BOUND` with repair `NONE`, fail-closed and without exposure authority; `group_id` is a label, not a legal party. Six canonical fixture scenarios plus a stdlib replay driver extend the boundary-vectors pack without duplicating it; no protocol command, FSM state, error-table entry, OpenAPI byte, product policy, funds or finality claim. A2 non-author exact-head review and KTX/KIX CI remain separate gates.

## 2026-11-11 partial-refund bearer REQUESTER (B5) — 위치 안내만

- [builder evidence](../validation/2026-11-11-cr1110-refund-bearer-requester/README.md) — owner decision 2026-11-10 adopts SET option B5 `REQUESTER` for partial refunds: the mock reports `refund_bearer_policy = "REQUESTER"`, `distribution_blocked` stays `false`, distribution continues without reducing payee faces or creating `recovery_due`, and the retained `REFUND_OBLIGATION_OPEN` gate in F04 is unchanged. The historical `DISTRIBUTION_BLOCKED_REFUND_BEARER_UNDEFINED` code stays in the SET §6 table as unreachable. All netting mechanics and numbers remain `UNDETERMINED`; the legal refund debtor is unchanged. Mock funds only, all execution flags false, no new protocol command. A2 non-author exact-head review and KTX/KIX CI remain separate gates.

## 2026-11-12 on-sale admission control (stage-5 local) — 위치 안내만

- [Contract revision ONSALE-STAGE5-LOCAL-0.1](../runtime/ONSALE_ADMISSION_CONTROL.md) · [builder evidence](../validation/2026-11-12-k-onsale-admission-control/README.md) — the historical R4 on-sale contract is refreshed for the adopted local, non-production PostgreSQL 17.11 backend: §§1–8 stay verbatim, and the revision adds the clause-by-clause local realization map (§9), the open values with owners (§10, DECISION_REQUIRED · Astra / UNDETERMINED) and the non-claims (§11). The new top-level `onsale/` package composes `durable/` unchanged and implements the waiting room and GA routing locally: GA sum invariant and per-shard capacity with no global hot row, waiting/admitted separation with a coarse versioned artifact and bounded authorized session views, §4 admission tokens with fixture HMAC signing (caller-supplied key, never stored), CommandIdentity without routing components, replay/conflict/UNKNOWN first-result semantics, versioned negative hints that are never a permanent SOLD verdict, queue-position-preserving reissue with single capacity consumption, five-class budgets with no starvation, first-of group-commit proposal, and append-only §8 evidence with per-row CRC fail-closed. No public endpoint, no new protocol command, all execution flags false; fairness/capacity/TTL/strategy/signature values are not invented. Non-author exact-head review and KTX/KIX CI remain separate gates.

## 2026-11-12 economics reference model (Track K stage 6, R-10) — 위치 안내만

- [Economics reference model](../reference/economics/README.md) · [builder evidence](../validation/2026-11-12-k-stage6-economics-reference/README.md) — synthetic-money economics as a reference model: one explicit, sequential, in-memory `EconomicsSession` composing unchanged published layers (`kix:commerce:2` calculation, the frozen lifecycle/finance Core, stage-5 pure capture admission with an optional local-PG binding, the SET-POLICY-DRAFT-0.4 settlement FSM, the four published payment-effect commands, and the resale `seller_due` face). Covers asset/policy authentication, OrderLine, immutable quotes, free orders, discounts, bundles, multiple intents and captures, allocation, refunds and payouts, resale seller payout and multiple assets. Internal Python API only — no wire names, no catalogue entries, no new protocol error codes; every rate/cap/TTL/budget/expiry is caller-supplied synthetic fixture input, nothing defaults a product policy value. u128 quotes above the KRW-only `10**12` fixture money bound are refused, never narrowed; non-KRW groups compose calculation/admission but their settlement binding is refused (no FX). `evidenceClass` is `SYNTHETIC_REFERENCE`, every execution flag false. Product policy values and new protocol commands stay `DECISION_REQUIRED · Astra`; legal/tax/accounting and provider-dependent values stay `UNDETERMINED` with their owners. The optional durable binding (`durable/test_economics_binding.py`) is local-only and not CI-wired. Non-author exact-head review and KTX/KIX CI remain separate gates.

## 2026-11-12 authenticated export (Track K stage 7, R-11) — 위치 안내만

- [Authenticated export fixture](../authenticated_export/README.md) · [builder evidence](../validation/2026-11-12-k-stage7-authenticated-export/README.md) — the new top-level `authenticated_export/` package composes `durable/` unchanged and implements `runtime/AUTHENTICATED_EXPORT.md` §§1–5 locally: one single-shard `SERIALIZABLE READ ONLY` MVCC snapshot as the source cut (`pg_current_snapshot()` identity + per-table `{rowCount, contentSha256}`; WAL LSN is provenance only, never the cut), projection-applied watermarks recorded separately with visible lag, an `ExportManifestV1`-shaped local manifest carrying the contract's exact field names, per-file sha256 + `manifestHash` binding, fixture HMAC-SHA256 authentication with caller-supplied keys and fail-closed consumer verification, a local atomic anti-rollback registry, the pinned `kix-local-export-types/1` type mapping (u128 decimal text Wide128-lossless, binary(16)/binary(32) hex widths, epoch-ms units, pinned vocabularies, verbatim inbox occurred-time text/offset), and an audit trace resolving query → exportId → manifest → cut/watermarks → files/hashes → schema versions. FULL_SNAPSHOT and INCREMENTAL (`table-keyset/1`, `startExclusive-endInclusive`, PK-identity dedup) modes; no multi-shard cut is certified and no global-atomicity claim is made. No Arrow/Parquet materialization; the production signing scheme, trust root/registry and anti-rollback policy stay `DECISION_REQUIRED · Astra`. The PG-bound suite is local-only and not CI-wired; all execution flags false. Non-author exact-head review and KTX/KIX CI remain separate gates.

## 2026-11-13 economics-to-credit consumer vectors — 위치 안내만

- [Economics/F04 consumer field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md) · [builder evidence](../validation/2026-11-13-plan-economics-credit-consumer-vectors/README.md) — location pointers for offline synthetic composition snapshots, separately stated arithmetic, byte pins and replay. No consumer acceptance, published read binding, policy adoption or evidence-grade change; A2 non-author exact-head review and KTX/KIX CI remain separate gates.

## 2026-11-13 Capital companion rejection vectors — 위치 안내만

- [Capital rejection schema, case inventory and replay](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-companion-rejection-vectors) · [builder evidence](../validation/2026-11-13-plan-capital-refusal-vectors/README.md) — 51 source-cited synthetic rejection inputs for unchanged F04 §§7.11–7.12 observers, preserving JSON types and omitted/null distinction, with exact reference-only error replay, non-mutation, source/artifact pins and unchanged positive controls. No new error precedence, default, netting, reconciliation completion, binding or execution authority. External Capital acceptance remains UNVERIFIED; A2 non-author exact-head review and KTX/KIX CI remain separate gates.

## Stage 7 CPU analytics / SQL audit (local evidence)

- [CPU analytics audit](../analytics_audit/README.md) — offline Rust / Polars / DuckDB harness; no production runtime.
- [2026-11-13 validation report](../validation/2026-11-13-k-stage7-cpu-analytics-sql-audit/README.md) — builder-authored results; no A2 review or exact-head CI claim.

## Stage 8 native GPU path plan (document only)

- [Native GPU path plan](operations/NATIVE_GPU_PATH_PLAN.md) · [builder evidence](../validation/2026-11-14-k-stage8-gpu-plan/README.md) — semantic acceptance, existing CPU coverage and GPU gaps, native ABI prerequisites, transfer-inclusive crossover measurement, dedicated runner options and undetermined costs. Plan only; no equipment selection/spend, GPU implementation, runner activation, policy adoption or performance claim. A2 non-author review and exact-head KTX/KIX CI remain separate gates.

## 2026-11-15 Capital operation replay vectors — 위치 안내만

- [Capital operation schema, histories and replay](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-operation-replay-vectors) · [input pack](../reference/credit_advance_f04/fixtures/capital_operation_replay_v1.json) · [complete results](../reference/credit_advance_f04/fixtures/capital_operation_replay_vectors_v1.json) · [builder evidence](../validation/2026-11-15-plan-capital-operation-replay-vectors/README.md) — three source-informed synthetic draw/repayment mutation histories, historical receipts versus current exposure, exact refusals, journal restore and unchanged shared-exposure observations with explicit synthetic limits. Companion evidence only; no producer, adapter, policy, runtime, published read or capability-grade change. External Capital acceptance UNVERIFIED; A2 non-author exact-head review and exact-head KTX/KIX CI remain separate gates.

## 2026-11-17 Commerce resale expiry vectors — 위치 안내만

- [Unpaid and paid resale expiry histories](../reference/booking_resale_admission/README.md#commerce-resale-expiry-vectors) · [inputs](../reference/booking_resale_admission/fixtures/commerce_resale_expiry_inputs_v1.json) · [outcomes](../reference/booking_resale_admission/fixtures/commerce_resale_expiry_receipts_v1.json) · [builder validation](../validation/2026-11-17-plan-plan-commerce-resale-expiry-vectors/README.md) — two source-informed in-process histories (27 steps), original-key historical replay after expiry, retained payment facts, unchanged holder/version and detached diagnostics. Seventh companion family; existing entries/statuses preserved. No refund, compensation, relisting or transfer behavior; product TTL and compensation policy remain UNDETERMINED with Astra/User and legal owners. All 13 reads NOT_BOUND, HOLD_SEMANTIC, SD1 OPEN/User-owned and external acceptance UNVERIFIED remain.
- Seven routed read pairs show `list-1` on the viewer's page at listing and an empty page from expiry onward. The seller sees expired `LISTED` in the unpaid history and expired `PAYMENT_NOTED` with the original payment reference in the paid history. [Checkpoint lookup](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#market-page-and-seller-detail-after-expiry) · [Builder validation](../validation/2026-12-02-plan-commerce-expired-listing-reads/README.md)

## 2026-11-18 Capital companion evidence index — 위치 안내만

- [Capital companion usage and coverage](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md) · [JSON index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json) · [builder validation](../validation/2026-11-18-plan-plan-capital-companion-evidence-index/README.md) — non-normative discovery of seven existing consumer families (379 associations), 87 supplemental observations and two supporting observer fixtures. Pins, scenario/case order, complete result references, replay symbols and guide sections are validated without changing behavioral evidence. Class B, frozen faces, separate refund obligations, NOT_BOUND and repair=NONE remain; external Capital acceptance UNVERIFIED, product limits UNDETERMINED—Astra and legal responsibility UNDETERMINED—User/legal. A2 non-author exact-head review and exact-head KTX/KIX CI remain delivery gates.

## 2026-11-18 Commerce admission cancellation vectors — 위치 안내만

- [Cancellation/adoption histories and replay](../reference/booking_resale_admission/README.md#commerce-admission-cancellation-vectors) · [inputs](../reference/booking_resale_admission/fixtures/commerce_admission_cancellation_inputs_v1.json) · [complete outcomes](../reference/booking_resale_admission/fixtures/commerce_admission_cancellation_receipts_v1.json) · [builder validation](../validation/2026-11-18-plan-plan-commerce-admission-cancellation-vec/README.md) — three source-informed in-process histories (26 steps) for TICKET_CANCELLED, TICKET_NOT_ISSUED and CANCEL_AFTER_ISSUE, preserving issued credentials and explicit issuance/adoption/authorization/consumption. Eighth companion family; prior entries/statuses preserved. HOLD_SEMANTIC, all 13 reads NOT_BOUND, SD1 OPEN/User-owned and external acceptance UNVERIFIED remain. Policy values UNDETERMINED—Astra/User; legal effects UNDETERMINED—User/legal. A2 non-author exact-head review and exact-head KTX/KIX CI remain separate delivery gates.

## 2026-11-18 Commerce expired hold release and slot reuse — 위치 안내만

- Two source-informed histories show how an expired hold retains its slot until explicit release, after which a fresh key can allocate the slot. Original-key replay returns the historical receipts while the new reservation keeps the slot. Rejected-key retention is process-local. [Replay guide](../reference/booking_resale_admission/README.md#commerce-expired-hold-release-and-slot-reuse-vectors) · [Inputs](../reference/booking_resale_admission/fixtures/commerce_hold_release_inputs_v1.json) · [Outcomes](../reference/booking_resale_admission/fixtures/commerce_hold_release_receipts_v1.json) · [Builder validation](../validation/2026-11-18-plan-plan-commerce-hold-release-vectors/README.md)

## 2026-11-20 Commerce linked purchase and partial refund — 위치 안내만

- One 18-step in-process history follows the same settlement through binding, issuance, a partial mock cancellation acceptance and separate admission authorization and consumption. The reservation cancellation returns `CANCEL_AFTER_ISSUE`. Compensation policy remains `UNDETERMINED` with Astra and JunTae. Legal refund liability remains `UNDETERMINED` with JunTae and legal counsel. [Replay guide](../reference/booking_resale_admission/README.md#commerce-linked-purchase-and-partial-refund-vectors) · [Inputs](../reference/booking_resale_admission/fixtures/commerce_linked_refund_inputs_v1.json) · [Complete outcomes](../reference/booking_resale_admission/fixtures/commerce_linked_refund_receipts_v1.json) · [Builder validation](../validation/2026-11-20-plan-commerce-linked-refund-vectors/README.md)

## 2026-11-20 Capital reconcile freshness vectors — 위치 안내만

- One synthetic F01–F04 history compares first receipts and original-key replays with fresh local matches and current variance after a full-gross refund. The frozen credit face and exposure persist, and the observation remains `NOT_BOUND` with `repair=NONE`. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-reconcile-freshness-vectors) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md) · [Inputs](../reference/credit_advance_f04/fixtures/capital_reconcile_freshness_v1.json) · [Complete results](../reference/credit_advance_f04/fixtures/capital_reconcile_freshness_vectors_v1.json) · [Builder validation](../validation/2026-11-20-plan-capital-reconcile-freshness-vectors/README.md)

## 2026-11-20 Capital later settlement statement vectors — 위치 안내만

- A synthetic F01–F04 history follows a requester-borne partial refund, a later statement and its original-key replay, and the distribution of newly confirmed cash against frozen credit. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-later-settlement-statement-vectors) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#l1-later-settlement-statement-after-a-requester-refund) · [Builder validation](../validation/2026-11-20-plan-capital-later-statement-vectors/README.md)

## 2026-11-20 Commerce late payment after booking cancellation — 위치 안내만

- One 16-step in-process history covers `TERMINAL_IMMUTABLE` on late synthetic payment and exact replay, historical cancellation replay after slot reuse, and separate payment, issuance, authorization and consumption receipts for the replacement buyer. Compensation is `UNDETERMINED` with Astra and JunTae. [Replay guide](../reference/booking_resale_admission/README.md#commerce-late-payment-after-booking-cancellation-vectors) · [Companion index](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#late-payment-after-booking-cancellation) · [Builder validation](../validation/2026-11-20-plan-commerce-late-payment-after-cancel/README.md)
- Nine socket-free booking and show reads link to the replacement payment, issuance and consumption receipts. The cancelled booking reports the slot's current right in `slot_right_id` after issuance, while only the replacement booking reports that right in its own `right` field. [Checkpoint reads and replay](status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#booking-reads-after-cancelled-slot-reuse) · [Builder validation](../validation/2026-11-30-plan-commerce-reused-slot-booking-reads/README.md)

## 2026-11-20 Capital mixed-checkpoint views — 위치 안내만

- Four synthetic F04 §7.12 pairs show 70,000 KRW of outstanding exposure from mixed repayment views versus 55,000 at the repayment checkpoint. Mixing the initial and close views returns `VIEW_BINDING_CONFLICT`, and the close checkpoint yields 30,000. Callers select checkpoints. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-mixed-checkpoint-views) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#mixed-checkpoint-comparisons) · [Builder validation](../validation/2026-11-20-plan-capital-mixed-checkpoint-views/README.md)

## 2026-11-20 Capital omitted exposure members — 위치 안내만

- Two synthetic F04 §7.12 comparisons show how caller-supplied membership changes reported exposure. Omitting one advance brings E2 within the fixture limit. E1's reported exposure falls while its shared claim still carries the full reservation. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-omitted-exposure-members) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#omitted-exposure-member-comparisons) · [Builder validation](../validation/2026-11-20-plan-capital-omitted-exposure-members/README.md)

## 2026-11-24 Capital payee order recovery — 위치 안내만

- Two synthetic R1 distribution orders assign the same 10,000 KRW recovery due to different payees. The two histories share the post-refund variance and frozen credit and exposure observations. Product waterfall priority remains UNDETERMINED with Astra. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-payee-order-recovery) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#payee-order-recovery-comparison) · [Builder validation](../validation/2026-11-24-plan-capital-payee-order-recovery/README.md)

## 2026-11-24 Capital offsetting claim gaps — 위치 안내만

- Two pinned F04 §7.11 claim observations report +40,000 and −40,000 KRW. The diagnostic sum is zero, and both claims remain outside their original synthetic tolerances with `NOT_BOUND` and `repair=NONE`. Product thresholds remain UNDETERMINED with Astra. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-offsetting-claim-gaps) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#offsetting-claim-gap-comparison) · [Builder validation](../validation/2026-11-24-plan-capital-offsetting-claim-gaps/README.md)

## 2026-11-25 Capital commerce refund checkpoints — 위치 안내만

- Three pinned Commerce receipts trace the requester refund from 0 to 4,000 to 2,500 KRW outstanding. The same 10,001 KRW frozen F04 face yields zero variance at every checkpoint, and the credit exposure and repayment history remain fixed. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-commerce-refund-checkpoints) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#commerce-refund-checkpoints) · [Builder validation](../validation/2026-11-25-plan-capital-commerce-refund-checkpoints/README.md)

## 2026-11-25 Capital overlapping exposure groups — 위치 안내만

- At one pinned E3 checkpoint, A+B reports 70,000 KRW and B+C reports 50,000 KRW outstanding. The distinct-member union reports 90,000 KRW. Both groups count the same defaulted advance B, and including B twice in one call returns `VIEW_INVALID`. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-overlapping-exposure-groups) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#overlapping-exposure-group-comparisons) · [Builder validation](../validation/2026-11-25-plan-capital-overlapping-exposure-groups/README.md)

## 2026-11-25 Capital resale distribution checkpoints — 위치 안내만

- Three pinned Commerce receipts trace `settle-resale` through commit, mock ownership transfer to `buyer-B` at version 2, and distribution. Two §7.11 observations report zero and −12,000 KRW of variance against the same frozen F04 face, with the exposure and repayment journal byte-identical across checkpoints. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-resale-distribution-checkpoints) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#resale-distribution-checkpoints) · [Builder validation](../validation/2026-11-25-plan-capital-resale-distribution-checkpoints/README.md)

- Two frozen F04 §7.12 views sum to 1,000,000,000,001 fixture KRW. The group is within limit at that total and outside it one unit below. A detached view at the same total returns `VIEW_INVALID`. [Capital group sum boundary evidence](../validation/2026-11-26-plan-capital-group-sum-boundary/README.md)

## 2026-11-27 Capital draw refusal after restore — 위치 안내만

- At S1's mock settlement commit, two credit machines share the same accepted journal and zero exposure. The original returns its stored `SETTLEMENT_NOT_COMMITTED` refusal. The restored mock accepts the identical draw and records 10,000 fixture KRW of exposure against the captured face. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-draw-refusal-after-restore) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#draw-refusal-after-restore) · [Builder validation](../validation/2026-11-27-plan-capital-draw-refusal-after-restore/README.md)

## 2026-11-27 Capital equal-gross claim binding — 위치 안내만

- Two committed claims share a 100,000 KRW fixture gross. Both F04 branches offer the S2 claim. The S2 binding accepts one mock draw of 10,000 KRW, and the S1 binding returns `SETTLEMENT_BINDING_CONFLICT` with zero exposure. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-equal-gross-claim-binding) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#equal-gross-claim-binding) · [Builder validation](../validation/2026-11-27-plan-capital-equal-gross-claim-binding/README.md)

## 2026-11-27 Capital refund versus repayment — 위치 안내만

- A 1,500 KRW mock cancellation acceptance leaves 2,500 KRW refund outstanding and 10,000 KRW credit outstanding. A separate 1,500 KRW F04 repayment note from the same checkpoint leaves 4,000 KRW refund outstanding and 8,500 KRW credit outstanding. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-refund-versus-repayment) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#refund-versus-repayment) · [Builder validation](../validation/2026-11-27-plan-capital-refund-versus-repayment/README.md)

## 2026-11-28 Capital statement component identity — 위치 안내만

- Two synthetic `part-2` observations share 40,000 KRW gross, 37,000 KRW cash and equal F04 observations. The accepted journals record the remaining 3,000 KRW as fee or held. Submitting the other split returns `STATEMENT_BINDING_CONFLICT` with zero accepted appends. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-statement-component-identity) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#statement-component-identity) · [Builder validation](../validation/2026-11-28-plan-capital-statement-component-identity/README.md)

## 2026-11-29 Capital split capture claim — 위치 안내만

- An UNKNOWN second capture retains its 6,000 KRW reservation and blocks settlement. Confirming the second capture allows explicit settlement of a 10,000 KRW mock claim, which F04 freezes on a bound 6,000 KRW mock draw. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-split-capture-claim) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#split-capture-claim) · [Builder validation](../validation/2026-11-29-plan-plan-capital-split-capture-claim/README.md)

## 2026-11-29 Capital payout exposure — 위치 안내만

- The synthetic organizer payout applies 9,700 KRW after both STATUS and FUNDS, in either order. The frozen F04 advance remains 6,000 KRW outstanding with zero repaid at all seven checkpoints. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-payout-exposure) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#payout-exposure) · [Builder validation](../validation/2026-11-29-plan-capital-payout-exposure/README.md)

## 2026-11-30 Capital asset claim isolation — 위치 안내만

- One order confirms 10,000 KRW and 500 synthetic-token atoms in separate captures. F04 draws 6,000 KRW against the committed 10,000 KRW claim. The token settlement returns `FIXTURE_MONEY_KRW_ONLY` and preserves the KRW claim and four-entry credit journal. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-asset-claim-isolation) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#asset-claim-isolation) · [Builder validation](../validation/2026-11-30-plan-capital-asset-claim-isolation/README.md)

## 2026-11-30 Capital refund effect checkpoints — 위치 안내만

- Mock acceptance can leave zero F03 refund outstanding while the synthetic cash effect is `OUTCOME_UNKNOWN`. Completing the effect first leaves 10,000 KRW in F03 refund outstanding. Both orders converge with 10,000 KRW of frozen F04 exposure still outstanding. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-refund-effect-checkpoints) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#refund-effect-checkpoints) · [Builder validation](../validation/2026-11-30-plan-capital-refund-effect-checkpoints/README.md)

## 2026-11-30 Capital discounted line refund — 위치 안내만

- Two confirmed capture legs settle the 8,900 KRW payable on a 10,000 KRW synthetic bundle. Binding the 4,375 KRW requester refund for `line-a` preserves the frozen claim and 6,000 KRW of outstanding F04 exposure. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-discounted-line-refund) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#discounted-line-refund) · [Builder validation](../validation/2026-11-30-plan-capital-discounted-line-refund/README.md)

## 2026-12-01 Capital draw restore checkpoints — 위치 안내만

- The same accepted F04 draw journal refuses at capture and restores at both committed checkpoints. Both restores freeze 60,000 synthetic KRW confirmed cash on face and preserve 15,000 KRW outstanding after the later settlement view reaches 97,000 KRW in confirmed cash. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-draw-restore-checkpoints) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#draw-restore-checkpoints) · [Builder validation](../validation/2026-12-01-plan-capital-draw-restore-checkpoints/README.md)

## 2026-12-01 Capital free/paid claim boundary — 위치 안내만

- The free group completes at creation. Its settlement and refund requests return `FREE_ORDER_NO_SETTLEMENT` and `FREE_ORDER_NO_REFUND` after the paid group's mock draw. Both refusals preserve the sole 10,000 KRW frozen face, 6,000 KRW outstanding and both accepted journals. [Vector pack](../reference/credit_advance_f04/fixtures/capital_free_paid_claim_boundary_vectors_v1.json) · [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-freepaid-claim-boundary) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#freepaid-claim-boundary) · [Builder validation](../validation/2026-12-01-plan-capital-free-paid-claim-boundary/README.md)

## 2026-12-01 Capital fully held statement — 위치 안내만

- Before distribution, both synthetic statements close the receivable, freeze 100,000 KRW of unpaid face and record 10,000 KRW of outstanding mock exposure. Available cash is 100,000 KRW in the cash history and zero in the held history. [Vector pack](../reference/credit_advance_f04/fixtures/capital_fully_held_statement_vectors_v1.json) · [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-fully-held-statement) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#fully-held-statement) · [Builder validation](../validation/2026-12-01-plan-capital-fully-held-statement/README.md)

## 2026-12-01 Capital split refund movements — 위치 안내만

- After full F03 mock acceptance, cumulative status confirms 10,000 KRW while the cash effect is `OUTCOME_UNKNOWN` with 4,000 KRW applied. The second synthetic movement brings it to `DONE`. F04 retains 10,000 KRW outstanding across both advances. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-split-refund-movements) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#split-refund-movements) · [Builder validation](../validation/2026-12-01-plan-capital-split-refund-movements/README.md)

## 2026-12-01 Capital refund movement identity — 위치 안내만

- A fresh source reporting an existing 5,000 KRW refund movement receives `duplicate=true` and leaves the synthetic effect `OUTCOME_UNKNOWN` with 5,000 KRW applied. A distinct 5,000 KRW movement brings the effect to `DONE` with 10,000 KRW applied. Both histories retain 10,000 KRW of mock acceptance and 10,000 KRW of F04 exposure with zero repaid. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-refund-movement-identity) · [Source and movement lookup](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#refund-movement-identity) · [Builder validation](../validation/2026-12-01-plan-capital-refund-movement-identity/README.md)

## 2026-12-02 Capital payout conflict exposure — 위치 안내만

- Opposite orders of `FUNDS` and `FENCED_FAILURE` put the same synthetic organizer payout in `EVIDENCE_CONFLICT` with review required and zero applied. Funds-first retains 9,700 KRW in `fundsAmount`. Fence-first records the late movement in `conflictingFacts` with zero in `fundsAmount`. Both preserve the frozen 10,000 KRW claim, F04 journal and 6,000 KRW outstanding exposure. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-payout-conflict-exposure) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#payout-conflict-exposure) · [Builder validation](../validation/2026-12-02-plan-plan-capital-payout-conflict-exposure/README.md)

## 2026-12-03 Capital cross-payee movement — 위치 안내만

- When the platform reports the organizer's synthetic movement, the payout returns `SOURCE_EVIDENCE_CONFLICT` and applied amounts stay 300 KRW for the organizer and zero for the platform. A distinct movement applies 300 KRW to each. Both histories preserve the F04 frozen claim, four-entry journal and 6,000 KRW outstanding with zero repaid. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-cross-payee-movement) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#cross-payee-movement) · [Builder validation](../validation/2026-12-03-plan-plan-capital-cross-payee-movement/README.md)

## 2026-12-03 Capital overlapping line refunds — 위치 안내만

- Selecting `line-a` with `line-b` returns `LINE_ALREADY_REFUNDED:line-a` and preserves the 4,375 KRW obligation. A fresh request for `line-b` binds another 2,625 KRW. Both histories preserve the 8,900 KRW frozen F04 face and 6,000 KRW outstanding. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-overlapping-line-refunds) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#overlapping-line-refunds) · [Builder validation](../validation/2026-12-03-plan-capital-overlapping-line-refunds/README.md)

## 2026-12-03 Capital refund by asset group — 위치 안내만

- On the same mixed order, `group-token/line-1` returns `FIXTURE_MONEY_KRW_ONLY` and `group-krw/line-1` binds a 10,000 KRW F03 obligation with a local refund intent and zero observed cash return. Both replays retain 500 token atoms in `group-token`, a 10,000 KRW frozen F04 face, 6,000 KRW outstanding and zero repaid. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-refund-by-asset-group) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#refund-by-asset-group) · [Builder validation](../validation/2026-12-03-plan-capital-refund-by-asset-group/README.md)

## 2026-12-04 Capital competing draw order — 위치 안내만

- Reversing the order of two 70,000 KRW synthetic F04 draws against `stl-s2` changes which advance succeeds. Both histories retain 70,000 KRW reserved and outstanding, with 30,000 KRW residual. [Builder validation](../validation/2026-12-04-plan-capital-competing-draw-order/README.md)

## 2026-12-04 Capital reobserved commit movement — 위치 안내만

- At the first frozen L1 checkpoint, replaying the commit key adds zero entries. A fresh key for the same movement adds one entry and leaves confirmed cash at 60,000 KRW. A new movement ID for that amount is refused. [Vector pack](../reference/credit_advance_f04/fixtures/capital_reobserved_commit_movement_vectors_v1.json) · [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-reobserved-commit-movement) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#reobserved-commit-movement) · [Builder validation](../validation/2026-12-04-plan-capital-reobserved-commit-movement/README.md)

## 2026-12-04 Capital distribution receipt replay — 위치 안내만

- Replaying `dist-1` returns the original organizer effect and leaves 37,000 KRW undistributed. The distinct `dist-2` allocates that cash in the same payee order. The index links each receipt and its current claim. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-distribution-receipt-replay) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#distribution-receipt-replay) · [Builder validation](../validation/2026-12-04-plan-capital-distribution-receipt-replay/README.md)

## 2026-12-05 Capital offer distribution cut — 위치 안내만

- The synthetic histories draw 15,000 KRW after the same distribution and leave 40,000 KRW outstanding to payees. The offer before distribution freezes 100,000 KRW of open face, and the offer after distribution freezes 40,000 KRW. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-offer-distribution-cut) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#offer-distribution-cut) · [Builder validation](../validation/2026-12-05-plan-capital-offer-distribution-cut/README.md)

## 2026-12-05 Capital frozen face after close — 위치 안내만

- Both synthetic redraws start after full repayment and close, with zero exposure and reservation and a frozen 100,000 KRW face. The original commit claim supports a fresh 15,000 KRW draw. The later 40,000 KRW distribution claim reaches `APPROVED` and draw returns `FACE_SNAPSHOT_FROZEN` with zero new exposure. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-frozen-face-after-close) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#frozen-face-after-close) · [Builder validation](../validation/2026-12-05-plan-capital-frozen-face-after-close/README.md)

## 2026-12-05 Capital paid group claim source — 위치 안내만

- Both synthetic histories confirm 20,000 KRW in captures. The selected group's settlement supplies the frozen 10,000 KRW claim and the existing 6,000 KRW F04 draw. The sibling stays authorized with a null claim. The index rejects exchanged source receipts at equal totals. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-paid-group-claim-source) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#paid-group-claim-source) · [Builder validation](../validation/2026-12-05-plan-capital-paid-group-claim-source/README.md)

## 2026-12-06 Capital statement movement scope — 위치 안내만

- A repeated statement movement label resolves to two settlement-qualified mock records. Both histories retain two separate frozen F04 claims and report 90,000 KRW outstanding. External cash reconciliation remains `UNDETERMINED` pending provider evidence. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-statement-movement-scope) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#statement-movement-scope) · [Builder validation](../validation/2026-12-06-plan-capital-statement-movement-scope/README.md)

## 2026-12-06 Capital sibling draw reads — 위치 안내만

- Three advance reads report the same frozen claim after `draw-c`. Only `adv-p1-c` carries a draw ID and 100,000 KRW of synthetic exposure, and the projection counts the claim reservation once. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-sibling-draw-reads) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#sibling-draw-reads) · [Builder validation](../validation/2026-12-06-plan-capital-sibling-draw-reads/README.md)

## 2026-12-06 Capital payout distribution gate — 위치 안내만

- Both synthetic groups reach `COMPLETED` from the same frozen F04 draw. Direct completion returns `PAYOUT_NOT_DISTRIBUTED` with no effect. Distribution before completion supports a 9,700 KRW organizer intent with zero applied. Both cases retain 6,000 KRW in outstanding F04 exposure. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-payout-distribution-gate) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#payout-distribution-gate) · [Builder validation](../validation/2026-12-06-plan-capital-payout-distribution-gate/README.md)

## 2026-12-06 Capital refund reserved cash — 위치 안내만

- A 9,700 KRW prepared organizer payout leaves 300 KRW available and the full cash refund returns `REFUND_INSUFFICIENT_CONFIRMED_FUNDS`. The 10,000 KRW F03 obligation survives with zero mock acceptance and requires manual reconciliation with zero retries. The control records a local refund intent in `OUTCOME_UNKNOWN`. Both cases preserve 6,000 KRW of outstanding F04 exposure. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-refund-reserved-cash) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#refund-with-reserved-cash) · [Builder validation](../validation/2026-12-06-plan-plan-capital-refund-reserved-cash/README.md)

## 2026-12-07 Capital refund leg order — 위치 안내만

- Reversing two equal 4,450 KRW payment legs moves the extra won in the `line-a` refund to the other leg. Both histories bind the same 4,375 KRW requester obligation and preserve the frozen F04 snapshot with 6,000 KRW outstanding. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-refund-leg-order) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#refund-leg-order) · [Builder validation](../validation/2026-12-07-plan-capital-refund-leg-order/README.md)

## 2026-12-07 Capital refund evidence gate — 위치 안내만

- Each of five single-key omissions returns `REFUND_EVIDENCE_FIELDS` and preserves the committed claim and refund bookkeeping. All five references bind a 4,375 KRW requester obligation with zero mock acceptance. Every case preserves the frozen F04 snapshot with 6,000 KRW outstanding. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-refund-evidence-gate) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#refund-evidence-gate) · [Builder validation](../validation/2026-12-07-plan-capital-refund-evidence-gate/README.md)

## 2026-12-07 Capital refund beneficiary conflict — 위치 안내만

- After the shared 30,000 KRW R2 obligation, changing the second beneficiary refuses the 70,000 KRW obligation and its later mock acceptance. Both branches end with zero refund outstanding, with 100,000 KRW accepted in the original and 30,000 KRW in the changed branch. External return stays open and F04 outstanding exposure stays at 100,000 KRW in both. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-refund-beneficiary-conflict) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#refund-beneficiary-conflict) · [Builder validation](../validation/2026-12-07-plan-capital-refund-beneficiary-conflict/README.md)

## 2026-12-07 Capital refund movement overage — 위치 안내만

- A fresh movement for the remaining 5,000 KRW completes the synthetic refund. A 5,001 KRW report is refused and leaves the effect `OUTCOME_UNKNOWN` with 5,000 KRW applied. Both outcomes retain the full F03 mock acceptance and frozen F04 exposure. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-refund-movement-overage) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#refund-movement-overage) · [Builder validation](../validation/2026-12-07-plan-capital-refund-movement-overage/README.md)

## 2026-12-08 Capital refund after paid payout — 위치 안내만

- Compares the indexed `PREPARED` organizer payout (`10,000/9,700/300` KRW pool/reserved/available) against the same payout taken to `DONE` through synthetic `STATUS` and `FUNDS` observations (`300/0/300` KRW) before the same full cash refund. Both calls return `REFUND_INSUFFICIENT_CONFIRMED_FUNDS` after F03 binds the 10,000 KRW obligation with zero mock acceptance, no refund effect, and unchanged frozen F04 exposure (6,000 KRW outstanding, zero repaid). Swapping the two payout histories fails; refund-versus-payout priority remains `UNDETERMINED` with Astra. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-refund-after-paid-payout) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#refund-after-paid-payout) · [Builder validation](../validation/2026-12-08-plan-capital-refund-after-paid-payout/README.md)

## 2026-12-08 SDK compatibility-manifest negative-case closure — 위치 안내만

- Appends 22 single-fault cases (78 total, preserving the original 56 cases byte-for-byte) to the companion `bootstrap-2` negative-vector matrix and adds a disposable-root manifest-generator core-source drift test, flipping 14 `PARTIAL` rows to `COVERED` (`rows=51 COVERED=42 PARTIAL=8 NOT_COVERED=1`) while leaving `C3-SEMANTIC-KIND-DEFERRED` at `NOT_COVERED` (`contract-compatibility-profile`) and preserving all generated SDK, manifest, profile, sidecar, bound-vector, verifier and locked-blob bytes. [Evidence map](status/SDK_COMPAT_MANIFEST_EVIDENCE_MAP.md) · [Roll-up](status/EVIDENCE_MAP_ROLLUP.md) · [Builder validation](../validation/2026-12-08-plan-plan-sdk-compat-map-negative-closure/README.md)

## 2026-12-09 Capital adverse-outcome consumer index — 위치 안내만

- A non-normative, machine-readable navigation index for `kix-capital` enumerates every caller-visible refusal and adverse outcome already recorded in the merged Capital packs: 51 `capital_refusal` contract refusals, 36 error envelopes across the operation-replay, terminal-capacity, pre-draw-terminal and refund-identity histories, and 8 reconcile-gap observations from the freshness, offsetting-claim-gap and shared-exposure-completeness packs. Each of the 95 outcomes records the exact error type/code (or none for a gap), the family/scenario/case/step pointer, the first-result/no-mutation predicate the existing replay test establishes, and a `NOT_BOUND` recovery with the existing owner/blocker and `repair=NONE`. The 20-code refusal set is derived from the pinned fixtures. 27 source files are pinned by raw-byte `sha256` and Git blob. No published read returns a refusal code or the gap, and `get_operation_recovery` is a Commerce resale read, not a Capital credit recovery or substitute. No read, route, command, fixture or policy value is added and no existing record's status changes. [Index](status/CAPITAL_ADVERSE_OUTCOME_INDEX_V1.md) · [Record](status/CAPITAL_ADVERSE_OUTCOME_INDEX_V1.json) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md) · [Fact-binding matrix](status/CAPITAL_FACT_BINDING_MATRIX_V1.md) · [Builder validation](../validation/2026-12-09-plan-capital-adverse-outcome-consumer-index/README.md)

## 2026-12-09 Capital read-gap decision evidence — 위치 안내만

- Adds a dated, non-normative decision-evidence pack for the three blocked Capital published-read gaps already recorded in `CAPITAL_FACT_BINDING_MATRIX_V1`: shared-exposure group membership and sum (owner `Astra`), payout effect (owner `payment provider`), and reconciliation status (owners `payment provider` and `Astra`). For each gap it inventories the 23 matrix evidence cells across the merged companion families, the two supporting observer fixtures and the 41 adverse outcomes that already cite the same blocker rows; names the exact field names and relations a published read would have to expose; lists eight one-reply owner questions; and records a nine-axis impact inventory with `candidate`/`value` left unset. All three gaps remain `NOT_BOUND` with `repair: "NONE"`. The stdlib checker (`scripts/check_capital_read_gap_decision_evidence.py`, plain and `--self-test`, wired into `.github/workflows/protocol.yml`) re-derives the gaps from the pinned matrix, recomputes 11 pin digests, resolves every citation, and refuses a recorded option, numeric value, invented owner, promoted read status, `NOT_BOUND` binding/route/fallback/command or stale pin. No option, numeric limit, tolerance, netting rule, waterfall, priority or visibility value is selected; no read, route, command, grant, contract, fixture or existing record status changes. [Evidence](status/CAPITAL_READ_GAP_DECISION_EVIDENCE_V1.md) · [Record](status/CAPITAL_READ_GAP_DECISION_EVIDENCE_V1.json) · [Checker](../scripts/check_capital_read_gap_decision_evidence.py) · [Builder validation](../validation/2026-12-09-plan-plan-capital-read-gap-decision-evidence/README.md)

## 2026-12-09 Commerce adverse-outcome consumer index — 위치 안내만

- A non-normative, machine-readable navigation index for `kix-commerce-apps` enumerates the 14 caller-visible refusals already present in four merged Commerce families: the 5 adverse steps of the 44-step journey conformance pack, the 4 bound-issuance refusals, the 4 bound-resale refusals, and the one delivered refusal of the withdrawal/delivery pack. Each outcome records its exact source declaration and recorded outcome pointer, the exact error type/code (`business-reject` for the 6 journey/withheld outcomes; `UNDETERMINED` for the 8 bound outcomes whose pinned input declares only `expect_error`), and the first-result/no-mutation predicate the existing replay test establishes. Every recovery cell is `BOUND` to one exact published read tuple — `get_show` (2), `get_booking` (5), `get_credential` (1), `get_listing` on the dedicated resale route (6) — joined to `COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json` and the read-name coverage register; the `NOT_BOUND` branch cites an existing owner/blocker and `repair=NONE`, and the checker refuses promotion, invention and cross-transport substitution. The loss-zero scan covers the four `COMMERCE_LOSS_RECOVERY_INDEX_V1.json` fixtures, excludes `commerce_journey_receipts_v1.json`, and records the two `UNKNOWN` withdrawal cases as out of scope. 19 source files are pinned by raw-byte `sha256` and Git blob. Semantic consumption stays `HOLD_SEMANTIC`, external acceptance stays `UNVERIFIED`, and no read, route, command, fixture or policy value is added. [Index](status/COMMERCE_ADVERSE_OUTCOME_INDEX_V1.md) · [Record](status/COMMERCE_ADVERSE_OUTCOME_INDEX_V1.json) · [Journey read matrix](status/COMMERCE_JOURNEY_READ_COVERAGE_MATRIX_V1.md) · [Read bindings](status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json) · [Read-name register](status/COMMERCE_READ_NAME_COVERAGE_V1.json) · [Builder validation](../validation/2026-12-09-plan-plan-commerce-adverse-outcome-consumer-i/README.md)

## 2026-12-08 Capital consumer fact binding matrix — 위치 안내만

- A non-normative, machine-readable matrix keys the eight integration-step-3 consumer facts (settlement obligation, refund obligation, mock refund acceptance, frozen claim face, reserved/outstanding exposure, shared-exposure group membership and sum, payout effect, reconciliation status) to all 53 merged Capital companion families and to the three published point reads (`get_settlement`, `get_credit_advance`, `get_credit_claim`) on `POST /x-kix-contract-only/local-call` under `read-model-reference-1` with `grants: "none"` and `HOLD_SEMANTIC`. 121 cells cover 53 families; 43 cells stay `NOT_BOUND` with `repair=NONE` and a named existing owner (`Astra`, `User/legal`, `payment provider`). No contract, fixture, catalogue, SDK or policy value changes. [Matrix](status/CAPITAL_FACT_BINDING_MATRIX_V1.md) · [Record](status/CAPITAL_FACT_BINDING_MATRIX_V1.json) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md) · [Builder validation](../validation/2026-12-08-plan-plan-capital-fact-binding-matrix/README.md)

## 2026-12-08 Capital frozen-claim and shared-exposure invariants — 위치 안내만

- A stdlib-only regression walks every published reference of the 53 merged Capital companion families and asserts only the contract-stated frozen-claim and shared-exposure relations: `open_face` decomposition, accepted reserve-note sum, `snapshot_frozen`, frozen-face constancy across refund/distribution/acceptance checkpoints, always-false flags, and distinct-claim shared-exposure limits. `Counts: packs=53 units_total=1058 units_checked=800 units_skipped=258 findings=0 class_b=0`. Missing fields are explicit skips, never passes; serialized `canonical_state` strings are opaque; product limits, netting, legal responsibility and external acceptance stay `UNDETERMINED`/`UNVERIFIED`. No fixture, contract, index or policy byte changes. [Map](status/CAPITAL_FROZEN_CLAIM_INVARIANTS_MAP_V1.md) · [Record](status/CAPITAL_FROZEN_CLAIM_INVARIANTS_MAP_V1.json) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md) · [Builder validation](../validation/2026-12-08-plan-capital-frozen-claim-invariants/README.md)

## 2026-12-08 Capital frozen-claim invariant skip and opaque-state closure — 위치 안내만

- Extends the same walker to decode JSON-encoded `canonical_state` strings in place, adds shape-gated **C7** settlement-obligation arithmetic and **C8** settlement-variance relation, folds the `capital_refusal` published argument snapshots into the same 51 units, and records `VIEW_INVALID`/`VIEW_NOT_FROZEN` refusal inputs as `skipped_expected_negative_input` (never a pass). Five previously zero families now check units: `capital_refusal` 23/51, `capital_payee_order_recovery` 2/2, `capital_offsetting_claim_gaps` 2/2, `capital_commerce_refund_checkpoints` 3/3 and `capital_resale_distribution_checkpoints` 2/3. `Counts: units_total=1058 units_checked=834 units_skipped=224 findings=0 class_b=0 packs=53`; the Markdown Counts line, per-invariant table, 53-family table and JSON record are enforced consistent by tests. No tolerance, netting, waterfall or product limit value is chosen; product limits, legal responsibility and external acceptance stay `UNDETERMINED`/`UNVERIFIED`. No fixture, contract, companion-index or policy byte changes. [Map](status/CAPITAL_FROZEN_CLAIM_INVARIANTS_MAP_V1.md) · [Record](status/CAPITAL_FROZEN_CLAIM_INVARIANTS_MAP_V1.json) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json) · [Builder validation](../validation/2026-12-08-plan-capital-frozen-claim-invariant-skip-closure/README.md)

## 2026-12-08 Published read-profile verifier negative vectors — 위치 안내만

- Extends the companion single-fault manifest-v1 negative corpus (`sdk/conformance/vectors/manifest-verifier-negative.vectors.json`) with a canonical `readProfiles` section covering both published read tuples (`read-model-reference-1` at `3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8` and `commerce-resale-read-transport-1` at `a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe`, 36 single-fault cases each) and adds a bounded `SEMANTIC_CONFORMANCE grants drift` guard in `sdk/compat/verify_compat.mjs`. Preserves all 78 `bootstrap-2` cases, all pinned manifests/profiles/sidecars/vectors/OpenAPI/catalogue/`sdk/src/manifest.ts` bytes, and both locked kernel blobs; semantic status remains `HOLD_SEMANTIC`, `read-model-reference-1` keeps `grants: "none"`, and `commerce-resale-read-transport-1` keeps `grants: "local fixture resale reads only"`. [SDK README](../sdk/README.md#manifest-v1-verifier-negative-vectors) · [Builder validation](../validation/2026-12-08-plan-producer-read-profile-verifier-negatives/README.md)

## 2026-12-08 READ_MODEL_QUERIES clause-to-evidence map — 위치 안내만

- Adds a non-normative, builder-authored clause-to-evidence map (`docs/status/READ_MODEL_QUERIES_EVIDENCE_MAP.md`), machine-readable JSON companion (`docs/status/READ_MODEL_QUERIES_EVIDENCE_MAP_V1.json`), and stdlib checker (`scripts/check_read_model_queries_evidence_map.py`, plain and `--self-test`, wired into `.github/workflows/protocol.yml`) mapping `docs/contracts/READ_MODEL_QUERIES.md` §§0–8 to existing tests, vectors, and fixtures (`Counts: exercised=22 partial=5 not-bound=4 undetermined=8`; no pass counted for a skip). Records the 10 point queries under `read-model-reference-1` (`grants: "none"`, `HOLD_SEMANTIC`), the six dedicated resale routes under `commerce-resale-read-transport-1` (`grants: "local fixture resale reads only"`, noting `get_operation_recovery` outside the 13), `list_shows` and `list_bookings` as `NOT_BOUND` with owner `Astra`, the seven product screen reads as out-of-contract `NOT_BOUND` with owner `Product/Protocol`, the 40-key core vs 94-action read-model catalogue boundary, and all six `UNDETERMINED` values (`visibility`, `limit`, `cursor lifetime`, `sort key`, `open phases`, `retention`) unchanged. Updates `docs/status/EVIDENCE_MAP_ROLLUP.md` so `READ_MODEL_QUERIES.md` is mapped; no contract, catalogue, OpenAPI, SDK, manifest, profile, vector, `reference/v0.3-rc1/**`, or locked kernel byte changes. [Evidence map](status/READ_MODEL_QUERIES_EVIDENCE_MAP.md) · [Record](status/READ_MODEL_QUERIES_EVIDENCE_MAP_V1.json) · [Checker](../scripts/check_read_model_queries_evidence_map.py) · [Roll-up](status/EVIDENCE_MAP_ROLLUP.md) · [Builder validation](../validation/2026-12-08-plan-read-model-queries-clause-evidence-map/README.md)

## 2026-12-08 Live producer read-tuple delta — 위치 안내만

- Adds a non-normative, machine-readable delta record (`docs/status/PRODUCER_TUPLE_DELTA_V1.json`), human record (`docs/status/PRODUCER_TUPLE_DELTA_V1.md`) and stdlib checker (`scripts/check_producer_tuple_delta.py`, plain and `--self-test`, wired into `.github/workflows/protocol.yml`) that pin the live bytes on the observed `origin/main` that the historical `bootstrap-2` tuple does not cover: the 94-action `read-model-reference-1` catalogue (40 core + 44 FSM + 10 point queries) and the six `commerce-resale-read-transport-1` dedicated `/x-kix-contract-only/read/<query>` routes. The 10 point queries stay `grants: "none"` / `HOLD_SEMANTIC`; the six routes stay `local fixture resale reads only` / `LOCAL_FIXTURE_READ_ONLY`; `list_shows`, `list_bookings` and the seven product screen reads stay `NOT_BOUND` (owners `Astra` / `Product/Protocol`); SD1 stays `OPEN`/`User` and external consumer acceptance `UNVERIFIED`. No contract, catalogue, SDK output, manifest, profile, vector, `reference/v0.3-rc1/**`, locked kernel blob or `.aiops/program.json` change. [Record](status/PRODUCER_TUPLE_DELTA_V1.md) · [JSON](status/PRODUCER_TUPLE_DELTA_V1.json) · [Checker](../scripts/check_producer_tuple_delta.py) · [Builder validation](../validation/2026-12-08-plan-producer-live-read-tuple-delta/README.md)

## 2026-12-08 Capital shared-exposure reconcile completeness gap — 위치 안내만

- Adds self-contained synthetic comparison pack `capital_shared_exposure_reconcile_completeness` (54th Capital companion family, 3 cases, 13 supplemental observations) placing `claim-fresh` / `adv-fresh` (fresh matched reconcile, `0` KRW variance) and `claim-stale` / `adv-stale` (pre-refund matched reconcile followed by a full-gross `bind_refund`, `-100,000` KRW current variance) in one caller-supplied shared-exposure group (`synthetic-completeness-pool`, explicit synthetic `limit=100,000` KRW, `tolerance=0`). Frozen F04 faces (`100,000` KRW each), reserved sums (`15,000` KRW each) and credit journals remain unchanged; the group report counts both claims once (`200,000` KRW open face, `30,000` KRW reserved/outstanding exposure); a diagnostic sum taken only over matched rows (`0`) remains distinguishable from the full-group observation and establishes no completeness verdict or closed total. Records the contract-undefined currentness/completeness relation as Class B (`CB-219`, `CREDIT_ADVANCE_F04.md` §7.11, owner `Astra / payment provider`), updates the companion index, frozen-claim invariant map (`54` packs, `1074` units, `850` checked, `224` skipped, `0` findings) and Capital consumer fact binding matrix (`54` families, `124` cells, `21` `NOT_BOUND`), and preserves all contracts, predecessor fixture bytes, policy posture, `reference/v0.3-rc1/**` and locked kernel blobs. [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-shared-exposure-reconcile-completeness-gap) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#shared-exposure-reconcile-completeness-gap) · [Class B index](status/CLASS_B_CHARACTERIZATION_INDEX.md) · [Builder validation](../validation/2026-12-08-plan-capital-shared-exposure-reconcile-completeness/README.md)

## 2026-12-08 Capital exposure-mutation provenance (I1–I5) — 위치 안내만

- Adds a stdlib-only, non-normative cross-pack exposure-mutation provenance walker with invariant IDs **I1–I5** (separate from the merged C1–C8 frozen-claim map) over all 54 merged Capital companion families on `origin/main` (recording the 53-to-54 base delta from PR #656), decoding JSON-encoded `canonical_state` strings in place and excluding historical duplicate receipts (F04 §7.3). Asserts that `outstanding_exposure` changes only across accepted `draw`/`repay`/`close` steps (I1), `repaid_exposure` is monotone non-decreasing and increases only on accepted `repay` steps (I2), refund acceptance/movement, payout/effect, distribution and reconcile/restore observations leave `outstanding_exposure`, `repaid_exposure` (I3) and frozen `open_face`/`reserved_open` (I4) unchanged from the preceding checkpoint, and any unit missing required fields, identifiers, preceding checkpoints, observation pairs or explicit step classification is explicitly skipped and never counted as a pass (I5). `Counts: units_total=1074 units_checked=291 units_skipped=783 findings=0 class_b=0 packs=54`; wired plain and `--self-test` into `.github/workflows/protocol.yml`. No fixture, contract, companion index, C1–C8 file, SDK output, policy value, `reference/v0.3-rc1/**` or locked kernel blob changes; product limits, tolerance, netting, legal responsibility and external `kix-capital` acceptance stay `UNDETERMINED`/`UNVERIFIED`. [Map](status/CAPITAL_EXPOSURE_MUTATION_PROVENANCE_MAP_V1.md) · [Record](status/CAPITAL_EXPOSURE_MUTATION_PROVENANCE_MAP_V1.json) · [Checker](../scripts/check_capital_exposure_mutation_provenance.py) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md) · [Builder validation](../validation/2026-12-08-plan-capital-exposure-mutation-provenance/README.md)
- 2026-12-09 cross-pack checkpoint revision (I1–I5): documents the nine `checkpoint_ref` predecessor links across the four single-checkpoint comparison families (`capital_draw_restore_checkpoints` → `capital_later_statement`; `capital_overlapping_line_refunds` → `capital_discounted_line_refund`; `capital_refund_by_asset_group` → `capital_asset_claim_isolation`; `capital_frozen_face_after_close` same-pack `/after_close`), validates each source and target pointer by path plus sha256/git-blob, and replaces every previously unexplained `skipped_no_preceding_checkpoint` in those families with a checked transition or the explicit `skipped_linked_predecessor_mismatch`/`skipped_link_target` reason and pointer. `Counts: units_total=1075 units_checked=292 units_skipped=783 findings=0 class_b=0 packs=55`; `Cross-pack: links=9 packs=4 linked_units_total=37 linked_units_checked=4 linked_units_retained_skip=33 link_target_units=2`. No fixture, companion index, contract, policy value, `reference/v0.3-rc1/**` or locked kernel blob changes; product limits, tolerance, netting, legal responsibility and external `kix-capital` acceptance stay `UNDETERMINED`/`UNVERIFIED`. [Map](status/CAPITAL_EXPOSURE_MUTATION_PROVENANCE_MAP_V1.md) · [Record](status/CAPITAL_EXPOSURE_MUTATION_PROVENANCE_MAP_V1.json) · [Checker](../scripts/check_capital_exposure_mutation_provenance.py) · [Builder validation](../validation/2026-12-09-plan-capital-provenance-cross-pack-checkpoint/README.md)

## 2026-12-08 SDK point-query invocation conformance — 위치 안내만

- Adds the standalone companion vector `sdk/conformance/vectors/point-query-invocation.vectors.json` and two node tests proving that each of the ten published `read-model-reference-1` local-call point queries (`get_show`, `get_booking`, `get_right`, `get_presentation`, `get_listing`, `get_admission`, `get_credential`, `get_settlement`, `get_credit_advance`, `get_credit_claim`) is invoked through `createLocalCallClient` with a fixture-derived positive envelope and dispatched exactly once to the caller-supplied transport, and that a missing subject, unknown subject field, unknown top-level field and the two `NOT_BOUND` read names (`list_shows`, `list_bookings`) are rejected before transport with `MISSING_REQUIRED`, `UNKNOWN_FIELD`, `ENVELOPE_EXTRA` and `UNKNOWN_ACTION`. The vector is not bound by the manifest or profile; no SDK regeneration, catalogue, OpenAPI, contract, manifest, profile, `sdk/sdk-pin.json`, `reference/v0.3-rc1/**` or locked kernel byte changes; `grants` stays `none` and semantic consumers stay `HOLD_SEMANTIC`. [Vector](../sdk/conformance/vectors/point-query-invocation.vectors.json) · [Conformance suite](../sdk/conformance/conformance.test.mjs) · [Builder validation](../validation/2026-12-08-plan-sdk-point-query-invocation-conformance/README.md)

## 2026-12-09 Consumer read registry consistency join — 위치 안내만

- Adds a non-normative, stdlib-only cross-registry consistency checker (`scripts/check_consumer_read_registry_consistency.py`, plain and `--self-test`, wired into `.github/workflows/protocol.yml`) plus a machine-readable join record and human mirror that re-derive **25 shared read adjudications** (**16 `BOUND`**, **9 `NOT_BOUND`**) from `COMMERCE_READ_NAME_COVERAGE_V1.json`, `COMMERCE_CONSUMER_INTERFACE_MAP_V1.json`, `READ_MODEL_QUERIES_EVIDENCE_MAP_V1.json` and `CAPITAL_FACT_BINDING_MATRIX_V1.json`, resolving each only by its exact `(manifest_sha256, method, path, query)` tuple against the single `COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json` index and the two pinned manifests/profiles. Requires the same disposition, grant, stated request subject and unbound owner, with blocker clause sets non-empty and pairwise nested; the existing `list_shows`/`list_bookings` wording variance is preserved as an AGENTS §8-B characterization, never reconciled. `HOLD_SEMANTIC` catalogue statuses stay on their separate axis; four dual-tuple names (`get_listing`, `get_right`, `get_presentation`, `get_settlement`) are never resolved by bare name. No status, grant, binding, vector, contract, SDK, manifest, profile, `reference/v0.3-rc1/**`, `.aiops`, `docs/tasks` or locked kernel byte changes; no `UNDETERMINED` value is decided. [Join record](status/CONSUMER_READ_REGISTRY_CONSISTENCY_V1.md) · [Join JSON](status/CONSUMER_READ_REGISTRY_CONSISTENCY_V1.json) · [Checker](../scripts/check_consumer_read_registry_consistency.py) · [Builder validation](../validation/2026-12-09-plan-producer-consumer-read-registry-consiste/README.md)

## 2026-12-09 Commerce journey per-step read coverage — 위치 안내만

- Adds a non-normative, machine-readable matrix, human mirror and stdlib checker (`scripts/check_commerce_journey_read_coverage.py`, plain and `--self-test`, wired into `.github/workflows/protocol.yml`) that re-derive the 44 ordered steps of the existing journey pack from `commerce_journey_conformance_v1.json` and `commerce_journey_receipts_v1.json`. Each of the 40 step facts records either the exact published read binding that observes it (`38` `BOUND` facts over `43` read rows, resolved by `(manifest_sha256, method, path, query)` and the profile grant) or `NOT_BOUND` with the existing Astra owner/blocker (`2` facts: `list_shows`, `list_bookings`). Payment observation, issuance, admission, resale payment, transfer, settlement and refund facts stay separate; the seven `final_expect.separate_facts` rows are distinct with matching step, checkpoint and value. The 13-name read universe stays `11` bound and `2` `NOT_BOUND`; `18` companion read-pair observations are cross-referenced to the same exact binding and grant. The checker's detached `--self-test` controls cover missing/duplicate/reordered/unknown steps, unresolved or ambiguous citations, wrong grants, `NOT_BOUND` binding/route/command/fallback promotion, merged payment/issuance/admission kinds, stale separate facts, cross-references and pins. No fixture, read, route, command, contract, SDK or protocol behavior is added or changed; `HOLD_SEMANTIC` and external acceptance `UNVERIFIED` stand. [Matrix](status/COMMERCE_JOURNEY_READ_COVERAGE_MATRIX_V1.md) · [Record](status/COMMERCE_JOURNEY_READ_COVERAGE_MATRIX_V1.json) · [Checker](../scripts/check_commerce_journey_read_coverage.py) · [Builder validation](../validation/2026-12-09-plan-commerce-journey-read-coverage-matrix/README.md)

## 2026-12-09 Resale read SDK boundary — 위치 안내만

- Adds a non-normative, machine-readable status record (`docs/status/RESALE_READ_SDK_BOUNDARY_V1.json`), human mirror (`…V1.md`), standalone companion vector and stdlib checker (`scripts/check_resale_read_sdk_boundary.py`, plain and `--self-test`, wired into `.github/workflows/protocol.yml`) that pin the boundary between the generated 0.x client and the six dedicated resale reads. The client's read action set is derived as exactly the ten `read-model-reference-1` point queries (`get_show`, `get_booking`, `get_right`, `get_presentation`, `get_listing`, `get_admission`, `get_credential`, `get_settlement`, `get_credit_advance`, `get_credit_claim`); the six `POST /x-kix-contract-only/read/<query>` routes (`list_open_listings`, `get_listing`, `get_right`, `get_presentation`, `get_settlement`, `get_operation_recovery`) are derived from the live integration-gate OpenAPI as `TRANSPORT_BOUND_ONLY_NOT_SDK_ACTION`. The four shared suffixes are resolved by transport tuple, not by bare name; the two exclusive names appear in no SDK action, `READ_COMMAND_MACHINES` key or contract-only catalogue entry. The checker refuses boundary promotion, any route claimed SDK-bound or recorded as an SDK action, grant changes and `NOT_BOUND` substitutions; the ten point queries keep `grants: "none"` / `HOLD_SEMANTIC`, the six routes keep `local fixture resale reads only`, and `list_shows`, `list_bookings` (owner `Astra`) and the seven product screen reads (owner `Product/Protocol`) stay `NOT_BOUND` unchanged. No command, route, client action, endpoint, catalogue, manifest, profile, OpenAPI, SDK output, `.aiops` or locked kernel byte changes. [Status record](status/RESALE_READ_SDK_BOUNDARY_V1.md) · [JSON](status/RESALE_READ_SDK_BOUNDARY_V1.json) · [Checker](../scripts/check_resale_read_sdk_boundary.py) · [Vector](../sdk/conformance/vectors/resale-read-sdk-boundary.vectors.json) · [Builder validation](../validation/2026-12-09-plan-plan-producer-resale-read-sdk-boundary/README.md)

## 2026-12-09 SDK command numeric boundary conformance — 위치 안내만

- Adds four offline, schema-driven node tests and one standalone companion vector proving the generated 0.x local-call client enforces every schema-declared numeric and bounded-string boundary in the pinned 94-action catalogue (40 core + 44 FSM + 10 point query): 99 integer fields (41 declared `0..1000000000000`; 58 `type: "integer"` with no declared bound, exercised as the client safe-integer window and recorded as an AGENTS §8-B characterization) accept their boundaries and reject `minimum−1`/`maximum+1`, fractions, numeric strings, booleans, `null`, `-0` and out-of-safe-range values; 177 `1..300` bounded string fields accept lengths 1 and 300 and reject lengths 0 and 301; every rejection occurs before transport (call count 0) and every accepted value is forwarded unchanged. No generated, catalogue, manifest, profile, OpenAPI, grant or client byte changes; `grants` stays `none` and semantic consumers stay `HOLD_SEMANTIC`. [Vector](../sdk/conformance/vectors/command-numeric-boundaries.vectors.json) · [Conformance suite](../sdk/conformance/conformance.test.mjs) · [Builder validation](../validation/2026-12-09-plan-sdk-command-numeric-boundary-conformance/README.md)

## 2026-12-09 SDK compatibility-manifest residual PARTIAL closure — 위치 안내만

- Closes the five test-only `PARTIAL` rows of the [SDK compatibility-manifest clause-to-test evidence map](status/SDK_COMPAT_MANIFEST_EVIDENCE_MAP.md) with four offline assertions in `sdk/conformance/conformance.test.mjs`: canonical round-trips for the historical/current manifests, profiles and both bound vectors plus pretty-JSON structure for the two OpenAPI pins (`C1-APPLIES-TO`); 40/84/94 unique code-point-sorted catalogue keys with recomputed `command_set_sha256` (`C3-CATALOGUE-COUNTS`); the four required disclaimer contents on both historical bootstrap profiles (`C3-NON-CLAIMS`); and a disposable-root generation run whose complete output set is exactly the `read-model-reference-1` profile/manifest/sidecar while six historical revision bytes stay unchanged (`C5-B1-NOT-REGENERATED`, `C5-NO-REWRITE-OLD-MANIFEST`). The map now reads `Counts: rows=51 COVERED=47 PARTIAL=3 NOT_COVERED=1`; `C1-PARSESTRICT-BODIES`, `C2-SOURCE-REFS` and `C2-B2-SOURCE-PIN` stay `PARTIAL` with owner `p-sdk follow-up`, and `C3-SEMANTIC-KIND-DEFERRED` stays `NOT_COVERED`. No verifier, client, generator, catalogue, manifest, profile, sidecar, vector or `reference/v0.3-rc1/**` byte is regenerated or overwritten; no verifier ordering, waiver or policy value is decided. [Roll-up](status/EVIDENCE_MAP_ROLLUP.md) · [Conformance suite](../sdk/conformance/conformance.test.mjs) · [Checker](../scripts/check_sdk_compat_manifest_evidence_map.py) · [Builder validation](../validation/2026-12-09-plan-sdk-compat-map-residual-partial-closure/README.md)

## 2026-12-09 FSM readiness refusal coverage for all 44 actions — 위치 안내만

- Extends the socket-free readiness suite from the 28 Commerce-fixture FSM actions to all 44 published FSM actions, including `settlement_observe_statement`, the four `reservation_release`/`reservation_bind_settlement`/`reservation_authorize_admission`/`reservation_consume` actions, `resale_release_hold`, `resale_close` and the nine `credit_*` actions. Minimal schema-valid envelopes are derived from `docs/contracts/openapi/fsm-command-contract.json` required fields and dispatched through a readiness-enabled gate; every action returns `422` `READINESS_FSM_REFUSED` with `rejected=true` and `journalDecision=not_attempted`, zero `fsm.call`, zero journal append and unchanged journal bytes. A new standalone companion vector records the 44 action IDs and envelope shapes and is not bound by any SDK manifest or profile; the 28-case `commerce-readiness-refusals.vectors.json` and its qualified tuple stay byte-identical. `K-READINESS-FSM-REFUSED` keeps `PARTIAL`, its HTTP gap beyond the existing `settlement_initiate` fixture and its `Astra` owner. No refusal-spelling, gate, catalogue, contract, grant, policy value, SDK or generated byte changes. [Vector](../sdk/conformance/vectors/fsm-readiness-refusals.vectors.json) · [Test](../integration_gate/test_offline_limits.py) · [Evidence map](status/INTEGRATION_GATE_CONTRACT_EVIDENCE_MAP.md) · [Builder validation](../validation/2026-12-09-plan-gate-readiness-fsm-refusal-44/README.md)

## 2026-12-14 F01 로컬 검표 자격 재발급 ADR — 위치 안내만

이 절은 문서의 위치만 안내한다. 승인 문서가 아니며, 확정 조건은 그 문서가 정한다.

| 문서 | 다루는 것 | 상태(문서가 스스로 적은 대로) |
|---|---|---|
| [ADR-0004](adr/0004-local-resale-credential-reissue.md) | 공식 리셀 양수인의 로컬 검표 자격(`LOCAL_RESALE_ADMISSION_V2`): 동일 `right_id`·generation 유지, 발행 1→이전 2→재발급 2→소비 3 버전 전이, 이전 수락 즉시 기존 자격 무효, `REISSUE_PENDING`(인계 실패는 이전 사실 보존·자격 없음·권위 없음), 이전 한 건당 한 번의 재발급, 직접 예약 검표 우회 차단, `UNBOUND` 이전 후 후속 정산. 기존 §11.4의 두 `STALE_VERSION` 거절과 원발행 증거, `venue_credential_reissued=false` 보존 | 설계 결정 기록(proposed). 정식 검토 대상. 구현 완료·정식 감사 완료 주장 없음. 원본 계약·카탈로그·SDK·기존 golden 불변 |

## Capital default sibling reads

The [consumer guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-default-sibling-reads)
and [companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#capital-default-sibling-reads)
trace synthetic T2 point reads across default and sibling repayment.
The [validation report](../validation/2026-12-24-plan-plan-capital-default-sibling-reads/README.md) lists the local checks and results.

## Capital default and partial repayment order

The [paired F04 histories](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-default-and-partial-repayment-order)
show why a 20,000 KRW partial repayment changes retained exposure only before
default. The [companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#capital-default-and-partial-repayment-order)
links the vectors and [local verification](../validation/2026-12-27-plan-capital-default-repayment-order/README.md).

## Capital equal member substitution

- [Field guide](status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-equal-member-substitution) · [Companion index](status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#capital-equal-member-substitution) · [Builder evidence](../validation/2026-12-27-plan-capital-equal-member-substitution/README.md)

- [Protocol validation for plan-plan-capital-equal-outstanding-capacity](../validation/2026-12-27-plan-plan-capital-equal-outstanding-capacity/README.md)
