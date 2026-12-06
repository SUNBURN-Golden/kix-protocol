"""Replay missing synthetic refund evidence against the same frozen F04 draw."""

from copy import deepcopy
import hashlib
from pathlib import Path
import unittest

from test_capital_discounted_line_refund import PACK as DISCOUNTED_PACK
from test_capital_discounted_line_refund import ROOT, SOURCE_PINS, _drawn_session
from test_capital_operation_replay_vectors import canonical, load, same
from test_capital_overlapping_line_refunds import CHECKPOINT_PIN


PACK = Path(__file__).with_name('fixtures') / 'capital_refund_evidence_gate_vectors_v1.json'
DRAWN_REF = CHECKPOINT_PIN['path'] + '#/cases/3/expected_result/ok'
REQUIRED_EVIDENCE = (
    'CONFIRMED_ORIGINAL_PAYMENTS',
    'CURRENT_LINE_RIGHT_STATE',
    'REFUND_POLICY_AUTHORITY',
    'UNRESOLVED_REFUND_RESERVATIONS',
    'CURRENT_PROVIDER_REFUNDABLE_CAPACITY',
)


def _snapshot(group, credit, advance_id, claim_id):
    from test_economics_credit_consumer_vectors import _credit_snapshot

    return deepcopy({
        'settlement': group['settlement'],
        'refundedLines': group['refundedLines'],
        'refundReserved': group['refundReserved'],
        'credit': _credit_snapshot(credit, [advance_id], claim_id),
    })


def _replay_case(case_id, omitted, checkpoints):
    # Economics adds sibling reference directories to sys.path.
    from reference.economics import EconomicsLocalError, quotes, support

    committed, drawn, bound = (case['expected_result']['ok'] for case in checkpoints[2:])
    settlement = committed['settlement']
    claim_id = settlement['claim']['claim_id']
    advance_id = drawn['receipt']['credit']['advance_id']

    with _drawn_session() as (session, assets, credit, (order_id, group_id), cases):
        same(checkpoints[3], cases[3])
        same(('order-bundle', 'group-1'), (order_id, group_id))
        group = session.view(order_id)['orders'][order_id]['groups'][group_id]
        before = _snapshot(group, credit, advance_id, claim_id)
        same({'settlement': settlement, 'refundedLines': [], 'refundReserved': {},
              'credit': drawn['credit']}, before)

        line_ids = ['line-a']
        proposal = quotes.propose_line_refund(
            assets, group['quote'], group['plan'], line_ids, group['plan']['planHash'])
        same(bound['proposal'], proposal)
        authorization = support.authorization(proposal)
        if omitted is not None:
            del authorization[omitted]
        arguments = {
            'order_id': order_id, 'group_id': group_id, 'line_ids': line_ids,
            'refund_id': 'refund-line-a', 'authorization': authorization,
            'refund_policy_ref': 'refund-1', 'reason': 'synthetic discounted line refund',
            'idempotency_key': 'refund-line-a',
        }
        try:
            receipt = session.refund_lines(**arguments)
        except EconomicsLocalError as error:
            result = {'error': {'type': type(error).__name__, 'code': str(error)}}
        else:
            result = {'ok': receipt}
        group = session.view(order_id)['orders'][order_id]['groups'][group_id]
        after = _snapshot(group, credit, advance_id, claim_id)
    return {
        'case_id': case_id, 'checkpoint_ref': DRAWN_REF, 'proposal': proposal,
        'request': {'operation': 'refund_lines', 'arguments': arguments},
        'expected_result': result, 'before': before, 'after': after,
    }


def _replay():
    pins = [*SOURCE_PINS, CHECKPOINT_PIN]
    for pin in pins:
        same(pin['sha256'], hashlib.sha256((ROOT / pin['path']).read_bytes()).hexdigest())
    predecessor = load(DISCOUNTED_PACK)
    checkpoints = predecessor['cases']
    same(['committed', 'drawn', 'refund_bound'], [case['case_id'] for case in checkpoints[2:]])
    proposal = checkpoints[4]['expected_result']['ok']['proposal']
    same(REQUIRED_EVIDENCE, proposal['requiredEvidence'])
    cases = [_replay_case('omit_' + key, key, checkpoints) for key in REQUIRED_EVIDENCE]
    cases.append(_replay_case('complete', None, checkpoints))
    return {
        'fixture_version': 'capital-refund-evidence-gate/1',
        'fixture_kind': 'SYNTHETIC_REFUND_EVIDENCE_GATE',
        'synthetic_only': True,
        'provenance': predecessor['provenance'],
        'source_pins': pins,
        'cases': cases,
    }


class CapitalRefundEvidenceGateTests(unittest.TestCase):
    def test_refund_evidence_gate(self):
        actual = _replay()
        *refusals, complete = actual['cases']
        predecessor = load(DISCOUNTED_PACK)['cases']
        drawn = predecessor[3]['expected_result']['ok']
        bound = predecessor[4]['expected_result']['ok']
        proposal = complete['proposal']
        same(['line-a'], proposal['lineIds'])
        same(['4375', 'KRW', False], [proposal['customerRefund']['atoms'],
                                      proposal['customerRefund']['asset']['reference'],
                                      proposal['executionAuthorized']])
        complete_request = complete['request']
        complete_arguments = complete_request['arguments']
        full_authorization = {key: 'evidence-' + key for key in REQUIRED_EVIDENCE}
        same(full_authorization, complete_arguments['authorization'])

        for case, omitted in zip(refusals, REQUIRED_EVIDENCE, strict=True):
            with self.subTest(case=case['case_id']):
                authorization = dict(full_authorization)
                del authorization[omitted]
                same(dict(complete_request, arguments=dict(complete_arguments, authorization=authorization)),
                     case['request'])
                same({'error': {'type': 'EconomicsLocalError', 'code': 'REFUND_EVIDENCE_FIELDS'}},
                     case['expected_result'])
                self.assertEqual(canonical(case['before']), canonical(case['after']),
                                 'refused refund must preserve settlement, lines, reservations and credit')

        same(0, complete['before']['settlement']['claim']['refund_face'])
        same({'ok': bound['receipt']}, complete['expected_result'])
        same({key: bound[key] for key in complete['after']}, complete['after'])
        receipt = complete['expected_result']['ok']
        same(['PARTIAL', 'REQUESTER'], [receipt['kind'], receipt['bearer']])
        claim = complete['after']['settlement']['claim']
        same(['REQUESTER', 4375, 4375, 0], [claim[key] for key in (
            'refund_bearer_policy', 'refund_face', 'refund_outstanding', 'refund_accepted')])
        same(['line-a'], complete['after']['refundedLines'])
        same({'leg-1': 2409, 'leg-2': 1966}, complete['after']['refundReserved'])

        for case in actual['cases']:
            for cut in ('before', 'after'):
                with self.subTest(case=case['case_id'], cut=cut):
                    snapshot = case[cut]['credit']
                    same(drawn['credit'], snapshot)
                    view, = snapshot['views']
                    for row in (view, snapshot['claim']):
                        same([True, 8900], [row['snapshot_frozen'], row['open_face']])
                    same([6000, 0], [view['outstanding_exposure'], view['repaid_exposure']])
        same(actual, load(PACK))


if __name__ == '__main__':
    unittest.main()
