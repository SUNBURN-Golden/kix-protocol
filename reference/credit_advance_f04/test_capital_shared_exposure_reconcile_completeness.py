"""Offline replay of a two-claim shared-exposure reconciliation-completeness gap.

One synthetic claim carries a fresh matched reconcile receipt and zero current
variance at caller-supplied tolerance 0. A second claim in the same
caller-supplied shared-exposure group carries a matched reconcile receipt from
before a full-gross ``bind_refund``; its current settlement view then reports
-100,000 KRW against the unchanged 100,000 KRW frozen F04 face while the refund
component stays ``NOT_BOUND``.

Both claims remain counted once under the explicit caller-supplied group limit,
neither credit state/journal nor frozen face/reserved sum is mutated by any
observation, and a sum taken only over matched rows (0) is distinguishable from
the full-group observation. No completeness predicate, ``RECONCILED_COMPLETE``
label, closed total, product limit, tolerance default or new authority is
introduced. Tests are read-only and never regenerate fixtures.
"""
from __future__ import annotations

import copy
import hashlib
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_SETTLEMENT_DIR = HERE.parent / 'settlement_f01_f03'
for _path in (HERE, _SETTLEMENT_DIR):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from credit_fixture import FixtureError, decode_json, exact_fields  # noqa: E402
from credit_fsm import CreditMachine  # noqa: E402
from settlement_credit_boundary_vectors import replay_scenario_with_state  # noqa: E402
from settlement_fsm import SettlementMachine  # noqa: E402
from settlement_variance import observe_settlement_variance  # noqa: E402
from shared_exposure import canonical, observe_shared_exposure  # noqa: E402

PACK_PATH = (
    'reference/credit_advance_f04/fixtures/'
    'capital_shared_exposure_reconcile_completeness_vectors_v1.json'
)
PACK_SHA256 = '08acf40e479acd68d9c8b6069d12127e9041f00c1ca17fae40d74dcf1b6a06fe'
PACK_GIT_BLOB = 'e09f6d0d9441a1331ec69f040fa5ccc71b5f43d9'
FIXTURE_VERSION = 'capital-shared-exposure-reconcile-completeness/1'
FIXTURE_KIND = 'SYNTHETIC_SHARED_EXPOSURE_RECONCILE_COMPLETENESS'
CONTRACT = 'docs/contracts/CREDIT_ADVANCE_F04.md#7.11-7.12'
GROUP_ID = 'synthetic-completeness-pool'
LIMIT = 100_000
TOLERANCE = 0
GROSS = 100_000
ADVANCE_AMOUNT = 15_000
REFUND_AMOUNT = 100_000
POLICY = {
    'fee_bps': 500,
    'fee_payee': 'platform',
    'kind': 'PRIMARY_FEE_BPS',
    'residual_payee': 'organizer',
}
DEBTOR_ROLE = 'fixture-merchant'
BENEFICIARY_ROLE = 'fixture-label'

SOURCE_PINS = (
    (
        'reference/credit_advance_f04/fixtures/capital_operation_replay_v1.json',
        '831125251e5e0b1767cda4dba444f2c6d391403ba975ef05f17b475eeb124599',
    ),
    (
        'reference/credit_advance_f04/fixtures/capital_reconcile_freshness_v1.json',
        'f5a59872cb5c5a72028df4803666b990e86eb615f853db37c4a2267530b1d035',
    ),
    (
        'reference/credit_advance_f04/fixtures/settlement_variance_v1.json',
        'f2db31f337bc44d5931e97f0e5c57d529e8f1f444339366b50178c304df38b76',
    ),
    (
        'reference/credit_advance_f04/fixtures/shared_exposure_v1.json',
        'cdb001701376c02cd3515bcdd939193922c960bdcaebf80ca8d3f0d7732c1c03',
    ),
    (
        'reference/credit_advance_f04/settlement_variance.py',
        'af5db942825f8268bde42142d343454bca3e0bb43ca417fdfb86d590e347005d',
    ),
    (
        'reference/credit_advance_f04/shared_exposure.py',
        'd2cb1411d1d8e68dcde7d70eec8891b64e6e999ae98228fc017625bf8a07e955',
    ),
    (
        'reference/settlement_f01_f03/settlement_fsm.py',
        '94576ce74cf7b31e23d04beaee43e3749b959913d4f9fd4055420eff32c98b47',
    ),
    (
        'reference/credit_advance_f04/credit_fsm.py',
        'e8c0a76ff92131f7760f759009c4df622678743f073996818a8822b7657cb3e7',
    ),
)

