from __future__ import annotations
import hashlib
import json
from pathlib import Path

NOW = '2026-11-29T12:00:00Z'


def dump_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def dump_jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(''.join(json.dumps(row, ensure_ascii=False) + '\n' for row in rows), encoding='utf-8')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def unknowns_table(unknowns, heading='## 6. Неизвестное, противоречия и ограничения'):
    """Render the canonical schema 2.2 Unknowns table from canonical registry rows."""
    lines = [
        heading,
        '',
        '| Unknown ID | Вопрос / конфликт | Влияние | Что разрешит | Статус |',
        '|---|---|---|---|---|',
    ]
    for row in unknowns:
        lines.append(
            f'| {row["unknown_id"]} | {row["question"]} | see section 5 | owner follow-up | {row["status"]} |'
        )
    return '\n'.join(lines) + '\n\n'


def build(root: Path) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    (root / 'raw' / 'inputs').mkdir(parents=True, exist_ok=True)
    (root / 'raw' / 'sources').mkdir(parents=True, exist_ok=True)
    (root / 'analysis').mkdir(parents=True, exist_ok=True)
    (root / 'reviews').mkdir(parents=True, exist_ok=True)
    source_text = {
        'S-001': 'Retailer A\nModel: Test Vacuum X\nPrice: 8,999 UAH\nStock: in stock\nCaptured: 2026-11-29\n',
        'S-002': 'Retailer B\nModel: Test Vacuum X\nPrice: 9,299 UAH\nStock: in stock\nCaptured: 2026-11-29\n',
        'S-003': 'Manufacturer specification\nTest Vacuum X\nSuction: 13,000 Pa\nNoise: 60 dB(A)\nWarranty: 24 months\n',
    }
    artifacts = {}
    for sid, text in source_text.items():
        path = root / 'raw' / 'sources' / (sid + '.txt')
        path.write_text(text, encoding='utf-8')
        artifacts[sid] = path.relative_to(root).as_posix()
    raw = root / 'raw' / 'inputs' / 'IN-001.txt'
    raw.write_text('Pick a quiet robot vacuum under 15,000 UAH.', encoding='utf-8')
    sources = [
        {'source_id': 'S-001', 'title': 'Retailer A live offer', 'locator': 'https://a.example/test-vacuum-x', 'scope': 'Price, stock', 'access_method': 'web_fetch', 'captured_at': NOW, 'retrieval_status': 'ok', 'coverage': 'partial', 'source_type': 'retailer', 'authority': 'secondary', 'independence_group': 'retailer-a', 'artifact_path': artifacts['S-001'], 'artifact_sha256': sha(root / artifacts['S-001']), 'capture_policy': 'verbatim text capture', 'query_or_request': 'model page', 'freshness_status': 'current'},
        {'source_id': 'S-002', 'title': 'Retailer B live offer', 'locator': 'https://b.example/test-vacuum-x', 'scope': 'Price, stock', 'access_method': 'web_fetch', 'captured_at': NOW, 'retrieval_status': 'ok', 'coverage': 'partial', 'source_type': 'retailer', 'authority': 'secondary', 'independence_group': 'retailer-b', 'artifact_path': artifacts['S-002'], 'artifact_sha256': sha(root / artifacts['S-002']), 'capture_policy': 'verbatim text capture', 'query_or_request': 'model page', 'freshness_status': 'current'},
        {'source_id': 'S-003', 'title': 'Manufacturer specification', 'locator': 'https://manufacturer.example/test-vacuum-x/spec', 'scope': 'Suction, noise, warranty', 'access_method': 'web_fetch', 'captured_at': NOW, 'retrieval_status': 'ok', 'coverage': 'partial', 'source_type': 'manufacturer', 'authority': 'primary', 'independence_group': 'manufacturer-x', 'artifact_path': artifacts['S-003'], 'artifact_sha256': sha(root / artifacts['S-003']), 'capture_policy': 'verbatim text capture', 'query_or_request': 'specification page', 'freshness_status': 'current'},
    ]
    evidence = [
        {'evidence_id': 'E-001', 'source_id': 'S-001', 'kind': 'offer', 'locator': 'Price line', 'excerpt_or_observation': 'Price: 8,999 UAH; stock: in stock.', 'context': 'Retailer page captured on 2026-11-29.', 'captured_at': NOW, 'applicability': {'status': 'current', 'region': 'UA'}, 'price': 8999, 'currency': 'UAH'},
        {'evidence_id': 'E-002', 'source_id': 'S-002', 'kind': 'offer', 'locator': 'Price line', 'excerpt_or_observation': 'Price: 9,299 UAH; stock: in stock.', 'context': 'Retailer page captured on 2026-11-29.', 'captured_at': NOW, 'applicability': {'status': 'current', 'region': 'UA'}, 'price': 9299, 'currency': 'UAH'},
        {'evidence_id': 'E-003', 'source_id': 'S-003', 'kind': 'quote', 'locator': 'Specification table', 'excerpt_or_observation': 'Suction 13,000 Pa; noise 60 dB(A); warranty 24 months.', 'context': 'Manufacturer specification page.', 'captured_at': NOW, 'applicability': {'status': 'current', 'region': 'UA'}},
    ]
    reviews = {}
    checks = {
        'source_reopened': True,
        'exact_locator_checked': True,
        'scope_version_checked': True,
        'quote_or_observation_matches': True,
        'counter_evidence_search': True,
        'numbers_units_rechecked': True,
    }
    claims = [
        {'claim_id': 'C-001', 'type': 'FACT', 'status': 'VERIFIED', 'statement': 'Test Vacuum X has current Ukrainian offers between 8,999 and 9,299 UAH on 2026-11-29.', 'scope': 'Two retailers, model page, 2026-11-29', 'origin': 'external', 'method': 'observed', 'decision_relevant': True, 'numeric_claim': True, 'evidence_ids': ['E-001', 'E-002'], 'applicability': {'status': 'current', 'region': 'UA'}, 'verification': {'mode': 'internal_reviewer', 'reviewer_id': 'review-agent', 'review_session_id': 'fresh-review-session', 'reviewer_relationship': 'internal', 'execution_mode': 'fresh_context', 'review_artifact_path': 'reviews/C-001.json', 'checked_at': NOW, 'checks': dict(checks)}},
        {'claim_id': 'C-002', 'type': 'FACT', 'status': 'VERIFIED', 'statement': 'The manufacturer specifies 13,000 Pa, 60 dB(A) and a 24-month warranty for Test Vacuum X.', 'scope': 'Manufacturer specification page', 'origin': 'external', 'method': 'reported', 'decision_relevant': True, 'numeric_claim': True, 'evidence_ids': ['E-003'], 'applicability': {'status': 'current'}, 'verification': {'mode': 'internal_reviewer', 'reviewer_id': 'review-agent', 'review_session_id': 'fresh-review-session', 'reviewer_relationship': 'internal', 'execution_mode': 'fresh_context', 'review_artifact_path': 'reviews/C-002.json', 'checked_at': NOW, 'checks': dict(checks)}},
        {'claim_id': 'C-003', 'type': 'INFERENCE', 'status': 'VERIFIED', 'statement': 'The estimated three-year TCO of Test Vacuum X is 14,996 UAH under the stated consumable assumptions.', 'scope': 'Pilot scenario, Ukraine, 2026-11-29', 'origin': 'agent', 'method': 'calculated', 'decision_relevant': True, 'numeric_claim': True, 'evidence_ids': ['E-001', 'E-002'], 'reasoning': 'Purchase price 8,999 UAH plus three annual consumable allowances of 1,999 UAH; no energy or repair cost is asserted.', 'applicability': {'status': 'current', 'region': 'UA'}, 'verification': {'mode': 'internal_reviewer', 'reviewer_id': 'review-agent', 'review_session_id': 'fresh-review-session', 'reviewer_relationship': 'internal', 'execution_mode': 'fresh_context', 'review_artifact_path': 'reviews/C-003.json', 'checked_at': NOW, 'checks': dict(checks)}},
    ]
    for claim in claims:
        review = {'claim_id': claim['claim_id'], 'claim_statement': claim['statement'], 'claim_scope': claim['scope'], 'evidence_ids': list(claim['evidence_ids']), 'reviewer_id': 'review-agent', 'reviewer_session_id': 'fresh-review-session', 'reviewer_mode': 'internal_reviewer', 'reviewer_relationship': 'internal', 'execution_mode': 'fresh_context', 'decision': 'confirm', 'checked_at': NOW, 'checks': dict(checks), 'independent_source_ids': ['S-001', 'S-002'] if claim['claim_id'] in {'C-001', 'C-003'} else ['S-003'], 'independent_evidence_ids': claim['evidence_ids']}
        dump_json(root / 'reviews' / (claim['claim_id'] + '.json'), review)
        reviews[claim['claim_id']] = review
    unknowns = [
        {'unknown_id': 'U-001', 'type': 'unknown', 'question': 'Is long-term repair support in Ukraine adequate after year three?', 'status': 'open', 'priority': 'medium', 'blocking': {'scope': 'none', 'ids': []}, 'include_in_report': True},
        {'unknown_id': 'U-002', 'type': 'unknown', 'question': 'What manual cleaning consumables, equipment and time would the no-purchase baseline require?', 'status': 'open', 'priority': 'medium', 'blocking': {'scope': 'none', 'ids': []}, 'include_in_report': True},
    ]
    options = {'schema_version': '2.2', 'currency': 'UAH', 'options': [
        {'option_id': 'O-001', 'class': 'buy', 'status': 'shortlisted', 'label': 'Test Vacuum X', 'summary': 'Quiet 13,000 Pa model; best value in this synthetic fixture.', 'key_claim_ids': ['C-001', 'C-002', 'C-003'], 'unknown_ids': ['U-001'], 'purchase_readiness': {'availability': 'in_stock', 'availability_checked_at': NOW, 'availability_freshness': 'current', 'availability_claim_ids': ['C-001'], 'mandatory_requirements': 'pass', 'mandatory_requirement_claim_ids': ['C-002'], 'purchase_ready': True, 'rationale': 'Retailer offer is current and the declared specification satisfies the mandatory brief.'}, 'attributes': [{'name': 'noise', 'value': 60, 'unit': 'dB(A)', 'status': 'known', 'explanation': 'Manufacturer declared value; not a home measurement.'}], 'cost_model': {'currency': 'UAH', 'price_uah': 8999, 'upfront_action_cost': 8999, 'tco_1y': 10998, 'tco_3y': 14996, 'tco_completeness': 'complete', 'tco_components': [{'name': 'purchase', 'kind': 'purchase', 'amount': 8999, 'period': 'once', 'basis': 'lowest current offer'}, {'name': 'consumables', 'kind': 'consumables', 'amount': 1999, 'period': 'per_year', 'basis': 'filter and brush allowance'}], 'tco_assumptions': ['one filter and one brush set per year', 'no energy or repair cost asserted'], 'unknown_cost_ids': [], 'tco_basis': 'purchase plus three annual consumable allowances'}},
        {'option_id': 'O-002', 'class': 'buy', 'status': 'shortlisted', 'label': 'Premium alternative', 'summary': 'Higher upfront price with the same core specification.', 'key_claim_ids': ['C-002'], 'unknown_ids': [], 'purchase_readiness': {'availability': 'in_stock', 'availability_checked_at': NOW, 'availability_freshness': 'current', 'availability_claim_ids': ['C-001'], 'mandatory_requirements': 'pass', 'mandatory_requirement_claim_ids': ['C-002'], 'purchase_ready': True, 'rationale': 'Retailer offer is current and the declared specification satisfies the mandatory brief.'}, 'cost_model': {'currency': 'UAH', 'price_uah': 11999, 'upfront_action_cost': 11999, 'tco_1y': 13998, 'tco_3y': 17996, 'tco_completeness': 'complete', 'tco_components': [{'name': 'purchase', 'kind': 'purchase', 'amount': 11999, 'period': 'once', 'basis': 'retailer offer'}, {'name': 'consumables', 'kind': 'consumables', 'amount': 1999, 'period': 'per_year', 'basis': 'same allowance'}], 'tco_assumptions': ['same consumable allowance'], 'unknown_cost_ids': [], 'tco_basis': 'purchase plus consumables'}},
        {'option_id': 'O-003', 'class': 'do_nothing', 'status': 'shortlisted', 'label': 'Do nothing now', 'summary': 'No purchase; keep the existing cleaning process. Cash outlay is zero, but effort and consumables are not measured.', 'key_claim_ids': [], 'unknown_ids': ['U-002'], 'attributes': [{'name': 'noise', 'value': None, 'unit': 'dB(A)', 'status': 'unknown', 'explanation': 'No robot is purchased; household/manual cleaning noise was not measured and is not a 0 dB performance claim.'}], 'cost_model': {'currency': 'UAH', 'price_uah': 0, 'upfront_action_cost': 0, 'tco_1y': None, 'tco_3y': None, 'tco_completeness': 'unknown', 'tco_components': [{'name': 'no purchase', 'kind': 'purchase', 'amount': 0, 'period': 'once', 'basis': 'no device is purchased'}, {'name': 'manual cleaning consumables and effort', 'kind': 'other', 'period': 'once', 'unknown_id': 'U-002', 'basis': 'not measured; explicit unknown rather than zero'}], 'tco_assumptions': ['no device is purchased', 'manual cleaning consumables, equipment and effort are unknown'], 'unknown_cost_ids': ['U-002'], 'tco_basis': 'cash outlay zero; total ownership cost unknown, not a numeric zero-cost advantage'}},
    ]}
    decision = {'schema_version': '2.2', 'decision_id': 'DEC-001', 'created_at': NOW, 'updated_at': NOW, 'status': 'FINAL', 'mode': 'action', 'outcome': 'buy', 'chosen_option_id': 'O-001', 'leading_option_id': None, 'price_leader_option_id': 'O-001', 'no_action_reason': None, 'action_gate': 'requires_owner_decision', 'blocking_unknown_ids': [], 'claim_ids': ['C-001', 'C-002', 'C-003'], 'conditions': [{'condition_id': 'K-001', 'text': 'Owner approves the purchase.', 'status': 'open', 'verification': 'explicit owner confirmation', 'owner_required': True}, {'condition_id': 'K-002', 'text': 'Price and stock are rechecked immediately before buying.', 'status': 'open', 'verification': 'dated retailer capture', 'owner_required': False}], 'residual_risks': ['Actual noise in the owner apartment is not measured.'], 'action': {'type': 'buy', 'option_id': 'O-001', 'currency': 'UAH', 'upfront_action_cost': 8999, 'description': 'Owner decides whether to buy.'}, 'decision_right': {'level': 'D1', 'authority': 'agent', 'rationale': 'Owner asked the agent to choose a model.', 'owner_input_id': 'IN-001'}, 'action_authority': {'level': 'D2', 'authority': 'owner', 'rationale': 'The purchase itself is owner-only.'}, 'summary': 'Test Vacuum X is the chosen value option; purchase requires owner approval.'}
    brief = {'schema_version': '2.2', 'brief_version': 1, 'research_id': 'EH-PILOT-001', 'created_at': NOW, 'updated_at': NOW, 'story_raw': {'input_id': 'IN-001'}, 'need_statement': 'Choose a quiet robot vacuum for a 60 m2 apartment with a cat.', 'target': {'name': 'Test Vacuum X'}, 'objective': 'Compare current Ukrainian offers and recommend a purchase.', 'owner_inputs': [{'input_id': 'IN-001', 'kind': 'initial_brief', 'received_at': NOW, 'language': 'en', 'raw_path': 'raw/inputs/IN-001.txt', 'raw_sha256': sha(raw), 'bytes': raw.stat().st_size, 'verbatim': True, 'extraction': None, 'question_id': None, 'answer_type': None, 'answer_value': None, 'delegation': {'level': 'D1', 'scope': 'choose_model', 'bounds': ['purchase remains D2'], 'owner_input_id': 'IN-001'}, 'risk_acceptance': None, 'directive': None, 'supersedes': None, 'batch_id': 'B-001', 'affected_ids': ['need_statement'], 'impact_id': None}], 'fields': {'budget': 15000, 'currency': 'UAH', 'region': 'UA', 'room_area_m2': 60, 'has_pets': True}, 'constraints': ['budget <= 15000 UAH', 'quiet operation'], 'success_criteria': ['compare at least three active options', 'show 1-year and 3-year TCO'], 'risk': {'class': 'R2', 'rationale': 'Ready-made consumer device; no safety or legal decision.', 'evidence_regime': 'E2', 'safety_or_legal': False, 'risk_authority': 'owner', 'confirmed_by': 'owner'}, 'thresholds': {'status': 'unconfigured', 'p0_purchase': None, 'p1_purchase': None, 'r2_financial': None, 'r3_financial': None}, 'status': 'decision_ready'}
    coverage = {'schema_version': '2.2', 'questions': [
        {'question_id': 'Q-001', 'question': 'What does the owner need?', 'priority': 'critical', 'applicability': 'applicable', 'status': 'PASS', 'criterion': 'Need and constraints are explicit', 'bar': 'budget, room, pet and quiet requirement recorded', 'source_ids': ['S-001', 'S-002'], 'evidence_ids': ['E-001', 'E-002'], 'claim_ids': ['C-001']},
        {'question_id': 'Q-002', 'question': 'Which option leads on value and fit?', 'priority': 'critical', 'applicability': 'applicable', 'status': 'PASS', 'criterion': 'At least three options compared', 'bar': 'two purchase options plus do_nothing', 'source_ids': ['S-001', 'S-002', 'S-003'], 'evidence_ids': ['E-001', 'E-002', 'E-003'], 'claim_ids': ['C-001', 'C-002', 'C-003']},
    ], 'owner_questions': []}
    manifest = {'schema_version': '2.2', 'validator_version': '2.5.0', 'skill_version': '1.8.0', 'research_id': 'EH-PILOT-001', 'researcher_id': 'researcher', 'target': {'name': 'Test Vacuum X'}, 'created_at': NOW, 'updated_at': NOW, 'research_status': 'COMPLETE', 'profile': 'P2', 'support_scope': 'P2_READY_DEVICE_PILOT', 'progress': {'stage': 'S6', 'completed_steps': ['S0', 'S1', 'S2', 'S3', 'S4', 'S5', 'S6'], 'remaining_steps': [], 'next_action': {'type': 'owner_decision', 'description': 'Owner decides whether to buy.'}, 'waiting_for_user': None, 'last_impact_id': None, 'stale_evidence_ids': [], 'updated_at': NOW}, 'pipeline': [], 'artifacts': []}
    report = (
        '# Report\n\n## 0. Краткий ответ\n\nDEC-001 is FINAL; chosen O-001; action_gate requires_owner_decision.\n\n'
        '## 1. Главный вывод\n\nO-001 leads.\n\n'
        '## 2. Паспорт объекта и границы исследования\n\nPilot.\n\n'
        '## 3. Методика и фактическое покрытие\n\nTwo offers and one manufacturer page.\n\n'
        '## 4. Подтверждённые факты и доказательства\n\nPrices and specifications.\n\n'
        '## 5. Анализ, выводы и практический результат\n\nTCO comparison.\n\n'
        + unknowns_table(unknowns) +
        '\n## 7. Контроль выполнения и финальная валидация\n\nPending validation.\n\n'
        '## 8. Решение\n\nChosen O-001; purchase remains D2.\n'
    )
    dump_json(root / 'brief.json', brief)
    dump_json(root / 'coverage.json', coverage)
    dump_json(root / 'options.json', options)
    dump_json(root / 'decision.json', decision)
    dump_json(root / 'manifest.json', manifest)
    dump_jsonl(root / 'sources.jsonl', sources)
    dump_jsonl(root / 'evidence.jsonl', evidence)
    dump_jsonl(root / 'claims.jsonl', claims)
    dump_jsonl(root / 'unknowns.jsonl', unknowns)
    dump_json(root / 'tool-preflight.json', {'platform': 'test-harness', 'checked_at': NOW, 'capabilities': [{'capability': 'python3', 'required': True, 'status': 'AVAILABLE_VERIFIED', 'verification_method': 'python --version', 'observed_result': 'Python 3.12'}]})
    (root / 'README.md').write_text('# Demo P2 archive\n', encoding='utf-8')
    (root / 'plan.md').write_text('# Plan\nCompare offers and build a decision.\n', encoding='utf-8')
    (root / 'analysis' / 'comparison.md').write_text('# Comparison\nO-001 is cheaper.\n', encoding='utf-8')
    (root / 'report.md').write_text(report, encoding='utf-8')
    return root


