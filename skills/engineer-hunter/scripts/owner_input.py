#!/usr/bin/env python3
"""Idempotent, atomic owner-input append for a schema 2.0/2.1/2.2 archive.

This is a small file transaction helper, not an orchestrator. It is used for the
first P2 slice where one owner sentence and at most one blocking question exist.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from protocol_v2 import SUPPORTED_SCHEMA_VERSIONS, atomic_write


def now_iso():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace('+00:00', 'Z')


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load_object(path: Path) -> dict:
    value = json.loads(path.read_text(encoding='utf-8-sig'))
    if not isinstance(value, dict):
        raise ValueError(f'{path.name} must contain a JSON object')
    return value


def canonical(value) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'))


def inside(root: Path, relative: Path) -> Path:
    target = (root / relative).resolve()
    target.relative_to(root.resolve())
    return target


def transaction(root: Path, changes: dict[Path, bytes]) -> None:
    previous = {}
    for relative in changes:
        target = inside(root, relative)
        previous[target] = target.read_bytes() if target.exists() else None
    written = []
    try:
        for relative, data in changes.items():
            target = inside(root, relative)
            target.parent.mkdir(parents=True, exist_ok=True)
            fd, temp_name = tempfile.mkstemp(prefix='.txn-', dir=str(target.parent))
            try:
                with os.fdopen(fd, 'wb') as stream:
                    stream.write(data)
                    stream.flush()
                    os.fsync(stream.fileno())
                os.replace(temp_name, target)
                written.append(target)
            finally:
                if os.path.exists(temp_name):
                    try:
                        os.unlink(temp_name)
                    except OSError:
                        pass
    except Exception:
        for target in written:
            old = previous.get(target)
            if old is None:
                try:
                    target.unlink()
                except OSError:
                    pass
            else:
                fd, temp_name = tempfile.mkstemp(prefix='.rollback-', dir=str(target.parent))
                try:
                    with os.fdopen(fd, 'wb') as stream:
                        stream.write(old)
                        stream.flush()
                        os.fsync(stream.fileno())
                    os.replace(temp_name, target)
                finally:
                    if os.path.exists(temp_name):
                        try:
                            os.unlink(temp_name)
                        except OSError:
                            pass
        raise


def record_owner_input(root: Path, *, input_id: str, kind: str, raw_text: str, received_at: str | None = None,
                       question_id: str | None = None, answer_type: str | None = None,
                       answer_value: str | None = None, delegation: dict | None = None,
                       affected_ids: list[str] | None = None, impact: dict | None = None,
                       language: str = 'und', verbatim: bool = True,
                       extraction: dict | None = None) -> dict:
    root = root.resolve()
    brief_path = root / 'brief.json'
    manifest_path = root / 'manifest.json'
    brief = load_object(brief_path)
    manifest = load_object(manifest_path)
    if (brief.get('schema_version') not in SUPPORTED_SCHEMA_VERSIONS
            or manifest.get('schema_version') not in SUPPORTED_SCHEMA_VERSIONS):
        raise ValueError('owner-input helper requires schema_version 2.0, 2.1 or 2.2')
    if not isinstance(input_id, str) or not input_id.startswith('IN-'):
        raise ValueError('input_id must use the IN- prefix')
    raw_bytes = raw_text.encode('utf-8')
    raw_sha = digest(raw_bytes)
    inputs = brief.get('owner_inputs')
    if not isinstance(inputs, list):
        raise ValueError('brief.owner_inputs must be an array')
    for existing in inputs:
        if existing.get('input_id') == input_id:
            if existing.get('raw_sha256') == raw_sha:
                return {'status': 'unchanged', 'input_id': input_id, 'reason': 'same input_id and raw bytes'}
            raise ValueError(f'{input_id} already exists with different raw bytes')
        if existing.get('raw_sha256') == raw_sha:
            return {'status': 'unchanged', 'input_id': existing.get('input_id'), 'reason': 'same raw bytes already ingested'}
    if question_id is not None and not isinstance(question_id, str):
        raise ValueError('question_id must be a string or null')
    if not isinstance(language, str) or not language.strip() or not re.fullmatch(r'(?:und|[A-Za-z]{2,3}(?:-[A-Za-z0-9]{2,8})*)', language):
        raise ValueError('language must be a BCP-47 language tag or und')
    if not isinstance(verbatim, bool):
        raise ValueError('verbatim must be boolean')
    if verbatim:
        if extraction is not None:
            raise ValueError('extraction must be null when verbatim=true')
    else:
        if not isinstance(extraction, dict):
            raise ValueError('extraction metadata is required when verbatim=false')
        for key in ('method', 'source', 'limitations'):
            if not isinstance(extraction.get(key), str) or not extraction[key].strip():
                raise ValueError(f'extraction.{key} is required when verbatim=false')
    if delegation is not None:
        if not isinstance(delegation, dict) or delegation.get('level') != 'D1':
            raise ValueError('delegation must be an object with level D1')
        delegation = dict(delegation, owner_input_id=input_id)
    if impact is not None:
        if not isinstance(impact, dict) or not impact.get('impact_id'):
            raise ValueError('impact must contain impact_id')
        impact = dict(impact)
        impact.setdefault('input_id', input_id)
    version = int(brief.get('brief_version', 0))
    stamp = received_at or now_iso()
    raw_relative = Path('raw') / 'inputs' / (input_id + '.txt')
    impact_relative = None
    if impact is not None:
        impact_id = str(impact['impact_id'])
        impact_relative = Path('impacts') / (impact_id + '.json')
        impact['schema_version'] = SCHEMA_VERSION
        impact['created_at'] = impact.get('created_at') or stamp
    row = {
        'input_id': input_id,
        'kind': kind,
        'received_at': stamp,
        'language': language,
        'raw_path': raw_relative.as_posix(),
        'raw_sha256': raw_sha,
        'bytes': len(raw_bytes),
        'verbatim': verbatim,
        'extraction': extraction,
        'question_id': question_id,
        'answer_type': answer_type,
        'answer_value': answer_value,
        'delegation': delegation,
        'risk_acceptance': None,
        'directive': None,
        'supersedes': None,
        'batch_id': 'B-' + input_id.removeprefix('IN-'),
        'affected_ids': affected_ids or [],
        'impact_id': impact.get('impact_id') if impact else None,
    }
    revision = Path('brief') / 'revisions' / f'BRIEF-{version:04d}.json'
    brief['owner_inputs'] = inputs + [row]
    brief['brief_version'] = version + 1
    brief['updated_at'] = stamp
    manifest.setdefault('progress', {})
    manifest['progress']['updated_at'] = stamp
    if impact_relative is not None:
        manifest['progress']['last_impact_id'] = impact.get('impact_id')
    changes = {
        raw_relative: raw_bytes,
        revision: (json.dumps({**brief, 'brief_version': version, 'owner_inputs': inputs}, ensure_ascii=False, indent=2) + '\n').encode('utf-8'),
        brief_path.relative_to(root): (json.dumps(brief, ensure_ascii=False, indent=2) + '\n').encode('utf-8'),
        manifest_path.relative_to(root): (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode('utf-8'),
    }
    if impact_relative is not None:
        changes[impact_relative] = (json.dumps(impact, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    transaction(root, changes)
    return {'status': 'appended', 'input_id': input_id, 'brief_version': version + 1, 'raw_sha256': raw_sha, 'impact_id': impact.get('impact_id') if impact else None}


def main() -> int:
    parser = argparse.ArgumentParser(description='Idempotently append one owner input to a schema 2.0/2.1/2.2 archive')
    parser.add_argument('archive', type=Path)
    parser.add_argument('--input-id', required=True)
    parser.add_argument('--kind', required=True)
    parser.add_argument('--raw-file', type=Path, required=True)
    parser.add_argument('--received-at')
    parser.add_argument('--question-id')
    parser.add_argument('--delegation-scope')
    parser.add_argument('--language', default='und', help='BCP-47 language tag (default: und)')
    provenance = parser.add_mutually_exclusive_group()
    provenance.add_argument('--verbatim', dest='verbatim', action='store_true', help='raw file is the exact owner text (default)')
    provenance.add_argument('--not-verbatim', dest='verbatim', action='store_false', help='raw file is extracted/transcribed/translated')
    parser.set_defaults(verbatim=True)
    parser.add_argument('--extraction-json', type=Path, help='JSON object with method, source and limitations; required with --not-verbatim')
    parser.add_argument('--affected-id', action='append', default=[])
    args = parser.parse_args()
    delegation = None
    if args.delegation_scope:
        delegation = {'level': 'D1', 'scope': args.delegation_scope, 'bounds': ['purchase remains D2']}
    extraction = None
    if args.extraction_json:
        extraction = json.loads(args.extraction_json.read_text(encoding='utf-8-sig'))
    result = record_owner_input(args.archive, input_id=args.input_id, kind=args.kind,
                                 raw_text=args.raw_file.read_text(encoding='utf-8'),
                                 received_at=args.received_at, question_id=args.question_id,
                                 delegation=delegation, affected_ids=args.affected_id,
                                 language=args.language, verbatim=args.verbatim, extraction=extraction)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

