"""Frozen-claim and shared-exposure invariants over the Capital companions.

Stdlib-only regression over the 59 indexed Capital companion families.  It
reads the published companion index and its referenced envelopes, never
writes a fixture, never calls a machine and never invents a policy value.
The committed map is compared to a fresh recomputation, so a silent drift
in a fixture, the index or the walker fails the suite.  JSON-encoded
``canonical_state`` strings are decoded and walked in place, and the
refusal pack's published argument snapshots are folded into the same unit.

Negative controls mutate an in-memory deep copy of a published envelope and
require the walker to name the exact invariant.  A field a pack does not
carry must be reported as ``skipped_*``; it can never become a pass.
"""
from __future__ import annotations

import copy
import hashlib
import json
import re
import sys
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

import capital_frozen_claim_invariant_support as support
from capital_frozen_claim_invariant_support import (
    ALWAYS_FALSE_FLAGS,
    INDEX_GIT_BLOB,
    INDEX_PATH,
    INDEX_SHA256,
    INVARIANTS,
    MAP_PATH,
    ROOT,
    STATUSES,
    FaceObservation,
    build_map,
    evaluate_frozen_face_constancy,
    evaluate_unit,
    family_cell,
    git_blob_sha,
    iter_nodes,
    load_documents,
    load_index,
    render_human_map,
    resolve,
    unit_refs,
)

MAP_MD = 'docs/status/CAPITAL_FROZEN_CLAIM_INVARIANTS_MAP_V1.md'
REQUIRED_FIELDS = (
    {'open_face', 'reserved_open', 'residual_unreserved', 'snapshot_frozen',
     'journal', 'shared_exposure_report', 'obligations', 'variance',
     'tolerance', 'within_tolerance', 'observable', *ALWAYS_FALSE_FLAGS}
)
EXPECTED_COUNTS = {
    'packs': 59,
    'units_total': 1196,
    'units_checked': 968,
    'units_skipped': 228,
    'findings': 0,
    'class_b': 0,
}
EXPECTED_INVARIANT_CHECKED = {
    'C1_open_face_decomposition': 738,
    'C2_reserved_note_sum': 287,
    'C3_snapshot_frozen': 579,
    'C4_frozen_face_not_revalued': 649,
    'C5_always_false_flags': 951,
    'C6_shared_exposure_distinct_claims': 312,
    'C7_settlement_obligation_arithmetic': 488,
    'C8_settlement_variance_relation': 74,
}
EXPECTED_NEGATIVE_INPUT_SKIPS = 28
EXPECTED_TARGET_FAMILY_CHECKED = {
    'capital_refusal': 23,
    'capital_payee_order_recovery': 2,
    'capital_offsetting_claim_gaps': 2,
    'capital_commerce_refund_checkpoints': 3,
    'capital_resale_distribution_checkpoints': 2,
}
EXPECTED_TARGET_FAMILY_INVARIANT = {
    'capital_refusal': 'C1_open_face_decomposition',
    'capital_payee_order_recovery': 'C7_settlement_obligation_arithmetic',
    'capital_offsetting_claim_gaps': 'C8_settlement_variance_relation',
    'capital_commerce_refund_checkpoints': 'C8_settlement_variance_relation',
    'capital_resale_distribution_checkpoints':
        'C8_settlement_variance_relation',
}

_INDEX = None
_DOCUMENTS = None
_REPORT = None
_MAP = None
_COMMITTED_MAP = None


def setUpModule():
    global _INDEX, _DOCUMENTS, _REPORT, _MAP, _COMMITTED_MAP
    _INDEX = load_index(ROOT)
    _DOCUMENTS = load_documents(_INDEX, ROOT)
    _REPORT = support.build_report(_INDEX, _DOCUMENTS)
    _MAP = build_map(_REPORT)
    _COMMITTED_MAP = json.loads(
        (ROOT / MAP_PATH).read_text(encoding='utf-8'))


def _pack(pack_id):
    for pack in _INDEX['packs']:
        if pack['id'] == pack_id:
            return pack
    raise AssertionError('unknown pack %s' % pack_id)


def _first_node(document, predicate):
    for pointer, node in iter_nodes(document):
        if predicate(node):
            return pointer, node
    raise AssertionError('no matching node')


def _invariant_status(result, invariant):
    return result['statuses'][invariant]


def _finding_invariants(result):
    return {finding.invariant for finding in result['findings']}


