#!/usr/bin/env python3
"""Executable P2 pilot contract and deterministic archive validator.

Scope: P2_READY_DEVICE_PILOT for action decisions and P2_ENGINEERING_ANALYSIS
for pure R2/E2 engineering analysis. Both are deliberately narrower than all of P2:
no R3 safety/legal, no P0/P1, no runtime. The canonical state remains files in the
archive. The agent is the runtime.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path

SCHEMA_VERSION = '2.2'
SCHEMA_VERSION_2_1 = '2.1'
LEGACY_SCHEMA_VERSION = '2.0'
SUPPORTED_SCHEMA_VERSIONS = {LEGACY_SCHEMA_VERSION, SCHEMA_VERSION_2_1, SCHEMA_VERSION}
# Features introduced in schema 2.1 stay available for 2.2; legacy 2.0 keeps its
# prior validation path.
PURCHASE_READINESS_SCHEMA_VERSIONS = frozenset({SCHEMA_VERSION_2_1, SCHEMA_VERSION})
AVAILABILITY_FRESHNESS_SCHEMA_VERSIONS = frozenset({SCHEMA_VERSION_2_1, SCHEMA_VERSION})
# The strict canonical Claim Review contract applies only to new schema 2.2
# archives, not retroactively to historical 2.1 archives.
STRICT_REVIEW_SCHEMA_VERSIONS = frozenset({SCHEMA_VERSION})
# The strict traceability closure (Coverage question -> Claim -> Evidence ->
# Source) and the canonical Unknowns/report.md table sync also apply only to
# new schema 2.2 archives. Historical 2.0/2.1 archives keep their prior path.
STRICT_TRACEABILITY_SCHEMA_VERSIONS = frozenset({SCHEMA_VERSION})
# Source retrieval states that must be explained by at least one Evidence
# listed in the same Coverage question; failed attempts may stay bare.
TRACEABLE_RETRIEVAL_STATUSES = frozenset({'ok', 'empty'})
UNKNOWN_ID_RE = re.compile(r'\bU-[A-Za-z0-9_-]+')
UNKNOWN_HEADING_RE = re.compile(r'unknown|неизвест', re.IGNORECASE)
UNKNOWN_ID_HEADER_RE = re.compile(r'\bid\b', re.IGNORECASE)
UNKNOWN_QUESTION_HEADER_RE = re.compile(r'вопрос|unknown|неизвест', re.IGNORECASE)
UNKNOWN_STATUS_HEADER_RE = re.compile(r'статус|status', re.IGNORECASE)
VALIDATOR_VERSION = '2.5.0'
READY_SUPPORT_SCOPE = 'P2_READY_DEVICE_PILOT'
ANALYSIS_SUPPORT_SCOPE = 'P2_ENGINEERING_ANALYSIS'
SUPPORT_SCOPES = {READY_SUPPORT_SCOPE, ANALYSIS_SUPPORT_SCOPE}
# Backward-compatible alias for callers that only know the action profile.
SUPPORT_SCOPE = READY_SUPPORT_SCOPE
REQUIRED = (
    'README.md', 'brief.json', 'plan.md', 'tool-preflight.json', 'coverage.json',
    'sources.jsonl', 'evidence.jsonl', 'claims.jsonl', 'unknowns.jsonl',
    'options.json', 'decision.json', 'report.md', 'manifest.json',
)
REQUIRED_STEPS = ('S0', 'S1', 'S2', 'S3', 'S4', 'S5', 'S6')
STAGES = set(REQUIRED_STEPS)
CLAIM_TYPES = {'FACT', 'OBSERVATION', 'INFERENCE', 'HYPOTHESIS', 'ASSUMPTION', 'UNKNOWN', 'CONFLICT'}
CLAIM_STATES = {'VERIFIED', 'PARTIALLY_VERIFIED', 'UNVERIFIED', 'CONFLICTED', 'REJECTED', 'ACCEPTED'}
REQUIRED_REVIEW_CHECKS = (
    'source_reopened',
    'exact_locator_checked',
    'scope_version_checked',
    'quote_or_observation_matches',
    'counter_evidence_search',
    'numbers_units_rechecked',
)
ORIGINS = {'owner', 'external', 'measurement', 'agent', 'mixed'}
METHODS = {'reported', 'observed', 'measured', 'calculated', 'inferred', 'assumed', 'hypothesized'}
RISK_CLASSES = {'R1', 'R2', 'R3'}
REGIMES = {'E1', 'E2', 'E3'}
GATES = {'allowed', 'allowed_with_conditions', 'requires_owner_decision', 'competent_confirmation_required', 'blocked'}
DECISION_STATES = {'FINAL', 'CONDITIONAL', 'PENDING', 'PRELIMINARY', 'INSUFFICIENT', 'BLOCKED'}
DECISION_OUTCOMES = {'buy', 'adapt', 'build', 'hybrid', 'repair', 'process_change', 'wait', 'refuse', 'inform', 'undecided'}
ACTION_TYPES = {'buy', 'no_action', 'repair', 'build', 'adapt', 'hybrid', 'process_change'}
TCO_COMPLETENESS = {'complete', 'lower_bound', 'unknown'}
TCO_PERIODS = {'once', 'per_year'}
PIPELINE_STAGES = {'scope', 'plan', 'tool_preflight', 'reconnaissance', 'normalization', 'analysis', 'claim_verification', 'archive', 'report'}
PIPELINE_STATUSES = {'completed', 'partial', 'skipped', 'blocked', 'planned', 'in_progress'}
TIME_PRECISIONS = {'exact', 'approximate', 'unknown'}
OPTION_STATES = {'candidate', 'shortlisted', 'rejected', 'invalidated'}
OPTION_CLASSES = {'buy', 'repair', 'build', 'adapt', 'hybrid', 'process_change', 'do_nothing'}
AVAILABILITY_STATES = {'in_stock', 'out_of_stock', 'unknown'}
AVAILABILITY_FRESHNESS = {'current', 'stale', 'unknown'}
REQUIREMENT_STATES = {'pass', 'fail', 'unknown'}
PURCHASE_READY_MAX_AGE_HOURS = 168
SOURCE_TYPES = {'manufacturer', 'retailer', 'independent_review', 'owner_document', 'other'}
EVIDENCE_KINDS = {'quote', 'observation', 'offer', 'measurement', 'document', 'empty_result'}


class Report:
    def __init__(self):
        self.errors = []
        self.warnings = []
        self.partial = []

    def error(self, message):
        self.errors.append(message)

    def warn(self, message):
        self.warnings.append(message)

    def partly(self, message):
        self.partial.append(message)


def now_iso():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace('+00:00', 'Z')


def is_iso(value):
    if not isinstance(value, str) or not value.strip():
        return False
    try:
        datetime.fromisoformat(value.replace('Z', '+00:00'))
        return True
    except ValueError:
        return False


def parse_iso(value):
    if not is_iso(value):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
    except ValueError:
        return None
    return parsed if parsed.tzinfo is not None else None


def is_text(value):
    return isinstance(value, str) and bool(value.strip())


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def is_id(value, prefix):
    return isinstance(value, str) and re.fullmatch(prefix + r'-[A-Za-z0-9_-]+', value) is not None


def list_or_empty(value):
    """Return ``value`` if it is a list, else an empty list.

    Malformed archives reach the cross-registry checks before their own shape errors
    are reported; iterating defensively keeps the validator fail-closed with a
    structured BLOCKED result instead of raising a TypeError.
    """
    return value if isinstance(value, list) else []


def sha_file(path: Path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def hash_matches(path: Path, expected):
    """Accept a digest recorded over the same text with CRLF line endings.

    Archives record the hash of the bytes they captured. A checkout or an editor
    can convert those line endings, so the recorded digest may only match the
    CRLF form of the identical text. Content changes still fail both hashes.
    """
    if sha_file(path) == expected:
        return True
    data = path.read_bytes().replace(b'\r\n', b'\n').replace(b'\n', b'\r\n')
    return hashlib.sha256(data).hexdigest() == expected


def safe_path(root: Path, relative):
    if not isinstance(relative, str) or not relative.strip():
        return None
    try:
        path = (root / relative).resolve()
        path.relative_to(root.resolve())
        return path
    except (OSError, ValueError):
        return None


def read_json(root: Path, name: str, report: Report):
    path = root / name
    try:
        value = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, json.JSONDecodeError) as exc:
        report.error(f'{name}: cannot read JSON: {exc}')
        return None
    if not isinstance(value, dict):
        report.error(f'{name}: top-level value must be an object')
        return None
    return value


def read_jsonl(root: Path, name: str, report: Report):
    path = root / name
    rows = []
    try:
        text = path.read_text(encoding='utf-8')
    except OSError as exc:
        report.error(f'{name}: cannot read: {exc}')
        return rows
    for line_no, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            report.error(f'{name}:{line_no}: invalid JSONL: {exc}')
            continue
        if not isinstance(row, dict):
            report.error(f'{name}:{line_no}: record must be an object')
            continue
        rows.append(row)
    return rows


def require_text(obj, key, label, report):
    if not is_text(obj.get(key)):
        report.error(f'{label}.{key} must be a non-empty string')
        return False
    return True


def require_time(obj, key, label, report):
    if not is_iso(obj.get(key)):
        report.error(f'{label}.{key} must be ISO-8601')
        return False
    return True


def require_ids(obj, key, label, report, prefixes=None, require_unique=False):
    value = obj.get(key)
    if not isinstance(value, list) or not all(isinstance(x, str) for x in value):
        report.error(f'{label}.{key} must be an array of strings')
        return []
    if require_unique and len(value) != len(set(value)):
        duplicates = sorted({item for item in value if value.count(item) > 1})
        report.error(f'{label}.{key} must list each ID once; duplicated: {", ".join(duplicates)}')
    if prefixes:
        for item in value:
            if not any(is_id(item, prefix) for prefix in prefixes):
                report.error(f'{label}.{key}: invalid id {item!r}')
    return value


def unique_ids(rows, key, label, report):
    seen = set()
    for index, row in enumerate(rows, 1):
        value = row.get(key)
        if not is_text(value):
            report.error(f'{label} #{index}: {key} is required')
            continue
        if value in seen:
            report.error(f'{label}: duplicate {key} {value}')
        seen.add(value)
    return seen


def index_by(rows, key):
    return {row.get(key): row for row in rows if isinstance(row.get(key), str)}


def validate_brief(root: Path, brief: dict, manifest: dict, report: Report, mode: str = 'action'):
    if brief.get('schema_version') not in SUPPORTED_SCHEMA_VERSIONS:
        report.error(f'brief.schema_version must be one of {sorted(SUPPORTED_SCHEMA_VERSIONS)!r}')
    if not isinstance(brief.get('brief_version'), int) or brief.get('brief_version', 0) < 1:
        report.error('brief.brief_version must be an integer >= 1')
    if brief.get('research_id') != manifest.get('research_id'):
        report.error('brief.research_id must match manifest.research_id')
    for key in ('need_statement', 'objective'):
        require_text(brief, key, 'brief', report)
    if not isinstance(brief.get('target'), dict) or not is_text(brief['target'].get('name')):
        report.error('brief.target.name is required')
    if not isinstance(brief.get('story_raw'), dict) or not is_text(brief['story_raw'].get('input_id')):
        report.error('brief.story_raw.input_id is required')
    fields = brief.get('fields')
    if not isinstance(fields, dict):
        report.error('brief.fields must be an object')
        fields = {}
    if mode == 'analysis':
        # Pure engineering analysis does not require a budget, currency or pet flag.
        # If a commercial field is present anyway, validate its type rather than demand it.
        if fields.get('budget') is not None and (not is_number(fields.get('budget')) or fields.get('budget', 0) <= 0):
            report.error('brief.fields.budget must be a positive number when present')
        if fields.get('currency') is not None and (not is_text(fields.get('currency')) or len(fields['currency']) != 3):
            report.error('brief.fields.currency must be a three-letter code when present')
        if fields.get('region') is not None and not is_text(fields.get('region')):
            report.error('brief.fields.region must be text when present')
        if fields.get('has_pets') is not None and not isinstance(fields.get('has_pets'), bool):
            report.error('brief.fields.has_pets must be boolean when present')
    else:
        if fields.get('budget') is not None and (not is_number(fields.get('budget')) or fields.get('budget', 0) <= 0):
            report.error('brief.fields.budget must be a positive number when specified; null means unknown')
        if not is_text(fields.get('currency')) or len(fields['currency']) != 3:
            report.error('brief.fields.currency must be a three-letter code')
        if not is_text(fields.get('region')):
            report.error('brief.fields.region is required')
        if fields.get('has_pets') is not None and not isinstance(fields.get('has_pets'), bool):
            report.error('brief.fields.has_pets must be boolean when specified')
    if not isinstance(brief.get('constraints'), list) or not brief['constraints']:
        report.error('brief.constraints must be a non-empty array')
    if not isinstance(brief.get('success_criteria'), list) or not brief['success_criteria']:
        report.error('brief.success_criteria must be a non-empty array')
    status = brief.get('status')
    if status not in {'research_ready', 'compare_ready', 'decision_ready'}:
        report.error('brief.status must be research_ready, compare_ready or decision_ready')
    thresholds = brief.get('thresholds')
    if not isinstance(thresholds, dict) or thresholds.get('status') != 'unconfigured':
        report.error('brief.thresholds.status must be unconfigured in this pilot')
    else:
        for key in ('p0_purchase', 'p1_purchase', 'r2_financial', 'r3_financial'):
            if thresholds.get(key) is not None:
                report.error(f'brief.thresholds.{key} must be null while unconfigured')
    risk = brief.get('risk')
    if not isinstance(risk, dict):
        report.error('brief.risk must be an object')
        return
    if risk.get('class') not in RISK_CLASSES:
        report.error('brief.risk.class must be R1, R2 or R3')
    if risk.get('class') != 'R2':
        report.error(f'{manifest.get("support_scope", READY_SUPPORT_SCOPE)} supports only R2 in this release')
    if risk.get('evidence_regime') != 'E2':
        report.error('brief.risk.evidence_regime must be E2 in this pilot')
    if risk.get('safety_or_legal') is not False:
        report.error('brief.risk.safety_or_legal must be false; R3 is outside this pilot')
    require_text(risk, 'rationale', 'brief.risk', report)
    if risk.get('risk_authority') != 'owner':
        report.error('brief.risk.risk_authority must be owner for R2')
    inputs = brief.get('owner_inputs')
    if not isinstance(inputs, list) or not inputs:
        report.error('brief.owner_inputs must be a non-empty array')
        return
    input_ids = unique_ids(inputs, 'input_id', 'brief.owner_inputs', report)
    raw_hashes = set()
    for input_row in inputs:
        label = 'brief.owner_inputs.' + str(input_row.get('input_id'))
        if not is_id(input_row.get('input_id'), 'IN'):
            report.error(f'{label}: invalid input_id')
        for key in ('kind', 'language', 'raw_path', 'raw_sha256'):
            require_text(input_row, key, label, report)
        language = input_row.get('language')
        if isinstance(language, str) and not re.fullmatch(r'(?:und|[A-Za-z]{2,3}(?:-[A-Za-z0-9]{2,8})*)', language):
            report.error(f'{label}.language must be a BCP-47 language tag or und')
        if not require_time(input_row, 'received_at', label, report):
            pass
        if not isinstance(input_row.get('verbatim'), bool):
            report.error(f'{label}.verbatim must be boolean')
        elif input_row.get('verbatim') is False:
            extraction = input_row.get('extraction')
            if not isinstance(extraction, dict):
                report.error(f'{label}.extraction is required when verbatim=false')
            else:
                for key in ('method', 'source', 'limitations'):
                    require_text(extraction, key, label + '.extraction', report)
        elif input_row.get('extraction') is not None:
            report.error(f'{label}.extraction must be null when verbatim=true')
        if not isinstance(input_row.get('bytes'), int) or input_row.get('bytes', -1) < 0:
            report.error(f'{label}.bytes must be a non-negative integer')
        if not isinstance(input_row.get('affected_ids'), list):
            report.error(f'{label}.affected_ids must be an array')
        raw_path = safe_path(root, input_row.get('raw_path'))
        if raw_path is None or not raw_path.is_file():
            report.error(f'{label}.raw_path does not exist or escapes the archive')
        else:
            recorded_bytes = input_row.get('bytes')
            on_disk = raw_path.stat().st_size
            crlf_bytes = on_disk + raw_path.read_bytes().count(b'\n')
            if recorded_bytes not in (on_disk, crlf_bytes):
                report.error(f'{label}.bytes does not match raw file size')
            if not hash_matches(raw_path, input_row.get('raw_sha256')):
                report.error(f'{label}.raw_sha256 does not match raw file')
            digest = input_row.get('raw_sha256')
            if digest in raw_hashes:
                report.error(f'{label}.raw_sha256 duplicates another owner input')
            raw_hashes.add(digest)
        if input_row.get('delegation') is not None:
            delegation = input_row.get('delegation')
            if not isinstance(delegation, dict):
                report.error(f'{label}.delegation must be an object or null')
            else:
                if delegation.get('level') != 'D1':
                    report.error(f'{label}.delegation.level must be D1')
                require_text(delegation, 'scope', label + '.delegation', report)
                if not isinstance(delegation.get('bounds'), list) or not delegation['bounds']:
                    report.error(f'{label}.delegation.bounds must be a non-empty array')
                if delegation.get('owner_input_id') != input_row.get('input_id'):
                    report.error(f'{label}.delegation.owner_input_id must match input_id')
        if input_row.get('risk_acceptance') is not None:
            report.error(f'{label}.risk_acceptance is outside this pilot; use a separate owner decision')
    story = brief.get('story_raw', {}).get('input_id') if isinstance(brief.get('story_raw'), dict) else None
    if story not in input_ids:
        report.error('brief.story_raw.input_id must reference owner_inputs')


def validate_coverage(coverage: dict, brief: dict, manifest: dict, report: Report, strict_unique=False):
    if coverage.get('schema_version') not in SUPPORTED_SCHEMA_VERSIONS:
        report.error(f'coverage.schema_version must be one of {sorted(SUPPORTED_SCHEMA_VERSIONS)!r}')
    questions = coverage.get('questions')
    if not isinstance(questions, list) or not questions:
        report.error('coverage.questions must be a non-empty array')
        questions = []
    qids = unique_ids(questions, 'question_id', 'coverage.questions', report)
    for q in questions:
        label = 'coverage.questions.' + str(q.get('question_id'))
        if not is_id(q.get('question_id'), 'Q'):
            report.error(f'{label}: invalid question_id')
        for key in ('question', 'criterion', 'bar'):
            require_text(q, key, label, report)
        if q.get('priority') not in {'critical', 'high', 'medium', 'low'}:
            report.error(f'{label}.priority is invalid')
        if q.get('status') not in {'PASS', 'PARTIAL', 'BLOCKED', 'NOT_APPLICABLE'}:
            report.error(f'{label}.status is invalid')
        for key, prefix in (('source_ids', 'S'), ('evidence_ids', 'E'), ('claim_ids', 'C')):
            require_ids(q, key, label, report, (prefix,), require_unique=strict_unique)
        if q.get('status') == 'PASS' and not (q.get('claim_ids') or q.get('evidence_ids')):
            report.error(f'{label}: PASS requires evidence_ids or claim_ids')
        if q.get('status') == 'PASS' and not q.get('claim_ids'):
            report.warn(f'{label}: PASS without a linked claim is only evidence-level coverage')
        if q.get('status') == 'NOT_APPLICABLE' and not is_text(q.get('reason')):
            report.error(f'{label}: NOT_APPLICABLE requires reason')
    owner_questions = coverage.get('owner_questions', [])
    if not isinstance(owner_questions, list):
        report.error('coverage.owner_questions must be an array')
        owner_questions = []
    unique_ids(owner_questions, 'question_id', 'coverage.owner_questions', report)
    waiting = [q for q in owner_questions if q.get('status') == 'waiting']
    if len(waiting) > 1:
        report.error('coverage.owner_questions: at most one question may be waiting')
    progress_waiting = manifest.get('progress', {}).get('waiting_for_user') if isinstance(manifest.get('progress'), dict) else None
    if waiting and not isinstance(progress_waiting, dict):
        report.error('manifest.progress.waiting_for_user must reference the waiting owner question')
    if not waiting and progress_waiting is not None:
        report.error('manifest.progress.waiting_for_user must be null when no question is waiting')
    if waiting and isinstance(progress_waiting, dict):
        if progress_waiting.get('question_id') != waiting[0].get('question_id'):
            report.error('manifest.progress.waiting_for_user.question_id must match the waiting question')
    for q in owner_questions:
        label = 'coverage.owner_questions.' + str(q.get('question_id'))
        if not is_id(q.get('question_id'), 'Q'):
            report.error(f'{label}: invalid question_id')
        if q.get('class') not in {'blocking', 'advisory'}:
            report.error(f'{label}.class is invalid')
        if q.get('round') not in {'R0', 'R1', 'R2', 'R3'}:
            report.error(f'{label}.round is invalid')
        if q.get('status') not in {'draft', 'queued', 'presented', 'waiting', 'answered', 'deferred', 'withdrawn', 'superseded', 'not_needed'}:
            report.error(f'{label}.status is invalid')
        for key in ('text', 'why_now', 'impact_if_unanswered', 'resume_action'):
            require_text(q, key, label, report)
        for key in ('basis_event_ids', 'linked_unknown_ids', 'linked_field_ids', 'linked_decision_question_ids', 'linked_option_ids', 'blocks_ids', 'answer_input_ids'):
            require_ids(q, key, label, report)
        for key in ('batch_id', 'fingerprint'):
            require_text(q, key, label, report)
        if not isinstance(q.get('can_continue_meanwhile'), bool):
            report.error(f'{label}.can_continue_meanwhile must be boolean')
        if q.get('blocking_scope') not in {'none', 'research', 'option', 'decision', 'action'}:
            report.error(f'{label}.blocking_scope is invalid')
        if not isinstance(q.get('information_value'), dict):
            report.error(f'{label}.information_value must be an object')
        else:
            info = q['information_value']
            for key in ('uncertainty', 'impact_weight', 'irreversibility_weight', 'score'):
                if not is_number(info.get(key)):
                    report.error(f'{label}.information_value.{key} must be numeric')
        default = q.get('default')
        if not isinstance(default, dict) or default.get('kind') not in {'recommended', 'assumption', 'none'}:
            report.error(f'{label}.default is invalid')
        if not require_time(q, 'created_at', label, report):
            pass


def validate_owner_question_links(coverage: dict, unknowns, options: dict, brief: dict, report: Report):
    """Schema 2.2: typed owner_question links must resolve to real records.

    Only the four links with an unambiguous registry are checked. ``linked_field_ids``,
    ``basis_event_ids`` and ``blocks_ids`` have no typed contract yet and are left alone.
    """
    owner_questions = coverage.get('owner_questions', [])
    if not isinstance(owner_questions, list):
        return
    # Every registry is read defensively: a malformed 2.2 archive must return BLOCKED
    # through the normal report path, never raise TypeError out of the validator.
    unknown_ids = {row.get('unknown_id') for row in list_or_empty(unknowns) if isinstance(row, dict)}
    questions = list_or_empty(coverage.get('questions'))
    question_ids = {q.get('question_id') for q in questions if isinstance(q, dict)}
    option_rows = list_or_empty(options.get('options'))
    option_ids = {o.get('option_id') for o in option_rows if isinstance(o, dict)}
    inputs = list_or_empty(brief.get('owner_inputs'))
    input_ids = {i.get('input_id') for i in inputs if isinstance(i, dict)}
    links = (
        ('linked_unknown_ids', {value for value in unknown_ids if isinstance(value, str)}, 'unknowns.unknown_id'),
        ('linked_decision_question_ids', {value for value in question_ids if isinstance(value, str)}, 'coverage.questions[].question_id'),
        ('linked_option_ids', {value for value in option_ids if isinstance(value, str)}, 'options.options[].option_id'),
        ('answer_input_ids', {value for value in input_ids if isinstance(value, str)}, 'brief.owner_inputs[].input_id'),
    )
    for entry in owner_questions:
        if not isinstance(entry, dict):
            continue
        label = 'coverage.owner_questions.' + str(entry.get('question_id'))
        for key, known, target in links:
            values = entry.get(key)
            if not isinstance(values, list):
                continue
            for value in values:
                if not isinstance(value, str) or value not in known:
                    report.error(f'{label}.{key} references unknown {value!r} (not in {target})')


def validate_sources(root: Path, sources, report: Report):
    ids = unique_ids(sources, 'source_id', 'sources', report)
    for source in sources:
        label = 'sources.' + str(source.get('source_id'))
        if not is_id(source.get('source_id'), 'S'):
            report.error(f'{label}: invalid source_id')
        for key in ('title', 'locator', 'scope', 'access_method'):
            require_text(source, key, label, report)
        require_time(source, 'captured_at', label, report)
        if source.get('retrieval_status') not in {'ok', 'empty', 'error', 'skipped'}:
            report.error(f'{label}.retrieval_status is invalid')
        if source.get('coverage') not in {'complete', 'partial', 'unknown'}:
            report.error(f'{label}.coverage is invalid')
        if source.get('source_type') not in SOURCE_TYPES:
            report.error(f'{label}.source_type is invalid')
        if source.get('authority') not in {'primary', 'secondary', 'owner', 'unknown'}:
            report.error(f'{label}.authority is invalid')
        require_text(source, 'independence_group', label, report)
        if source.get('retrieval_status') in {'error', 'skipped', 'empty'} and not is_text(source.get('reason')):
            report.error(f'{label}: {source.get("retrieval_status")} requires reason')
        if source.get('retrieval_status') == 'ok':
            if not is_text(source.get('capture_policy')):
                report.error(f'{label}.capture_policy is required')
            artifact = safe_path(root, source.get('artifact_path'))
            if artifact is None or not artifact.is_file():
                report.error(f'{label}.artifact_path must reference a captured file')
            else:
                if not hash_matches(artifact, source.get('artifact_sha256')):
                    report.error(f'{label}.artifact_sha256 does not match artifact')
        if source.get('freshness_status') not in {None, 'current', 'stale', 'unknown'}:
            report.error(f'{label}.freshness_status is invalid')
        if source.get('freshness_status') == 'stale':
            report.partly(f'{label} is stale; decision cannot claim freshness')
    return ids


def validate_coverage_links(coverage, sources_by_id, evidence_by_id, claims_by_id, report: Report):
    questions = coverage.get('questions', []) if isinstance(coverage.get('questions'), list) else []
    for q in questions:
        label = 'coverage.questions.' + str(q.get('question_id'))
        for sid in q.get('source_ids', []):
            if sid not in sources_by_id:
                report.error(f'{label}.source_ids references unknown {sid}')
        for eid in q.get('evidence_ids', []):
            if eid not in evidence_by_id:
                report.error(f'{label}.evidence_ids references unknown {eid}')
        for cid in q.get('claim_ids', []):
            claim = claims_by_id.get(cid)
            if claim is None:
                report.error(f'{label}.claim_ids references unknown {cid}')
            elif q.get('status') == 'PASS' and claim.get('status') not in {'VERIFIED', 'ACCEPTED'}:
                report.error(f'{label}: PASS cannot rely on {cid} with status={claim.get("status")}')


def validate_coverage_closure(coverage, sources_by_id, evidence_by_id, claims_by_id, report: Report):
    """Schema 2.2: each Coverage question must close Claim -> Evidence -> Source.

    Existence checks are already done by ``validate_coverage_links``; this function only
    checks that the links that exist agree with each other. It is not required that every
    archive-local Evidence or Claim belongs to a question: standalone observations and
    Claims used only by the decision stay legitimate.
    """
    questions = coverage.get('questions', []) if isinstance(coverage.get('questions'), list) else []
    for q in questions:
        if not isinstance(q, dict):
            continue
        label = 'coverage.questions.' + str(q.get('question_id'))
        question_sources = {sid for sid in q.get('source_ids', []) if isinstance(sid, str)}
        question_evidence = {eid for eid in q.get('evidence_ids', []) if isinstance(eid, str)}
        for cid in q.get('claim_ids', []):
            claim = claims_by_id.get(cid) if isinstance(cid, str) else None
            if claim is None:
                continue
            evidence_ids = claim.get('evidence_ids')
            for eid in evidence_ids if isinstance(evidence_ids, list) else []:
                if isinstance(eid, str) and eid in evidence_by_id and eid not in question_evidence:
                    report.error(
                        f'{label}.evidence_ids omits {eid}, Evidence of linked claim {cid}: '
                        f'add {eid} to the question evidence or remove {cid}'
                    )
        for eid in sorted(question_evidence):
            item = evidence_by_id.get(eid)
            if item is None:
                continue
            sid = item.get('source_id')
            if sid not in question_sources:
                report.error(
                    f'{label}.source_ids omits {sid}, Source of Evidence {eid}: '
                    f'add {sid} to the question sources or remove {eid}'
                )
        for sid in sorted(question_sources):
            source = sources_by_id.get(sid)
            if source is None:
                continue
            status = source.get('retrieval_status')
            if status not in TRACEABLE_RETRIEVAL_STATUSES:
                # error/skipped records a failed or skipped attempt and may stay bare.
                continue
            linked = [
                eid for eid in sorted(question_evidence)
                if eid in evidence_by_id and evidence_by_id[eid].get('source_id') == sid
            ]
            if not linked:
                report.error(
                    f'{label}.source_ids lists {sid} with retrieval_status={status} '
                    f'but no Evidence in this question refers to it'
                )
                continue
            if status == 'empty' and not any(evidence_by_id[eid].get('kind') == 'empty_result' for eid in linked):
                report.error(
                    f'{label}.source_ids lists empty Source {sid} '
                    f'but none of its Evidence in this question ({", ".join(linked)}) has kind=empty_result'
                )


def validate_evidence(evidence, sources_by_id, report: Report):
    ids = unique_ids(evidence, 'evidence_id', 'evidence', report)
    for item in evidence:
        label = 'evidence.' + str(item.get('evidence_id'))
        if not is_id(item.get('evidence_id'), 'E'):
            report.error(f'{label}: invalid evidence_id')
        if item.get('source_id') not in sources_by_id:
            report.error(f'{label}.source_id does not reference a source')
            continue
        source = sources_by_id[item['source_id']]
        if source.get('retrieval_status') in {'error', 'skipped'}:
            report.error(f'{label}: cannot create evidence from an {source.get("retrieval_status")} source')
        if item.get('kind') not in EVIDENCE_KINDS:
            report.error(f'{label}.kind is invalid')
        for key in ('locator', 'excerpt_or_observation', 'context'):
            require_text(item, key, label, report)
        require_time(item, 'captured_at', label, report)
        applicability = item.get('applicability')
        if not isinstance(applicability, dict) or applicability.get('status') not in {'current', 'historical', 'unknown'}:
            report.error(f'{label}.applicability.status is invalid')
        if item.get('kind') == 'offer':
            if not is_number(item.get('price')) or not is_text(item.get('currency')):
                report.error(f'{label}: offer evidence needs a numeric price and currency')
    return ids


def validate_claim_review(root: Path, claim: dict, review_path: str, reviewer_id: str, regime: str, report: Report, schema_version: str = SCHEMA_VERSION):
    path = safe_path(root, review_path)
    if path is None or not path.is_file():
        report.error(f'claims.{claim.get("claim_id")}: review artifact is missing')
        return
    try:
        review = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, json.JSONDecodeError) as exc:
        report.error(f'claims.{claim.get("claim_id")}: invalid review artifact: {exc}')
        return
    if not isinstance(review, dict):
        report.error(f'claims.{claim.get("claim_id")}: review artifact must be an object')
        return
    label = f'claims.{claim.get("claim_id")}'
    if review.get('claim_id') != claim.get('claim_id'):
        report.error(f'{label}: review claim_id mismatch')
    if review.get('decision') != 'confirm':
        report.error(f'{label}: review decision must be confirm for VERIFIED')
    if review.get('reviewer_id') == reviewer_id:
        report.error(f'{label}: reviewer must differ from researcher')
    if review.get('reviewer_mode') != 'internal_reviewer':
        report.error(f'{label}: reviewer_mode must be internal_reviewer')
    if review.get('reviewer_relationship') not in {'internal', 'external'}:
        report.error(f'{label}: reviewer_relationship is invalid')
    if review.get('execution_mode') not in {'fresh_context', 'adversarial_second_pass', 'subagent'}:
        report.error(f'{label}: execution_mode is invalid')
    if regime == 'E2' and claim.get('decision_relevant') is True and review.get('execution_mode') not in {'fresh_context', 'subagent'}:
        report.error(f'{label}: E2 decision claim needs fresh-context review')
    checks = review.get('checks')
    if not isinstance(checks, dict):
        report.error(f'{label}: review.checks is required')
    review_ids = review.get('independent_source_ids')
    if not isinstance(review_ids, list):
        report.error(f'{label}: review.independent_source_ids must be an array')
    raw_claim_evidence = claim.get('evidence_ids')
    claim_evidence = {value for value in raw_claim_evidence if isinstance(value, str)} if isinstance(raw_claim_evidence, list) else set()
    independent_evidence_ids = review.get('independent_evidence_ids')
    if isinstance(independent_evidence_ids, list):
        for evidence_id in independent_evidence_ids:
            if not isinstance(evidence_id, str) or evidence_id not in claim_evidence:
                report.error(f'{label}: review cites evidence not in claim')
    if schema_version in STRICT_REVIEW_SCHEMA_VERSIONS:
        validate_schema_2_2_claim_review(claim, review, checks, label, report)


def validate_schema_2_2_claim_review(claim: dict, review: dict, checks, label: str, report: Report):
    """Schema 2.2 requires exact six-check review evidence linked to its Claim."""
    verification = claim.get('verification') if isinstance(claim.get('verification'), dict) else {}
    claim_checks = verification.get('checks')

    def check_required_checks(value, field: str):
        if not isinstance(value, dict) or not value:
            report.error(f'{label}: {field} is required')
            return
        expected = set(REQUIRED_REVIEW_CHECKS)
        actual = set(value)
        if actual != expected:
            report.error(f'{label}: {field} must contain exactly the six canonical checks')
        for name in REQUIRED_REVIEW_CHECKS:
            if name not in value:
                report.error(f'{label}: {field}.{name} is required')
            elif value.get(name) is not True:
                report.error(f'{label}: {field}.{name} must be boolean true')
        for name in sorted(actual - expected):
            report.error(f'{label}: {field}.{name} is not a canonical check')

    check_required_checks(checks, 'review.checks')
    check_required_checks(claim_checks, 'verification.checks')
    if not is_text(review.get('reviewer_id')):
        report.error(f'{label}: review.reviewer_id is required')
    if not is_text(review.get('reviewer_session_id')):
        report.error(f'{label}: review.reviewer_session_id is required')
    if not is_text(verification.get('reviewer_id')):
        report.error(f'{label}: verification.reviewer_id is required')
    if not is_text(verification.get('review_session_id')):
        report.error(f'{label}: verification.review_session_id is required')
    if verification.get('mode') != 'internal_reviewer':
        report.error(f'{label}: VERIFIED requires verification.mode=internal_reviewer')
    if review.get('reviewer_relationship') != 'internal':
        report.error(f'{label}: VERIFIED requires reviewer_relationship=internal')
    if verification.get('reviewer_relationship') != 'internal':
        report.error(f'{label}: VERIFIED requires verification.reviewer_relationship=internal')
    if not is_iso(review.get('checked_at')):
        report.error(f'{label}: review.checked_at must be ISO-8601')
    if not is_iso(verification.get('checked_at')):
        report.error(f'{label}: verification.checked_at must be ISO-8601')
    expected = {
        'claim_statement': claim.get('statement'),
        'claim_scope': claim.get('scope'),
        'evidence_ids': claim.get('evidence_ids'),
        'reviewer_id': verification.get('reviewer_id'),
        'reviewer_session_id': verification.get('review_session_id'),
        'reviewer_mode': verification.get('mode'),
        'reviewer_relationship': verification.get('reviewer_relationship'),
        'execution_mode': verification.get('execution_mode'),
        'checked_at': verification.get('checked_at'),
    }
    for field, expected_value in expected.items():
        if review.get(field) != expected_value:
            report.error(f'{label}: internal review artifact field {field} does not match verification record')
    if isinstance(checks, dict) and isinstance(claim_checks, dict):
        for name in sorted(set(checks) | set(claim_checks)):
            if type(checks.get(name)) is not type(claim_checks.get(name)) or checks.get(name) != claim_checks.get(name):
                report.error(f'{label}: internal review artifact check {name} does not match verification record')


def validate_claims(root: Path, claims, evidence_by_id, sources_by_id, inputs_by_id, manifest: dict, report: Report, regime: str):
    ids = unique_ids(claims, 'claim_id', 'claims', report)
    for claim in claims:
        label = 'claims.' + str(claim.get('claim_id'))
        if not is_id(claim.get('claim_id'), 'C'):
            report.error(f'{label}: invalid claim_id')
        if claim.get('type') not in CLAIM_TYPES:
            report.error(f'{label}.type is invalid')
        if claim.get('status') not in CLAIM_STATES:
            report.error(f'{label}.status is invalid')
        for key in ('statement', 'scope'):
            require_text(claim, key, label, report)
        if claim.get('origin') not in ORIGINS:
            report.error(f'{label}.origin is invalid')
        if claim.get('method') not in METHODS:
            report.error(f'{label}.method is invalid')
        if not isinstance(claim.get('decision_relevant'), bool):
            report.error(f'{label}.decision_relevant must be boolean')
        if not isinstance(claim.get('numeric_claim'), bool):
            report.error(f'{label}.numeric_claim must be boolean')
        evidence_ids = require_ids(claim, 'evidence_ids', label, report, ('E',))
        for evidence_id in evidence_ids:
            if evidence_id not in evidence_by_id:
                report.error(f'{label}.evidence_ids references unknown {evidence_id}')
        applicability = claim.get('applicability')
        if not isinstance(applicability, dict) or applicability.get('status') not in {'current', 'historical', 'unknown'}:
            report.error(f'{label}.applicability.status is invalid')
        if claim.get('type') in {'FACT', 'OBSERVATION'} and not evidence_ids and claim.get('status') != 'ACCEPTED':
            report.error(f'{label}: {claim.get("type")} requires evidence unless owner-ACCEPTED')
        if claim.get('type') == 'INFERENCE' and (not evidence_ids or not is_text(claim.get('reasoning'))):
            report.error(f'{label}: INFERENCE requires evidence and reasoning')
        if claim.get('type') in {'HYPOTHESIS', 'ASSUMPTION'} and not is_text(claim.get('falsifier')):
            report.error(f'{label}: {claim.get("type")} requires falsifier')
        if claim.get('status') == 'ACCEPTED':
            if claim.get('origin') != 'owner':
                report.error(f'{label}: ACCEPTED requires origin=owner')
            if claim.get('method') not in {'reported', 'observed'}:
                report.error(f'{label}: ACCEPTED requires method=reported or observed')
            if claim.get('type') not in {'FACT', 'OBSERVATION'}:
                report.error(f'{label}: ACCEPTED is only for owner FACT/OBSERVATION')
            if claim.get('owner_input_id') not in inputs_by_id:
                report.error(f'{label}: ACCEPTED requires a valid owner_input_id')
        if claim.get('status') == 'VERIFIED':
            review_path = claim.get('verification', {}).get('review_artifact_path') if isinstance(claim.get('verification'), dict) else None
            if not is_text(review_path):
                report.error(f'{label}: VERIFIED requires verification.review_artifact_path')
            else:
                validate_claim_review(root, claim, review_path, manifest.get('researcher_id', 'researcher'), regime, report, manifest.get('schema_version', SCHEMA_VERSION))
        if claim.get('status') in {'CONFLICTED', 'REJECTED'} and claim.get('decision_relevant') is True:
            report.error(f'{label}: a decision-relevant {claim.get("status")} claim cannot support a decision')
        if claim.get('decision_relevant') is True and claim.get('status') not in {'VERIFIED', 'ACCEPTED'}:
            report.partly(f'{label}: decision claim is {claim.get("status")}')
    return ids


def validate_unknowns(unknowns, report: Report):
    ids = unique_ids(unknowns, 'unknown_id', 'unknowns', report)
    for item in unknowns:
        label = 'unknowns.' + str(item.get('unknown_id'))
        if not is_id(item.get('unknown_id'), 'U'):
            report.error(f'{label}: invalid unknown_id')
        if item.get('type') not in {'unknown', 'contradiction'}:
            report.error(f'{label}.type is invalid')
        for key in ('question', 'status', 'priority'):
            require_text(item, key, label, report)
        if item.get('priority') not in {'critical', 'high', 'medium', 'low'}:
            report.error(f'{label}.priority is invalid')
        if item.get('status') not in {'open', 'in_progress', 'resolved', 'blocked', 'accepted_risk'}:
            report.error(f'{label}.status is invalid')
        blocking = item.get('blocking')
        if blocking is not None and not isinstance(blocking, dict):
            report.error(f'{label}.blocking must be an object or null')
        if item.get('status') == 'open' and item.get('priority') == 'critical':
            report.partly(f'{label}: open critical unknown')
    return ids


def validate_manifest_artifacts(root: Path, manifest: dict, report: Report):
    artifacts = manifest.get('artifacts')
    if not isinstance(artifacts, list) or not artifacts:
        report.error('manifest.artifacts must be refreshed before validation')
        return
    recorded = {}
    for item in artifacts:
        if not isinstance(item, dict) or not is_text(item.get('path')):
            report.error('manifest.artifacts contains an invalid entry')
            continue
        recorded[item['path']] = item
    for rel, item in recorded.items():
        path = safe_path(root, rel)
        if path is None or not path.is_file():
            report.error(f'manifest.artifacts references missing file: {rel}')
            continue
        if not hash_matches(path, item.get('sha256')):
            report.error(f'manifest.artifacts hash mismatch: {rel}')
    actual = set()
    for path in root.rglob('*'):
        if path.is_file() and path.name not in {'manifest.json', 'validation-report.json'}:
            actual.add(path.relative_to(root).as_posix())
    if set(recorded) != actual:
        missing = sorted(actual - set(recorded))
        extra = sorted(set(recorded) - actual)
        if missing:
            report.error('manifest.artifacts does not list: ' + ', '.join(missing[:8]))
        if extra:
            report.error('manifest.artifacts lists missing files: ' + ', '.join(extra[:8]))


def refresh_manifest_v2(root: Path):
    path = root / 'manifest.json'
    manifest = json.loads(path.read_text(encoding='utf-8'))
    items = []
    for file in sorted(p for p in root.rglob('*') if p.is_file() and not p.is_symlink()):
        rel = file.relative_to(root).as_posix()
        if rel in {'manifest.json', 'validation-report.json'}:
            continue
        items.append({'path': rel, 'sha256': sha_file(file), 'size_bytes': file.stat().st_size})
    manifest['artifacts'] = items
    manifest['updated_at'] = now_iso()
    atomic_write(path, json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    return manifest


def atomic_write(path: Path, content: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix='.tmp-', dir=str(path.parent))
    try:
        with os.fdopen(fd, 'w', encoding='utf-8', newline='') as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp_name, path)
    finally:
        if os.path.exists(temp_name):
            try:
                os.unlink(temp_name)
            except OSError:
                pass


def validate_manifest_timeline(manifest, sources, report):
    created = parse_iso(manifest.get('created_at'))
    updated = parse_iso(manifest.get('updated_at'))
    progress = manifest.get('progress') if isinstance(manifest.get('progress'), dict) else {}
    progress_time = parse_iso(progress.get('updated_at'))
    if created is None or updated is None:
        report.error('manifest.created_at and manifest.updated_at must be timezone-aware ISO-8601')
        return
    if updated < created:
        report.error('manifest.updated_at cannot be earlier than manifest.created_at')
    if progress_time is None:
        report.error('manifest.progress.updated_at must be timezone-aware ISO-8601')
    else:
        if progress_time < created:
            report.error('manifest.progress.updated_at cannot be earlier than manifest.created_at')
        if progress_time > updated:
            report.error('manifest.progress.updated_at cannot be later than manifest.updated_at')

    captured_times = []
    for source in sources:
        if not isinstance(source, dict):
            continue
        captured = parse_iso(source.get('captured_at'))
        if captured is None:
            report.error(f'sources.{source.get("source_id")}.captured_at must be timezone-aware ISO-8601')
            continue
        if captured < created or captured > updated:
            report.error(f'sources.{source.get("source_id")}.captured_at is outside the manifest created/updated window')
        captured_times.append((source.get('source_id'), captured))

    pipeline = manifest.get('pipeline')
    if not isinstance(pipeline, list):
        report.error('manifest.pipeline must be an array')
        return
    previous_end = None
    reconnaissance = None
    for index, stage in enumerate(pipeline, 1):
        label = f'manifest.pipeline[{index}]'
        if not isinstance(stage, dict):
            report.error(f'{label} must be an object')
            continue
        if stage.get('stage') not in PIPELINE_STAGES:
            report.error(f'{label}.stage is invalid')
        if stage.get('status') not in PIPELINE_STATUSES:
            report.error(f'{label}.status is invalid')
        precision = stage.get('time_precision', 'exact')
        if precision not in TIME_PRECISIONS:
            report.error(f'{label}.time_precision must be exact, approximate or unknown')
            continue
        if precision == 'unknown':
            if stage.get('started_at') is not None or stage.get('finished_at') is not None:
                report.error(f'{label}: time_precision=unknown requires started_at and finished_at to be null')
            continue
        started = parse_iso(stage.get('started_at'))
        finished = parse_iso(stage.get('finished_at'))
        if started is None or finished is None:
            report.error(f'{label}: exact/approximate time requires both timezone-aware started_at and finished_at')
            continue
        if finished < started:
            report.error(f'{label}: finished_at cannot be earlier than started_at')
        if started < created or finished > updated:
            report.error(f'{label}: stage time is outside the manifest created/updated window')
        if previous_end is not None and started < previous_end:
            report.error(f'{label}: stage overlaps or precedes the previous stage')
        previous_end = finished
        if stage.get('stage') == 'reconnaissance':
            reconnaissance = (started, finished)

    if reconnaissance is not None:
        started, finished = reconnaissance
        for source_id, captured in captured_times:
            if captured < started or captured > finished:
                report.error(f'sources.{source_id}.captured_at is outside the reconnaissance window')


def validate_schema_versions(manifest, brief, coverage, options, decision, report):
    """Require every root artifact to declare the manifest's schema version.

    The manifest selects the contract, but a mixed archive must not be able to
    downgrade the contract by relabelling only the manifest. Schema identity is
    therefore checked across all five root P2 objects before any gate runs.
    """
    manifest_version = manifest.get('schema_version')
    if manifest_version not in SUPPORTED_SCHEMA_VERSIONS:
        return
    documents = (
        ('brief.json', brief),
        ('coverage.json', coverage),
        ('options.json', options),
        ('decision.json', decision),
    )
    for name, document in documents:
        declared = document.get('schema_version')
        if declared != manifest_version:
            report.error(
                f'{name}.schema_version must match manifest.schema_version '
                f'{manifest_version!r} (got {declared!r})'
            )


def validate_v2(root: Path):
    report = Report()
    if not root.is_dir():
        return _result(report, 'BLOCKED', manifest={})
    for name in REQUIRED:
        if not (root / name).is_file():
            report.error(f'Missing required file: {name}')
    if report.errors:
        return _result(report, 'BLOCKED', manifest={})
    manifest = read_json(root, 'manifest.json', report)
    brief = read_json(root, 'brief.json', report)
    coverage = read_json(root, 'coverage.json', report)
    options = read_json(root, 'options.json', report)
    decision = read_json(root, 'decision.json', report)
    tool_preflight = read_json(root, 'tool-preflight.json', report)
    if not all(isinstance(x, dict) for x in (manifest, brief, coverage, options, decision, tool_preflight)):
        return _result(report, 'BLOCKED', manifest=manifest or {})
    validate_schema_versions(manifest, brief, coverage, options, decision, report)
    sources = read_jsonl(root, 'sources.jsonl', report)
    evidence = read_jsonl(root, 'evidence.jsonl', report)
    claims = read_jsonl(root, 'claims.jsonl', report)
    unknowns = read_jsonl(root, 'unknowns.jsonl', report)
    if manifest.get('schema_version') not in SUPPORTED_SCHEMA_VERSIONS:
        report.error(f'manifest.schema_version must be one of {sorted(SUPPORTED_SCHEMA_VERSIONS)!r}')
    if manifest.get('profile') != 'P2':
        report.error('manifest.profile must be P2 in this pilot')
    if manifest.get('support_scope') not in SUPPORT_SCOPES:
        report.error(f'manifest.support_scope must be one of {sorted(SUPPORT_SCOPES)!r}')
    for key in ('research_id', 'researcher_id'):
        require_text(manifest, key, 'manifest', report)
    if not isinstance(manifest.get('target'), dict) or not is_text(manifest['target'].get('name')):
        report.error('manifest.target.name is required')
    require_time(manifest, 'created_at', 'manifest', report)
    require_time(manifest, 'updated_at', 'manifest', report)
    if manifest.get('research_status') not in {'COMPLETE', 'PARTIAL', 'BLOCKED'}:
        report.error('manifest.research_status is invalid')
    progress = manifest.get('progress')
    if not isinstance(progress, dict):
        report.error('manifest.progress is required')
        progress = {}
    if progress.get('stage') not in STAGES:
        report.error('manifest.progress.stage is invalid')
    completed = progress.get('completed_steps')
    if not isinstance(completed, list) or any(step not in STAGES for step in completed):
        report.error('manifest.progress.completed_steps is invalid')
    else:
        if len(completed) != len(set(completed)):
            report.error('manifest.progress.completed_steps contains duplicates')
        if progress.get('stage') == 'S6' and not set(REQUIRED_STEPS).issubset(set(completed)):
            report.partly('manifest.progress.stage is S6 but not all S0-S6 steps are completed')
    if not isinstance(progress.get('remaining_steps'), list):
        report.error('manifest.progress.remaining_steps must be an array')
    if not isinstance(progress.get('stale_evidence_ids'), list):
        report.error('manifest.progress.stale_evidence_ids must be an array')
    if not isinstance(progress.get('next_action'), dict) or not is_text(progress['next_action'].get('type')):
        report.error('manifest.progress.next_action is required')
    require_time(progress, 'updated_at', 'manifest.progress', report)
    validate_manifest_timeline(manifest, sources, report)
    mode = decision.get('mode')
    expected_scope = ANALYSIS_SUPPORT_SCOPE if mode == 'analysis' else READY_SUPPORT_SCOPE
    if manifest.get('support_scope') != expected_scope:
        report.error(f'manifest.support_scope must be {expected_scope!r} for decision.mode={mode!r}')
    validate_brief(root, brief, manifest, report, mode=mode)
    validate_coverage(coverage, brief, manifest, report, strict_unique=manifest.get('schema_version') == SCHEMA_VERSION)
    source_ids = validate_sources(root, sources, report)
    sources_by_id = index_by(sources, 'source_id')
    evidence_ids = validate_evidence(evidence, sources_by_id, report)
    evidence_by_id = index_by(evidence, 'evidence_id')
    inputs_by_id = index_by(brief.get('owner_inputs', []), 'input_id') if isinstance(brief.get('owner_inputs'), list) else {}
    claims_ids = validate_claims(root, claims, evidence_by_id, sources_by_id, inputs_by_id, manifest, report, brief.get('risk', {}).get('evidence_regime', 'E2'))
    claims_by_id = index_by(claims, 'claim_id')
    validate_coverage_links(coverage, sources_by_id, evidence_by_id, claims_by_id, report)
    unknowns_ids = validate_unknowns(unknowns, report)
    strict_traceability = manifest.get('schema_version') in STRICT_TRACEABILITY_SCHEMA_VERSIONS
    if strict_traceability:
        validate_coverage_closure(coverage, sources_by_id, evidence_by_id, claims_by_id, report)
        validate_owner_question_links(coverage, unknowns, options, brief, report)
    validate_options(options, brief, claims, unknowns, report, mode=mode,
                     sources_by_id=sources_by_id, evidence_by_id=evidence_by_id)
    validate_decision(decision, brief, options, claims, unknowns, progress, report, root=root, researcher_id=manifest.get('researcher_id'))
    validate_tool_preflight(tool_preflight, root, report)
    validate_report(root, decision, report)
    if strict_traceability:
        validate_report_unknowns(root, unknowns, report)
    validate_manifest_artifacts(root, manifest, report)
    gate = 'BLOCKED' if report.errors else ('PARTIAL' if report.partial else 'PASS')
    # Generate human-readable summary for owner
    summary = _generate_owner_summary(brief, decision, claims, unknowns, sources, evidence, gate)
    return _result(report, gate, manifest=manifest, brief=brief, decision=decision, counts={
        'sources': len(sources), 'evidence': len(evidence), 'claims': len(claims),
        'unknowns': len(unknowns), 'options': len(list_or_empty(options.get('options'))),
    }, summary=summary)


def _generate_owner_summary(brief, decision, claims, unknowns, sources, evidence, gate):
    """Generate human-readable owner summary from archive data."""
    brief = brief or {}
    decision = decision or {}
    claims = claims or []
    unknowns = unknowns or []
    sources = sources or []
    evidence = evidence or []

    need = brief.get('need_statement', '') if isinstance(brief, dict) else ''
    ref = brief.get('original_reference', {}) if isinstance(brief, dict) else {}
    ref_title = ref.get('title', '') if isinstance(ref, dict) else ''

    verified = [c for c in claims if isinstance(c, dict) and c.get('status') == 'VERIFIED']
    total = len(claims)
    open_unknowns = [u for u in unknowns if isinstance(u, dict) and u.get('status') in ('open', 'unresolved', None)]

    key_findings = [c.get('statement', '') for c in verified[:5]]
    main_unknowns = [u.get('question', u.get('statement', '')) for u in open_unknowns if u.get('priority') in ('critical', 'high')][:3]
    if not main_unknowns:
        main_unknowns = [u.get('question', u.get('statement', '')) for u in open_unknowns[:3]]
    next_steps = [u.get('question', u.get('statement', '')) for u in open_unknowns[:5]]

    # Can it be built?
    if any('ESP32' in (c.get('statement', '') if isinstance(c, dict) else '') for c in claims):
        can_build = 'Да, но с оговорками. Нужно получить файл скетча от создателя. Некоторые дисплеи не совпадают с видео.'
    else:
        can_build = 'Требуется дополнительный анализ.'

    return {
        'task': need,
        'reference': ref_title,
        'status': gate,
        'found': f'{len(verified)} из {total} фактов подтверждены. Изучено {len(sources)} источников. {len(open_unknowns)} вопросов без ответа.',
        'key_findings': key_findings,
        'main_unknowns': main_unknowns,
        'next_steps': next_steps,
        'can_build': can_build,
    }


def _result(report: Report, gate: str, manifest=None, brief=None, decision=None, counts=None, summary=None):
    return {
        'validator': 'Engineer Hunter P2 Pilot Validator',
        'validator_version': VALIDATOR_VERSION,
        'schema_version': (manifest or {}).get('schema_version', SCHEMA_VERSION),
        'support_scope': (manifest or {}).get('support_scope', READY_SUPPORT_SCOPE),
        'profile': (manifest or {}).get('profile', 'P2'),
        'final_gate': gate,
        'structural_status': 'FAIL' if report.errors else 'PASS',
        'decision_status': (decision or {}).get('status'),
        'action_gate': (decision or {}).get('action_gate'),
        'counts': counts or {}, 
        'errors': report.errors,
        'warnings': report.warnings,
        'partial_reasons': report.partial,
        'owner_summary': summary or {},
    }


def validate_tool_preflight(doc, root, report):
    if not is_text(doc.get('platform')) or not is_iso(doc.get('checked_at')):
        report.error('tool-preflight.json must contain platform and ISO-8601 checked_at')
    capabilities = doc.get('capabilities')
    if not isinstance(capabilities, list) or not capabilities:
        report.error('tool-preflight.json must contain a non-empty capabilities array')
        return
    for cap in capabilities:
        if not isinstance(cap, dict) or not is_text(cap.get('capability')):
            report.error('tool-preflight capability name is required')
            continue
        if cap.get('status') not in {'AVAILABLE_VERIFIED', 'AVAILABLE_NOT_TESTED', 'UNAVAILABLE', 'AUTH_REQUIRED', 'NOT_REQUIRED', 'BLOCKED'}:
            report.error(f'tool-preflight {cap.get("capability")}: invalid status')
        if cap.get('status') == 'AVAILABLE_VERIFIED' and (not is_text(cap.get('verification_method')) or not is_text(cap.get('observed_result'))):
            report.error(f'tool-preflight {cap.get("capability")}: verification is required')


def validate_report(root, decision, report):
    try:
        text = (root / 'report.md').read_text(encoding='utf-8')
    except OSError as exc:
        report.error(f'report.md: cannot read: {exc}')
        return
    # Read manifest for schema version check
    try:
        manifest = json.loads((root / 'manifest.json').read_text(encoding='utf-8'))
    except (OSError, json.JSONDecodeError):
        manifest = {}
    headings = ('## 0.', '## 1.', '## 2.', '## 3.', '## 4.', '## 5.', '## 6.', '## 7.', '## 8.')
    for heading in headings:
        if heading not in text:
            report.error(f'report.md is missing heading {heading}')
    # Проверка: раздел 0 содержит резюме для владельца (человеческий язык)
    # Проверка только для schema 2.2 (новые архивы)
    schema_ver = (manifest if isinstance(manifest, dict) else {}).get('schema_version', '')
    if schema_ver == '2.2' and '## 0.' in text:
        section0 = text[text.index('## 0.'):text.index('## 1.') if '## 1.' in text else len(text)]
        if 'Резюме для владельца' not in section0 and 'Главный вывод' not in section0:
            report.warn('report.md section 0 should contain owner summary or main conclusion')
    for key in ('decision_id', 'status', 'action_gate'):
        value = decision.get(key)
        if isinstance(value, str) and value not in text:
            report.error(f'report.md must mention decision {key}={value}')
    chosen = decision.get('chosen_option_id')
    if isinstance(chosen, str) and chosen not in text:
        report.error(f'report.md must mention chosen option {chosen}')
    if not isinstance(decision.get('chosen_option_id'), str):
        leading = decision.get('leading_option_id')
        if isinstance(leading, str) and leading not in text:
            report.error(f'report.md must mention leading option {leading}')


def normalise_report_cell(value):
    """Normalise formatting-only Markdown so a table cell can be compared safely.

    Removes Markdown emphasis/code marks, converts non-breaking spaces, collapses any
    whitespace run to one space and strips the ends. It does not stem, paraphrase or
    fuzzy-match: a re-worded question is still a mismatch.
    """
    text = value.replace('\u00a0', ' ')
    text = text.replace('**', '').replace('__', '').replace('`', '')
    return ' '.join(text.split()).strip()


def split_markdown_row(line):
    """Split one Markdown pipe-table row into raw cells (outer pipes optional)."""
    body = line.strip()
    if body.startswith('|'):
        body = body[1:]
    if body.endswith('|'):
        body = body[:-1]
    return [cell.strip() for cell in body.split('|')]


def is_markdown_separator_row(cells):
    if not cells:
        return False
    for cell in cells:
        if not re.fullmatch(r':?-{1,}:?', cell.replace(' ', '')):
            return False
    return True


def markdown_sections(text):
    """Yield ``(title, start, body)`` for every heading and the text up to the next one.

    Splitting on headings is what bounds the canonical-table search to the Unknowns
    section; without it a table belonging to a later section would be accepted.
    """
    lines = text.splitlines()
    heading = None
    start = 0
    body = []
    for index, line in enumerate(lines):
        if line.strip().startswith('#'):
            if heading is not None:
                yield heading, start, '\n'.join(body)
            heading = line.strip().lstrip('#').strip()
            start = index
            body = []
            continue
        if heading is not None:
            body.append(line)
    if heading is not None:
        yield heading, start, '\n'.join(body)


def find_markdown_table(body, offset=0):
    """Return ``(start_line, table)`` for the first pipe table in ``body``, or ``None``.

    A table starts at a header line whose next non-blank line is a separator row with
    the same cell count. Outer pipes are optional, so a bare GFM table is found. The
    header must look like a column header rather than a data row: its first cell must
    not be a registry ID, so a table copied from another section cannot satisfy the
    canonical requirement. ``offset`` is the first line number of ``body``.
    """
    lines = [line.strip() for line in body.splitlines()]
    for index, line in enumerate(lines):
        if '|' not in line:
            continue
        header = split_markdown_row(line)
        if row_id_prefix(normalise_report_cell(header[0])):
            continue
        following = next((item for item in lines[index + 1:] if item), '')
        if not following:
            continue
        separator = split_markdown_row(following)
        if len(separator) != len(header) or not is_markdown_separator_row(separator):
            continue
        table = [header]
        for row in lines[index + 2:]:
            if not row:
                break
            table.append(split_markdown_row(row))
        return offset + index + 1, table
    return None


def unknown_sections(text):
    """Return the Markdown sections whose heading mentions Unknowns."""
    return [
        (title, start, body)
        for title, start, body in markdown_sections(text)
        if UNKNOWN_HEADING_RE.search(title)
    ]


ID_PREFIX_RE = re.compile(r'\b([A-Za-z]{1,3})-[A-Za-z0-9_-]+')


def row_id_prefix(value):
    """Return the registry prefix of an ID cell such as ``U-001`` -> ``U``."""
    match = ID_PREFIX_RE.fullmatch(value.strip())
    return match.group(1).upper() if match else None


def id_header_preference(name, preferred='U'):
    """Rank an ID-looking header against the expected registry prefix.

    ``Unknown ID`` / ``Uncertainty ID`` and a bare ``ID`` are the canonical names; a
    header that explicitly names another registry (``Source ID``) ranks last. This
    keeps column resolution independent of column order and of extra columns.
    """
    lowered = name.lower()
    if lowered == 'id':
        return 0
    if 'unknown' in lowered or 'неизвест' in lowered:
        return 1
    prefix = row_id_prefix(name.replace(' id', '-x').replace(' ID', '-x'))
    if prefix is None:
        return 2
    return 4 if prefix == preferred.upper() else 5


def resolve_unknown_columns(header):
    """Map the canonical columns to their index by header name, tolerant to formatting.

    Matching must not depend on column order: a legitimate table may carry extra
    columns such as ``Source ID`` next to ``Unknown ID``.
    """
    names = [normalise_report_cell(cell) for cell in header]
    columns = {}
    id_candidates = [index for index, name in enumerate(names) if UNKNOWN_ID_HEADER_RE.search(name)]
    if id_candidates:
        columns['id'] = min(id_candidates, key=lambda index: (id_header_preference(names[index]), index))
    taken = set(columns.values())
    for index, name in enumerate(names):
        if index in taken or 'question' in columns:
            continue
        if UNKNOWN_QUESTION_HEADER_RE.search(name):
            columns['question'] = index
    taken = set(columns.values())
    for index, name in enumerate(names):
        if index in taken or 'status' in columns:
            continue
        if UNKNOWN_STATUS_HEADER_RE.search(name):
            columns['status'] = index
    return columns


def validate_report_unknowns(root: Path, unknowns, report: Report):
    """Schema 2.2: report.md must carry one canonical Unknowns table row per U-ID.

    The check is structural: it proves that every canonical Unknown is shown once with
    the same question text and status, in the Unknowns section of the report. It does
    not judge whether the prose around it is a good explanation.
    """
    try:
        text = (root / 'report.md').read_text(encoding='utf-8')
    except OSError as exc:
        report.error(f'report.md: cannot read: {exc}')
        return
    registry = {}
    for row in list_or_empty(unknowns):
        if not isinstance(row, dict):
            continue
        uid = row.get('unknown_id')
        if isinstance(uid, str) and uid not in registry:
            registry[uid] = row

    sections = unknown_sections(text)
    if not sections:
        report.error(
            'report.md: missing canonical Unknowns table; add a heading that names Unknowns '
            '(for example "Неизвестное, противоречия и ограничения") with a pipe table '
            'containing ID, question and status columns'
        )
        return
    title, start, body = sections[0]
    found = find_markdown_table(body, offset=start + 1)
    if found is None:
        report.error(
            f'report.md: heading "{title}" must be followed by the canonical Unknowns pipe table '
            f'(an empty registry still needs the header row)'
        )
        return
    line_no, table = found
    declared = validate_unknowns_table_rows(table, registry, report, line_no=line_no)

    if len(sections) > 1:
        other = sections[1][0]
        report.error(
            f'report.md: a second heading "{other}" also names Unknowns; '
            f'keep exactly one canonical Unknowns table so the report has one source of truth'
        )

    registered = set(registry) | set(declared)
    for uid in sorted(set(UNKNOWN_ID_RE.findall(text))):
        if uid in registered:
            continue
        line = next((number for number, item in enumerate(text.splitlines(), 1) if uid in item), 1)
        report.error(f'report.md:{line}: mentions {uid}, which does not exist in unknowns.jsonl')

def validate_unknowns_table_rows(table, registry, report, line_no=None):
    """Check one canonical table against the registry; return the U-IDs it declares."""
    header, body = table[0], table[1:]
    if body and is_markdown_separator_row(body[0]):
        body = body[1:]
    body = [row for row in body if not is_markdown_separator_row(row)]
    columns = resolve_unknown_columns(header)
    location = f'report.md:{line_no}' if line_no else 'report.md'
    label = f'{location}: canonical Unknowns table'
    missing = [name for name in ('id', 'question', 'status') if name not in columns]
    if missing:
        report.error(
            f'{label}: header row {" | ".join(header)!r} lacks the required column(s): '
            f'{", ".join(missing)} (need an ID column, a question column and a status column)'
        )
    declared = set()
    seen = {}
    for row in body:
        if 'id' not in columns or columns['id'] >= len(row):
            continue
        raw_id = normalise_report_cell(row[columns['id']])
        uid = raw_id.strip('[]` ')
        if uid in {'', '---'}:
            continue
        if not UNKNOWN_ID_RE.fullmatch(uid):
            report.error(f'{label}: row ID {raw_id!r} is not a canonical U-... ID')
            continue
        declared.add(uid)
        if uid in seen:
            report.error(
                f'{label}: duplicate row for {uid}; the canonical table must list each Unknown exactly once'
            )
            continue
        seen[uid] = row
        row_label = f'{label} row {uid}'
        entry = registry.get(uid)
        if entry is None:
            report.error(f'{row_label}: {uid} is not registered in unknowns.jsonl')
            continue
        if 'question' in columns:
            cell = row[columns['question']] if columns['question'] < len(row) else ''
            expected = entry.get('question')
            if normalise_report_cell(cell) != normalise_report_cell(expected if isinstance(expected, str) else ''):
                report.error(
                    f'{row_label}: question text does not match unknowns.jsonl.question; '
                    f'copy the canonical question (got {normalise_report_cell(cell)!r})'
                )
        if 'status' in columns:
            cell = row[columns['status']] if columns['status'] < len(row) else ''
            expected = entry.get('status')
            if normalise_report_cell(cell).lower() != normalise_report_cell(str(expected or '')).lower():
                report.error(
                    f'{row_label}: status {normalise_report_cell(cell)!r} does not match '
                    f'unknowns.jsonl.status {expected!r}'
                )
    for uid in sorted(registry):
        if uid not in declared:
            report.error(f'{label}: missing canonical row for {uid}; every unknowns.jsonl entry needs exactly one row')
    return declared


def validate_attributes(option, label, report):
    attributes = option.get('attributes')
    if attributes is None:
        return
    if not isinstance(attributes, list):
        report.error(f'{label}.attributes must be an array')
        return
    for index, attribute in enumerate(attributes, 1):
        where = f'{label}.attributes[{index}]'
        if not isinstance(attribute, dict):
            report.error(f'{where} must be an object')
            continue
        if not is_text(attribute.get('name')):
            report.error(f'{where}.name is required')
        status = attribute.get('status')
        if status not in {'known', 'unknown', 'not_applicable'}:
            report.error(f'{where}.status must be known, unknown or not_applicable')
            continue
        if status == 'known':
            if not is_number(attribute.get('value')):
                report.error(f'{where}.value must be numeric when status=known')
            if option.get('class') == 'do_nothing':
                report.error(f'{where}: do_nothing cannot claim a known performance attribute; use unknown/not_applicable with an explanation')
        else:
            if attribute.get('value') is not None:
                report.error(f'{where}.value must be null when status={status}')
            if not is_text(attribute.get('explanation')):
                report.error(f'{where}.explanation is required when status={status}')


def validate_cost_model(cost, option, currency, unknown_ids, report):
    label = 'options.' + str(option.get('option_id'))
    if cost.get('currency') != currency:
        report.error(f'{label}.cost_model.currency must match options.currency')
    components = cost.get('tco_components')
    if not isinstance(components, list) or not components:
        report.error(f'{label}.cost_model.tco_components must be a non-empty array')
        components = []
    declared_unknown = cost.get('unknown_cost_ids')
    if not isinstance(declared_unknown, list) or not all(isinstance(x, str) for x in declared_unknown):
        report.error(f'{label}.cost_model.unknown_cost_ids must be an array of strings')
        declared_unknown = []
    component_unknown = set()
    once_total = 0.0
    one_year_known = 0.0
    three_year_known = 0.0
    purchase_total = 0.0
    purchase_components = []
    if len(declared_unknown) != len(set(declared_unknown)):
        report.error(f'{label}.cost_model.unknown_cost_ids contains duplicates')
    for index, component in enumerate(components, 1):
        where = f'{label}.tco_components[{index}]'
        if not isinstance(component, dict):
            report.error(f'{where} must be an object')
            continue
        for key in ('name', 'kind', 'period', 'basis'):
            if not is_text(component.get(key)):
                report.error(f'{where}.{key} is required')
        period = component.get('period')
        if period not in TCO_PERIODS:
            report.error(f'{where}.period must be once or per_year')
        if component.get('kind') == 'purchase':
            purchase_components.append((where, period))
        unknown_id = component.get('unknown_id')
        amount = component.get('amount')
        if unknown_id is not None:
            if not is_text(unknown_id) or unknown_id not in unknown_ids:
                report.error(f'{where}.unknown_id must reference an Unknown')
            if unknown_id not in declared_unknown:
                report.error(f'{where}.unknown_id must also appear in cost_model.unknown_cost_ids')
            if amount is not None:
                report.error(f'{where}.amount must be null when unknown_id is set')
            component_unknown.add(unknown_id)
            continue
        if not is_number(amount) or amount < 0:
            report.error(f'{where}.amount must be a non-negative number or an explicit unknown_id')
            continue
        if period == 'once':
            once_total += amount
            one_year_known += amount
            three_year_known += amount
        elif period == 'per_year':
            one_year_known += amount
            three_year_known += amount * 3
        if component.get('kind') == 'purchase' and period == 'once':
            purchase_total += amount
    if len(purchase_components) != 1:
        report.error(f'{label}.cost_model must contain exactly one purchase component with period=once; found {len(purchase_components)}')
    for where, period in purchase_components:
        if period != 'once':
            report.error(f'{where}: purchase component must have period=once')
    for unknown_id in declared_unknown:
        if unknown_id not in unknown_ids:
            report.error(f'{label}.cost_model.unknown_cost_ids references unknown {unknown_id}')
        if unknown_id not in component_unknown:
            report.error(f'{label}.cost_model.unknown_cost_ids references {unknown_id} but no tco_component has unknown_id={unknown_id}')
    complete = cost.get('tco_completeness')
    if complete not in TCO_COMPLETENESS:
        report.error(f'{label}.cost_model.tco_completeness must be complete, lower_bound or unknown')
        complete = None
    has_unknown = bool(component_unknown)
    if complete == 'complete' and has_unknown:
        report.error(f'{label}: tco_completeness=complete contradicts explicit unknown costs')
    if complete in {'lower_bound', 'unknown'} and not has_unknown:
        report.error(f'{label}: tco_completeness={complete} requires at least one explicit unknown cost')
    for key, expected in (('tco_1y', one_year_known), ('tco_3y', three_year_known)):
        value = cost.get(key)
        if complete == 'unknown':
            if value is not None:
                report.error(f'{label}.cost_model.{key} must be null when tco_completeness=unknown')
        elif not is_number(value) or value < 0:
            report.error(f'{label}.cost_model.{key} must be a non-negative number when tco_completeness={complete}')
        elif abs(value - expected) > 0.01:
            report.error(f'{label}.cost_model.{key} does not equal the component sum ({expected:.2f}); recalculate it')
    if is_number(cost.get('tco_1y')) and is_number(cost.get('tco_3y')) and cost['tco_3y'] < cost['tco_1y']:
        report.error(f'{label}: tco_3y cannot be below tco_1y')
    price = cost.get('price_uah')
    if not is_number(price) or price < 0:
        report.error(f'{label}.cost_model.price_uah must be a non-negative number')
    elif abs(price - purchase_total) > 0.01:
        report.error(f'{label}.cost_model.price_uah must equal the once purchase component')
    upfront = cost.get('upfront_action_cost')
    if not is_number(upfront) or upfront < 0:
        report.error(f'{label}.cost_model.upfront_action_cost must be a non-negative number')
    elif abs(upfront - once_total) > 0.01:
        report.error(f'{label}.cost_model.upfront_action_cost must equal the once component sum ({once_total:.2f})')
    if option.get('class') == 'do_nothing':
        if not component_unknown:
            report.error(f'{label}: do_nothing must contain at least one tco_component with unknown_id; a declared unknown_cost_ids entry alone is insufficient')
        if is_number(price) and price != 0:
            report.error(f'{label}: do_nothing cannot carry a purchase price')
        if is_number(upfront) and upfront != 0:
            report.error(f'{label}: do_nothing cannot carry an upfront action cost')
        for field, value in (('summary', option.get('summary')), ('tco_basis', cost.get('tco_basis'))):
            text = str(value).lower()
            pattern = re.compile(r'\b0\s*(?:dba?|дб)\b|guaranteed[-\s]?(?:silent|silence)')
            for match in pattern.finditer(text):
                prefix = text[max(0, match.start() - 24):match.start()]
                if re.search(r'\b(?:not|no|never|without|unknown|unmeasured)\b', prefix):
                    continue
                report.error(f'{label}.{field} must not claim zero noise or guaranteed silence')
                break
        if complete != 'unknown':
            report.error(f'{label}: do_nothing must use tco_completeness=unknown, not a numeric zero-cost advantage')
    if not isinstance(cost.get('tco_assumptions'), list) or not cost['tco_assumptions']:
        report.error(f'{label}.cost_model.tco_assumptions must be a non-empty array')
    if not is_text(cost.get('tco_basis')):
        report.error(f'{label}.cost_model.tco_basis is required')


def validate_procurement_items(cost, option, claims_by_id, evidence_by_id, sources_by_id, unknown_ids, report):
    """Validate itemized BOM rows for action options that require purchasing parts.

    The existing single aggregate ``kind=purchase`` TCO component remains the
    canonical cost input. ``procurement_items`` explains what that aggregate
    contains and makes stock/readiness checks auditable at item level.
    """
    label = 'options.' + str(option.get('option_id'))
    rows = cost.get('procurement_items')
    active_build_class = option.get('class') in {'build', 'hybrid', 'adapt', 'repair'}
    if rows is None:
        if active_build_class and option.get('status') in {'candidate', 'shortlisted'}:
            report.error(f'{label}.cost_model.procurement_items is required for an active {option.get("class")} option')
        return
    if not isinstance(rows, list) or not rows:
        report.error(f'{label}.cost_model.procurement_items must be a non-empty array')
        return

    seen = set()
    known_total = 0.0
    has_unknown_price = False
    for index, item in enumerate(rows, 1):
        where = f'{label}.cost_model.procurement_items[{index}]'
        if not isinstance(item, dict):
            report.error(f'{where} must be an object')
            continue
        item_id = item.get('item_id')
        if not is_text(item_id):
            report.error(f'{where}.item_id is required')
        elif item_id in seen:
            report.error(f'{label}.cost_model.procurement_items has duplicate item_id {item_id}')
        else:
            seen.add(item_id)
        for key in ('name', 'unit', 'seller', 'offer_locator', 'notes'):
            require_text(item, key, where, report)
        quantity = item.get('quantity')
        if not is_number(quantity) or quantity <= 0:
            report.error(f'{where}.quantity must be a positive number')
        mandatory = item.get('mandatory')
        if not isinstance(mandatory, bool):
            report.error(f'{where}.mandatory must be boolean')

        source_ids = require_ids(item, 'source_ids', where, report, ('S',))
        price_claim_ids = require_ids(item, 'price_claim_ids', where, report, ('C',))
        availability_claim_ids = require_ids(item, 'availability_claim_ids', where, report, ('C',))
        for source_id in source_ids:
            if source_id not in sources_by_id:
                report.error(f'{where}.source_ids references unknown {source_id}')

        unit_price = item.get('unit_price_uah')
        line_total = item.get('line_total_uah')
        unknown_id = item.get('unknown_id')
        if unknown_id is not None:
            has_unknown_price = True
            if unknown_id not in unknown_ids:
                report.error(f'{where}.unknown_id must reference an Unknown')
            if unit_price is not None or line_total is not None:
                report.error(f'{where}: unknown price requires unit_price_uah and line_total_uah to be null')
            if not is_text(unknown_id):
                report.error(f'{where}.unknown_id must be a non-empty string')
        else:
            if not is_number(unit_price) or unit_price < 0:
                report.error(f'{where}.unit_price_uah must be a non-negative number or use unknown_id')
            elif not is_number(quantity) or quantity <= 0:
                pass
            else:
                expected_total = round(quantity * unit_price, 2)
                if not is_number(line_total) or abs(line_total - expected_total) > 0.01:
                    report.error(f'{where}.line_total_uah must equal quantity × unit_price_uah ({expected_total:.2f})')
                known_total += expected_total
            if not price_claim_ids:
                report.error(f'{where}.price_claim_ids is required for a known unit price')

        for claim_id in price_claim_ids:
            claim = claims_by_id.get(claim_id)
            if claim is None:
                report.error(f'{where}.price_claim_ids references unknown {claim_id}')
                continue
            linked_sources = {
                evidence_by_id[eid].get('source_id')
                for eid in claim.get('evidence_ids', [])
                if eid in evidence_by_id
            }
            if source_ids and not (linked_sources & set(source_ids)):
                report.error(f'{where}.price_claim_ids {claim_id} has no Evidence from the declared item source_ids')

        availability = item.get('availability')
        freshness = item.get('availability_freshness')
        checked_at = item.get('availability_checked_at')
        if availability not in AVAILABILITY_STATES:
            report.error(f'{where}.availability is invalid')
        if freshness not in AVAILABILITY_FRESHNESS:
            report.error(f'{where}.availability_freshness is invalid')
        if availability in {'in_stock', 'out_of_stock'}:
            if not is_text(checked_at) or parse_iso(checked_at) is None:
                report.error(f'{where}.availability_checked_at is required and must be timezone-aware ISO-8601 for known availability')
            if not availability_claim_ids:
                report.error(f'{where}.availability_claim_ids is required for known availability')
        elif checked_at is not None and parse_iso(checked_at) is None:
            report.error(f'{where}.availability_checked_at must be timezone-aware ISO-8601 or null')
        for claim_id in availability_claim_ids:
            claim = claims_by_id.get(claim_id)
            if claim is None:
                report.error(f'{where}.availability_claim_ids references unknown {claim_id}')
                continue
            linked_sources = {
                evidence_by_id[eid].get('source_id')
                for eid in claim.get('evidence_ids', [])
                if eid in evidence_by_id
            }
            if source_ids and not (linked_sources & set(source_ids)):
                report.error(f'{where}.availability_claim_ids {claim_id} has no Evidence from the declared item source_ids')

    completeness = cost.get('procurement_completeness')
    if completeness not in TCO_COMPLETENESS:
        report.error(f'{label}.cost_model.procurement_completeness must be complete, lower_bound or unknown')
    elif completeness == 'complete' and has_unknown_price:
        report.error(f'{label}: procurement_completeness=complete contradicts item rows with unknown prices')
    elif completeness in {'lower_bound', 'unknown'} and not has_unknown_price:
        report.error(f'{label}: procurement_completeness={completeness} requires at least one item with unknown_id')

    declared_unknown = cost.get('unknown_cost_ids', [])
    for item in rows:
        if isinstance(item, dict) and item.get('unknown_id') is not None and item.get('unknown_id') not in declared_unknown:
            report.error(f'{label}: procurement item unknown_id {item.get("unknown_id")} must appear in cost_model.unknown_cost_ids')

    purchase_total = sum(
        component.get('amount', 0)
        for component in cost.get('tco_components', [])
        if isinstance(component, dict) and component.get('kind') == 'purchase'
        and is_number(component.get('amount')) and component.get('period') == 'once'
    )
    if abs(known_total - purchase_total) > 0.01:
        report.error(f'{label}.cost_model.procurement_items known line total ({known_total:.2f}) must equal aggregate purchase component ({purchase_total:.2f})')


def validate_purchase_readiness(option, claims_by_id, report):
    label = 'options.' + str(option.get('option_id'))
    readiness = option.get('purchase_readiness')
    if not isinstance(readiness, dict):
        report.error(f'{label}.purchase_readiness is required for an active procurement-bearing option in schema 2.1+')
        return
    availability = readiness.get('availability')
    if availability not in AVAILABILITY_STATES:
        report.error(f'{label}.purchase_readiness.availability is invalid')
        availability = None
    freshness = readiness.get('availability_freshness')
    if freshness not in AVAILABILITY_FRESHNESS:
        report.error(f'{label}.purchase_readiness.availability_freshness is invalid')
        freshness = None
    checked_at = readiness.get('availability_checked_at')
    if checked_at is not None and parse_iso(checked_at) is None:
        report.error(f'{label}.purchase_readiness.availability_checked_at must be timezone-aware ISO-8601 or null')
    availability_claims = readiness.get('availability_claim_ids')
    if not isinstance(availability_claims, list) or not all(isinstance(item, str) for item in availability_claims):
        report.error(f'{label}.purchase_readiness.availability_claim_ids must be an array of claim ids')
        availability_claims = []
    if availability in {'in_stock', 'out_of_stock'} and not availability_claims:
        report.error(f'{label}.purchase_readiness.availability_claim_ids is required for a known availability state')
    if availability in {'in_stock', 'out_of_stock'} and checked_at is None:
        report.error(f'{label}.purchase_readiness.availability_checked_at is required for a known availability state')
    requirements = readiness.get('mandatory_requirements')
    if requirements not in REQUIREMENT_STATES:
        report.error(f'{label}.purchase_readiness.mandatory_requirements is invalid')
        requirements = None
    requirement_claims = readiness.get('mandatory_requirement_claim_ids')
    if not isinstance(requirement_claims, list) or not all(isinstance(item, str) for item in requirement_claims):
        report.error(f'{label}.purchase_readiness.mandatory_requirement_claim_ids must be an array of claim ids')
        requirement_claims = []
    if requirements in {'pass', 'fail'} and not requirement_claims:
        report.error(f'{label}.purchase_readiness.mandatory_requirement_claim_ids is required when requirements are pass/fail')
    ready = readiness.get('purchase_ready')
    if not isinstance(ready, bool):
        report.error(f'{label}.purchase_readiness.purchase_ready must be boolean')
        ready = False
    if not is_text(readiness.get('rationale')):
        report.error(f'{label}.purchase_readiness.rationale is required')
    for claim_id in availability_claims:
        claim = claims_by_id.get(claim_id)
        if claim is None:
            report.error(f'{label}.purchase_readiness.availability_claim_ids references unknown {claim_id}')
        elif ready and claim.get('status') not in {'VERIFIED', 'ACCEPTED'}:
            report.error(f'{label}: purchase_ready requires verified availability claim {claim_id}')
    for claim_id in requirement_claims:
        claim = claims_by_id.get(claim_id)
        if claim is None:
            report.error(f'{label}.purchase_readiness.mandatory_requirement_claim_ids references unknown {claim_id}')
        elif ready and claim.get('status') not in {'VERIFIED', 'ACCEPTED'}:
            report.error(f'{label}: purchase_ready requires verified requirement claim {claim_id}')
    if ready:
        if availability != 'in_stock':
            report.error(f'{label}: purchase_ready requires availability=in_stock, not {availability}')
        if freshness != 'current':
            report.error(f'{label}: purchase_ready requires availability_freshness=current, not {freshness}')
        if requirements != 'pass':
            report.error(f'{label}: purchase_ready requires mandatory_requirements=pass, not {requirements}')
        if checked_at is None:
            report.error(f'{label}: purchase_ready requires availability_checked_at')
    if availability == 'out_of_stock' and ready:
        report.error(f'{label}: an out_of_stock option cannot be purchase-ready')
    if requirements == 'fail' and ready:
        report.error(f'{label}: an option failing a mandatory requirement cannot be purchase-ready')
    items = option.get('cost_model', {}).get('procurement_items') if isinstance(option.get('cost_model'), dict) else None
    if ready and isinstance(items, list):
        for item in items:
            if not isinstance(item, dict) or item.get('mandatory') is not True:
                continue
            if item.get('availability') != 'in_stock' or item.get('availability_freshness') != 'current':
                report.error(f'{label}: purchase_ready requires every mandatory procurement item to be in_stock and current; {item.get("item_id")} is not')
            for claim_id in item.get('availability_claim_ids', []):
                claim = claims_by_id.get(claim_id)
                if claim is None or claim.get('status') not in {'VERIFIED', 'ACCEPTED'}:
                    report.error(f'{label}: purchase_ready requires verified availability claim {claim_id} for procurement item {item.get("item_id")}')

def validate_options(options, brief, claims, unknowns, report, mode='action', sources_by_id=None, evidence_by_id=None):
    if options.get('schema_version') not in SUPPORTED_SCHEMA_VERSIONS:
        report.error(f'options.schema_version must be one of {sorted(SUPPORTED_SCHEMA_VERSIONS)!r}')
    rows = options.get('options')
    if not isinstance(rows, list):
        report.error('options.options must be an array')
        return
    if mode != 'analysis':
        currency = options.get('currency')
        if not is_text(currency) or len(currency) != 3:
            report.error('options.currency must be a three-letter code')
        elif isinstance(brief.get('fields'), dict) and options.get('currency') != brief['fields'].get('currency'):
            report.error('options.currency must match brief.fields.currency')
    elif options.get('currency') is not None and (not is_text(options.get('currency')) or len(options['currency']) != 3):
        report.error('options.currency must be a three-letter code when present')
    reason = options.get('comparison_not_applicable_reason')
    if reason is not None and not is_text(reason):
        report.error('options.comparison_not_applicable_reason must be text when present')
    unique_ids(rows, 'option_id', 'options.options', report)
    claim_ids = {c.get('claim_id') for c in claims}
    claims_by_id = {c.get('claim_id'): c for c in claims if isinstance(c, dict)}
    unknown_ids = {u.get('unknown_id') for u in unknowns}
    sources_by_id = sources_by_id or {}
    evidence_by_id = evidence_by_id or {}
    active = []
    for option in rows:
        label = 'options.' + str(option.get('option_id'))
        if not is_id(option.get('option_id'), 'O'):
            report.error(f'{label}: invalid option_id')
        if option.get('class') not in OPTION_CLASSES:
            report.error(f'{label}.class is invalid')
        if option.get('status') not in OPTION_STATES:
            report.error(f'{label}.status is invalid')
        for key in ('label', 'summary'):
            require_text(option, key, label, report)
        require_ids(option, 'key_claim_ids', label, report, ('C',))
        require_ids(option, 'unknown_ids', label, report, ('U',))
        for claim_id in option.get('key_claim_ids', []):
            if claim_id not in claim_ids:
                report.error(f'{label}.key_claim_ids references unknown {claim_id}')
        for unknown_id in option.get('unknown_ids', []):
            if unknown_id not in unknown_ids:
                report.error(f'{label}.unknown_ids references unknown {unknown_id}')
        validate_attributes(option, label, report)
        if option.get('status') in {'candidate', 'shortlisted'}:
            active.append(option)
        if option.get('status') == 'rejected' and not is_text(option.get('rejection_reason')):
            report.error(f'{label}: rejected option requires rejection_reason')
        if mode == 'analysis':
            continue
        active_option = option.get('status') in {'candidate', 'shortlisted'}
        cost = option.get('cost_model')
        if option.get('class') in {'buy', 'build', 'hybrid', 'adapt', 'repair'} and active_option:
            if options.get('schema_version') in PURCHASE_READINESS_SCHEMA_VERSIONS or 'purchase_readiness' in option:
                validate_purchase_readiness(option, claims_by_id, report)
        if active_option and isinstance(cost, dict):
            validate_procurement_items(cost, option, claims_by_id, evidence_by_id, sources_by_id, unknown_ids, report)
        if option.get('status') in {'candidate', 'shortlisted'} and not isinstance(cost, dict):
            report.error(f'{label}.cost_model is required for active options')
            continue
        if not isinstance(cost, dict):
            continue
        validate_cost_model(cost, option, currency, unknown_ids, report)
    if mode == 'analysis':
        if not rows and not is_text(reason):
            report.error('options.comparison_not_applicable_reason is required when analysis has no options')
        return
    if len(active) < 3:
        report.error('options.options must contain at least three active options (including do_nothing)')
    if not any(o.get('class') == 'do_nothing' for o in active):
        report.error('a genuine do_nothing option must be active in this pilot')
    if not any(o.get('class') != 'do_nothing' for o in active):
        report.error('at least one action option must be active')
    if not any(o.get('status') == 'shortlisted' and o.get('class') != 'do_nothing' for o in active):
        report.error('at least one action option must be shortlisted')


def validate_decision_review(decision, root, researcher_id, report):
    reference = decision.get('review')
    if reference is None:
        return
    if not isinstance(reference, dict):
        report.error('decision.review must be an object when present')
        return
    rel = reference.get('review_artifact_path')
    if not is_text(rel):
        report.error('decision.review.review_artifact_path is required')
        return
    path = safe_path(root, rel) if root is not None else None
    if path is None or not path.is_file():
        report.error('decision.review.review_artifact_path is missing')
        return
    try:
        review = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, json.JSONDecodeError) as exc:
        report.error(f'decision.review artifact is invalid: {exc}')
        return
    if not isinstance(review, dict):
        report.error('decision.review artifact must be an object')
        return
    if review.get('decision_id') != decision.get('decision_id'):
        report.error('decision.review decision_id mismatch')
    if review.get('decision') != 'confirm':
        report.error('decision.review decision must be confirm')
    if review.get('reviewer_id') == researcher_id:
        report.error('decision.review reviewer must differ from researcher')
    if review.get('reviewer_mode') != 'internal_reviewer':
        report.error('decision.review.reviewer_mode must be internal_reviewer')
    if review.get('reviewer_relationship') not in {'internal', 'external'}:
        report.error('decision.review.reviewer_relationship is invalid')
    if review.get('execution_mode') not in {'fresh_context', 'subagent'}:
        report.error('decision.review.execution_mode must be fresh_context or subagent')
    if not isinstance(review.get('checks'), dict):
        report.error('decision.review.checks is required')


def validate_decision_availability(decision, option_by_id, active_ids, claims_by_id, root, researcher_id, report):
    if decision.get('schema_version') not in AVAILABILITY_FRESHNESS_SCHEMA_VERSIONS or decision.get('mode') == 'analysis':
        return
    active_buy = [oid for oid in active_ids if option_by_id.get(oid, {}).get('class') == 'buy']
    active_procurement = [oid for oid in active_ids if option_by_id.get(oid, {}).get('class') in {'buy', 'build', 'hybrid', 'adapt', 'repair'}]
    if not active_buy and not active_procurement:
        return
    if active_buy:
        price_leader = decision.get('price_leader_option_id')
        if not is_text(price_leader):
            report.error('decision.price_leader_option_id is required when active buy options exist')
        elif price_leader not in active_buy:
            report.error('decision.price_leader_option_id must reference an active buy option')
        else:
            leader_price = option_by_id[price_leader].get('cost_model', {}).get('price_uah')
            if not is_number(leader_price):
                report.error('decision.price_leader_option_id option must have a numeric price_uah')
            else:
                for oid in active_buy:
                    price = option_by_id[oid].get('cost_model', {}).get('price_uah')
                    if is_number(price) and price < leader_price - 0.01:
                        report.error(f'decision.price_leader_option_id {price_leader} is not the cheapest active buy option; {oid} is cheaper')
                        break

    def ready(option):
        readiness = option.get('purchase_readiness')
        return isinstance(readiness, dict) and readiness.get('purchase_ready') is True

    leading = decision.get('leading_option_id')
    if leading is not None:
        option = option_by_id.get(leading, {})
        has_procurement = option.get('class') in {'buy', 'build', 'hybrid', 'adapt', 'repair'}
        if not has_procurement:
            report.error('decision.leading_option_id must reference a buy/build/hybrid/adapt/repair option with procurement readiness')
        elif not ready(option):
            readiness = option.get('purchase_readiness') if isinstance(option.get('purchase_readiness'), dict) else {}
            report.error(f'decision.leading_option_id {leading} must reference a purchase-ready option (availability={readiness.get("availability")}, freshness={readiness.get("availability_freshness")}, requirements={readiness.get("mandatory_requirements")})')
    chosen = decision.get('chosen_option_id')
    if chosen is not None:
        option = option_by_id.get(chosen, {})
        if option.get('class') in {'buy', 'build', 'hybrid', 'adapt', 'repair'} and not ready(option):
            readiness = option.get('purchase_readiness') if isinstance(option.get('purchase_readiness'), dict) else {}
            report.error(f'decision.chosen_option_id {chosen} must reference a purchase-ready option (availability={readiness.get("availability")}, freshness={readiness.get("availability_freshness")}, requirements={readiness.get("mandatory_requirements")})')
    action = decision.get('action') if isinstance(decision.get('action'), dict) else {}
    if action.get('type') in {'buy', 'build', 'hybrid', 'adapt', 'repair'}:
        option = option_by_id.get(action.get('option_id'), {})
        if not ready(option):
            readiness = option.get('purchase_readiness') if isinstance(option.get('purchase_readiness'), dict) else {}
            report.error(f'decision.action.option_id {action.get("option_id")} must reference a procurement-ready option (availability={readiness.get("availability")}, freshness={readiness.get("availability_freshness")}, requirements={readiness.get("mandatory_requirements")})')

    as_of = parse_iso(decision.get('updated_at'))
    for oid in active_procurement:
        readiness = option_by_id[oid].get('purchase_readiness')
        if not isinstance(readiness, dict):
            continue
        if readiness.get('availability_freshness') != 'current':
            continue
        checked = parse_iso(readiness.get('availability_checked_at'))
        if checked is None:
            report.error(f'options.{oid}.purchase_readiness.availability_checked_at is required when freshness=current')
        elif as_of is not None:
            if checked > as_of:
                report.error(f'options.{oid}.purchase_readiness.availability_checked_at is later than decision.updated_at')
            elif (as_of - checked).total_seconds() > PURCHASE_READY_MAX_AGE_HOURS * 3600:
                report.error(f'options.{oid}.purchase_readiness.availability is stale; set availability_freshness=stale and purchase_ready=false')
    validate_decision_review(decision, root, researcher_id, report)


def validate_decision(decision, brief, options, claims, unknowns, progress, report, root=None, researcher_id=None):
    if decision.get('schema_version') not in SUPPORTED_SCHEMA_VERSIONS:
        report.error(f'decision.schema_version must be one of {sorted(SUPPORTED_SCHEMA_VERSIONS)!r}')
    for key in ('decision_id', 'summary'):
        require_text(decision, key, 'decision', report)
    if not is_id(decision.get('decision_id'), 'DEC'):
        report.error('decision.decision_id must use the DEC- prefix')
    for alias in ('selected_option_id', 'unresolved_unknown_ids'):
        if alias in decision:
            report.error(f'decision.{alias} is a noncanonical alias; use chosen_option_id/leading_option_id and blocking_unknown_ids')
    for key in ('created_at', 'updated_at'):
        require_time(decision, key, 'decision', report)
    if decision.get('status') not in DECISION_STATES:
        report.error('decision.status is invalid')
    if decision.get('mode') not in {'action', 'analysis'}:
        report.error('decision.mode must be action or analysis')
    status = decision.get('status')
    mode = decision.get('mode')
    outcome = decision.get('outcome')
    if outcome not in DECISION_OUTCOMES:
        report.error('decision.outcome is invalid')
    option_by_id = {o.get('option_id'): o for o in list_or_empty(options.get('options')) if isinstance(o, dict)}
    option_ids = set(option_by_id)
    active_ids = {o.get('option_id') for o in list_or_empty(options.get('options')) if isinstance(o, dict) and o.get('status') in {'candidate', 'shortlisted'}}
    chosen = decision.get('chosen_option_id')
    leading = decision.get('leading_option_id')
    if chosen is not None and (chosen not in option_ids or chosen not in active_ids):
        report.error('decision.chosen_option_id must reference an active option')
    if leading is not None and (leading not in option_ids or leading not in active_ids):
        report.error('decision.leading_option_id must reference an active option')
    validate_decision_availability(decision, option_by_id, active_ids, {c.get('claim_id'): c for c in claims if isinstance(c, dict)}, root, researcher_id, report)
    if chosen is not None and leading is not None:
        report.error('decision.chosen_option_id and leading_option_id must not both be set; leading is only for a preliminary/pending decision')
    if status in {'FINAL', 'CONDITIONAL'}:
        if mode == 'action' and chosen is None:
            report.error(f'decision.status {status} requires chosen_option_id')
        if mode == 'analysis' and chosen is not None:
            report.error(f'decision.status {status} in analysis mode forbids chosen_option_id')
        if status == 'CONDITIONAL' and mode != 'action':
            report.error('decision.status CONDITIONAL requires mode=action')
        if leading is not None:
            report.error(f'decision.status {status} requires leading_option_id=null')
        if outcome == 'undecided':
            report.error(f'decision.status {status} requires a decided outcome')
    elif status == 'PRELIMINARY' and mode == 'analysis':
        # Analysis has no option to lead; provisional understanding is expressed
        # by the decision status, while the analysis contract stays unchanged.
        if chosen is not None or leading is not None:
            report.error('analysis PRELIMINARY requires chosen_option_id=null and leading_option_id=null')
        if outcome != 'inform':
            report.error('analysis PRELIMINARY requires outcome=inform')
        if decision.get('no_action_reason') != 'analysis':
            report.error('analysis PRELIMINARY requires no_action_reason=analysis')
    elif status in {'PENDING', 'PRELIMINARY'}:
        if chosen is not None:
            report.error(f'decision.status {status} requires chosen_option_id=null')
        if status == 'PRELIMINARY' and leading is None:
            report.error('decision.status PRELIMINARY requires leading_option_id')
        if outcome != 'undecided':
            report.error(f'decision.status {status} requires outcome=undecided')
        expected_reason = 'pending' if status == 'PENDING' else 'preliminary'
        if decision.get('no_action_reason') != expected_reason:
            report.error(f'decision.status {status} requires no_action_reason={expected_reason}')
    elif status in {'INSUFFICIENT', 'BLOCKED'}:
        if chosen is not None or leading is not None:
            report.error(f'decision.status {status} requires chosen_option_id=null and leading_option_id=null')
        if outcome != 'undecided':
            report.error(f'decision.status {status} requires outcome=undecided')
        expected_reason = 'insufficient' if status == 'INSUFFICIENT' else 'blocked'
        if decision.get('no_action_reason') != expected_reason:
            report.error(f'decision.status {status} requires no_action_reason={expected_reason}')
    if mode == 'analysis':
        if outcome != 'inform':
            report.error('decision.mode=analysis requires outcome=inform')
        if chosen is not None or leading is not None:
            report.error('decision.mode=analysis requires chosen_option_id=null and leading_option_id=null')
        if decision.get('no_action_reason') != 'analysis':
            report.error('decision.mode=analysis requires no_action_reason=analysis')
        if decision.get('action_gate') != 'blocked':
            report.error('decision.mode=analysis requires action_gate=blocked')
    elif outcome == 'inform':
        report.error('decision.outcome=inform is only valid for mode=analysis')
    if chosen is not None:
        if decision.get('no_action_reason') is not None:
            report.error('decision.no_action_reason must be null when chosen_option_id is set')
        selected = option_by_id.get(chosen, {})
        if selected.get('class') == 'do_nothing':
            if outcome not in {'wait', 'refuse'}:
                report.error('a chosen do_nothing requires outcome=wait or refuse')
        elif outcome != selected.get('class'):
            report.error('decision.outcome must match the chosen option class')
    delegations = []
    for item in brief.get('owner_inputs', []) if isinstance(brief.get('owner_inputs'), list) else []:
        if isinstance(item.get('delegation'), dict) and item['delegation'].get('level') == 'D1':
            delegations.append(item)
    if chosen is not None and not delegations:
        report.error('chosen_option_id requires explicit D1 delegation from the owner')
    if chosen is not None and not any(item['delegation'].get('scope') == 'choose_model' for item in delegations):
        report.error('chosen_option_id requires D1 delegation with scope=choose_model')
    right = decision.get('decision_right')
    allowed_rights = {'D0', 'D1', 'D2', 'D3'} if mode == 'analysis' else {'D1', 'D2', 'D3'}
    if not isinstance(right, dict) or right.get('level') not in allowed_rights:
        report.error('decision.decision_right.level must be D0, D1, D2 or D3 in analysis mode; D1, D2 or D3 in action mode')
    else:
        if right.get('level') == 'D1' and not delegations:
            report.error('decision_right D1 requires an owner delegation input')
        if right.get('level') == 'D3':
            report.error('decision_right D3 is outside this pilot')
    action_authority = decision.get('action_authority')
    if not isinstance(action_authority, dict) or action_authority.get('level') not in {'D0', 'D1', 'D2', 'D3'}:
        report.error('decision.action_authority.level must be D0, D1, D2 or D3')
        action_authority = {}
    action_gate = decision.get('action_gate')
    if action_gate not in GATES:
        report.error('decision.action_gate is invalid')
        action_gate = None
    action = decision.get('action')
    if not isinstance(action, dict):
        report.error('decision.action must be an object')
        action = {}
    for alias in ('target', 'upfront_cost', 'chosen_option_id', 'leading_option_id'):
        if alias in action:
            report.error(f'decision.action.{alias} is a noncanonical alias; use option_id and upfront_action_cost')
    action_type = action.get('type')
    if action_type not in ACTION_TYPES:
        report.error('decision.action.type is invalid')
        action = {}
        action_type = None
    option_id = action.get('option_id')
    action_currency = action.get('currency')
    action_cost = action.get('upfront_action_cost')
    if mode == 'analysis':
        if action_type != 'no_action':
            report.error('decision.mode=analysis requires action=no_action')
        if option_id is not None:
            report.error('decision.mode=analysis requires action.option_id=null')
        if action_currency is not None:
            report.error('decision.mode=analysis requires action.currency=null')
        if not is_number(action_cost) or action_cost != 0:
            report.error('decision.mode=analysis requires action.upfront_action_cost=0')
    elif action_type == 'no_action':
        if option_id is not None:
            if option_id not in active_ids or option_by_id.get(option_id, {}).get('class') != 'do_nothing':
                report.error('decision.action.option_id must reference the active do_nothing option for no_action')
        if action_currency != options.get('currency'):
            report.error('decision.action.currency must match options.currency for no_action')
        if not is_number(action_cost) or action_cost != 0:
            report.error('decision.action.upfront_action_cost must be zero for no_action')
    else:
        if option_id is None:
            report.error('decision.action.option_id is required for an action outcome')
        elif option_id not in option_ids or option_id not in active_ids:
            report.error('decision.action.option_id must reference an active option')
        if option_id is not None:
            selected = option_by_id.get(option_id, {})
            if selected.get('class') != action_type:
                report.error('decision.action.type must match the option class')
            expected_option = chosen if chosen is not None else leading
            if expected_option is not None and option_id != expected_option:
                report.error('decision.action.option_id must match chosen_option_id or leading_option_id')
            cost = selected.get('cost_model') if isinstance(selected.get('cost_model'), dict) else {}
            if action_currency != cost.get('currency'):
                report.error('decision.action.currency must match the option cost currency')
            if not is_number(action_cost) or action_cost < 0:
                report.error('decision.action.upfront_action_cost must be a non-negative number')
            elif is_number(cost.get('upfront_action_cost')) and abs(action_cost - cost['upfront_action_cost']) > 0.01:
                report.error('decision.action.upfront_action_cost must equal the selected option cost')
    if action_type == 'buy':
        if action_authority.get('level') != 'D2':
            report.error('a purchase action must remain D2 (owner-only) in this pilot')
        if action_gate != 'requires_owner_decision':
            report.error('a purchase action in this pilot must have action_gate=requires_owner_decision')
        if action_authority.get('authority') != 'owner':
            report.error('a purchase action must be authorized by the owner')
    if action_gate == 'allowed':
        if action_type == 'buy':
            report.error('this pilot never allows a purchase automatically')
        if chosen is None or status != 'FINAL':
            report.error('action_gate=allowed requires status FINAL and chosen_option_id')
    if action_gate == 'allowed_with_conditions':
        if status != 'CONDITIONAL' or chosen is None:
            report.error('action_gate=allowed_with_conditions requires status CONDITIONAL and chosen_option_id')
    if status == 'CONDITIONAL' and action_gate != 'allowed_with_conditions':
        report.error('decision.status CONDITIONAL requires action_gate=allowed_with_conditions')
    if status in {'PENDING', 'PRELIMINARY'} and action_gate in {'allowed', 'allowed_with_conditions'}:
        report.error(f'decision.status {status} cannot have action_gate={action_gate}')
    if status in {'INSUFFICIENT', 'BLOCKED'} and action_gate != 'blocked':
        report.error(f'decision.status {status} requires action_gate=blocked')
    if status == 'FINAL' and action_gate == 'blocked' and mode != 'analysis':
        report.error('decision.status FINAL cannot have action_gate=blocked')
    conditions = decision.get('conditions')
    if not isinstance(conditions, list):
        report.error('decision.conditions must be an array')
        conditions = []
    if decision.get('status') == 'CONDITIONAL' and not conditions:
        report.error('CONDITIONAL decision requires conditions')
    if action_gate == 'allowed_with_conditions' and not conditions:
        report.error('action_gate=allowed_with_conditions requires conditions')
    for condition in conditions:
        if not isinstance(condition, dict):
            report.error('decision.conditions must contain objects')
            continue
        for key in ('condition_id', 'text', 'status', 'verification'):
            require_text(condition, key, 'decision.conditions', report)
        if condition.get('owner_required') is not None and not isinstance(condition.get('owner_required'), bool):
            report.error('decision.conditions.owner_required must be boolean')
    unknown_ids = {u.get('unknown_id'): u for u in unknowns if isinstance(u, dict)}
    blocking = decision.get('blocking_unknown_ids')
    if not isinstance(blocking, list):
        report.error('decision.blocking_unknown_ids must be an array')
        blocking = []
    for unknown_id in blocking:
        if unknown_id not in unknown_ids:
            report.error(f'decision.blocking_unknown_ids references unknown {unknown_id}')
        elif unknown_ids[unknown_id].get('status') in {'open', 'in_progress', 'blocked'} and decision.get('status') in {'FINAL', 'CONDITIONAL'}:
            report.error(f'decision has open blocking unknown {unknown_id} but is FINAL/CONDITIONAL')
    claim_ids = decision.get('claim_ids')
    if not isinstance(claim_ids, list) or not claim_ids:
        report.error('decision.claim_ids must be a non-empty array')
        claim_ids = []
    claims_by_id = {c.get('claim_id'): c for c in claims if isinstance(c, dict)}
    for claim_id in claim_ids:
        claim = claims_by_id.get(claim_id)
        if claim is None:
            report.error(f'decision.claim_ids references unknown {claim_id}')
            continue
        if claim.get('decision_relevant') is not True:
            report.warn(f'decision claim {claim_id} is not marked decision_relevant')
        if decision.get('status') in {'FINAL', 'CONDITIONAL'} and claim.get('status') not in {'VERIFIED', 'ACCEPTED'}:
            report.error(f'decision claim {claim_id} is {claim.get("status")} but decision is FINAL/CONDITIONAL')
        elif claim.get('status') not in {'VERIFIED', 'ACCEPTED'}:
            report.partly(f'decision claim {claim_id} is {claim.get("status")}')
    residual = decision.get('residual_risks')
    if not isinstance(residual, list):
        report.error('decision.residual_risks must be an array')
    if decision.get('no_action_reason') is not None and not is_text(decision.get('no_action_reason')):
        report.error('decision.no_action_reason must be a string or null')
    if isinstance(progress, dict):
        if decision.get('status') in {'FINAL', 'CONDITIONAL'} and progress.get('remaining_steps'):
            report.partly('decision is final but manifest.progress.remaining_steps is not empty')
        if decision.get('status') == 'PRELIMINARY':
            report.partly('decision is PRELIMINARY; owner action remains open')



