# ADR-0004 — 공식 리셀 양수인의 로컬 검표 자격 (`LOCAL_RESALE_ADMISSION_V2`)

Date: 2026-12-14.
Status: 설계 결정 기록(proposed). 설계 선택은 실행 계획에서 완료됐다(Codex gpt-6.3-astra xhigh 실행 계획 `exec-plan-astra63-1213.md` §3, JunTae 승인 2026-12-13). 이 문서는 그 선택을 저장소의 결정 기록으로 작성한 것이며 정식 검토 대상이다. 구현 완료나 정식 감사 완료를 주장하지 않는다. 병합은 설계 결정의 기록 채택이지 구현 착수·완료나 감사 완료가 아니다.
Base: 이 세션에서 관측한 로컬 `origin/main` `828d1c362713df20e11e560993bbd4c3ffec1be1` (최초 작성 세션 시작 시점의 브랜치 `agent/kix-x63-reissue-adr` HEAD와 동일). 빌더 세션은 `git fetch`를 실행하지 않았다(슈퍼바이저가 git·네트워크를 담당). 이 값은 세션 시작 시점의 로컬 캐시 기준이며 영구 최신 HEAD가 아니다. 아래 인용의 줄 번호는 이 base 기준이다.
노드: `x63-reissue-adr` (issue 없음, `docs/tasks/`에 이 노드를 이름하는 파일 없음). `docs/adr/`에는 `0001`–`0003`이 있었으므로 다음 빈 번호인 0004를 쓴다.

## 0. 상태와 효력

이 문서는 F01(기존 계약에 명시된 자격 재발급 공백)의 설계 결정 기록이다. 기존 계약 §9–11의 기계·명령·거절 결과를 바꾸지 않고, 새 동작을 로컬 전용 프로파일 `LOCAL_RESALE_ADMISSION_V2` 안에서만 정의한다.

- 원본 계약(`docs/contracts/BOOKING_RESALE_ADMISSION_GATES.md`), `protocol_contract.json`, OpenAPI 카탈로그, SDK, 기존 승인 라벨, 기존 golden은 변경하지 않는다.
- 두 잠금 kernel blob(`AGENTS.md` §4)과 `reference/v0.3-rc1/**`는 그대로다.
- B01–B05, R01–R05, P03 라벨은 **설계중** 그대로다. 이 ADR이 그 라벨을 올리지 않는다.
- 실자금·실 PG/은행/KYC 호출·공개 운영 엔드포인트·Sui testnet/mainnet·R2·자체 복제/합의/저장 엔진·새 coin/TIX 모듈 잠금은 유지된다([프로그램 결정 §5](../decisions/PROGRAM_DECISIONS_20260928.md)).
- 작성자는 빌더다. 자기 검토를 독립 검토로 세지 않는다. Astra와 Gemini의 검토는 동일한 최종 HEAD를 대상으로 한다.

## 1. 배경 — 기존 계약이 고정한 공백

기존 계약은 리셀 이전 뒤의 검표를 **거절**로 고정했다. [`BOOKING_RESALE_ADMISSION_GATES.md`](../contracts/BOOKING_RESALE_ADMISSION_GATES.md) §11.4(`:869-893`)의 두 `STALE_VERSION` 사례를 그대로 옮긴다.

| 먼저 | 다음 | 종결 |
|---|---|---|
| 리셀 `accept_resale` | 옛 보유자·버전 1의 허가 또는 소비 | `STALE_VERSION`. 예약은 `ISSUED`, 버전 1. 이 기계는 `ELIGIBLE` |
| 리셀 `accept_resale` | 새 보유자·버전 2의 허가 | `STALE_VERSION`. 현장 자격을 다시 발급하지 않음. `venue_credential_reissued`는 거짓 |

즉 이전 뒤에는 옛 보유자(판매자)의 v1 제시도, 새 보유자(양수인)의 v2 제시도 기존 `AdmissionMachine`에서 거절된다. 양수인이 입장할 수 있는 로컬 자격 경로가 없다는 것이 F01 공백이다. 기존 회귀 [`test_admission_fsm.py:299`](../../reference/booking_resale_admission/test_admission_fsm.py) `test_transfer_then_entry_rejects_both_presentations`가 이 두 거절과 거절 후 상태 불변(digest 동일), `venue_credential_reissued=false`를 이미 검증한다. 이 회귀는 역사적 동작으로 보존한다.

