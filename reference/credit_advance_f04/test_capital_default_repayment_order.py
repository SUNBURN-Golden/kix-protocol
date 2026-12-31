"""Source-informed F04 order comparison. Expected artifacts are read only."""
import copy
import unittest
from pathlib import Path

import test_capital_terminal_capacity_vectors as terminal
from test_capital_operation_replay_vectors import PROVENANCE, load, same, sha

HERE = Path(__file__).resolve().parent
FIXTURE = HERE / 'fixtures/capital_default_repayment_order_v1.json'
VECTORS = HERE / 'fixtures/capital_default_repayment_order_vectors_v1.json'
VERSION = 'capital-default-repayment-order/1'
IDS = ('D1_repayment_before_default', 'D2_default_before_repayment')
TAIL = ('draw-c-blocked', 'late-repay-replay', 'late-default-replay',
        'reconcile', 'reconcile-replay')


def validate_fixture(fixture):
    same(terminal.FIXTURE_SHA256, sha(terminal.FIXTURE.read_bytes()))
    same(terminal.VECTORS_SHA256, sha(terminal.VECTORS.read_bytes()))
    source = load(terminal.FIXTURE)
    terminal.validate_fixture(source)
    t2 = source['scenarios'][1]
    steps = {row['step_id']: row for row in t2['steps']}
    same(dict(fixture_version=VERSION, synthetic_only=True, provenance=PROVENANCE,
              fixture_kind='SYNTHETIC_DEFAULT_REPAYMENT_ORDER_VECTORS',
              scenarios=fixture['scenarios']), fixture)
    same(list(IDS), [s['scenario_id'] for s in fixture['scenarios']])
    for branch, scenario in enumerate(fixture['scenarios']):
        first = ('repay-part', 'default-a') if branch == 0 else ('default-a', 'repay-part')
        order = first + TAIL
        arithmetic = scenario['expected_arithmetic']
        same(dict(t2, scenario_id=IDS[branch], steps=[steps[key] for key in order],
                  expected_arithmetic=arithmetic), scenario)
        same(['initial', *order], [row['step_id'] for row in arithmetic])


def verify_pair(inputs, outputs):
    same(list(IDS), [s['scenario_id'] for s in outputs])
    for scenario, result in zip(inputs, outputs, strict=True):
        same([s['step_id'] for s in scenario['steps']],
             [r['step_id'] for r in result['history']])
        terminal.verify_arithmetic(scenario, result)
    paid, unpaid = [s['history'][-1]['snapshot']['shared_exposure']['observable']
                    for s in outputs]
    same(20_000, unpaid['group_outstanding_exposure'] - paid['group_outstanding_exposure'])


class CapitalDefaultRepaymentOrderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixture = load(FIXTURE)
        validate_fixture(fixture)
        cls.inputs = fixture['scenarios']
        cls.actual = [terminal.replay(s) for s in cls.inputs]

    def test_complete_history_vectors(self):
        same('0a89d28edaf278831c78418aa21099e1eac2504a52a778b39db92cf12f0a8e45',
             sha(FIXTURE.read_bytes()))
        same('777a391f2639289ca6811b3d59aeb696df4e4cb9a9a085dc16dbbcd202c8d453',
             sha(VECTORS.read_bytes()))
        sources = terminal.SOURCE_PATHS + tuple(
            str(path.relative_to(terminal.ROOT)) for path in
            (terminal.FIXTURE, terminal.VECTORS, HERE / 'test_capital_terminal_capacity_vectors.py'))
        pins = [dict(path=p, sha256=sha(terminal.read_bootstrap_2_input(p))) for p in sources]
        same(dict(vector_version=VERSION, fixture_sha256=sha(FIXTURE.read_bytes()),
                  source_pins=pins, scenarios=self.actual), load(VECTORS))
        verify_pair(self.inputs, self.actual)

    def test_identical_initial_snapshots(self):
        left, right = self.actual
        t2 = load(terminal.VECTORS)['scenarios'][1]
        for key in ('setup_results', 'initial_snapshot'):
            same(t2[key], left[key])
            same(left[key], right[key])

    def test_default_repayment_order(self):
        for i, scenario in enumerate(self.actual):
            rows = scenario['history']
            default = rows[1-i]
            repay = rows[i]
            same('default', default['result']['ok']['applied'])
            before = scenario['initial_snapshot'] if i else repay['snapshot']
            same(before['shared_exposure'], default['snapshot']['shared_exposure'])
            if i:
                same({'error': {'type': 'CreditError', 'code': 'TERMINAL_IMMUTABLE'}},
                     repay['result'])
                same(default['snapshot'], repay['snapshot'])
            else:
                same('repay', repay['result']['ok']['applied'])
                same('DRAWN', repay['snapshot']['credit']['views'][0]['phase'])
            view = rows[-1]['snapshot']['credit']['views'][0]
            same(['DEFAULTED', 'NOTED', 70_000, 0 if i else 20_000, 70_000 if i else 50_000],
                 [view[k] for k in ('phase', 'note_status', 'drawn_exposure',
                                    'repaid_exposure', 'outstanding_exposure')])

    def test_shared_exposure_and_capacity(self):
        for scenario, total in zip(self.actual, (80_000, 100_000)):
            rows = scenario['history']
            same('ADVANCE_EXCEEDS_OPEN_FACE', rows[2]['result']['error']['code'])
            group = rows[-1]['snapshot']['shared_exposure']
            same(['fixture-terminal-pool-2', 80_000, total <= 80_000, 2, 1],
                 [group[k] for k in ('group_id', 'limit', 'within_limit',
                                     'advance_count', 'claim_count')])
            claim, = group['claims']
            same(['claim-1', ['adv-1', 'adv-2']], [claim['claim_id'], claim['advance_ids']])
            same(total, group['observable']['group_outstanding_exposure'])
            for row in rows[2:]:
                same(rows[1]['snapshot'], row['snapshot'])

    def test_frozen_claim_and_settlement(self):
        for scenario in self.actual:
            initial = scenario['initial_snapshot']
            same('COMMITTED', initial['settlement']['view']['phase'])
            for current in terminal.checkpoints(scenario):
                same(initial['settlement'], current['settlement'])
                same(initial['credit']['claim'], current['credit']['claim'])
                for view in [current['credit']['claim'], *current['credit']['views']]:
                    same([True, 100_000, 97_000, 0, 100_000, 0],
                         [view[k] for k in ('snapshot_frozen', 'open_face',
                                            'confirmed_cash_on_face', 'recovery_due_on_face',
                                            'reserved_open', 'residual_unreserved')])

    def test_reconciliation_is_observational(self):
        for scenario, count in zip(self.actual, (13, 12)):
            row = scenario['history'][-2]
            receipt = row['result']['ok']
            current = row['snapshot']
            credit = current['credit']
            same([True, None, count, credit['state_digest'], credit['views'][0]],
                 [receipt[k] for k in ('matched', 'effect', 'entry_count', 'state_digest', 'credit')])
            for item in [receipt, credit['claim'], *credit['views']]:
                for flag in ('funds_executed', 'repayment_observed', 'bank_debit_observed'):
                    self.assertIs(item[flag], False)
            group = current['shared_exposure']
            same(dict(code='SHARED_EXPOSURE_NOT_BOUND', contract_status='NOT_BOUND',
                      repair='NONE'), group['mapping'])
            same([True, False, False], [group[k] for k in
                                       ('fail_closed', 'mutates_state', 'authorizes_exposure')])

    def test_first_results_and_restore(self):
        for scenario, count in zip(self.actual, (13, 12)):
            rows = {r['step_id']: r['result'] for r in scenario['history']}
            for key, replay in (("repay-part", "late-repay-replay"),
                                ("default-a", "late-default-replay"),
                                ("reconcile", "reconcile-replay")):
                first = rows[key]
                if 'error' in first:
                    same(first, rows[replay])
                else:
                    self.assertIs(first['ok']['duplicate'], False)
                    same(dict(first['ok'], duplicate=True, applied=None), rows[replay]['ok'])
            final = scenario['history'][-1]['snapshot']
            journal = final['credit']['journal']
            same(count, len(journal))
            same(['repay', 'default'] if count == 13 else ['default'],
                 [entry['op'] for entry in journal[11:]])
            checks = scenario['restore_checks']
            same(final, checks['before'])
            same(final, checks['after'])
            same('SETTLEMENT_SOURCE_REQUIRED', checks['without_source']['error']['code'])

    def test_swapped_branch_rejected(self):
        detached = copy.deepcopy(load(VECTORS)['scenarios'])
        left, right = [s['history'][-1] for s in detached]
        left['snapshot'], right['snapshot'] = right['snapshot'], left['snapshot']
        with self.assertRaises(AssertionError):
            verify_pair(self.inputs, detached)
