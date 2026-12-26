"""Compare cash observation orders after the same accepted synthetic F refund."""

import copy
import hashlib
import unittest

from settlement_credit_boundary_vectors import canonical
from test_capital_operation_replay_vectors import load, same
from test_capital_refund_effect_checkpoints import (
    FIXTURES,
    PACK as PREDECESSOR,
    ROOT,
    SOURCE_PINS as PREDECESSOR_SOURCE_PINS,
    _checkpoints,
    _effect_amounts,
    _inputs,
    _refund_amounts,
    _replay,
)


PACK = ROOT / FIXTURES / 'capital_refund_funds_first_vectors_v1.json'
SOURCE_PINS = [
    *PREDECESSOR_SOURCE_PINS,
    {'path': PREDECESSOR.relative_to(ROOT).as_posix(),
     'sha256': '35a8fc1433ee69ecef2e37aee8798772adc8f794600b492c99b362eece8c6ca2'},
]
CASES = (
    ('status_first', ['accept', 'STATUS', 'FUNDS']),
    ('funds_first', ['accept', 'FUNDS', 'STATUS']),
)


def _replay_pack():
    for pin in SOURCE_PINS:
        if hashlib.sha256((ROOT / pin['path']).read_bytes()).hexdigest() != pin['sha256']:
            raise AssertionError(f"source pin mismatch: {pin['path']}")
    predecessor = load(PREDECESSOR)
    inputs = _inputs()
    same(predecessor['inputs'], inputs)
    same('synthetic-return-movement-f', inputs['observations']['FUNDS']['movement_id'])
    cases = [_replay(inputs, *case) for case in CASES]
    baseline = predecessor['cases'][0]
    same('acceptance_first', baseline['case_id'])
    same(_checkpoints(baseline), _checkpoints(cases[0]))
    return {
        'fixture_version': 'capital-refund-funds-first/1',
        'fixture_kind': 'SYNTHETIC_CAPITAL_REFUND_FUNDS_FIRST',
        'synthetic_only': True, 'source_pins': SOURCE_PINS, 'inputs': inputs, 'cases': cases,
    }


class CapitalRefundFundsFirstTests(unittest.TestCase):
    def test_refund_funds_first(self):
        pack = _replay_pack()
        for case in pack['cases']:
            with self.subTest(case=case['case_id']):
                self._assert_checkpoint_semantics(case)
        status, funds = map(_checkpoints, pack['cases'])
        same(status[:3], funds[:3])
        same(status[-1]['effect'], funds[-1]['effect'])
        self.assertEqual(PACK.read_bytes(), canonical(pack))

    def _assert_checkpoint_semantics(self, case):
        order = dict(CASES)[case['case_id']]
        same(order, case['observation_order'])
        history = _checkpoints(case)
        same(['drawn', 'refund_intent', *order], [row['step_id'] for row in history])
        drawn, intent, accepted, first, done = history
        same(None, drawn['effect'])
        same(intent['effect'], accepted['effect'])
        same('observe_mock_cancel_acceptance', accepted['receipt']['applied'])
        same(accepted['settlement'], accepted['receipt']['settlement'])
        for row in (first, done):
            same(accepted['settlement'], row['settlement'])

        # Mock acceptance changes the obligation independently of cash evidence.
        balances = [(0, 0, 0, 0), (10000, 0, 10000, 0)] + [(10000, 10000, 0, 10000)] * 3
        for row, expected in zip(history, balances, strict=True):
            self.assertEqual(_refund_amounts(row), expected, f"refund amounts at {row['step_id']}")
            self._assert_frozen_claim(drawn, row)

        pending = ('OUTCOME_UNKNOWN', 0, 0, 0)
        intermediate = {
            'STATUS': ('OUTCOME_UNKNOWN', 10000, 0, 0),
            'FUNDS': ('OUTCOME_UNKNOWN', 0, 10000, 0),
        }
        effects = [pending, pending, intermediate[order[1]], ('DONE', 10000, 10000, 10000)]
        dispatch = intent['receipt']['reversal']['dispatch']
        for row, expected in zip(history[1:], effects, strict=True):
            effect = row['effect']
            self.assertEqual((effect['state'], *_effect_amounts(row)), expected,
                             f"cash effect amounts at {row['step_id']}")
            same(['effect-refund-f', 'CASH_REFUND_FIXTURE', 'KRW', 10000,
                  dispatch['requestHash'], dispatch['idempotencyKey']],
                 [effect['request']['effectId'], effect['routeProfile'], effect['currency'],
                  effect['amount'], effect['requestHash'], effect['idempotencyKey']])
            confirmed, observed = expected[1] == 10000, expected[2] == 10000
            same([confirmed, observed], [effect['confirmed'], effect['fundsObserved']])
            if row['step_id'] in ('STATUS', 'FUNDS'):
                same('synthetic-provider-refund-f', effect['providerOperationId'])
                same({'state': expected[0], 'confirmed': confirmed, 'fundsObserved': observed,
                      'review': False}, row['receipt'])

    def _assert_frozen_claim(self, drawn, row):
        credit, pool = row['credit'], row['shared_exposure']
        # Includes the full journal, frozen faces and state digest.
        same(drawn['credit'], credit)
        same(drawn['shared_exposure'], pool)
        settlement = row['settlement']
        claim = settlement['claim']
        same(10000, claim['confirmed_cash'])
        for view in (settlement, claim):
            same([False, False, False], [view['external_return_closed'], view['bank_debit_observed'],
                                         view['funds_executed']])
        same(['offer', 'approve', 'bind_settlement', 'draw'] * 2,
             [entry['op'] for entry in credit['journal']])
        for view in [credit['claim'], *credit['views']]:
            same([claim['claim_id'], claim['trade_id'], True, 10000, 10000, 0, False, False, False],
                 [view[key] for key in ('claim_id', 'trade_id', 'snapshot_frozen', 'open_face',
                                        'reserved_open', 'residual_unreserved', 'repayment_observed',
                                        'bank_debit_observed', 'funds_executed')])
        for view, advance, amount in zip(credit['views'], ('advance-f-1', 'advance-f-2'),
                                         (6000, 4000), strict=True):
            same([advance, settlement['settlement_id'], 'DRAWN', amount, amount, 0, []],
                 [view[key] for key in ('advance_id', 'settlement_id', 'phase', 'drawn_exposure',
                                        'outstanding_exposure', 'repaid_exposure', 'repayments')])
        same(['synthetic-pool-f', 1, 2, 10000, 'NOT_BOUND', False],
             [pool[key] for key in ('group_id', 'claim_count', 'advance_count', 'limit',
                                    'refund_component', 'authorizes_exposure')])
        same(['NOT_BOUND', 'NONE'], [pool['mapping']['contract_status'], pool['mapping']['repair']])
        same({'group_drawn_exposure': 10000, 'group_outstanding_exposure': 10000,
              'group_repaid_exposure': 0, 'group_open_face': 10000,
              'group_reserved_open': 10000, 'group_residual_unreserved': 0}, pool['observable'])

    def test_status_first_payload_rejected_as_funds_first(self):
        status, funds = copy.deepcopy(load(PACK)['cases'])
        history = _checkpoints(funds)
        history[3] = {**_checkpoints(status)[3], 'step_id': 'FUNDS'}
        with self.assertRaisesRegex(AssertionError, 'cash effect amounts at FUNDS'):
            self._assert_checkpoint_semantics(funds)


if __name__ == '__main__':
    unittest.main()