def _evaluate(pack, unit, document=None):
    """Evaluate a unit with any targeted supplementary argument documents."""
    if document is None:
        document = resolve(ROOT, unit.ref, _DOCUMENTS)
    supplementary = tuple(
        resolve(ROOT, ref, _DOCUMENTS) for ref in unit.supplementary_refs)
    return evaluate_unit(pack['id'], unit.ref, document, supplementary)


def _map_pack(pack_id):
    for pack in _COMMITTED_MAP['packs']:
        if pack['id'] == pack_id:
            return pack
    raise AssertionError('unknown map pack %s' % pack_id)


class MapCoverageTests(unittest.TestCase):
    def test_equal_member_capacity(self):
        pack = next(p for p in _COMMITTED_MAP['packs'] if p['id'] == 'capital_equal_member_substitution')
        self.assertEqual(pack['status_counts']['C6_shared_exposure_distinct_claims']['checked'], 3)

    def test_map_has_exactly_the_57_packs_in_index_order(self):
        """Check the original 57 plus every appended family against the full index."""
        ids = [pack['id'] for pack in _COMMITTED_MAP['packs']]
        self.assertEqual(ids, [pack['id'] for pack in _INDEX['packs']])
        self.assertEqual(len(ids), 59)
        self.assertEqual(len(set(ids)), 59)

    def test_recovery_index_order_and_identity(self):
        ids = [pack["id"] for pack in _COMMITTED_MAP["packs"]]
        self.assertEqual(ids, [
            'settlement_credit_boundary',
            'economics_credit_consumer',
            'capital_refusal',
            'capital_operation_replay',
            'capital_terminal_capacity',
            'capital_cross_claim_history',
            'capital_refund_composition',
            'capital_refund_identity',
            'capital_reconcile_freshness',
            'capital_predraw_terminal',
            'capital_later_statement',
            'capital_mixed_checkpoint_views',
            'capital_omitted_exposure_members',
            'capital_payee_order_recovery',
            'capital_offsetting_claim_gaps',
            'capital_commerce_refund_checkpoints',
            'capital_overlapping_exposure_groups',
            'capital_resale_distribution_checkpoints',
            'capital_group_sum_boundary',
            'capital_draw_refusal_after_restore',
            'capital_equal_gross_claim_binding',
            'capital_refund_versus_repayment',
            'capital_statement_component_identity',
            'capital_split_capture_claim',
            'capital_payout_exposure',
            'capital_asset_claim_isolation',
            'capital_refund_effect_checkpoints',
            'capital_discounted_line_refund',
            'capital_draw_restore_checkpoints',
            'capital_free_paid_claim_boundary',
            'capital_fully_held_statement',
            'capital_split_refund_movements',
            'capital_refund_movement_identity',
            'capital_payout_conflict_exposure',
            'capital_cross_payee_movement',
            'capital_overlapping_line_refunds',
            'capital_refund_by_asset_group',
            'capital_competing_draw_order',
            'capital_reobserved_commit_movement',
            'capital_distribution_receipt_replay',
            'capital_offer_distribution_cut',
            'capital_frozen_face_after_close',
            'capital_paid_group_claim_source',
            'capital_cross_group_capture_id',
            'capital_statement_movement_scope',
            'capital_sibling_draw_reads',
            'capital_payout_distribution_gate',
            'capital_refund_reserved_cash',
            'capital_refund_leg_order',
            'capital_refund_evidence_gate',
            'capital_refund_beneficiary_conflict',
            'capital_refund_movement_overage',
            'capital_refund_after_paid_payout',
            'capital_shared_exposure_reconcile_completeness',
            'capital_refund_after_resale_exposure',
            'capital_default_sibling_reads',
            'capital_default_repayment_order',
            'capital_equal_member_substitution',
            'capital_sibling_draw_identity',
        ])
        self.assertEqual(len(set(ids)), 59)

    def test_map_matches_recomputation(self):
        self.assertEqual(
            _COMMITTED_MAP, _MAP,
            'committed map differs from a fresh walk of index + fixtures')

    def test_map_header(self):
        self.assertEqual(
            _COMMITTED_MAP['record_schema_version'],
            'kix-capital-frozen-claim-invariants-map/2')
        self.assertEqual(
            _COMMITTED_MAP['record_kind'], 'NON_NORMATIVE_ASSERTION_MAP')
        self.assertIs(_COMMITTED_MAP['normative'], False)
        self.assertEqual(_COMMITTED_MAP['record_date'], '2026-12-08')
        self.assertEqual(
            _COMMITTED_MAP['task'],
            'plan-plan-capital-frozen-claim-invariants')

    def test_source_index_pins_recomputed(self):
        source = _COMMITTED_MAP['source_index']
        raw = (ROOT / INDEX_PATH).read_bytes()
        self.assertEqual(source['path'], INDEX_PATH)
        self.assertEqual(source['sha256'], hashlib.sha256(raw).hexdigest())
        self.assertEqual(source['sha256'], INDEX_SHA256)
        self.assertEqual(source['gitBlob'], git_blob_sha(raw))
        self.assertEqual(source['gitBlob'], INDEX_GIT_BLOB)

    def test_every_pack_names_its_fields(self):
        for pack in _COMMITTED_MAP['packs']:
            self.assertIsInstance(pack['fields'], list)
            self.assertEqual(pack['fields'], sorted(pack['fields']))
            self.assertLessEqual(set(pack['fields']), REQUIRED_FIELDS)
            self.assertEqual(
                pack['index_pack_ref'],
                INDEX_PATH + '#/packs/' + str(
                    [item['id'] for item in _INDEX['packs']].index(pack['id'])))

    def test_every_section_lists_all_eight_invariants(self):
        for pack in _COMMITTED_MAP['packs']:
            for section in pack['sections']:
                self.assertEqual(
                    set(section['assertions']), set(INVARIANTS))
                for status in section['assertions'].values():
                    self.assertIn(status, STATUSES)

    def test_pack_and_global_counts_reconcile(self):
        total = checked = skipped = 0
        for pack in _COMMITTED_MAP['packs']:
            counts = pack['counts']
            self.assertEqual(
                counts['checked'] + counts['skipped'], counts['units'])
            section_units = sum(
                section['counts']['units'] for section in pack['sections'])
            self.assertEqual(section_units, counts['units'])
            for invariant in INVARIANTS:
                self.assertEqual(
                    sum(pack['status_counts'][invariant].values()),
                    counts['units'])
            total += counts['units']
            checked += counts['checked']
            skipped += counts['skipped']
        self.assertEqual(total, _COMMITTED_MAP['counts']['units_total'])
        self.assertEqual(checked, _COMMITTED_MAP['counts']['units_checked'])
        self.assertEqual(skipped, _COMMITTED_MAP['counts']['units_skipped'])
        self.assertEqual(checked + skipped, total)

    def test_exact_envelope_counts(self):
        self.assertEqual(_COMMITTED_MAP['counts'], EXPECTED_COUNTS)

    def test_exact_invariant_checked_counts(self):
        for invariant, expected in EXPECTED_INVARIANT_CHECKED.items():
            self.assertEqual(
                _COMMITTED_MAP['status_counts'][invariant]['checked'],
                expected, invariant)
            self.assertEqual(
                sum(_COMMITTED_MAP['status_counts'][invariant].values()),
                EXPECTED_COUNTS['units_total'])

    def test_missing_field_is_never_a_pass(self):
        for pack in _COMMITTED_MAP['packs']:
            fields = set(pack['fields'])
            checks = (
                ('open_face', INVARIANTS[0]),
                ('journal', INVARIANTS[1]),
                ('snapshot_frozen', INVARIANTS[2]),
                ('shared_exposure_report', INVARIANTS[5]),
                ('obligations', INVARIANTS[6]),
                ('variance', INVARIANTS[7]),
            )
            for field, invariant in checks:
                statuses = [section['assertions'][invariant]
                            for section in pack['sections']]
                if field not in fields:
                    self.assertNotIn(
                        'checked', statuses,
                        '%s reports %s checked without carrying %s'
                        % (pack['id'], invariant, field))

    def test_map_findings_and_class_b_are_empty(self):
        self.assertEqual(_COMMITTED_MAP['findings'], [])
        self.assertEqual(_COMMITTED_MAP['classBObservations'], [])
        self.assertEqual(_REPORT['findings'], [])
        self.assertEqual(_COMMITTED_MAP['counts']['findings'], 0)
        self.assertEqual(_COMMITTED_MAP['counts']['class_b'], 0)

    def test_limitations_name_the_open_items(self):
        limitations = ' '.join(_COMMITTED_MAP['limitations'])
        for token in ('UNDETERMINED', 'NOT_BOUND', 'Astra',
                      'durability', 'exactly-once', 'kix-capital'):
            self.assertIn(token, limitations)

    def test_human_map_publishes_exact_counts(self):
        text = (ROOT / MAP_MD).read_text(encoding='utf-8')
        counts = _COMMITTED_MAP['counts']
        for label, value in (
            ('units_total', counts['units_total']),
            ('units_checked', counts['units_checked']),
            ('units_skipped', counts['units_skipped']),
        ):
            self.assertIn('%s=%d' % (label, value), text)

    def test_human_map_is_rendered_from_record(self):
        committed = (ROOT / MAP_MD).read_text(encoding='utf-8')
        self.assertEqual(committed, render_human_map(_COMMITTED_MAP))

    def test_human_map_counts_line_matches_record(self):
        text = (ROOT / MAP_MD).read_text(encoding='utf-8')
        match = re.search(
            r'`Counts: units_total=(\d+) units_checked=(\d+) '
            r'units_skipped=(\d+) findings=(\d+) class_b=(\d+) '
            r'packs=(\d+)`', text)
        self.assertIsNotNone(match)
        counts = _COMMITTED_MAP['counts']
        self.assertEqual(
            tuple(int(group) for group in match.groups()),
            (counts['units_total'], counts['units_checked'],
             counts['units_skipped'], counts['findings'],
             counts['class_b'], counts['packs']))

    def test_human_map_per_invariant_table_matches_record(self):
        text = (ROOT / MAP_MD).read_text(encoding='utf-8')
        rows = re.findall(r'^\| (C\d) \| (.*?) \|$', text, re.MULTILINE)
        parsed = {}
        for short, rest in rows:
            cells = [cell.strip() for cell in rest.split('|')]
            if len(cells) != len(support.STATUS_COLUMNS):
                continue
            parsed.setdefault(short, []).append(cells)
        for definition in _COMMITTED_MAP['invariants']:
            short = definition['id'].split('_', 1)[0]
            status_counts = _COMMITTED_MAP['status_counts'][definition['id']]
            expected = [str(status_counts[column])
                        for column in support.STATUS_COLUMNS]
            self.assertIn(expected, parsed[short],
                          'per-invariant row %s does not match JSON' % short)

    def test_human_map_family_table_matches_record(self):
        text = (ROOT / MAP_MD).read_text(encoding='utf-8')
        rows = re.findall(
            r'^\| \d+ \| `([^`]+)` \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| '
            r'(.*?) \|$', text, re.MULTILINE)
        parsed = {row[0]: row[1:] for row in rows}
        self.assertEqual(set(parsed), {pack['id']
                                       for pack in _COMMITTED_MAP['packs']})
        for pack in _COMMITTED_MAP['packs']:
            units, checked, skipped, field_count, rest = parsed[pack['id']]
            self.assertEqual(int(units), pack['counts']['units'])
            self.assertEqual(int(checked), pack['counts']['checked'])
            self.assertEqual(int(skipped), pack['counts']['skipped'])
            self.assertEqual(int(field_count), len(pack['fields']))
            cells = [cell.strip() for cell in rest.split('|')]
            expected = [family_cell(pack, definition['id'])
                        for definition in _COMMITTED_MAP['invariants']]
            self.assertEqual(cells, expected, pack['id'])