PACK_KEYS = {
    'fixture_version',
    'fixture_kind',
    'synthetic_only',
    'contract',
    'source_pins',
    'policy',
    'debtor_role',
    'beneficiary_role',
    'group_id',
    'limit',
    'tolerance',
    'claims',
    'cases',
    'expected_arithmetic',
    'non_claims',
}
CLAIM_KEYS = {
    'claim_id',
    'trade_id',
    'advance_id',
    'draw_id',
    'gross',
    'amount',
    'setup_steps',
}
CASE_IDS = (
    'fresh_matched_zero_variance',
    'stale_matched_receipt_gap',
    'group_counts_both_claims_once',
)
CLAIMS_SPEC = (
    ('claim-fresh', 'trade-claim-fresh', 'adv-fresh', 'draw-fresh'),
    ('claim-stale', 'trade-claim-stale', 'adv-stale', 'draw-stale'),
)
SETUP_OPS = (
    ('settlement', 'initiate'),
    ('settlement', 'authorize'),
    ('settlement', 'capture'),
    ('settlement', 'commit'),
    ('credit', 'offer'),
    ('credit', 'approve'),
    ('credit', 'bind_settlement'),
    ('credit', 'draw'),
)
ALWAYS_FALSE_FLAGS = frozenset({
    'funds_executed',
    'license_granted',
    'regulated_product',
    'collateral_perfected',
    'priority_bound',
    'disposal_controlled',
    'revenue_assigned',
    'admission_granted',
    'legal_debtor_bound',
    'bank_debit_observed',
    'external_pledge_complete',
    'durable',
    'repayment_observed',
    'interest_defined',
    'right_cancelled',
    'external_return_closed',
    'economic_finality_claimed',
    'underwriting_executed',
    'kyc_executed',
    'ownership_mutated',
    'ticket_ownership_authoritative',
})
FORBIDDEN_COMPLETION_KEYS = frozenset({
    'reconciled_complete',
    'reconciliation_complete',
    'completeness',
    'completeness_status',
    'closed_total',
    'is_complete',
    'group_reconciled',
})
FORBIDDEN_COMPLETION_TOKENS = (
    'RECONCILED_COMPLETE',
    'GROUP_RECONCILED_COMPLETE',
    'CLOSED_TOTAL',
)


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _git_blob(raw: bytes) -> str:
    return hashlib.sha1(b'blob %d\0' % len(raw) + raw).hexdigest()


def _same(left, right, message: str = 'canonical value mismatch') -> None:
    if canonical(left) != canonical(right):
        raise AssertionError(message)


def _read_pack(path: Path = ROOT / PACK_PATH) -> tuple[dict, bytes]:
    raw = path.read_bytes()
    pack = decode_json(raw.decode('utf-8'))
    if canonical(pack) != raw:
        raise AssertionError('pack is not canonical JSON')
    return pack, raw


def _capture_snapshot(settlement: SettlementMachine, credit: CreditMachine,
                      claim_id: str, advance_id: str) -> dict:
    return {
        'settlement': {
            'view': settlement.view(claim_id),
            'journal': settlement.export_journal(),
            'canonical_state': settlement.canonical_state(),
            'state_digest': settlement.state_digest(),
        },
        'credit': {
            'views': [credit.view(advance_id)],
            'claim': credit.view_claim(claim_id),
            'journal': credit.export_journal(),
            'canonical_state': credit.canonical_state(),
            'state_digest': credit.state_digest(),
        },
    }


def _scan_forbidden_completion(value, where: str = 'root') -> None:
    if isinstance(value, dict):
        for key, child in value.items():
            if key.lower() in FORBIDDEN_COMPLETION_KEYS:
                raise AssertionError(f'forbidden completion key at {where}.{key}')
            _scan_forbidden_completion(child, f'{where}.{key}')
    elif isinstance(value, list):
        for idx, child in enumerate(value):
            _scan_forbidden_completion(child, f'{where}[{idx}]')
    elif isinstance(value, str):
        for token in FORBIDDEN_COMPLETION_TOKENS:
            if token in value:
                raise AssertionError(f'forbidden completion token {token} at {where}')


