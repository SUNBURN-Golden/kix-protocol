"""Frozen-claim and shared-exposure invariants over the Capital companions.

Stdlib-only regression over the 53 merged Capital companion families.  It
reads the published companion index and its referenced envelopes, never
writes a fixture, never calls a machine and never invents a policy value.
The committed map is compared to a fresh recomputation, so a silent drift
in a fixture, the index or the walker fails the suite.

Negative controls mutate an in-memory deep copy of a published envelope and
require the walker to name the exact invariant.  A field a pack does not
carry must be reported as ``skipped_*``; it can never become a pass.
"""
from __future__ import annotations

import copy
import hashlib
import json
import unittest
from pathlib import Path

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
    git_blob_sha,
    iter_nodes,
    load_documents,
    load_index,
    resolve,
    unit_refs,
)

MAP_MD = 'docs/status/CAPITAL_FROZEN_CLAIM_INVARIANTS_MAP_V1.md'
REQUIRED_FIELDS = (
    {'open_face', 'reserved_open', 'residual_unreserved', 'snapshot_frozen',
     'journal', 'shared_exposure_report', *ALWAYS_FALSE_FLAGS}
)
EXPECTED_COUNTS = {
    'packs': 53,
    'units_total': 1058,
    'units_checked': 800,
    'units_skipped': 258,
    'findings': 0,
    'class_b': 0,
}
EXPECTED_INVARIANT_CHECKED = {
    'C1_open_face_decomposition': 605,
    'C2_reserved_note_sum': 258,
    'C3_snapshot_frozen': 474,
    'C4_frozen_face_not_revalued': 547,
    'C5_always_false_flags': 799,
    'C6_shared_exposure_distinct_claims': 280,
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


class MapCoverageTests(unittest.TestCase):
    def test_map_has_exactly_the_53_packs_in_index_order(self):
        ids = [pack['id'] for pack in _COMMITTED_MAP['packs']]
        self.assertEqual(ids, [pack['id'] for pack in _INDEX['packs']])
        self.assertEqual(len(ids), 53)
        self.assertEqual(len(set(ids)), 53)

    def test_map_matches_recomputation(self):
        self.assertEqual(
            _COMMITTED_MAP, _MAP,
            'committed map differs from a fresh walk of index + fixtures')

    def test_map_header(self):
        self.assertEqual(
            _COMMITTED_MAP['record_schema_version'],
            'kix-capital-frozen-claim-invariants-map/1')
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

    def test_every_section_lists_all_six_invariants(self):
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


class InvariantTests(unittest.TestCase):
    def _unit(self, pack_id, ref_suffix):
        pack = _pack(pack_id)
        for unit in unit_refs(pack):
            if unit.ref.endswith(ref_suffix):
                return unit, resolve(ROOT, unit.ref, _DOCUMENTS)
        raise AssertionError('missing unit %s %s' % (pack_id, ref_suffix))

    def test_c1_every_carried_triple_decomposes(self):
        total = 0
        for pack in _INDEX['packs']:
            for unit in unit_refs(pack):
                document = resolve(ROOT, unit.ref, _DOCUMENTS)
                result = evaluate_unit(pack['id'], unit.ref, document)
                if _invariant_status(result, INVARIANTS[0]) == 'checked':
                    total += 1
                self.assertNotIn(INVARIANTS[0], _finding_invariants(result))
        self.assertEqual(total, EXPECTED_INVARIANT_CHECKED[INVARIANTS[0]])

    def test_c1_negative_control(self):
        unit, document = self._unit(
            'settlement_credit_boundary', '/scenarios/0/steps/4/result')
        document = copy.deepcopy(document)
        _, node = _first_node(
            document, lambda item: all(
                field in item for field in
                ('open_face', 'reserved_open', 'residual_unreserved')))
        node['residual_unreserved'] = node['open_face'] - node[
            'reserved_open'] + 1
        result = evaluate_unit('mutation', unit.ref, document)
        self.assertIn(INVARIANTS[0], _finding_invariants(result))

    def test_c2_reserve_notes_sum_to_reserved_open(self):
        total = 0
        skipped_no_journal = 0
        for pack in _INDEX['packs']:
            for unit in unit_refs(pack):
                document = resolve(ROOT, unit.ref, _DOCUMENTS)
                result = evaluate_unit(pack['id'], unit.ref, document)
                status = _invariant_status(result, INVARIANTS[1])
                if status == 'checked':
                    total += 1
                elif status == 'skipped_no_complete_note_journal':
                    skipped_no_journal += 1
                self.assertNotIn(INVARIANTS[1], _finding_invariants(result))
        self.assertEqual(total, EXPECTED_INVARIANT_CHECKED[INVARIANTS[1]])
        self.assertEqual(skipped_no_journal, 0)

    def test_c2_negative_control(self):
        unit, document = self._unit(
            'economics_credit_consumer', '/scenarios/0/steps/11/result')
        document = copy.deepcopy(document)
        _, node = _first_node(
            document,
            lambda item: isinstance(item.get('journal'), list)
            and support._claim_view(item) is not None)
        claim = support._claim_view(node)
        claim['reserved_open'] += 1
        result = evaluate_unit('mutation', unit.ref, document)
        self.assertIn(INVARIANTS[1], _finding_invariants(result))

    def test_c2_error_envelope_is_skipped_not_checked(self):
        unit, document = self._unit(
            'capital_predraw_terminal',
            '/scenarios/0/history/0/snapshot')
        result = evaluate_unit('capital_predraw_terminal', unit.ref, document)
        self.assertEqual(
            _invariant_status(result, INVARIANTS[1]),
            'skipped_missing_field')

    def test_c3_claim_views_are_frozen(self):
        claim_scopes = 0
        for pack in _INDEX['packs']:
            for unit in unit_refs(pack):
                document = resolve(ROOT, unit.ref, _DOCUMENTS)
                result = evaluate_unit(pack['id'], unit.ref, document)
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
        unit, document = self._unit(
            'settlement_credit_boundary', '/scenarios/0/steps/4/result')
        result = evaluate_unit('settlement_credit_boundary', unit.ref, document)
        self.assertEqual(
            _invariant_status(result, INVARIANTS[2]),
            'skipped_unfrozen_pre_draw')

    def test_c3_negative_control(self):
        unit, document = self._unit(
            'economics_credit_consumer', '/scenarios/0/steps/11/result')
        document = copy.deepcopy(document)
        _, node = _first_node(
            document,
            lambda item: item.get('snapshot_frozen') is True
            and not ('advance_id' in item and 'phase' in item))
        node['snapshot_frozen'] = False
        result = evaluate_unit('mutation', unit.ref, document)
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
        checked = 0
        for pack in _INDEX['packs']:
            for unit in unit_refs(pack):
                document = resolve(ROOT, unit.ref, _DOCUMENTS)
                result = evaluate_unit(pack['id'], unit.ref, document)
                if _invariant_status(result, INVARIANTS[4]) == 'checked':
                    checked += 1
                self.assertNotIn(INVARIANTS[4], _finding_invariants(result))
        self.assertEqual(checked, EXPECTED_INVARIANT_CHECKED[INVARIANTS[4]])

    def test_c5_negative_control(self):
        unit, document = self._unit(
            'settlement_credit_boundary', '/scenarios/0/steps/4/result')
        document = copy.deepcopy(document)
        _, node = _first_node(
            document, lambda item: 'funds_executed' in item)
        node['funds_executed'] = True
        result = evaluate_unit('mutation', unit.ref, document)
        self.assertIn(INVARIANTS[4], _finding_invariants(result))

    def test_c6_shared_exposure_reports(self):
        checked = 0
        for pack in _INDEX['packs']:
            for unit in unit_refs(pack):
                document = resolve(ROOT, unit.ref, _DOCUMENTS)
                result = evaluate_unit(pack['id'], unit.ref, document)
                if _invariant_status(result, INVARIANTS[5]) == 'checked':
                    checked += 1
                self.assertNotIn(INVARIANTS[5], _finding_invariants(result))
        self.assertEqual(checked, EXPECTED_INVARIANT_CHECKED[INVARIANTS[5]])

    def _real_report(self):
        for pack in _INDEX['packs']:
            for unit in unit_refs(pack):
                document = resolve(ROOT, unit.ref, _DOCUMENTS)
                for _, node in iter_nodes(document):
                    if node.get('schema') == support.SHARED_EXPOSURE_SCHEMA:
                        return unit, node
        raise AssertionError('no shared-exposure report found')

    def test_c6_negative_control_duplicate_claim(self):
        unit, report = self._real_report()
        document = {'report': copy.deepcopy(report)}
        document['report']['claims'].append(
            copy.deepcopy(document['report']['claims'][0]))
        result = evaluate_unit('mutation', unit.ref, document)
        self.assertIn(INVARIANTS[5], _finding_invariants(result))

    def test_c6_negative_control_within_limit(self):
        unit, report = self._real_report()
        document = {'report': copy.deepcopy(report)}
        document['report']['within_limit'] = not report['within_limit']
        result = evaluate_unit('mutation', unit.ref, document)
        self.assertIn(INVARIANTS[5], _finding_invariants(result))

    def test_c6_negative_control_missing_limit(self):
        unit, report = self._real_report()
        document = {'report': copy.deepcopy(report)}
        del document['report']['limit']
        result = evaluate_unit('mutation', unit.ref, document)
        self.assertIn(INVARIANTS[5], _finding_invariants(result))

    def test_c6_negative_control_group_sum(self):
        unit, report = self._real_report()
        document = {'report': copy.deepcopy(report)}
        document['report']['observable']['group_open_face'] += 1
        result = evaluate_unit('mutation', unit.ref, document)
        self.assertIn(INVARIANTS[5], _finding_invariants(result))


class CountAndPinTests(unittest.TestCase):
    def test_error_envelope_is_skipped(self):
        pack = _pack('capital_refusal')
        unit = unit_refs(pack)[0]
        document = resolve(ROOT, unit.ref, _DOCUMENTS)
        result = evaluate_unit(pack['id'], unit.ref, document)
        self.assertFalse(result['checked'])
        for invariant in INVARIANTS:
            self.assertIn(
                result['statuses'][invariant],
                ('skipped_missing_field', 'skipped_single_snapshot',
                 'skipped_unfrozen_pre_draw',
                 'skipped_no_complete_note_journal'))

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