class InvariantTests(unittest.TestCase):
    def _unit(self, pack_id, ref_suffix):
        pack = _pack(pack_id)
        for unit in unit_refs(pack):
            if unit.ref.endswith(ref_suffix):
                return pack, unit, resolve(ROOT, unit.ref, _DOCUMENTS)
        raise AssertionError('missing unit %s %s' % (pack_id, ref_suffix))

    def _scan(self, invariant):
        total = skipped = negative = 0
        for pack in _INDEX['packs']:
            for unit in unit_refs(pack):
                result = _evaluate(pack, unit)
                status = _invariant_status(result, invariant)
                if status == 'checked':
                    total += 1
                elif status == 'skipped_missing_field':
                    skipped += 1
                elif status == 'skipped_expected_negative_input':
                    negative += 1
                self.assertNotIn(
                    invariant, _finding_invariants(result), unit.ref)
        return total, skipped, negative

    def test_c1_every_carried_triple_decomposes(self):
        total, _, _ = self._scan(INVARIANTS[0])
        self.assertEqual(total, EXPECTED_INVARIANT_CHECKED[INVARIANTS[0]])

    def test_c1_negative_control(self):
        pack, unit, document = self._unit(
            'settlement_credit_boundary', '/scenarios/0/steps/4/result')
        document = copy.deepcopy(document)
        _, node = _first_node(
            document, lambda item: all(
                field in item for field in
                ('open_face', 'reserved_open', 'residual_unreserved')))
        node['residual_unreserved'] = node['open_face'] - node[
            'reserved_open'] + 1
        result = _evaluate(pack, unit, document)
        self.assertIn(INVARIANTS[0], _finding_invariants(result))

    def test_c2_reserve_notes_sum_to_reserved_open(self):
        total, _, _ = self._scan(INVARIANTS[1])
        self.assertEqual(total, EXPECTED_INVARIANT_CHECKED[INVARIANTS[1]])
        skipped_no_journal = 0
        for pack in _INDEX['packs']:
            for unit in unit_refs(pack):
                result = _evaluate(pack, unit)
                if (_invariant_status(result, INVARIANTS[1])
                        == 'skipped_no_complete_note_journal'):
                    skipped_no_journal += 1
        self.assertEqual(skipped_no_journal, 0)

    def test_c2_negative_control(self):
        pack, unit, document = self._unit(
            'economics_credit_consumer', '/scenarios/0/steps/11/result')
        document = copy.deepcopy(document)
        _, node = _first_node(
            document,
            lambda item: isinstance(item.get('journal'), list)
            and support._claim_view(item) is not None)
        claim = support._claim_view(node)
        claim['reserved_open'] += 1
        result = _evaluate(pack, unit, document)
        self.assertIn(INVARIANTS[1], _finding_invariants(result))

    def test_c2_error_envelope_is_skipped_not_checked(self):
        pack, unit, document = self._unit(
            'capital_predraw_terminal',
            '/scenarios/0/history/0/snapshot')
        result = _evaluate(pack, unit, document)
        self.assertEqual(
            _invariant_status(result, INVARIANTS[1]),
            'skipped_missing_field')

    def test_c3_claim_views_are_frozen(self):
        claim_scopes = 0
        for pack in _INDEX['packs']:
            for unit in unit_refs(pack):
                document = resolve(ROOT, unit.ref, _DOCUMENTS)
                result = _evaluate(pack, unit, document)
                self.assertNotIn(
                    INVARIANTS[2], _finding_invariants(result))
                for _, node in iter_nodes(document):
                    if (all(field in node for field in
                            ('open_face', 'reserved_open',
                             'residual_unreserved', 'snapshot_frozen'))
                            and not ('advance_id' in node and 'phase' in node)):
                        self.assertIs(node['snapshot_frozen'], True)
                        claim_scopes += 1
        self.assertGreater(claim_scopes, 0)

    def test_c3_predraw_view_is_skipped_not_passed(self):
        pack, unit, document = self._unit(
            'settlement_credit_boundary', '/scenarios/0/steps/4/result')
        result = _evaluate(pack, unit, document)
        self.assertEqual(
            _invariant_status(result, INVARIANTS[2]),
            'skipped_unfrozen_pre_draw')

    def test_c3_negative_control(self):
        pack, unit, document = self._unit(
            'economics_credit_consumer', '/scenarios/0/steps/11/result')
        document = copy.deepcopy(document)
        _, node = _first_node(
            document,
            lambda item: item.get('snapshot_frozen') is True
            and not ('advance_id' in item and 'phase' in item))
        node['snapshot_frozen'] = False
        result = _evaluate(pack, unit, document)
        self.assertIn(INVARIANTS[2], _finding_invariants(result))

    def test_c4_frozen_face_is_constant(self):
        checked = 0
        for pack in _REPORT['packs']:
            if pack['status_counts'][INVARIANTS[3]]['checked']:
                checked += 1
        self.assertEqual(
            _REPORT['status_counts'][INVARIANTS[3]]['checked'],
            EXPECTED_INVARIANT_CHECKED[INVARIANTS[3]])
        self.assertGreater(checked, 0)

    def test_c4_negative_control(self):
        rows = [
            FaceObservation('s', 'scenario-1', 'ref#/a', '', 'claim-1', 100),
            FaceObservation('s', 'scenario-1', 'ref#/b', '', 'claim-1', 40),
        ]
        findings, checked = evaluate_frozen_face_constancy('mutation', rows)
        self.assertIn('claim-1', {claim for _, claim in checked})
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0].invariant, INVARIANTS[3])

    def test_c4_distinct_scenarios_are_not_one_frozen_claim(self):
        rows = [
            FaceObservation('s', 'case-a', 'ref#/a', '', 'claim-1', 100),
            FaceObservation('s', 'case-b', 'ref#/b', '', 'claim-1', 40),
        ]
        findings, _ = evaluate_frozen_face_constancy('mutation', rows)
        self.assertEqual(findings, [])

    def test_c5_always_false_flags(self):
        total, _, _ = self._scan(INVARIANTS[4])
        self.assertEqual(total, EXPECTED_INVARIANT_CHECKED[INVARIANTS[4]])

    def test_c5_negative_control(self):
        pack, unit, document = self._unit(
            'settlement_credit_boundary', '/scenarios/0/steps/4/result')
        document = copy.deepcopy(document)
        _, node = _first_node(
            document, lambda item: 'funds_executed' in item)
        node['funds_executed'] = True
        result = _evaluate(pack, unit, document)
        self.assertIn(INVARIANTS[4], _finding_invariants(result))

    def test_c6_shared_exposure_reports(self):
        total, _, _ = self._scan(INVARIANTS[5])
        self.assertEqual(total, EXPECTED_INVARIANT_CHECKED[INVARIANTS[5]])

    def _real_report(self):
        for pack in _INDEX['packs']:
            for unit in unit_refs(pack):
                document = resolve(ROOT, unit.ref, _DOCUMENTS)
                for _, node in iter_nodes(document):
                    if node.get('schema') == support.SHARED_EXPOSURE_SCHEMA:
                        return pack, unit, node
        raise AssertionError('no shared-exposure report found')

    def _mutated_report(self, mutate):
        pack, unit, report = self._real_report()
        document = {'report': copy.deepcopy(report)}
        mutate(document['report'])
        return pack, unit, document

    def test_c6_negative_control_duplicate_claim(self):
        pack, unit, document = self._mutated_report(
            lambda report: report['claims'].append(
                copy.deepcopy(report['claims'][0])))
        result = _evaluate(pack, unit, document)
        self.assertIn(INVARIANTS[5], _finding_invariants(result))

    def test_c6_negative_control_within_limit(self):
        pack, unit, document = self._mutated_report(
            lambda report: report.__setitem__(
                'within_limit', not report['within_limit']))
        result = _evaluate(pack, unit, document)
        self.assertIn(INVARIANTS[5], _finding_invariants(result))

    def test_c6_negative_control_missing_limit(self):
        pack, unit, document = self._mutated_report(
            lambda report: report.pop('limit'))
        result = _evaluate(pack, unit, document)
        self.assertIn(INVARIANTS[5], _finding_invariants(result))

    def test_c6_negative_control_group_sum(self):
        pack, unit, document = self._mutated_report(
            lambda report: report['observable'].__setitem__(
                'group_open_face',
                report['observable']['group_open_face'] + 1))
        result = _evaluate(pack, unit, document)
        self.assertIn(INVARIANTS[5], _finding_invariants(result))

    def test_c7_obligation_arithmetic(self):
        total, skipped, negative = self._scan(INVARIANTS[6])
        self.assertEqual(total, EXPECTED_INVARIANT_CHECKED[INVARIANTS[6]])
        self.assertEqual(skipped, 680)
        self.assertEqual(negative, EXPECTED_NEGATIVE_INPUT_SKIPS)

    def _first_obligation_unit(self):
        for pack in _INDEX['packs']:
            for unit in unit_refs(pack):
                document = resolve(ROOT, unit.ref, _DOCUMENTS)
                for _, node in iter_nodes(document):
                    if (support._obligation_rows(node) is not None
                            and 'gross' in node):
                        return pack, unit, document, node
        raise AssertionError('no complete obligation node found')

    def test_c7_negative_control_outstanding(self):
        pack, unit, document, node = self._first_obligation_unit()
        document = copy.deepcopy(document)
        _, mutated = _first_node(
            document,
            lambda item: support._obligation_rows(item) is not None
            and 'gross' in item)
        mutated['obligations'][0]['outstanding'] += 1
        result = _evaluate(pack, unit, document)
        self.assertIn(INVARIANTS[6], _finding_invariants(result))

    def test_c7_negative_control_face_sum(self):
        pack, unit, document, node = self._first_obligation_unit()
        document = copy.deepcopy(document)
        _, mutated = _first_node(
            document,
            lambda item: support._obligation_rows(item) is not None
            and 'gross' in item)
        mutated['obligations'][0]['face'] += 1
        result = _evaluate(pack, unit, document)
        self.assertIn(INVARIANTS[6], _finding_invariants(result))

    def _first_variance_unit(self):
        for pack in _INDEX['packs']:
            for unit in unit_refs(pack):
                document = resolve(ROOT, unit.ref, _DOCUMENTS)
                for _, node in iter_nodes(document):
                    if support._variance_observable(node) is not None:
                        return pack, unit, document
        raise AssertionError('no settlement-variance observation found')

    def test_c8_settlement_variance_relation(self):
        total, skipped, negative = self._scan(INVARIANTS[7])
        self.assertEqual(total, EXPECTED_INVARIANT_CHECKED[INVARIANTS[7]])
        self.assertEqual(skipped, 1094)
        self.assertEqual(negative, EXPECTED_NEGATIVE_INPUT_SKIPS)

    def test_c8_negative_control_variance(self):
        pack, unit, document = self._first_variance_unit()
        document = copy.deepcopy(document)

        def mutate(node):
            node['variance'] = node['variance'] + 1

        self._mutate_first_variance(document, mutate)
        result = _evaluate(pack, unit, document)
        self.assertIn(INVARIANTS[7], _finding_invariants(result))

    def test_c8_negative_control_within_tolerance(self):
        pack, unit, document = self._first_variance_unit()
        document = copy.deepcopy(document)

        def mutate(node):
            node['within_tolerance'] = not node['within_tolerance']

        self._mutate_first_variance(document, mutate)
        result = _evaluate(pack, unit, document)
        self.assertIn(INVARIANTS[7], _finding_invariants(result))

    def test_c8_negative_control_sign(self):
        pack, unit, document = self._first_variance_unit()
        document = copy.deepcopy(document)

        def mutate(node):
            node['sign'] = {'POSITIVE': 'NEGATIVE',
                            'NEGATIVE': 'POSITIVE',
                            'ZERO': 'POSITIVE'}[node['sign']]

        self._mutate_first_variance(document, mutate)
        result = _evaluate(pack, unit, document)
        self.assertIn(INVARIANTS[7], _finding_invariants(result))

    def test_c8_negative_control_mapping(self):
        pack, unit, document = self._first_variance_unit()
        document = copy.deepcopy(document)

        def mutate(node):
            node['mapping'] = {'code': 'SETTLEMENT_VARIANCE_BOUND',
                               'contract_status': 'BOUND',
                               'repair': 'AUTO'}

        self._mutate_first_variance(document, mutate)
        result = _evaluate(pack, unit, document)
        self.assertIn(INVARIANTS[7], _finding_invariants(result))

    def _mutate_first_variance(self, document, mutate):
        _, node = _first_node(
            document,
            lambda item: support._variance_observable(item) is not None)
        mutate(node)

    def test_canonical_state_is_decoded(self):
        embedded = 0
        for pack in _INDEX['packs']:
            for unit in unit_refs(pack):
                document = resolve(ROOT, unit.ref, _DOCUMENTS)
                unit_embedded = [
                    node for pointer, node in iter_nodes(document)
                    if '/canonical_state' in pointer]
                embedded += len(unit_embedded)
        self.assertGreater(embedded, 0)

    def test_embedded_canonical_state_claim_corruption_is_detected(self):
        pack = _pack('capital_operation_replay')
        unit = None
        for candidate in unit_refs(pack):
            document = resolve(ROOT, candidate.ref, _DOCUMENTS)
            if any('/canonical_state' in pointer
                   for pointer, _ in iter_nodes(document)):
                unit = candidate
                break
        self.assertIsNotNone(unit)
        document = copy.deepcopy(
            resolve(ROOT, unit.ref, _DOCUMENTS))

        def corrupt(container):
            if isinstance(container, dict):
                for key, value in list(container.items()):
                    if key == 'canonical_state' and isinstance(value, str):
                        decoded = json.loads(value)
                        for _, node in iter_nodes(decoded):
                            if support._is_amount_triple(node):
                                node['residual_unreserved'] = (
                                    node['open_face']
                                    - node['reserved_open'] + 1)
                                container[key] = json.dumps(decoded)
                                return True
                    elif corrupt(value):
                        return True
            elif isinstance(container, list):
                for value in container:
                    if corrupt(value):
                        return True
            return False

        self.assertTrue(corrupt(document))
        result = _evaluate(pack, unit, document)
        self.assertIn(INVARIANTS[0], _finding_invariants(result))