또한 §11.4 머리말(`:873`)은 직접 `MockGates` 호출과, `AdmissionMachine`을 거치지 않는 `ReservationMachine.authorize_admission` / `consume`은 신선도 게이트를 지나지 않는다고 명시한다. 현재 [`FsmHost`](../../integration_gate/fsm_host.py)(`:50`)는 `ReservationMachine`을 직접 조합하므로 `reservation_authorize_admission` / `reservation_consume`이 그 우회 경로다. 이 ADR은 제품 경로에서 그 우회를 닫는 설계를 기록한다(§5).

## 2. 결정

리셀 이후 검표는 **동일한 `right_id`를 유지하면서 현재 보유자와 권리 버전에 묶인 새 로컬 자격을 발급하는 방식**으로 구현한다. 여섯 가지 판단을 명시한다.

1. **동일 `right_id` 보존.** 재발급은 새 Right 객체를 만들지 않는다. `right_id`와 `generation`(1)은 이전·재발급·소비 전체에서 그대로다(§10.6 `:698-711`, `mock_gates.py:935`의 `generation == 1` 불변식).
2. **`1 → 2 → 3` 버전 전이.** 최초 발행 v1, 이전 수락 v2, 재발급은 v2 유지, 실제 소비 v3(§3).
3. **기존 자격 무효 시점.** `accept_resale` 수락 **즉시** 판매자의 기존 자격은 무효다. 그 시점부터 옛 보유자·옛 버전 제시는 현재 권리와 맞지 않는다(§3, §5).
4. **양수인 자격의 한 번만 발급.** 이전 한 건당 정확히 하나의 새 로컬 자격만 발급한다. 다른 명령 키를 써도 같은 이전의 두 번째 자격은 만들 수 없다(§6).
5. **직접 예약 검표 차단.** 예약 기계를 통한 직접 허가·소비도 공동 소유권 검사를 통과해야 한다. 살아 있는 리스팅, 이전 후 옛 버전, 확인 불가 소유권 원천은 거절한다(§5).
6. **`UNBOUND` 이전과 후속 정산.** 이 시연은 정산 id 없는 `UNBOUND` 이전 경로를 선택하고, 검표 후 별도 정산을 시작한다. 이전·검표 영수증은 정산 사실을 대신하지 않는다(§7).

기존 발행 영수증, 예약의 최초 구매자 기록, §11.4의 기존 자격 거절 결과는 **역사적 사실로 보존**한다. 새 동작은 `LOCAL_RESALE_ADMISSION_V2` 프로파일에서만 제공한다. 기존 공개 명령 및 조회 카탈로그에는 명령을 추가하지 않는다. 카탈로그 집합 밖의 새 프로토콜 명령은 계속 `DECISION_REQUIRED · Astra`다(계약 §9–11 머리말).

### 2.1 용어 정의

- **`LOCAL_RESALE_ADMISSION_V2`** — 이 ADR이 정의하는 로컬 전용 검표 자격 프로파일. 기존 §9–11 기계에 명령을 더하지 않고, 이전이 수락된 권리 하나를 인계받은 로컬 통합 세션 안에서만 재발급·허가·소비·조회 동작을 제공한다. 공개 카탈로그 명령이 아니다.
- **`REISSUE_PENDING`** — `accept_resale`이 **수락된 즉시** 시작되어 정확히 하나의 재발급이 성공할 때까지의 자격 상태(§3 행 4). 인계 확인(§4)은 이 상태의 시작점이 아니라 재발급으로 그 상태를 끝내기 위한 선행 조건이다. 이 동안 양수인에게 유효한 로컬 자격이 없으므로 검표 허가는 성립하지 않는다(거절). 인계가 실패하거나 재발급 중 오류가 나도 이전 사실과 판매자 자격 무효는 유지되고 상태는 `REISSUE_PENDING`에 남는다. 판매자에게 자동 복귀시키지 않는다. 오류 코드가 아니라 자격 상태다.
- **`local_credential_reissued`** — 새 프로파일의 로컬 자격 재발급 성공 여부만 표시하는 구분 필드. 기존 `venue_credential_reissued`(현장 자격 재발급)와 별개이며, 그 필드를 참으로 바꾸지 않는다.

