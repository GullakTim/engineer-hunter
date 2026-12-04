from __future__ import annotations
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import owner_input
from _test_support import cleanup_test_root, make_test_root
from _v2_fixture import NOW, build, build_analysis
from validate_research import refresh_manifest, validate_archive


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def dump(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def append_jsonl(path, row):
    with path.open('a', encoding='utf-8') as stream:
        stream.write(json.dumps(row, ensure_ascii=False) + '\n')


class V2ContractTests(unittest.TestCase):
    def setUp(self):
        self.root = make_test_root('v2-contract')
        build(self.root)
        refresh_manifest(self.root)

    def tearDown(self):
        cleanup_test_root(self.root)

    def validate(self):
        refresh_manifest(self.root)
        return validate_archive(self.root)

    def set_schema(self, schema_version):
        for name in ("manifest.json", "brief.json", "coverage.json", "options.json", "decision.json"):
            path = self.root / name
            value = load(path)
            value["schema_version"] = schema_version
            dump(path, value)

    def test_schema_2_1_keeps_purchase_readiness_and_availability_features(self):
        self.set_schema("2.1")
        result = self.validate()
        self.assertEqual(result["schema_version"], "2.1")
        self.assertEqual(result["final_gate"], "PASS", result["errors"])
        self.assertEqual(result["decision_status"], "FINAL")
        self.assertEqual(result["action_gate"], "requires_owner_decision")

        self._set_readiness("O-001", availability="out_of_stock", purchase_ready=False)
        self._set_readiness(
            "O-002",
            availability_checked_at="2026-11-20T12:00:00Z",
            availability_freshness="current",
            purchase_ready=True,
            rationale="Old observation treated as current by mistake.",
        )
        self._preliminary_buy("O-002")
        result = self.validate()
        self.assertEqual(result["final_gate"], "BLOCKED", result["errors"])
        self.assertEqual(result["schema_version"], "2.1")
        self.assertIn("stale", "\n".join(result["errors"]).lower())

    def test_schema_2_1_missing_purchase_readiness_blocks(self):
        self.set_schema("2.1")
        options = load(self.root / "options.json")
        for option in options["options"]:
            if option.get("class") == "buy":
                option.pop("purchase_readiness", None)
        dump(self.root / "options.json", options)
        result = self.validate()
        self.assertEqual(result["final_gate"], "BLOCKED", result["errors"])
        self.assertEqual(result["schema_version"], "2.1")
        self.assertTrue(any("purchase_readiness is required for an active procurement-bearing option in schema 2.1+" in error for error in result["errors"]), result["errors"])

    def test_valid_pilot_is_pass(self):
        result = self.validate()
        self.assertEqual(result['final_gate'], 'PASS', result['errors'])
        self.assertEqual(result['decision_status'], 'FINAL')
        self.assertEqual(result['action_gate'], 'requires_owner_decision')
        self.assertEqual(result['counts']['options'], 3)

    def test_action_brief_can_leave_owner_budget_unconfigured(self):
        path = self.root / 'brief.json'
        brief = load(path)
        brief['fields']['budget'] = None
        brief['fields'].pop('has_pets', None)
        dump(path, brief)
        result = self.validate()
        self.assertEqual(result['errors'], [], result['errors'])

    def test_chosen_and_leading_cannot_be_the_same_option(self):
        path = self.root / 'decision.json'
        decision = load(path)
        decision['chosen_option_id'] = 'O-001'
        decision['leading_option_id'] = 'O-001'
        dump(path, decision)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertTrue(any('chosen_option_id and leading_option_id' in x for x in result['errors']), result['errors'])

    def test_preliminary_decision_cannot_claim_a_chosen_option(self):
        path = self.root / 'decision.json'
        decision = load(path)
        decision['status'] = 'PRELIMINARY'
        decision['chosen_option_id'] = 'O-001'
        decision['leading_option_id'] = 'O-001'
        decision['outcome'] = 'undecided'
        decision['no_action_reason'] = 'preliminary'
        dump(path, decision)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertTrue(any('PRELIMINARY requires chosen_option_id=null' in x for x in result['errors']), result['errors'])

    def test_final_decision_records_only_the_chosen_option(self):
        path = self.root / 'decision.json'
        decision = load(path)
        decision['status'] = 'FINAL'
        decision['chosen_option_id'] = 'O-001'
        decision['leading_option_id'] = None
        decision['no_action_reason'] = None
        decision['outcome'] = 'buy'
        decision['action_gate'] = 'requires_owner_decision'
        decision['action']['option_id'] = 'O-001'
        dump(path, decision)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'PASS', result['errors'])
        self.assertEqual(result['decision_status'], 'FINAL')

    def test_tco_total_must_match_components(self):
        path = self.root / 'options.json'
        options = load(path)
        option = options['options'][0]
        option['cost_model']['tco_1y'] += 1
        dump(path, options)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertTrue(any('tco_1y does not equal the component sum' in x for x in result['errors']), result['errors'])

    def test_tco_component_change_requires_recalculated_total(self):
        path = self.root / 'options.json'
        options = load(path)
        option = options['options'][0]
        option['cost_model']['tco_components'][1]['amount'] += 100
        dump(path, options)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertTrue(any('tco_1y does not equal the component sum' in x for x in result['errors']), result['errors'])

    def test_action_uses_canonical_option_and_cost_fields(self):
        path = self.root / 'decision.json'
        decision = load(path)
        decision['action']['target'] = 'O-001'
        decision['action']['upfront_cost'] = 8999
        dump(path, decision)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertTrue(any('action.target' in x for x in result['errors']), result['errors'])

    def test_do_nothing_cannot_claim_known_zero_noise(self):
        path = self.root / 'options.json'
        options = load(path)
        do_nothing = next(o for o in options['options'] if o['class'] == 'do_nothing')
        do_nothing['attributes'] = [
            {'name': 'noise', 'value': 0, 'unit': 'dB(A)', 'status': 'known', 'explanation': 'No robot is purchased.'}
        ]
        dump(path, options)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertTrue(any('do_nothing' in x and 'attribute' in x for x in result['errors']), result['errors'])

    def test_analysis_final_does_not_require_a_chosen_option(self):
        cleanup_test_root(self.root)
        self.root = make_test_root('analysis-final')
        build_analysis(self.root)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'PASS', result['errors'])
        self.assertEqual(result['decision_status'], 'FINAL')
        self.assertEqual(result['action_gate'], 'blocked')

    def test_final_requires_a_chosen_option(self):
        path = self.root / 'decision.json'
        decision = load(path)
        decision['status'] = 'FINAL'
        decision['chosen_option_id'] = None
        decision['leading_option_id'] = 'O-001'
        decision['outcome'] = 'buy'
        decision['no_action_reason'] = 'preliminary'
        dump(path, decision)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertTrue(any('FINAL requires chosen_option_id' in x for x in result['errors']), result['errors'])

    def test_action_option_must_match_the_leading_option(self):
        path = self.root / 'decision.json'
        decision = load(path)
        decision['action']['option_id'] = 'O-002'
        dump(path, decision)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertTrue(any('action.option_id must match' in x for x in result['errors']), result['errors'])

    def test_unknown_cost_component_must_be_declared(self):
        path = self.root / 'options.json'
        options = load(path)
        option = options['options'][0]
        option['cost_model']['tco_components'].append({
            'name': 'Unpriced repair', 'kind': 'repair', 'period': 'once',
            'unknown_id': 'U-001', 'basis': 'not measured'
        })
        dump(path, options)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertTrue(any('must also appear in cost_model.unknown_cost_ids' in x for x in result['errors']), result['errors'])

    def test_do_nothing_numeric_zero_total_is_rejected(self):
        path = self.root / 'options.json'
        options = load(path)
        do_nothing = next(o for o in options['options'] if o['class'] == 'do_nothing')
        do_nothing['cost_model']['tco_completeness'] = 'complete'
        do_nothing['cost_model']['tco_1y'] = 0
        do_nothing['cost_model']['tco_3y'] = 0
        dump(path, options)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertTrue(any('do_nothing must use tco_completeness=unknown' in x for x in result['errors']), result['errors'])

    def test_purchase_component_is_required(self):
        path = self.root / 'options.json'
        options = load(path)
        option = options['options'][0]
        option['cost_model']['tco_components'] = [c for c in option['cost_model']['tco_components'] if c['kind'] != 'purchase']
        option['cost_model'].update(price_uah=0, upfront_action_cost=0, tco_1y=1999, tco_3y=5997)
        dump(path, options)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertTrue(any('exactly one purchase component' in x for x in result['errors']), result['errors'])

    def test_exactly_one_purchase_component_is_required(self):
        path = self.root / 'options.json'
        options = load(path)
        option = options['options'][0]
        option['cost_model']['tco_components'].append({
            'name': 'Duplicate purchase', 'kind': 'purchase', 'period': 'once',
            'amount': 0, 'basis': 'duplicate test component'
        })
        dump(path, options)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertTrue(any('exactly one purchase component' in x for x in result['errors']), result['errors'])

    def test_purchase_component_period_must_be_once(self):
        path = self.root / 'options.json'
        options = load(path)
        option = options['options'][0]
        option['cost_model']['tco_components'][0]['period'] = 'per_year'
        option['cost_model']['tco_3y'] = 32994
        dump(path, options)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertTrue(any('purchase component must have period=once' in x for x in result['errors']), result['errors'])

    def test_declared_unknown_must_have_a_component(self):
        path = self.root / 'options.json'
        options = load(path)
        option = options['options'][0]
        option['cost_model']['unknown_cost_ids'] = ['U-001']
        option['cost_model']['tco_completeness'] = 'lower_bound'
        dump(path, options)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertTrue(any('no tco_component has unknown_id' in x for x in result['errors']), result['errors'])

    def test_unknown_component_is_not_folded_into_known_totals(self):
        path = self.root / 'options.json'
        options = load(path)
        option = options['options'][0]
        option['cost_model']['tco_components'].append({
            'name': 'Unpriced repair risk', 'kind': 'repair', 'period': 'per_year',
            'unknown_id': 'U-001', 'basis': 'test-only explicit unknown'
        })
        option['cost_model']['unknown_cost_ids'] = ['U-001']
        option['cost_model']['tco_completeness'] = 'lower_bound'
        dump(path, options)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'PASS', result['errors'])
        self.assertEqual(result['structural_status'], 'PASS')
        updated = load(path)['options'][0]['cost_model']
        self.assertEqual(updated['tco_1y'], 10998)
        self.assertEqual(updated['tco_3y'], 14996)

    def test_component_unknown_must_exist_in_unknown_registry(self):
        path = self.root / 'options.json'
        options = load(path)
        option = options['options'][0]
        option['cost_model']['tco_components'].append({
            'name': 'Unregistered unknown', 'kind': 'repair', 'period': 'once',
            'unknown_id': 'U-999', 'basis': 'test-only unknown id'
        })
        option['cost_model']['unknown_cost_ids'] = ['U-999']
        option['cost_model']['tco_completeness'] = 'lower_bound'
        dump(path, options)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertTrue(any('unknown U-999' in x for x in result['errors']), result['errors'])

    def test_do_nothing_requires_an_explicit_unknown_component(self):
        path = self.root / 'options.json'
        options = load(path)
        do_nothing = next(o for o in options['options'] if o['class'] == 'do_nothing')
        do_nothing['cost_model']['tco_components'] = [c for c in do_nothing['cost_model']['tco_components'] if 'unknown_id' not in c]
        dump(path, options)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertTrue(any('do_nothing must contain at least one tco_component with unknown_id' in x for x in result['errors']), result['errors'])

    def test_no_action_option_must_be_active(self):
        options_path = self.root / 'options.json'
        options = load(options_path)
        do_nothing = next(o for o in options['options'] if o['class'] == 'do_nothing')
        do_nothing['status'] = 'rejected'
        do_nothing['rejection_reason'] = 'Test-only inactive do_nothing option.'
        dump(options_path, options)
        decision_path = self.root / 'decision.json'
        decision = load(decision_path)
        decision.update({
            'status': 'FINAL', 'outcome': 'wait', 'chosen_option_id': 'O-003',
            'leading_option_id': None, 'no_action_reason': None,
            'action_gate': 'requires_owner_decision',
            'action': {'type': 'no_action', 'option_id': 'O-003', 'currency': 'UAH', 'upfront_action_cost': 0},
        })
        dump(decision_path, decision)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertTrue(any('active do_nothing' in x for x in result['errors']), result['errors'])

    def test_manifest_updated_at_cannot_precede_created_at(self):
        path = self.root / 'manifest.json'
        manifest = load(path)
        manifest['created_at'] = '2030-01-01T12:00:00Z'
        manifest['updated_at'] = '2029-01-01T12:00:00Z'
        manifest['progress']['updated_at'] = '2030-01-01T12:00:00Z'
        dump(path, manifest)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertTrue(any('manifest.updated_at cannot be earlier than manifest.created_at' in x for x in result['errors']), result['errors'])

    def test_source_capture_must_fit_reconnaissance(self):
        manifest_path = self.root / 'manifest.json'
        manifest = load(manifest_path)
        manifest['pipeline'] = [{
            'stage': 'reconnaissance', 'status': 'completed',
            'started_at': '2026-11-29T11:50:00Z', 'finished_at': '2026-11-29T11:55:00Z',
            'time_precision': 'exact', 'notes': 'Test window.',
        }]
        dump(manifest_path, manifest)
        sources_path = self.root / 'sources.jsonl'
        sources = [json.loads(line) for line in sources_path.read_text(encoding='utf-8').splitlines() if line.strip()]
        sources[0]['captured_at'] = '2026-11-29T12:00:00Z'
        sources_path.write_text(''.join(json.dumps(row, ensure_ascii=False) + '\n' for row in sources), encoding='utf-8')
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertTrue(any('captured_at is outside the reconnaissance window' in x for x in result['errors']), result['errors'])

    def test_pipeline_stage_times_must_be_ordered(self):
        path = self.root / 'manifest.json'
        manifest = load(path)
        manifest['updated_at'] = '2026-11-29T12:30:00Z'
        manifest['progress']['updated_at'] = '2026-11-29T12:30:00Z'
        manifest['pipeline'] = [
            {'stage': 'scope', 'status': 'completed', 'started_at': '2026-11-29T12:00:00Z', 'finished_at': '2026-11-29T12:10:00Z'},
            {'stage': 'plan', 'status': 'completed', 'started_at': '2026-11-29T12:05:00Z', 'finished_at': '2026-11-29T12:20:00Z'},
        ]
        dump(path, manifest)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertTrue(any('overlaps or precedes the previous stage' in x for x in result['errors']), result['errors'])

    def test_pipeline_can_mark_unknown_time_without_inventing_it(self):
        path = self.root / 'manifest.json'
        manifest = load(path)
        manifest['pipeline'] = [{
            'stage': 'reconnaissance', 'status': 'completed',
            'started_at': None, 'finished_at': None, 'time_precision': 'unknown',
            'notes': 'Exact stage time was not preserved; order only.',
        }]
        dump(path, manifest)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'PASS', result['errors'])

    def test_chosen_option_requires_choose_model_scope(self):
        brief = load(self.root / 'brief.json')
        brief['owner_inputs'][0]['delegation']['scope'] = 'choose_color'
        dump(self.root / 'brief.json', brief)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertTrue(any('scope=choose_model' in e for e in result['errors']), result['errors'])

    def test_invalid_accepted_origin(self):
        append_jsonl(self.root / 'claims.jsonl', {
            'claim_id': 'C-099', 'type': 'FACT', 'status': 'ACCEPTED',
            'statement': 'Unsupported accepted fact.', 'scope': 'test',
            'origin': 'external', 'method': 'reported', 'decision_relevant': False,
            'numeric_claim': False, 'evidence_ids': [],
            'applicability': {'status': 'current'}, 'owner_input_id': 'IN-001',
        })
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertTrue(any('ACCEPTED requires origin=owner' in x for x in result['errors']), result['errors'])

    def test_noncanonical_decision_alias_is_rejected(self):
        path = self.root / 'decision.json'
        decision = load(path)
        decision['selected_option_id'] = 'O-001'
        dump(path, decision)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertTrue(any('noncanonical alias' in x for x in result['errors']), result['errors'])

    def test_unjustified_final_is_rejected(self):
        path = self.root / 'decision.json'
        decision = load(path)
        decision['status'] = 'FINAL'
        decision['action_gate'] = 'allowed'
        dump(path, decision)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertTrue(any('purchase action' in x or 'FINAL' in x for x in result['errors']), result['errors'])

    def test_unsupported_r3_is_rejected(self):
        path = self.root / 'brief.json'
        brief = load(path)
        brief['risk']['class'] = 'R3'
        dump(path, brief)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertTrue(any('supports only R2' in x for x in result['errors']), result['errors'])

    def test_duplicate_owner_input_is_rejected(self):
        path = self.root / 'brief.json'
        brief = load(path)
        brief['owner_inputs'].append(dict(brief['owner_inputs'][0]))
        dump(path, brief)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertTrue(any('duplicate input_id' in x for x in result['errors']), result['errors'])

    def test_multiple_waiting_questions_are_rejected(self):
        path = self.root / 'coverage.json'
        coverage = load(path)
        question = {
            'question_id': 'Q-101', 'class': 'blocking', 'round': 'R0', 'status': 'waiting',
            'text': 'Question one?', 'why_now': 'Material fork.', 'impact_if_unanswered': 'No choice.',
            'resume_action': 'Continue after answer.', 'basis_event_ids': [], 'linked_unknown_ids': [],
            'linked_field_ids': [], 'linked_decision_question_ids': [], 'linked_option_ids': [],
            'blocks_ids': [], 'answer_input_ids': [], 'batch_id': 'B-002', 'fingerprint': 'f-101',
            'can_continue_meanwhile': False, 'blocking_scope': 'decision',
            'information_value': {'uncertainty': 0.8, 'impact_weight': 0.8, 'irreversibility_weight': 0.7, 'score': 0.7},
            'default': {'kind': 'none'}, 'created_at': '2026-11-29T12:00:00Z',
        }
        coverage['owner_questions'] = [dict(question), dict(question, question_id='Q-102', fingerprint='f-102')]
        dump(path, coverage)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertTrue(any('at most one question may be waiting' in x for x in result['errors']), result['errors'])

    def test_owner_input_append_writes_version_and_raw_file(self):
        answer = 'Да, покупка после проверки гарантии.'
        result = owner_input.record_owner_input(self.root, input_id='IN-002', kind='owner_answer', raw_text=answer)
        self.assertEqual(result['status'], 'appended')
        brief = load(self.root / 'brief.json')
        self.assertEqual(brief['brief_version'], 2)
        self.assertEqual((self.root / 'raw/inputs/IN-002.txt').read_text(encoding='utf-8'), answer)
        self.assertTrue((self.root / 'brief/revisions/BRIEF-0001.json').is_file())
        again = owner_input.record_owner_input(self.root, input_id='IN-002', kind='owner_answer', raw_text=answer)
        self.assertEqual(again['status'], 'unchanged')

    def test_owner_input_preserves_language_and_extraction_provenance(self):
        extracted = 'Краткое содержание распознанной речи из видео.'
        result = owner_input.record_owner_input(
            self.root, input_id='IN-002', kind='video_transcript_summary', raw_text=extracted,
            language='uk', verbatim=False,
            extraction={'method': 'speech_recognition_summary', 'source': 'video track',
                        'limitations': 'Automatic transcription; punctuation and names may be wrong.'},
        )
        self.assertEqual(result['status'], 'appended')
        row = load(self.root / 'brief.json')['owner_inputs'][-1]
        self.assertEqual(row['language'], 'uk')
        self.assertFalse(row['verbatim'])
        self.assertEqual(row['extraction']['method'], 'speech_recognition_summary')
        self.assertEqual((self.root / row['raw_path']).read_text(encoding='utf-8'), extracted)

    def test_owner_input_rejects_nonverbatim_without_extraction_metadata(self):
        with self.assertRaisesRegex(ValueError, 'extraction metadata is required'):
            owner_input.record_owner_input(
                self.root, input_id='IN-002', kind='summary', raw_text='Summary',
                language='ru', verbatim=False,
            )

    def test_owner_input_rejects_invalid_language_tag(self):
        with self.assertRaisesRegex(ValueError, 'BCP-47'):
            owner_input.record_owner_input(
                self.root, input_id='IN-002', kind='owner_answer', raw_text='Text', language='Russian language'
            )

    def test_owner_input_accepts_legacy_schema_2_0(self):
        for name in ('brief.json', 'manifest.json'):
            path = self.root / name
            value = load(path)
            value['schema_version'] = '2.0'
            dump(path, value)
        result = owner_input.record_owner_input(self.root, input_id='IN-002', kind='owner_answer', raw_text='Legacy schema remains writable.')
        self.assertEqual(result['status'], 'appended')

    def _owner_question(self):
        return {
            'question_id': 'Q-101', 'class': 'blocking', 'round': 'R0', 'status': 'waiting',
            'text': 'Question one?', 'why_now': 'Material fork.', 'impact_if_unanswered': 'No choice.',
            'resume_action': 'Continue after answer.', 'basis_event_ids': [], 'linked_unknown_ids': [],
            'linked_field_ids': [], 'linked_decision_question_ids': [], 'linked_option_ids': [],
            'blocks_ids': [], 'answer_input_ids': [], 'batch_id': 'B-002', 'fingerprint': 'f-101',
            'can_continue_meanwhile': True, 'blocking_scope': 'decision',
            'information_value': {'uncertainty': 0.8, 'impact_weight': 0.8, 'irreversibility_weight': 0.7, 'score': 0.7},
            'default': {'kind': 'none'}, 'created_at': '2026-11-29T12:00:00Z',
        }

    def test_single_waiting_question_can_continue_meanwhile(self):
        path = self.root / 'coverage.json'
        coverage = load(path)
        coverage['owner_questions'] = [self._owner_question()]
        dump(path, coverage)
        manifest_path = self.root / 'manifest.json'
        manifest = load(manifest_path)
        manifest['progress']['waiting_for_user'] = {'question_id': 'Q-101'}
        dump(manifest_path, manifest)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'PASS', result['errors'])
        self.assertFalse(any('waiting question cannot' in x for x in result['errors']))

    def test_coverage_pass_cannot_rely_on_partial_claim(self):
        path = self.root / 'claims.jsonl'
        rows = [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()]
        for row in rows:
            if row['claim_id'] == 'C-001':
                row['status'] = 'PARTIALLY_VERIFIED'
        path.write_text(''.join(json.dumps(row, ensure_ascii=False) + '\n' for row in rows), encoding='utf-8')
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertTrue(any('PASS cannot rely on C-001' in x for x in result['errors']), result['errors'])

    def test_manifest_strictly_covers_new_files(self):
        (self.root / 'unlisted.txt').write_text('not in manifest\n', encoding='utf-8')
        result = validate_archive(self.root)
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertTrue(any('does not list: unlisted.txt' in x for x in result['errors']), result['errors'])

    def test_without_delegation_uses_leading_option(self):
        brief_path = self.root / 'brief.json'
        brief = load(brief_path)
        brief['owner_inputs'][0]['delegation'] = None
        dump(brief_path, brief)
        decision_path = self.root / 'decision.json'
        decision = load(decision_path)
        decision['chosen_option_id'] = None
        decision['leading_option_id'] = 'O-001'
        decision['status'] = 'PRELIMINARY'
        decision['outcome'] = 'undecided'
        decision['no_action_reason'] = 'preliminary'
        decision['decision_right'] = {'level': 'D2', 'basis': 'Owner has not delegated the choice.', 'owner_input_id': 'IN-001'}
        dump(decision_path, decision)
        report_path = self.root / 'report.md'
        report_path.write_text(report_path.read_text(encoding='utf-8') + '\nPRELIMINARY\n', encoding='utf-8')
        result = self.validate()
        self.assertEqual(result['final_gate'], 'PARTIAL', result['errors'])
        self.assertEqual(result['decision_status'], 'PRELIMINARY')
        self.assertFalse(any('chosen_option_id requires' in x for x in result['errors']), result['errors'])

    def test_broken_decision_object_link_is_rejected(self):
        path = self.root / 'decision.json'
        decision = load(path)
        decision['claim_ids'].append('C-999')
        dump(path, decision)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertTrue(any('C-999' in x for x in result['errors']), result['errors'])

    def test_repeated_owner_input_is_idempotent(self):
        first = owner_input.record_owner_input(self.root, input_id='IN-002', kind='owner_answer',
                                                raw_text='The cat is short-haired.', question_id='Q-101',
                                                answer_type='text', affected_ids=['fields.has_pets'])
        second = owner_input.record_owner_input(self.root, input_id='IN-002', kind='owner_answer',
                                                 raw_text='The cat is short-haired.', question_id='Q-101',
                                                 answer_type='text', affected_ids=['fields.has_pets'])
        brief = load(self.root / 'brief.json')
        self.assertEqual(first['status'], 'appended')
        self.assertEqual(second['status'], 'unchanged')
        self.assertEqual(brief['brief_version'], 2)
        self.assertEqual(len(brief['owner_inputs']), 2)
        self.assertEqual(sum(1 for x in brief['owner_inputs'] if x['input_id'] == 'IN-002'), 1)

    def test_failed_transaction_restores_prior_file(self):
        marker = self.root / 'ok.txt'
        marker.write_text('before', encoding='utf-8')
        (self.root / 'blocked').write_text('not a directory', encoding='utf-8')
        with self.assertRaises(OSError):
            owner_input.transaction(self.root, {
                Path('ok.txt'): b'after',
                Path('blocked/child.txt'): b'cannot write',
            })
        self.assertEqual(marker.read_text(encoding='utf-8'), 'before')

    def _option(self, option_id):
        options = load(self.root / 'options.json')
        return options, next(row for row in options['options'] if row['option_id'] == option_id)

    def _set_readiness(self, option_id, **changes):
        options, option = self._option(option_id)
        option['purchase_readiness'].update(changes)
        dump(self.root / 'options.json', options)

    def _sync_report(self):
        decision = load(self.root / 'decision.json')
        with (self.root / 'report.md').open('a', encoding='utf-8') as stream:
            stream.write('\nDecision {0} status={1} action_gate={2} leading={3} chosen={4} action={5}.\n'.format(
                decision['decision_id'], decision['status'], decision['action_gate'],
                decision['leading_option_id'], decision['chosen_option_id'], decision['action']['type']))

    def _preliminary_buy(self, option_id):
        options, option = self._option(option_id)
        decision = load(self.root / 'decision.json')
        decision.update({
            'status': 'PRELIMINARY',
            'outcome': 'undecided',
            'chosen_option_id': None,
            'leading_option_id': option_id,
            'no_action_reason': 'preliminary',
            'action_gate': 'requires_owner_decision',
        })
        decision['action'] = {
            'type': 'buy', 'option_id': option_id, 'currency': 'UAH',
            'upfront_action_cost': option['cost_model']['upfront_action_cost'],
            'description': 'Owner decides whether to buy after the current availability check.',
        }
        dump(self.root / 'decision.json', decision)
        self._sync_report()

    def _insufficient(self):
        decision = load(self.root / 'decision.json')
        decision.update({
            'status': 'INSUFFICIENT', 'outcome': 'undecided',
            'chosen_option_id': None, 'leading_option_id': None,
            'no_action_reason': 'insufficient', 'action_gate': 'blocked',
            'action': {'type': 'no_action', 'option_id': 'O-003', 'currency': 'UAH',
                       'upfront_action_cost': 0, 'description': 'No purchase-ready option.'},
        })
        dump(self.root / 'decision.json', decision)
        self._sync_report()

    def test_out_of_stock_price_leader_cannot_be_the_buy_target(self):
        self._set_readiness('O-001', availability='out_of_stock', purchase_ready=False,
                            rationale='Current observation says OutOfStock; price remains comparable.')
        self._preliminary_buy('O-001')
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        text = '\n'.join(result['errors'])
        self.assertIn('purchase-ready', text)
        self.assertIn('out_of_stock', text)

        self._set_readiness('O-001', availability='out_of_stock', purchase_ready=False)
        self._preliminary_buy('O-002')
        result = self.validate()
        self.assertEqual(result['errors'], [], result['errors'])
        self.assertEqual(result['decision_status'], 'PRELIMINARY')

    def test_unknown_availability_is_not_purchase_ready(self):
        self._set_readiness('O-001', availability='out_of_stock', purchase_ready=False)
        self._set_readiness('O-002', availability='unknown', availability_freshness='unknown',
                            availability_checked_at=None, purchase_ready=False,
                            rationale='No current check exists for this offer.')
        self._preliminary_buy('O-002')
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertIn('purchase-ready', '\n'.join(result['errors']))

        self._insufficient()
        result = self.validate()
        self.assertEqual(result['errors'], [], result['errors'])
        decision = load(self.root / 'decision.json')
        self.assertIsNone(decision['leading_option_id'])
        self.assertEqual(decision['action']['type'], 'no_action')

    def test_stale_availability_is_not_purchase_ready(self):
        self._set_readiness('O-001', availability='out_of_stock', purchase_ready=False)
        self._set_readiness('O-002', availability_checked_at='2026-11-20T12:00:00Z',
                            availability_freshness='current', purchase_ready=True,
                            rationale='Old observation treated as current by mistake.')
        self._preliminary_buy('O-002')
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertIn('stale', '\n'.join(result['errors']).lower())

        self._set_readiness('O-002', availability_freshness='stale', purchase_ready=False)
        self._insufficient()
        result = self.validate()
        self.assertEqual(result['errors'], [], result['errors'])

    def test_available_option_failing_mandatory_requirement_cannot_lead(self):
        self._set_readiness('O-001', availability='out_of_stock', purchase_ready=False)
        self._set_readiness('O-002', mandatory_requirements='fail', purchase_ready=True,
                            rationale='The offer is in stock but fails a mandatory requirement.')
        self._preliminary_buy('O-002')
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        text = '\n'.join(result['errors'])
        self.assertIn('mandatory_requirements=pass', text)

        self._set_readiness('O-002', mandatory_requirements='fail', purchase_ready=False)
        self._insufficient()
        result = self.validate()
        self.assertEqual(result['errors'], [], result['errors'])

    def test_available_option_passing_requirements_can_be_preliminary_leader(self):
        self._set_readiness('O-001', availability='out_of_stock', purchase_ready=False)
        self._set_readiness('O-002', availability='in_stock', availability_freshness='current',
                            availability_checked_at='2026-11-29T12:00:00Z',
                            mandatory_requirements='pass', purchase_ready=True)
        self._preliminary_buy('O-002')
        result = self.validate()
        self.assertEqual(result['errors'], [], result['errors'])
        self.assertEqual(result['structural_status'], 'PASS')
        decision = load(self.root / 'decision.json')
        self.assertEqual(decision['leading_option_id'], 'O-002')
        self.assertEqual(decision['price_leader_option_id'], 'O-001')
        self.assertEqual(decision['action']['option_id'], 'O-002')
        self.assertEqual(decision['action_gate'], 'requires_owner_decision')

    def test_no_purchase_ready_option_forbids_buy_action(self):
        self._set_readiness('O-001', availability='out_of_stock', purchase_ready=False)
        self._set_readiness('O-002', availability='out_of_stock', purchase_ready=False)
        self._preliminary_buy('O-002')
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertIn('purchase-ready', '\n'.join(result['errors']))

        self._insufficient()
        result = self.validate()
        self.assertEqual(result['errors'], [], result['errors'])
        decision = load(self.root / 'decision.json')
        self.assertIsNone(decision['leading_option_id'])
        self.assertIsNone(decision['chosen_option_id'])
        self.assertEqual(decision['action']['type'], 'no_action')

    def test_price_leader_must_be_cheapest_active_buy_option(self):
        decision = load(self.root / 'decision.json')
        decision['price_leader_option_id'] = 'O-002'
        dump(self.root / 'decision.json', decision)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertIn('price_leader_option_id', '\n'.join(result['errors']))

    def test_build_option_requires_itemized_procurement_and_current_stock(self):
        path = self.root / 'options.json'
        options = load(path)
        source_option = next(row for row in options['options'] if row['option_id'] == 'O-001')
        build_option = json.loads(json.dumps(source_option))
        build_option.update({
            'option_id': 'O-004', 'class': 'build', 'label': 'DIY build from modules',
            'summary': 'Assemble the device from individually procured modules.',
        })
        build_option['cost_model']['procurement_items'] = [{
            'item_id': 'BOM-001', 'name': 'ESP32-S3 controller board', 'quantity': 1,
            'unit': 'piece', 'unit_price_uah': 8999, 'line_total_uah': 8999,
            'seller': 'Retailer A', 'offer_locator': 'https://a.example/test-vacuum-x',
            'source_ids': ['S-001'], 'price_claim_ids': ['C-001'],
            'availability': 'in_stock', 'availability_freshness': 'current',
            'availability_checked_at': NOW, 'availability_claim_ids': ['C-001'],
            'mandatory': True, 'notes': 'Synthetic fixture item; amount matches aggregate purchase component.',
        }]
        build_option['cost_model']['procurement_completeness'] = 'complete'
        options['options'].append(build_option)
        dump(path, options)
        result = self.validate()
        self.assertEqual(result['errors'], [], result['errors'])

        build_option['cost_model']['procurement_items'][0]['availability'] = 'unknown'
        build_option['cost_model']['procurement_items'][0]['availability_freshness'] = 'unknown'
        build_option['cost_model']['procurement_items'][0]['availability_checked_at'] = None
        build_option['cost_model']['procurement_items'][0]['availability_claim_ids'] = []
        dump(path, options)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertTrue(any('procurement item' in error for error in result['errors']), result['errors'])

    def test_build_procurement_line_total_must_match_aggregate_purchase(self):
        path = self.root / 'options.json'
        options = load(path)
        source_option = next(row for row in options['options'] if row['option_id'] == 'O-001')
        build_option = json.loads(json.dumps(source_option))
        build_option.update({'option_id': 'O-004', 'class': 'build', 'label': 'DIY build', 'summary': 'Itemized build.'})
        build_option['cost_model']['procurement_items'] = [{
            'item_id': 'BOM-001', 'name': 'Controller board', 'quantity': 1, 'unit': 'piece',
            'unit_price_uah': 100, 'line_total_uah': 100, 'seller': 'Retailer A',
            'offer_locator': 'https://a.example/test-vacuum-x', 'source_ids': ['S-001'],
            'price_claim_ids': ['C-001'], 'availability': 'in_stock', 'availability_freshness': 'current',
            'availability_checked_at': NOW, 'availability_claim_ids': ['C-001'],
            'mandatory': True, 'notes': 'Fixture item deliberately mismatches the aggregate purchase amount.',
        }]
        build_option['cost_model']['procurement_completeness'] = 'complete'
        options['options'].append(build_option)
        dump(path, options)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertTrue(any('must equal aggregate purchase component' in error for error in result['errors']), result['errors'])

    def test_build_option_current_stock_timestamp_is_checked_for_staleness(self):
        path = self.root / 'options.json'
        options = load(path)
        source_option = next(row for row in options['options'] if row['option_id'] == 'O-001')
        build_option = json.loads(json.dumps(source_option))
        build_option.update({'option_id': 'O-004', 'class': 'build', 'label': 'DIY build', 'summary': 'Stale stock fixture.'})
        build_option['purchase_readiness']['availability_checked_at'] = '2020-01-01T00:00:00Z'
        build_option['cost_model']['procurement_items'] = [{
            'item_id': 'BOM-001', 'name': 'Controller board', 'quantity': 1, 'unit': 'piece',
            'unit_price_uah': 8999, 'line_total_uah': 8999, 'seller': 'Retailer A',
            'offer_locator': 'https://a.example/test-vacuum-x', 'source_ids': ['S-001'],
            'price_claim_ids': ['C-001'], 'availability': 'in_stock', 'availability_freshness': 'current',
            'availability_checked_at': NOW, 'availability_claim_ids': ['C-001'],
            'mandatory': True, 'notes': 'Fixture item with current stock; option-level check is stale.',
        }]
        build_option['cost_model']['procurement_completeness'] = 'complete'
        options['options'].append(build_option)
        dump(path, options)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertTrue(any('options.O-004.purchase_readiness.availability is stale' in error for error in result['errors']), result['errors'])