def _scan_always_false(value, where: str = 'root') -> None:
    if isinstance(value, dict):
        for key, child in value.items():
            if key in ALWAYS_FALSE_FLAGS and child is not False:
                raise AssertionError(f'always-false flag {key} is {child!r} at {where}')
            _scan_always_false(child, f'{where}.{key}')
    elif isinstance(value, list):
        for idx, child in enumerate(value):
            _scan_always_false(child, f'{where}[{idx}]')


def validate_pack_structure(pack: dict, reader=None) -> None:
    """Validate structure, bounded steps, and source pins without trusting outer hashes."""
    exact_fields(pack, PACK_KEYS, 'reconcile completeness pack')
    _same(
        [FIXTURE_VERSION, FIXTURE_KIND, True, CONTRACT, POLICY,
         DEBTOR_ROLE, BENEFICIARY_ROLE, GROUP_ID, LIMIT, TOLERANCE],
        [pack[k] for k in (
            'fixture_version', 'fixture_kind', 'synthetic_only', 'contract',
            'policy', 'debtor_role', 'beneficiary_role', 'group_id',
            'limit', 'tolerance',
        )],
        'pack header drift',
    )
    expected_pins = [{'path': path, 'sha256': digest} for path, digest in SOURCE_PINS]
    _same(expected_pins, pack['source_pins'], 'source_pins drift')
    read_bytes = (lambda p: (ROOT / p).read_bytes()) if reader is None else reader
    for pin in pack['source_pins']:
        if _sha256(read_bytes(pin['path'])) != pin['sha256']:
            raise AssertionError('source pin sha256 drift: ' + pin['path'])

    if type(pack['claims']) is not list or len(pack['claims']) != 2:
        raise AssertionError('claims must contain exactly two claim definitions')
    for claim, (cid, tid, aid, did) in zip(pack['claims'], CLAIMS_SPEC, strict=True):
        exact_fields(claim, CLAIM_KEYS, cid)
        _same([cid, tid, aid, did, GROSS, ADVANCE_AMOUNT],
              [claim[k] for k in ('claim_id', 'trade_id', 'advance_id', 'draw_id', 'gross', 'amount')],
              f'claim identity/amount drift: {cid}')
        steps = claim['setup_steps']
        if type(steps) is not list:
            raise AssertionError('setup_steps must be a list')
        _same(list(SETUP_OPS), [(s['target'], s['operation']) for s in steps],
              f'setup operation sequence drift: {cid}')

    if type(pack['cases']) is not list or len(pack['cases']) != 3:
        raise AssertionError('cases must contain exactly three case definitions')
    _same(list(CASE_IDS), [c['case_id'] for c in pack['cases']], 'case id/order drift')
    for idx, case in enumerate(pack['cases']):
        if idx < 2:
            exact_fields(case, {'case_id', 'claim_id', 'steps', 'expected_result'},
                         case['case_id'])
        else:
            exact_fields(case, {'case_id', 'claim_ids', 'steps', 'expected_result'},
                         case['case_id'])
    if type(pack['non_claims']) is not list or not pack['non_claims']:
        raise AssertionError('non_claims must be a non-empty list')
    _scan_forbidden_completion(pack)