## 3. 상태 전이

| 순서 | 사건 | 현재 보유자 | 현재 버전 | 자격 및 결과 |
|---:|---|---|---:|---|
| 1 | `issue` | seller | 1 | 최초 발행 자격 |
| 2 | `list_resale` | seller | 1 | 살아 있는 리스팅 동안 검표 거절 |
| 3 | `observe_resale_payment` | seller | 1 | 리셀 결제 관측만 기록 |
| 4 | `accept_resale` | buyer | 2 | 기존 자격 즉시 무효, `REISSUE_PENDING` |
| 5 | `reissue` | buyer | 2 | 정확히 하나의 새 로컬 자격 |
| 6 | `authorize` | buyer | 2 | 등록 게이트·요청·만료 조건에 묶인 허가 |
| 7 | `consume` | buyer | 3 | `CONSUMED_ONCE`, 이후 신규 소비 거절 |
| 8 | `settlement` | buyer | 3 | 검표 상태를 유지한 채 별도 정산 진행 |

`REISSUE_PENDING` 구간은 행 4에서 행 5까지다. 인계 성공·실패(§4)와 재발급 실패(§6)는 이 상태를 끝내지 않으며, 재발급 성공만 끝낸다. 이 구간 전체에서 검표 허가는 모든 경로에서 거절된다.

`reissue`는 버전을 추가로 올리지 않는다. 이전이 버전을 한 번 올리고(§10.6), 실제 소비가 한 번 더 올린다(§11.2 `:827`). 리셀이 없는 경로의 버전 순서는 §9.6(`:538`) 그대로다(발행 1, 소비 2). `1 → 2 → 3`은 이 프로파일의 리셀 경로에만 적용한다.

무효화 기제: `MockGates.accept_resale`(`mock_gates.py:469-516`)는 보유자를 수신자로 교체하고 버전을 1 올리며 리스팅·검표 허가를 권리에서 떨어뜨린다. 살아 있는 검표 허가가 묶인 예약에 있으면 이전 자체가 `ADMISSION_LOCKED`로 거절되므로(`resale_fsm.py:874`, 계약 §10.8), 이전이 수락된 경로에서 판매자 쪽 살아 있는 허가는 남지 않는다. 이전 수락 후 판매자의 v1 제시는 버전이 보유자보다 먼저라는 §11.3 순서에 따라 `STALE_VERSION`으로 거절된다.

## 4. 권위와 기록의 분리