class AnalysisModeTests(unittest.TestCase):
    def setUp(self):
        self.root = make_test_root('analysis-mode')
        build_analysis(self.root)
        refresh_manifest(self.root)

    def tearDown(self):
        cleanup_test_root(self.root)

    def validate(self):
        refresh_manifest(self.root)
        return validate_archive(self.root)

    def set_schema(self, schema_version):
        for name in ("manifest.json", "brief.json", "coverage.json", "options.json", "decision.json"):
            path = self.root / name
            value = load(path)
            value["schema_version"] = schema_version
            dump(path, value)

    def test_schema_2_1_analysis_features_are_preserved(self):
        self.set_schema("2.1")
        result = self.validate()
        self.assertEqual(result["schema_version"], "2.1")
        self.assertEqual(result["final_gate"], "PASS", result["errors"])
        self.assertEqual(result["decision_status"], "FINAL")
        self.assertEqual(result["action_gate"], "blocked")

    def test_analysis_with_empty_options_passes(self):
        result = self.validate()
        self.assertEqual(result['final_gate'], 'PASS', result['errors'])
        self.assertEqual(result['decision_status'], 'FINAL')
        self.assertEqual(result['action_gate'], 'blocked')
        self.assertEqual(result['counts']['options'], 0)

    def test_analysis_preliminary_keeps_analysis_contract_without_a_leader(self):
        decision = load(self.root / 'decision.json')
        decision['status'] = 'PRELIMINARY'
        dump(self.root / 'decision.json', decision)
        report_path = self.root / 'report.md'
        report_path.write_text(report_path.read_text(encoding='utf-8') + '\nstatus=PRELIMINARY\n', encoding='utf-8')
        result = self.validate()
        self.assertEqual(result['final_gate'], 'PARTIAL', result['errors'])
        self.assertEqual(result['decision_status'], 'PRELIMINARY')
        self.assertEqual(result['action_gate'], 'blocked')

    def test_analysis_empty_options_requires_reason(self):
        options = load(self.root / 'options.json')
        options.pop('comparison_not_applicable_reason')
        dump(self.root / 'options.json', options)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertIn('comparison_not_applicable_reason', '\n'.join(result['errors']))

    def test_analysis_cannot_buy_or_choose(self):
        decision = load(self.root / 'decision.json')
        decision['chosen_option_id'] = 'O-001'
        decision['action'] = {
            'type': 'buy', 'option_id': 'O-001', 'currency': 'UAH',
            'upfront_action_cost': 100, 'description': 'Not allowed in analysis.',
        }
        dump(self.root / 'decision.json', decision)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        errors = '\n'.join(result['errors'])
        self.assertIn('analysis requires chosen_option_id=null', errors)
        self.assertIn('analysis requires action=no_action', errors)

    def test_analysis_cannot_set_allowed_gate(self):
        decision = load(self.root / 'decision.json')
        decision['action_gate'] = 'allowed'
        dump(self.root / 'decision.json', decision)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertIn('analysis requires action_gate=blocked', '\n'.join(result['errors']))

    def test_analysis_can_record_technical_option_without_cost(self):
        options = load(self.root / 'options.json')
        options['options'] = [{
            'option_id': 'O-001', 'class': 'build', 'status': 'shortlisted',
            'label': 'Cellular GNSS architecture', 'summary': 'Technical alternative, not a purchase offer.',
            'key_claim_ids': ['C-001'], 'unknown_ids': [], 'attributes': [],
        }]
        dump(self.root / 'options.json', options)
        result = self.validate()
        self.assertEqual(result['errors'], [], result['errors'])
        self.assertEqual(result['counts']['options'], 1)

    def test_action_mode_still_rejects_empty_options(self):
        cleanup_test_root(self.root)
        self.root = make_test_root('action-empty-options')
        build(self.root)
        options = load(self.root / 'options.json')
        options['options'] = []
        options.pop('currency', None)
        dump(self.root / 'options.json', options)
        result = self.validate()
        self.assertEqual(result['final_gate'], 'BLOCKED')
        self.assertIn('at least three active options', '\n'.join(result['errors']))


if __name__ == '__main__':
    unittest.main()