def replay_pack(pack: dict) -> tuple[list[dict], dict]:
    """Replay setup and all three cases on fresh SettlementMachine/CreditMachine pairs."""
    machines: dict[str, tuple[SettlementMachine, CreditMachine, str]] = {}
    initial_states: dict[str, dict] = {}
    for claim in pack['claims']:
        cid = claim['claim_id']
        aid = claim['advance_id']

        def check_face(step, settlement, _credit, expected_cid=cid):
            if (step['target'], step['operation']) == ('credit', 'offer'):
                view = settlement.view(expected_cid)
                _same('COMMITTED', view['phase'], 'offer requires COMMITTED settlement')
                _same(view['claim'], step['arguments']['face'],
                      'offer face must copy literal committed claim')

        setup_results, settlement, credit = replay_scenario_with_state(
            {'steps': claim['setup_steps']}, observer=check_face)
        if not all('ok' in row['result'] for row in setup_results):
            raise AssertionError(f'setup rejected for {cid}')
        machines[cid] = (settlement, credit, aid)
        initial_states[cid] = _capture_snapshot(settlement, credit, cid, aid)

    actual_results: list[dict] = []
    traces: dict = {'initial': initial_states, 'machines': machines, 'step_traces': {}}

    for case in pack['cases']:
        case_id = case['case_id']
        if case_id in ('fresh_matched_zero_variance', 'stale_matched_receipt_gap'):
            cid = case['claim_id']
            settlement, credit, aid = machines[cid]
            methods = {
                ('settlement', 'reconcile'): settlement.reconcile,
                ('credit', 'reconcile'): credit.reconcile,
                ('settlement', 'bind_refund'): settlement.bind_refund,
            }
            s_receipt = None
            c_receipt = None
            step_trace = []
            for step in case['steps']:
                selector = (step['target'], step['operation'])
                if selector not in methods:
                    raise AssertionError(f'unsupported step {selector}')
                before = _capture_snapshot(settlement, credit, cid, aid)
                out = methods[selector](**step['arguments'])
                after = _capture_snapshot(settlement, credit, cid, aid)
                step_trace.append({
                    'step_id': step['step_id'],
                    'target': step['target'],
                    'operation': step['operation'],
                    'before': before,
                    'after': after,
                    'output': out,
                })
                if selector == ('settlement', 'reconcile'):
                    s_receipt = out
                elif selector == ('credit', 'reconcile'):
                    c_receipt = out
            traces['step_traces'][case_id] = step_trace
            if s_receipt is None or c_receipt is None:
                raise AssertionError(f'missing reconcile receipt in {case_id}')

            pre_obs = _capture_snapshot(settlement, credit, cid, aid)
            s_claim_arg = copy.deepcopy(pre_obs['settlement']['view']['claim'])
            c_claim_arg = copy.deepcopy(pre_obs['credit']['claim'])
            before_args = canonical([s_claim_arg, c_claim_arg])
            variance = observe_settlement_variance(
                s_claim_arg, c_claim_arg, tolerance=pack['tolerance'])
            if before_args != canonical([s_claim_arg, c_claim_arg]):
                raise AssertionError(f'variance observer mutated inputs in {case_id}')
            post_obs = _capture_snapshot(settlement, credit, cid, aid)
            _same(pre_obs, post_obs, f'variance observer mutated machine state in {case_id}')

            actual_results.append({
                'ok': {
                    'settlement_receipt': s_receipt,
                    'credit_receipt': c_receipt,
                    'variance': variance,
                    'snapshot': post_obs,
                },
            })
        elif case_id == 'group_counts_both_claims_once':
            claim_ids = case['claim_ids']
            _same(['claim-fresh', 'claim-stale'], claim_ids, 'group claim_ids drift')
            pre_group = {
                cid: _capture_snapshot(*machines[cid][:2], cid, machines[cid][2])
                for cid in claim_ids
            }
            views_arg = [
                copy.deepcopy(machines[cid][1].view(machines[cid][2]))
                for cid in claim_ids
            ]
            before_views = canonical(views_arg)
            group_obs = observe_shared_exposure(
                pack['group_id'], views_arg, limit=pack['limit'])
            if before_views != canonical(views_arg):
                raise AssertionError('shared exposure mutated views')
            post_group = {
                cid: _capture_snapshot(*machines[cid][:2], cid, machines[cid][2])
                for cid in claim_ids
            }
            _same(pre_group, post_group, 'shared exposure mutated machine state')
            actual_results.append({'ok': group_obs})
        else:
            raise AssertionError('unexpected case_id: ' + case_id)

    return actual_results, traces