- `ReservationMachine`의 원발행 기록은 최초 구매자와 버전 1을 유지한다. 발행 영수증(`kind = 1`)과 재생 스냅샷의 버전 1은 역사적 사실이다(§9.4 `:474`).
- `ResaleMachine`의 이전 영수증은 새 보유자와 버전 2의 이전 사실을 보존한다.
- 로컬 통합 세션은 이전이 수락된 권리 하나를 검표 전용 상태로 인계한다. 인계에는 실제 `accept_resale` 영수증과 `view`·`view_right`의 교차 검증이 필요하고, 보유자·`right_id`·`version_after`·공연·좌석·payment reference·transfer ID가 일치해야 한다. 인계 시점 결과는 `REISSUE_PENDING`이다 — 이 상태는 수락 시점부터 이미 시작되어 있고(§3 행 4), 인계 성공은 그 상태를 끝내지 않고 검표 권위만 옮긴다. 세션이 임의의 권리 dict를 입력받아 권리를 생성할 수 없다.
- **인계 실패.** `accept_resale`이 성공했어도 영수증·`view`·`view_right` 교차 검증이 실패하면(보유자·`right_id`·`version_after`·공연·좌석·payment reference·transfer ID 불일치, 또는 영수증·조회 불가) 인계는 실패한다. 실패한 인계는 수락된 이전 사실과 판매자 자격 무효를 보존한다 — 이 둘은 리셀 기계가 이미 수락한 사실이며 롤백하지 않는다. 통합 세션에 검표 권위를 만들지 않고 양수인에게 로컬 자격을 발급하지 않는다(`local_credential_reissued`는 거짓으로 남는다). 권리는 `REISSUE_PENDING`에 남으며, 그 권리에 대해 인계가 확인될 때까지 검표 허가·소비는 모든 경로에서 거절된다: 옛 보유자의 옛 버전 제시는 `STALE_VERSION`(§11.4)이고, 직접 예약 경로는 소유권 원천을 확인할 수 없으면 fail-closed 거절이다(§5). 인계 실패는 로컬 세션 수립 실패이지 새 공개 카탈로그 명령·오류 코드가 아니다. 재검증은 영수증·조회를 다시 읽는 명시적 행동이며 자동 재시도 루프가 아니고(§6), 같은 권리의 두 번째 이전이나 두 번째 리셀을 열지 않는다.
- 인계 후 현재 검표 권위는 그 세션이 독점 소유하는 `MockGates` 상태 한 개다. 인계 후 원래 리셀 상태와 새 검표 상태에 동시 쓰기를 허용하지 않는다.
- 원래 리셀 기계의 상태는 이전 시점의 읽기 전용 근거로 사용한다. **이 시연에서는 같은 권리의 두 번째 리셀을 허용하지 않는다**(인계 세션이 그 권리의 추가 리셀 쓰기를 차단). 이것은 기존 §10.2(`:621-622`)의 "이전 뒤 새 리스팅은 새 보유자·새 버전으로만 열린다"를 바꾸지 않는다. 그 규칙은 원래 리셀 기계의 계약으로 남고, 이 프로파일의 인계 세션이 그 경로를 열지 않는다.
- 통합 조회는 현재 검표 상태와 원발행·이전 영수증을 분리해서 반환한다.
- 원발행 기록이나 이전 영수증이 새 소비를 허가하는 근거가 될 수 없다.

`MockGates`에는 이미 이전 후 보유자 교체·버전 증가(`accept_resale`), 등록 게이트(`GATE_UNKNOWN`), 요청 일치(`ADMISSION_REQUEST_MISMATCH`), 검표 창(`ADMISSION_WINDOW_MS = 120_000`, `mock_gates.py:19`), 일회 소비(`CONSUMED_ONCE` / `ALREADY_CONSUMED`) 술어가 존재한다. 이 동작을 재사용한다.

## 5. 직접 검표 우회 차단

`FsmHost`, `TicketOperationsSession`(`ticket_operations_session.py:130`), 새 로컬 시연 세션에서 예약 기계를 통한 직접 허가와 소비도 공동 소유권 검사를 통과해야 한다.

- 이미 리셀에 채택된 권리의 살아 있는 리스팅은 검표를 차단한다(`LISTING_LOCKED`).
- 이전 완료 후 예약 쪽의 기존 버전은 `STALE_VERSION`으로 거절한다.
- 현재 소유권 원천을 확인할 수 없으면 거절한다(fail-closed). 소유권 원천 오류를 허용으로 넘기지 않는다.
- 검증에 실패한 명령은 권리, 재고, 허가, 소비 기록을 바꾸지 않는다.
- 기존 최초 결과 조회는 추가 효과 없이 허용한다.

리셀에 채택되지 않은 원발행 티켓의 기존 검표 동작은 유지한다. 독립적으로 생성한 과거 §9 예약 기계는 기존 계약 시험용으로 유지한다. 제품 경로는 반드시 보호된 조합을 사용한다. 기존 `AdmissionMachine`의 검증 순서(§11.3)와 최초 결과 조회는 보존한다.

## 6. 자격 결합·멱등성·실패와 replay

재발급의 필수 결합 필드는 다음과 같다.

`show_id`, `slot`, `reservation_id`, `order_id`, `right_id`, `listing_id`, `transfer_id`, `holder_role`, `right_version`, `credential_id`