def build_analysis(root: Path) -> Path:
    """Build a minimal pure-analysis archive with no commercial options."""
    build(root)
    options = {
        'schema_version': '2.2',
        'research_id': 'EH-PILOT-001',
        'observed_at': NOW,
        'comparison_not_applicable_reason': 'Pure engineering analysis; no commercial alternatives are being ranked.',
        'options': [],
    }
    dump_json(root / 'options.json', options)

    decision = json.loads((root / 'decision.json').read_text(encoding='utf-8'))
    decision.update({
        'status': 'FINAL',
        'mode': 'analysis',
        'outcome': 'inform',
        'chosen_option_id': None,
        'leading_option_id': None,
        'price_leader_option_id': None,
        'no_action_reason': 'analysis',
        'action_gate': 'blocked',
        'blocking_unknown_ids': [],
        'conditions': [],
        'claim_ids': ['C-001', 'C-002'],
        'residual_risks': ['No physical teardown or measurement was performed.'],
        'summary': 'The engineering object is explained without a purchase decision.',
        'action': {
            'type': 'no_action',
            'option_id': None,
            'currency': None,
            'upfront_action_cost': 0,
            'description': 'Analysis only; no action is requested.',
        },
        'decision_right': {'level': 'D0', 'authority': 'agent', 'rationale': 'Research and explanation only.'},
        'action_authority': {'level': 'D0', 'authority': 'agent', 'rationale': 'No practical action is proposed.'},
    })
    dump_json(root / 'decision.json', decision)

    brief = json.loads((root / 'brief.json').read_text(encoding='utf-8'))
    brief['need_statement'] = 'Explain the engineering object and its viable architectures.'
    brief['objective'] = 'Produce a traceable engineering analysis, not a purchase ranking.'
    brief['fields'] = {'region': 'UA'}
    brief['constraints'] = ['No purchase or action is requested.']
    brief['success_criteria'] = ['Explain the object and its subsystems.']
    dump_json(root / 'brief.json', brief)

    manifest = json.loads((root / 'manifest.json').read_text(encoding='utf-8'))
    manifest['support_scope'] = 'P2_ENGINEERING_ANALYSIS'
    manifest['target'] = {'name': 'Engineering object'}
    manifest['progress']['next_action'] = {'type': 'report', 'description': 'Deliver the engineering analysis.'}
    dump_json(root / 'manifest.json', manifest)

    unknowns = [json.loads(line) for line in (root / 'unknowns.jsonl').read_text(encoding='utf-8').splitlines() if line.strip()]
    (root / 'report.md').write_text(
        '# Report\n\n## 0. Краткий ответ\n\nDEC-001 is FINAL, mode=analysis, action_gate=blocked.\n\n'
        '## 1. Главный вывод\n\nEngineering explanation only.\n\n'
        '## 2. Паспорт объекта и границы исследования\n\nConceptual analysis.\n\n'
        '## 3. Методика и фактическое покрытие\n\nPublic specifications.\n\n'
        '## 4. Подтверждённые факты и доказательства\n\nC-001 and C-002.\n\n'
        '## 5. Анализ, выводы и практический результат\n\nSubsystems and constraints.\n\n'
        + unknowns_table(unknowns) +
        '## 7. Контроль выполнения и финальная валидация\n\nAnalysis complete.\n\n'
        '## 8. Решение\n\nNo action; analysis only.\n',
        encoding='utf-8',
    )
    return root