def verify_pack_semantics(pack: dict, reader=None) -> tuple[list[dict], dict]:
    """Full semantic verification independent of outer pack SHA-256."""
    validate_pack_structure(pack, reader=reader)
    actual_results, traces = replay_pack(pack)
    _scan_forbidden_completion(actual_results, 'actual_results')
    _scan_always_false(pack, 'pack')
    _scan_always_false(actual_results, 'actual_results')

    for case, actual in zip(pack['cases'], actual_results, strict=True):
        _same(case['expected_result'], actual, f"replay result mismatch: {case['case_id']}")

    expected_arith = pack['expected_arithmetic']
    exact_fields(expected_arith, set(CASE_IDS), 'expected_arithmetic')

    fresh_res = pack['cases'][0]['expected_result']['ok']
    stale_res = pack['cases'][1]['expected_result']['ok']
    group_res = pack['cases'][2]['expected_result']['ok']

    for case_id, res, expected_fresh in (
        ('fresh_matched_zero_variance', fresh_res, True),
        ('stale_matched_receipt_gap', stale_res, False),
    ):
        exact_fields(res, {'settlement_receipt', 'credit_receipt', 'variance', 'snapshot'},
                     case_id + ' ok')
        s_rec = res['settlement_receipt']
        c_rec = res['credit_receipt']
        var = res['variance']
        snap = res['snapshot']
        s_claim = snap['settlement']['view']['claim']
        c_claim = snap['credit']['claim']
        c_view = snap['credit']['views'][0]
        rec_var = observe_settlement_variance(
            s_rec['settlement']['claim'], c_claim, tolerance=pack['tolerance'])

        if s_rec['matched'] is not True or c_rec['matched'] is not True:
            raise AssertionError(f'{case_id}: both receipts must report matched=true')
        if s_rec['entry_count'] != 4 or c_rec['entry_count'] != 4:
            raise AssertionError(f'{case_id}: reconcile receipts must record 4 entries')

        digest_matches = s_rec['state_digest'] == snap['settlement']['state_digest']
        if digest_matches is not expected_fresh:
            raise AssertionError(f'{case_id}: receipt freshness mismatch')
        if expected_fresh:
            _same(s_rec['settlement'], snap['settlement']['view'],
                  'fresh receipt must match current settlement view')
            if var['variance'] != 0 or var['sign'] != 'ZERO' or var['within_tolerance'] is not True:
                raise AssertionError('fresh case must have zero variance within tolerance')
        else:
            if canonical(s_rec['settlement']) == canonical(snap['settlement']['view']):
                raise AssertionError('stale receipt must differ from post-refund settlement view')
            if var['variance'] != -100_000 or var['sign'] != 'NEGATIVE' or var['within_tolerance'] is not False:
                raise AssertionError('stale case must report -100000 NEGATIVE outside tolerance')

        if var['mapping'] != {
            'code': 'SETTLEMENT_VARIANCE_NOT_BOUND',
            'contract_status': 'NOT_BOUND',
            'repair': 'NONE',
        }:
            raise AssertionError(f'{case_id}: variance mapping drift')
        if (var['fail_closed'] is not True or var['mutates_state'] is not False
                or var['authorizes_exposure'] is not False
                or var['refund_component'] != 'NOT_BOUND'):
            raise AssertionError(f'{case_id}: variance boundary flags drift')

        observed_arith = {
            'claim_id': c_claim['claim_id'],
            'advance_id': c_view['advance_id'],
            'settlement_receipt_matched': s_rec['matched'],
            'credit_receipt_matched': c_rec['matched'],
            'settlement_receipt_entry_count': s_rec['entry_count'],
            'settlement_current_entry_count': len(snap['settlement']['journal']),
            'settlement_digest_matches_receipt': digest_matches,
            'credit_entry_count': len(snap['credit']['journal']),
            'credit_open_face': c_claim['open_face'],
            'credit_reserved_open': c_claim['reserved_open'],
            'credit_residual_unreserved': c_claim['residual_unreserved'],
            'outstanding_exposure': c_view['outstanding_exposure'],
            'settlement_outstanding': var['observable']['settlement_outstanding'],
            'refund_face': s_claim['refund_face'],
            'fixture_reclassified': s_claim['fixture_reclassified'],
            'refund_bearer_policy': s_claim['refund_bearer_policy'],
            'variance': var['variance'],
            'sign': var['sign'],
            'within_tolerance': var['within_tolerance'],
            'receipt_view_variance': rec_var['variance'],
        }
        _same(expected_arith[case_id], observed_arith, f'arithmetic drift: {case_id}')

    if group_res['mapping'] != {
        'code': 'SHARED_EXPOSURE_NOT_BOUND',
        'contract_status': 'NOT_BOUND',
        'repair': 'NONE',
    }:
        raise AssertionError('shared_exposure mapping drift')
    if (group_res['fail_closed'] is not True or group_res['mutates_state'] is not False
            or group_res['authorizes_exposure'] is not False
            or group_res['legal_debtor_bound'] is not False
            or group_res['refund_component'] != 'NOT_BOUND'):
        raise AssertionError('shared_exposure boundary flags drift')
    _same(['claim-fresh', 'claim-stale'], [c['claim_id'] for c in group_res['claims']],
          'group claims must count both claims once')
    if group_res['claim_count'] != 2 or group_res['advance_count'] != 2:
        raise AssertionError('group counts must be 2 claims and 2 advances')
    if group_res['within_limit'] is not (
            group_res['observable']['group_outstanding_exposure'] <= group_res['limit']):
        raise AssertionError('group within_limit formula mismatch')

    matched_only_sum = sum(
        r['variance']['variance']
        for r in (fresh_res, stale_res)
        if r['settlement_receipt']['matched']
        and r['settlement_receipt']['state_digest'] == r['snapshot']['settlement']['state_digest']
    )
    full_group_variance_sum = fresh_res['variance']['variance'] + stale_res['variance']['variance']
    group_arith = {
        'group_id': group_res['group_id'],
        'limit': group_res['limit'],
        'within_limit': group_res['within_limit'],
        'claim_count': group_res['claim_count'],
        'advance_count': group_res['advance_count'],
        **group_res['observable'],
        'matched_only_diagnostic_variance_sum': matched_only_sum,
        'full_group_current_variance_sum': full_group_variance_sum,
    }
    _same(expected_arith['group_counts_both_claims_once'], group_arith,
          'group arithmetic drift')
    return actual_results, traces


class CapitalSharedExposureReconcileCompletenessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pack, cls.raw = _read_pack()
        cls.actual, cls.traces = verify_pack_semantics(cls.pack)

    def test_artifact_and_source_pins(self):
        self.assertEqual(_sha256(self.raw), PACK_SHA256)
        self.assertEqual(_git_blob(self.raw), PACK_GIT_BLOB)
        self.assertEqual(canonical(self.pack), self.raw)

        # Verify reused R3 setup recipe structure and reconcile-freshness synthetic literals.
        op_replay = decode_json(
            (ROOT / SOURCE_PINS[0][0]).read_text(encoding='utf-8'))
        r3 = next(s for s in op_replay['scenarios']
                  if s['scenario_id'] == 'R3_reconcile_restore_replay')
        r3_ops = [(s['target'], s['operation']) for s in r3['setup_steps']]
        for claim in self.pack['claims']:
            self.assertEqual(
                [(s['target'], s['operation']) for s in claim['setup_steps']],
                r3_ops,
            )

        freshness = decode_json(
            (ROOT / SOURCE_PINS[1][0]).read_text(encoding='utf-8'))['scenarios'][0]
        self.assertEqual(self.pack['limit'], freshness['limit'])
        self.assertEqual(self.pack['tolerance'], freshness['tolerance'])
        freshness_init = freshness['setup_steps'][0]['arguments']
        freshness_offer = freshness['setup_steps'][4]['arguments']
        freshness_refund = freshness['steps'][2]['arguments']
        self.assertEqual(self.pack['policy'], freshness_init['policy'])
        self.assertEqual(self.pack['debtor_role'], freshness_init['debtor_role'])
        self.assertEqual(self.pack['beneficiary_role'], freshness_offer['beneficiary_role'])
        self.assertEqual(self.pack['claims'][0]['gross'], freshness_init['gross'])
        self.assertEqual(self.pack['claims'][0]['amount'], freshness_offer['amount'])
        self.assertEqual(
            self.pack['cases'][1]['steps'][2]['arguments']['amount'],
            freshness_refund['amount'],
        )

        with self.assertRaises(FixtureError):
            decode_json('{"dup":1,"dup":2}')

    def test_complete_replay(self):
        actual, _ = verify_pack_semantics(self.pack)
        _same(self.actual, actual)

        # Group observation over two claims in one shared CreditMachine agrees byte-for-byte.
        s_shared = SettlementMachine()
        c_shared = CreditMachine(settlement_source=s_shared)
        for claim in self.pack['claims']:
            cid = claim['claim_id']
            aid = claim['advance_id']
            for step in claim['setup_steps']:
                machine = s_shared if step['target'] == 'settlement' else c_shared
                getattr(machine, step['operation'])(**step['arguments'])
        shared_group = observe_shared_exposure(
            self.pack['group_id'],
            [c_shared.view('adv-fresh'), c_shared.view('adv-stale')],
            limit=self.pack['limit'],
        )
        _same(self.pack['cases'][2]['expected_result']['ok'], shared_group,
              'shared-machine group observation parity mismatch')

    def test_state_and_journals_unchanged(self):
        initial = self.traces['initial']
        traces = self.traces['step_traces']

        # Fresh claim: neither settlement nor credit changes across reconcile or variance.
        for row in traces['fresh_matched_zero_variance']:
            _same(initial['claim-fresh'], row['before'])
            _same(initial['claim-fresh'], row['after'])
        _same(initial['claim-fresh'],
              self.pack['cases'][0]['expected_result']['ok']['snapshot'])

        # Stale claim: credit state/journal/digest and frozen triple never change;
        # settlement journal grows only by the one bind_refund entry.
        stale_rows = traces['stale_matched_receipt_gap']
        self.assertEqual(len(stale_rows), 3)
        for row in stale_rows:
            _same(initial['claim-stale']['credit'], row['before']['credit'])
            _same(initial['claim-stale']['credit'], row['after']['credit'])
            for field, expected_val in (
                ('open_face', 100_000),
                ('reserved_open', 15_000),
                ('residual_unreserved', 85_000),
                ('snapshot_frozen', True),
            ):
                self.assertEqual(row['after']['credit']['claim'][field], expected_val)

        # Steps 0 and 1 (reconcile) leave settlement unchanged.
        for row in stale_rows[:2]:
            _same(initial['claim-stale']['settlement'], row['after']['settlement'])

        # Step 2 (bind_refund) appends exactly one bind_refund entry to settlement journal.
        refund_row = stale_rows[2]
        before_j = refund_row['before']['settlement']['journal']
        after_j = refund_row['after']['settlement']['journal']
        self.assertEqual(len(before_j), 4)
        self.assertEqual(len(after_j), 5)
        _same(before_j, after_j[:-1])
        self.assertEqual(after_j[-1]['op'], 'bind_refund')
        self.assertEqual(after_j[-1]['settlement_id'], 'claim-stale')
        self.assertEqual(after_j[-1]['body']['amount'], REFUND_AMOUNT)

        # Replaying the original stale reconcile key after bind_refund still returns
        # the historical matched=true receipt with duplicate=true and mutates nothing.
        s_stale, c_stale, _ = self.traces['machines']['claim-stale']
        before_replay = _capture_snapshot(s_stale, c_stale, 'claim-stale', 'adv-stale')
        stale_orig_receipt = self.pack['cases'][1]['expected_result']['ok']['settlement_receipt']
        replayed = s_stale.reconcile(
            settlement_id='claim-stale', idempotency_key='stale-settlement-reconcile')
        _same(dict(stale_orig_receipt, duplicate=True, applied=None), replayed)
        self.assertIs(replayed['matched'], True)
        self.assertEqual(replayed['entry_count'], 4)
        after_replay = _capture_snapshot(s_stale, c_stale, 'claim-stale', 'adv-stale')
        _same(before_replay, after_replay)

        # Canonical state digests match SHA-256 of canonical_state strings.
        for idx in (0, 1):
            snap = self.pack['cases'][idx]['expected_result']['ok']['snapshot']
            for machine_name in ('settlement', 'credit'):
                self.assertEqual(
                    _sha256(snap[machine_name]['canonical_state'].encode('utf-8')),
                    snap[machine_name]['state_digest'],
                )

    def test_group_and_matched_only_are_distinguishable(self):
        fresh = self.pack['cases'][0]['expected_result']['ok']
        stale = self.pack['cases'][1]['expected_result']['ok']
        group = self.pack['cases'][2]['expected_result']['ok']

        # Both claims carry matched=true receipts at entry_count=4.
        self.assertIs(fresh['settlement_receipt']['matched'], True)
        self.assertIs(stale['settlement_receipt']['matched'], True)
        self.assertIs(fresh['credit_receipt']['matched'], True)
        self.assertIs(stale['credit_receipt']['matched'], True)
        self.assertEqual(fresh['settlement_receipt']['entry_count'], 4)
        self.assertEqual(stale['settlement_receipt']['entry_count'], 4)

        # Matched-only sum (0) and stale current variance (-100,000) diverge sharply.
        self.assertEqual(fresh['variance']['variance'], 0)
        self.assertEqual(fresh['variance']['sign'], 'ZERO')
        self.assertIs(fresh['variance']['within_tolerance'], True)
        self.assertEqual(stale['variance']['variance'], -100_000)
        self.assertEqual(stale['variance']['sign'], 'NEGATIVE')
        self.assertIs(stale['variance']['within_tolerance'], False)

        # Even if a caller naively sums only claims with matched receipts using receipt
        # views (0 + 0 = 0), or only fresh matched rows (0), that diagnostic view differs
        # canonically from the full-group observation and from current variance.
        matched_only_view = {
            'matched_only_variance_sum': 0,
            'fresh_claim_count': 1,
            'fresh_outstanding_exposure': 15_000,
        }
        full_group_view = {
            'claim_count': group['claim_count'],
            'advance_count': group['advance_count'],
            'group_open_face': group['observable']['group_open_face'],
            'group_reserved_open': group['observable']['group_reserved_open'],
            'group_outstanding_exposure': group['observable']['group_outstanding_exposure'],
            'full_group_current_variance_sum': (
                fresh['variance']['variance'] + stale['variance']['variance']
            ),
        }
        self.assertNotEqual(canonical(matched_only_view), canonical(full_group_view))
        self.assertNotEqual(
            canonical(stale['settlement_receipt']['settlement']),
            canonical(stale['snapshot']['settlement']['view']),
        )
        self.assertNotEqual(
            canonical(fresh['variance']),
            canonical(stale['variance']),
        )

        # No RECONCILED_COMPLETE, closed total or authority claim anywhere.
        _scan_forbidden_completion(self.pack)
        _scan_forbidden_completion(self.actual)
        _scan_always_false(self.pack)
        _scan_always_false(self.actual)

    def test_detached_matched_substitution_is_rejected(self):
        # 1. Replace stale case's expected_result directly with fresh case's matched/zero result.
        detached = copy.deepcopy(self.pack)
        detached['cases'][1]['expected_result'] = copy.deepcopy(
            detached['cases'][0]['expected_result'])
        with self.assertRaises(AssertionError):
            verify_pack_semantics(detached)

        # 2. Replace stale case's variance/receipt/snapshot with fresh-like zero-variance data
        #    while rewriting claim_id/trade_id to claim-stale/trade-claim-stale.
        detached = copy.deepcopy(self.pack)
        stale_ok = detached['cases'][1]['expected_result']['ok']
        fresh_ok = copy.deepcopy(detached['cases'][0]['expected_result']['ok'])
        fresh_ok['variance']['claim_id'] = 'claim-stale'
        fresh_ok['variance']['trade_id'] = 'trade-claim-stale'
        stale_ok['variance'] = fresh_ok['variance']
        with self.assertRaises(AssertionError):
            verify_pack_semantics(detached)

        # 3. Replace stale case's post-refund settlement view with its pre-refund receipt view.
        detached = copy.deepcopy(self.pack)
        stale_ok = detached['cases'][1]['expected_result']['ok']
        stale_ok['snapshot']['settlement']['view'] = copy.deepcopy(
            stale_ok['settlement_receipt']['settlement'])
        stale_ok['snapshot']['settlement']['state_digest'] = (
            stale_ok['settlement_receipt']['state_digest'])
        with self.assertRaises(AssertionError):
            verify_pack_semantics(detached)

        # 3b. Substitute a fresh matched history on claim-stale by dropping bind_refund
        #     and matching expected_result to that fresh zero-variance replay.
        detached = copy.deepcopy(self.pack)
        detached['cases'][1]['steps'] = detached['cases'][1]['steps'][:2]
        replayed_fresh_stale, _ = replay_pack(detached)
        detached['cases'][1]['expected_result'] = replayed_fresh_stale[1]
        with self.assertRaises(AssertionError):
            verify_pack_semantics(detached)

        # 4. Omit claim-stale from the shared-exposure group report.
        detached = copy.deepcopy(self.pack)
        group_ok = detached['cases'][2]['expected_result']['ok']
        group_ok['claims'] = group_ok['claims'][:1]
        group_ok['claim_count'] = 1
        group_ok['advance_count'] = 1
        group_ok['observable']['group_open_face'] = 100_000
        group_ok['observable']['group_reserved_open'] = 15_000
        group_ok['observable']['group_outstanding_exposure'] = 15_000
        group_ok['observable']['group_drawn_exposure'] = 15_000
        group_ok['observable']['group_residual_unreserved'] = 85_000
        with self.assertRaises(AssertionError):
            verify_pack_semantics(detached)

        # 5. Flip authority/repair or inject a RECONCILED_COMPLETE claim.
        mutations = (
            lambda d: d['cases'][2]['expected_result']['ok'].__setitem__('authorizes_exposure', True),
            lambda d: d['cases'][1]['expected_result']['ok']['variance']['mapping'].__setitem__('repair', 'AUTOMATIC'),
            lambda d: d['cases'][2]['expected_result']['ok'].__setitem__('reconciliation_complete', True),
            lambda d: d['non_claims'].append('RECONCILED_COMPLETE'),
            lambda d: d['source_pins'][0].__setitem__('sha256', '0' * 64),
        )
        for idx, mutate in enumerate(mutations):
            with self.subTest(mutation=idx):
                detached = copy.deepcopy(self.pack)
                mutate(detached)
                with self.assertRaises(AssertionError):
                    verify_pack_semantics(detached)


if __name__ == '__main__':
    unittest.main()