검표 허가는 여기에 `gate_role`, `request`, `expires_ms`를 결합한다.

- 동일 명령 키와 동일 payload로 이미 **수락된** 명령은 최초 영수증을 반환한다(`duplicate: true`, `applied: null`, 효과 한 번 — §9.4·§10.7·§11.5의 최초 결과 규칙).
- 동일 명령 키와 다른 payload는 `IDEMPOTENCY_CONFLICT`로 거절한다.
- 동일 명령 키와 동일 payload로 이미 **거절된** 명령은 살아 있는 기계 안에서 같은 오류를 다시 낸다(§9.4 `:475`, §10.7 `:720`, §11.5 `:902`). 보존된 거절은 묶인 상태가 나중에 바뀌어도 그 키에 원래 오류를 재현하며, 새 효과에는 새 키가 필요하다(§9.4 `:485-486`). 기존 회귀 [`test_resale_fsm.py:460-484`](../../reference/booking_resale_admission/test_resale_fsm.py)가 정산 커밋 전후 같은 키의 `SETTLEMENT_NOT_COMMITTED` 재현과 저널·묶인 상태 불변을 이미 검증한다.
- 다른 키를 사용해 같은 이전에 두 번째 자격을 발급할 수도 없다. 이전 한 건당 유효 자격 하나, 권리 한 개당 소비 효과 하나다.
- 인계가 실패하거나 재발급 중 오류가 발생하면 이전 사실과 판매자 자격 무효는 유지되고 자격은 `REISSUE_PENDING`에 남는다. 판매자에게 자동 복귀시키지 않는다. 실패한 인계는 검표 권위·양수인 자격을 만들지 않는다(§4).

실패와 replay의 의미:

- `UNKNOWN`은 실패가 아니다. 불확실한 리셀 결제에서는 이전·재발급·소비·정산을 진행하지 않는다. 명시적으로 확인된 결제 사실만 이전을 완료한다.
- 응답 유실 뒤에는 운영자가 명시적으로 최초 결과 조회를 수행해 복구한다. 조회가 신규 명령 실행으로 이어지지 않는다. 원래 operation identity를 유지한다.
- 자동 재전송, 자동 복구 루프, 전체 상태 초기화는 금지한다.
- 거절된 명령은 저널에 들어가지 않고 비즈니스 상태(권리·재고·허가·소비)를 바꾸지 않는다(§9.4 `:479`, §10.7 `:722`, §11.5 `:904`). 거절이 키에 멱등성 기록으로 보존되는 것과 구분한다: 살아 있는 기계는 그 키에 원래 오류를 재현하지만, `restore`는 거절 기록을 복원하지 않는다(§9.4 `:479,486`).

기존 `venue_credential_reissued`, `admission_routing_production`, `offline_admission`, `funds_executed`, `economic_finality_claimed`는 계속 `false`다. 새 프로파일의 로컬 재발급 여부는 `local_credential_reissued`로 구분한다(§2.1).

## 7. 정산 순서

기존 계약 §10.5(`:659-696`)에 따라 사전 결합된 정산은 `accept_resale` 전에 `COMMITTED`여야 한다. 이 규칙은 그대로다.

이번 시연은 기존의 `UNBOUND` 이전 경로를 선택한다(정산 id 없는 `accept_resale`, `settlement_gate = UNBOUND`). 명시적으로 확인된 리셀 결제 사실(`observe_resale_payment`의 주입된 32바이트 사실)을 이용해 이전을 완료하고, 검표 후 [`TicketSettlementSession.initiate_from_resale`](../../reference/booking_resale_admission/ticket_operations_session.py)(`:52`)로 별도 정산을 시작한다.

이전 영수증과 검표 영수증은 정산 사실을 대신하지 않는다. `seller_due`(`mock_gates.py:469-516`의 목 정수 나눗셈)와 기존 settlement fixture의 분배 항목도 각각의 근거에 따라 별도로 표시한다. 정산은 검표 상태를 바꾸지 않고, 검표는 정산 단계를 대신하지 않는다(§11.3 `:866-867`).