class CountAndPinTests(unittest.TestCase):
    def test_expected_negative_input_is_skipped_not_passed(self):
        pack = _pack('capital_refusal')
        entry = next(
            item for item in pack['entries']
            if item['case_id'] == 'V12_unfrozen')
        unit = next(
            item for item in unit_refs(pack)
            if item.ref == entry['result_ref'])
        result = _evaluate(pack, unit)
        self.assertFalse(result['checked'])
        self.assertFalse(any(
            status == 'checked' for status in result['statuses'].values()))
        for invariant in support.TARGETED_INVARIANTS:
            self.assertEqual(
                result['statuses'][invariant],
                'skipped_expected_negative_input', invariant)
        for invariant in (INVARIANTS[1], INVARIANTS[3], INVARIANTS[5]):
            self.assertEqual(
                result['statuses'][invariant],
                'skipped_missing_field', invariant)

    def test_positive_refusal_arguments_are_checked(self):
        pack = _pack('capital_refusal')
        entry = next(
            item for item in pack['entries']
            if item['case_id'] == 'V01_tolerance_omitted')
        unit = next(
            item for item in unit_refs(pack)
            if item.ref == entry['result_ref'])
        result = _evaluate(pack, unit)
        self.assertTrue(result['checked'])
        for invariant in (INVARIANTS[0], INVARIANTS[2], INVARIANTS[4],
                          INVARIANTS[6]):
            self.assertEqual(
                result['statuses'][invariant], 'checked', invariant)

    def test_five_target_families_are_no_longer_zero(self):
        for pack_id, expected in EXPECTED_TARGET_FAMILY_CHECKED.items():
            pack = _map_pack(pack_id)
            self.assertGreater(pack['counts']['checked'], 0, pack_id)
            self.assertEqual(pack['counts']['checked'], expected, pack_id)
            invariant = EXPECTED_TARGET_FAMILY_INVARIANT[pack_id]
            self.assertGreater(
                pack['status_counts'][invariant]['checked'], 0,
                '%s did not check %s' % (pack_id, invariant))

    def test_refund_after_resale_exposure_checks_all_eight_invariants(self):
        pack = _map_pack('capital_refund_after_resale_exposure')
        self.assertEqual(pack['counts'], {'units': 1, 'checked': 1, 'skipped': 0})
        for invariant in INVARIANTS:
            self.assertEqual(
                pack['status_counts'][invariant]['checked'], 1, invariant)

    def test_every_skipped_unit_has_named_status(self):
        for pack in _INDEX['packs']:
            for unit in unit_refs(pack):
                result = _evaluate(pack, unit)
                for invariant, status in result['statuses'].items():
                    self.assertIn(status, STATUSES, (unit.ref, invariant))
                self.assertEqual(
                    result['checked'],
                    any(status == 'checked'
                        for status in result['statuses'].values()),
                    unit.ref)

    def test_unit_statuses_are_documented_enum(self):
        for invariant, counts in _REPORT['status_counts'].items():
            self.assertEqual(set(counts), set(STATUSES), invariant)

    def test_fixture_pins_unchanged(self):
        pins = {}
        for pack in _INDEX['packs']:
            pins[pack['input']['path']] = pack['input']['sha256']
            pins[pack['output']['path']] = pack['output']['sha256']
        for item in _INDEX.get('supporting_evidence', []):
            artifact = item.get('artifact')
            if artifact:
                pins[artifact['path']] = artifact['sha256']
        for path, expected in pins.items():
            raw = (ROOT / path).read_bytes()
            self.assertEqual(
                hashlib.sha256(raw).hexdigest(), expected, path)

    def test_contract_pins_unchanged(self):
        for contract in support.CONTRACTS:
            raw = (ROOT / contract['path']).read_bytes()
            self.assertEqual(
                hashlib.sha256(raw).hexdigest(), contract['sha256'],
                contract['path'])
            self.assertEqual(
                git_blob_sha(raw), contract['gitBlob'], contract['path'])

    def test_locked_kernel_blobs_match_agents_md_section_4(self):
        for path, expected in support.LOCKED_KERNEL_BLOBS:
            self.assertEqual(
                git_blob_sha((ROOT / path).read_bytes()), expected, path)

    def test_reference_v03_rc1_is_not_referenced_as_a_unit(self):
        for pack in _INDEX['packs']:
            for unit in unit_refs(pack):
                self.assertFalse(
                    unit.ref.startswith('reference/v0.3-rc1/'), unit.ref)


if __name__ == '__main__':
    unittest.main()