## 8. 비청구

- 이 ADR은 설계 결정 기록이다. **구현 완료나 정식 감사 완료를 주장하지 않는다.** 후속 구현은 실행 계획의 해당 노드가 각자의 작업 입력·검토·병합으로 진행한다(§9).
- 통과가 B01–B05, R01–R05, P03의 구현이나 설계확정이 아니다. 라벨은 설계중 그대로다.
- `CONSUMED_ONCE`는 운영 검표가 아니다. `admission_routing_production`, `offline_admission`, `venue_credential_reissued`는 거짓이다.
- 이 프로파일의 재생은 메모리 안의 결정론이다. 내구 원장, 체인 커밋먼트, 은행 exactly-once, 현장 exactly-once, 운영 검표 재생이 아니다.
- 순서는 한 프로세스 안의 순차 명령이다. `cross_channel_exclusive`는 거짓으로 남는다.
- 실자금 집행, 판매자 지급, 체인 최종성, 법적 권위, 현장 권한을 주장하지 않는다.
- 원본 계약·카탈로그·SDK·기존 golden·두 잠금 blob·`reference/v0.3-rc1/**`는 변경하지 않는다.

## 9. 후속 노드

이 ADR은 다음 노드의 설계 입력이다. 각 노드는 자체 작업 입력과 게이트를 따르며, 이 ADR만으로 착수·완료하지 않는다.

| 노드 | 범위 |
|---|---|
| `entry-guard` | 조합된 예약 직접 검표 경로의 소유권 우회 차단(§5) |
| `transfer-handoff` | 이전 완료 권리의 단일 검표 권위 인계(§4) |
| `credential-use` | 양수인 재발급·허가·일회 소비 구현(§3·§6) |
| `entry-journey` | 리셀에서 재발급·검표까지 전체 통합 회귀 |

## 10. References

관측 base `828d1c362713df20e11e560993bbd4c3ffec1be1` 기준.

- `docs/contracts/BOOKING_RESALE_ADMISSION_GATES.md` §9.4 `:468-496`; §9.5 `:498-531`; §9.6 `:533-539`; §10.2 `:597-622`; §10.5 `:659-696`; §10.6 `:698-711`; §10.7 `:713-733`; §10.8 `:735-760`; §11.2 `:819-838`; §11.3 `:840-867`; §11.4 `:869-893`; §11.5 `:895-917`; §11.7 `:943-955`.
- `reference/booking_resale_admission/mock_gates.py:19`(`ADMISSION_WINDOW_MS`), `:469-516`(`accept_resale`), `:518-573`(`authorize_admission`), `:575-631`(`consume_admission`), `:935`(`generation == 1` 불변식).
- `reference/booking_resale_admission/resale_fsm.py:869`(`ALREADY_CONSUMED`), `:874`(`ADMISSION_LOCKED`).
- `reference/booking_resale_admission/test_admission_fsm.py:299`(`test_transfer_then_entry_rejects_both_presentations`).
- `reference/booking_resale_admission/test_resale_fsm.py:460-484`(`test_bound_transfer_waits_for_mock_commit_and_reconciles` — 같은 키 거절의 원래 오류 재현과 저널 불변).
- `reference/booking_resale_admission/ticket_operations_session.py:52`(`initiate_from_resale`), `:130`(`TicketOperationsSession`).
- `reference/booking_resale_admission/admission_fsm.py:145-155`(`ownership_source` 결합).
- `integration_gate/fsm_host.py:50`(`FsmHost` 조합).
- `AGENTS.md` §4·§5·§8·§11·§12; `docs/decisions/PROGRAM_DECISIONS_20260928.md` §5.
- 설계 출처(저장소 밖, 이 세션의 읽기 전용 입력): `/workspace/kix-run/audits/exec-plan-astra63-1213.md` §3(Astra 설계 결정, JunTae 승인 2026-12-13)과 PR 09 `transfer-handoff`의 인계·인계 실패 제약(`:672-699`), `/workspace/kix-run/plans/x63-reissue-adr.md`(노드 항목 계획).
