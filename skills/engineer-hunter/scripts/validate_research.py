#!/usr/bin/env python3
"""Deterministic, fail-closed validator for an Engineer Hunter research archive.

Checks structure, IDs, provenance links, retrieval/coverage states, evidence scope,
claim-review records, report references, pipeline completion and SHA-256 integrity.
It cannot prove semantic truth: an internal adversarial reviewer role must reopen sources; external review is optional.
Exit codes: 0 PASS; 1 PARTIAL/BLOCKED; 2 validator/input error.
"""
from __future__ import annotations
import argparse, hashlib, json, re, sys
from datetime import datetime, timezone
from pathlib import Path

from protocol_v2 import SUPPORTED_SCHEMA_VERSIONS, refresh_manifest_v2, validate_v2

VERSION = "1.2.0"
CONTRACT_VERSION = "2.5.0"
REQUIRED = ("README.md", "brief.json", "plan.md", "tool-preflight.json", "coverage.json", "sources.jsonl",
            "evidence.jsonl", "claims.jsonl", "unknowns.jsonl", "report.md", "manifest.json")
STEPS = ("scope", "plan", "tool_preflight", "reconnaissance", "normalization",
         "specialist_analysis", "claim_verification", "archive", "report_generation")
HEADINGS = ("## 1. Главный вывод", "## 2. Паспорт объекта и границы исследования",
            "## 3. Методика и фактическое покрытие", "## 4. Подтверждённые факты и доказательства",
            "## 5. Анализ, выводы и практический результат",
            "## 6. Неизвестное, противоречия и ограничения",
            "## 7. Контроль выполнения и финальная валидация")
ID_RE = re.compile(r"\[([CEU]-[A-Z0-9_-]{3,})\]")
RETRIEVAL = {"ok", "empty", "error", "skipped"}
COVERAGE = {"complete", "partial", "unknown"}
CLAIM_TYPES = {"FACT", "OBSERVATION", "INFERENCE", "HYPOTHESIS", "UNKNOWN", "CONFLICT"}
CLAIM_STATES = {"VERIFIED", "PARTIALLY_VERIFIED", "UNVERIFIED", "CONFLICTED", "REJECTED"}


def now():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def crlf_variant(path: Path) -> str:
    """Hash the same bytes with CRLF line endings.

    An archive records the digest of the bytes it captured. Checkout rules and
    editors can convert CRLF to LF, so a digest that only matches this variant
    still describes these exact bytes, just with the original line endings.
    """
    data = path.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
    return hashlib.sha256(data).hexdigest()


def hash_matches(path: Path, expected: str) -> bool:
    if sha(path) == expected:
        return True
    return crlf_variant(path) == expected


def inside(root: Path, rel: str):
    try:
        path = (root / rel).resolve()
        path.relative_to(root.resolve())
        return path
    except (OSError, TypeError, ValueError):
        return None


def json_obj(path: Path):
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path.name} must contain a JSON object")
    return value


def jsonl(path: Path, errors: list[str]):
    rows = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            item = json.loads(line)
            if not isinstance(item, dict):
                raise ValueError("record must be an object")
            rows.append(item)
        except (json.JSONDecodeError, ValueError) as exc:
            errors.append(f"{path.name}:{line_no}: invalid JSONL: {exc}")
    return rows


def valid_time(value):
    if not isinstance(value, str) or not value.strip():
        return False
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
        return True
    except ValueError:
        return False


def refresh_manifest(root: Path):
    path = root / "manifest.json"
    manifest = json_obj(path)
    if manifest.get("schema_version") in SUPPORTED_SCHEMA_VERSIONS:
        return refresh_manifest_v2(root)
    items = []
    for file in sorted(p for p in root.rglob("*") if p.is_file() and not p.is_symlink()):
        rel = file.relative_to(root).as_posix()
        if rel in {"manifest.json", "validation-report.json"}:
            continue
        items.append({"path": rel, "sha256": sha(file), "size_bytes": file.stat().st_size})
    manifest["artifacts"] = items
    manifest["updated_at"] = now()
    path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def validate(root: Path):
    if root.is_dir() and (root / "manifest.json").is_file():
        try:
            manifest_doc = json_obj(root / "manifest.json")
        except (OSError, json.JSONDecodeError, ValueError):
            manifest_doc = {}
        if manifest_doc.get("schema_version") in SUPPORTED_SCHEMA_VERSIONS:
            return validate_v2(root)
    errors, warnings, partial = [], [], []
    if not root.is_dir():
        return {"final_gate": "BLOCKED", "errors": [f"Archive directory not found: {root}"], "warnings": []}
    for name in REQUIRED:
        if not (root / name).is_file():
            errors.append(f"Missing required file: {name}")
    if errors:
        return {"validator": "Engineer Hunter Research Validator", "validator_version": VERSION,
                "final_gate": "BLOCKED", "structural_status": "FAIL", "errors": errors, "warnings": warnings}
    try:
        brief, tools_doc, coverage_doc, manifest = (json_obj(root / n) for n in ("brief.json", "tool-preflight.json", "coverage.json", "manifest.json"))
        report = (root / "report.md").read_text(encoding="utf-8")
        sources = jsonl(root / "sources.jsonl", errors)
        evidence = jsonl(root / "evidence.jsonl", errors)
        claims = jsonl(root / "claims.jsonl", errors)
        unknowns = jsonl(root / "unknowns.jsonl", errors)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        return {"final_gate": "BLOCKED", "errors": [f"Cannot read archive: {exc}"], "warnings": warnings}

    # Dossier identity and integrity manifest.
    if manifest.get("schema_version") != "1.0": errors.append("manifest.schema_version must be '1.0'")
    if not manifest.get("research_id"): errors.append("manifest.research_id is required")
    if not isinstance(manifest.get("target"), dict) or not manifest["target"].get("name"):
        errors.append("manifest.target.name is required")
    if not valid_time(manifest.get("created_at")) or not valid_time(manifest.get("updated_at")):
        errors.append("manifest.created_at and updated_at must be ISO-8601")
    research_state = manifest.get("research_status")
    if research_state not in {"COMPLETE", "PARTIAL", "BLOCKED"}:
        errors.append("manifest.research_status must be COMPLETE, PARTIAL or BLOCKED")
    if not brief.get("target") or not brief.get("objective"):
        errors.append("brief.json must contain target and objective")
    if not tools_doc.get("platform") or not valid_time(tools_doc.get("checked_at")):
        errors.append("tool-preflight.json must contain platform and ISO-8601 checked_at")
    capabilities = tools_doc.get("capabilities")
    allowed_tool_states = {"AVAILABLE_VERIFIED", "AVAILABLE_NOT_TESTED", "UNAVAILABLE", "AUTH_REQUIRED", "NOT_REQUIRED", "BLOCKED"}
    if not isinstance(capabilities, list) or not capabilities:
        errors.append("tool-preflight.json must contain a non-empty capabilities array")
        capabilities = []
    for index, capability in enumerate(capabilities):
        if not isinstance(capability, dict) or not capability.get("capability"):
            errors.append(f"tool-preflight capability #{index + 1}: capability name required")
            continue
        if not isinstance(capability.get("required"), bool):
            errors.append(f"tool-preflight {capability.get('capability')}: required must be a boolean")
        status = capability.get("status")
        if status not in allowed_tool_states:
            errors.append(f"tool-preflight {capability.get('capability')}: invalid status")
            continue
        if status == "AVAILABLE_VERIFIED":
            if not capability.get("verification_method") or not capability.get("observed_result"):
                errors.append(f"tool-preflight {capability.get('capability')}: AVAILABLE_VERIFIED requires verification_method and observed_result")
            proof_rel = capability.get("verification_artifact_path")
            proof_path = inside(root, str(proof_rel)) if proof_rel else None
            if proof_path is None or not proof_path.is_file() or proof_path.is_symlink():
                errors.append(f"tool-preflight {capability.get('capability')}: AVAILABLE_VERIFIED requires an existing verification_artifact_path")
        elif status == "NOT_REQUIRED":
            if capability.get("required") is True:
                errors.append(f"tool-preflight {capability.get('capability')}: required capability cannot be NOT_REQUIRED")
            if not capability.get("reason"):
                errors.append(f"tool-preflight {capability.get('capability')}: NOT_REQUIRED requires reason")
        else:
            if not capability.get("reason"):
                errors.append(f"tool-preflight {capability.get('capability')}: {status} requires reason")
            if capability.get("required") is True:
                partial.append(f"Required capability {capability.get('capability')} is {status}")
    artifacts = manifest.get("artifacts")
    seen = set()
    if not isinstance(artifacts, list) or not artifacts:
        errors.append("manifest.artifacts must contain calculated SHA-256 entries; run --refresh-manifest")
    else:
        for item in artifacts:
            if not isinstance(item, dict) or not item.get("path") or not item.get("sha256"):
                errors.append("Each manifest.artifacts entry needs path and sha256"); continue
            rel = str(item["path"])
            if rel in seen: errors.append(f"Duplicate artifact path: {rel}"); continue
            seen.add(rel)
            target = inside(root, rel)
            if target is None: errors.append(f"Artifact path escapes archive: {rel}")
            elif not target.is_file(): errors.append(f"Artifact missing: {rel}")
            elif not hash_matches(target, item["sha256"]): errors.append(f"SHA-256 mismatch: {rel}")
        for name in REQUIRED:
            if name != "manifest.json" and name not in seen:
                errors.append(f"Required file absent from manifest.artifacts: {name}")
        actual = {
            p.relative_to(root).as_posix()
            for p in root.rglob("*")
            if p.is_file() and not p.is_symlink() and p.relative_to(root).as_posix() not in {"manifest.json", "validation-report.json"}
        }
        for rel in sorted(actual - seen):
            errors.append(f"Untracked artifact missing from manifest: {rel}")

    # Sources: an error or skip cannot be silently turned into an empty result.
    source_by_id = {}
    for row in sources:
        sid = row.get("source_id")
        if not sid: errors.append("Source has no source_id"); continue
        if sid in source_by_id: errors.append(f"Duplicate source_id: {sid}"); continue
        source_by_id[sid] = row
        for field in ("locator", "scope", "access_method"):
            if not row.get(field): errors.append(f"Source {sid}: missing {field}")
        status = row.get("retrieval_status")
        if status not in RETRIEVAL: errors.append(f"Source {sid}: invalid retrieval_status")
        if row.get("coverage") not in COVERAGE: errors.append(f"Source {sid}: invalid coverage")
        if not valid_time(row.get("captured_at")): errors.append(f"Source {sid}: captured_at must be ISO-8601")
        if status in {"error", "skipped"} and not row.get("reason"):
            errors.append(f"Source {sid}: {status} requires reason")
        if status == "empty" and not row.get("query_or_request"):
            errors.append(f"Source {sid}: empty requires exact query_or_request")
        if status == "ok" and not row.get("capture_policy"):
            errors.append(f"Source {sid}: ok requires capture_policy")
        artifact = row.get("artifact_path")
        if artifact:
            file = inside(root, str(artifact))
            if file is None or not file.is_file(): errors.append(f"Source {sid}: artifact_path missing or outside archive")
            elif not row.get("artifact_sha256"):
                errors.append(f"Source {sid}: artifact_path requires artifact_sha256")
            elif not hash_matches(file, row["artifact_sha256"]):
                errors.append(f"Source {sid}: artifact SHA-256 mismatch")
        elif status == "ok" and not row.get("retention_reason"):
            errors.append(f"Source {sid}: no raw artifact; retention_reason is required")

    # Evidence: each record must resolve to a successfully retrieved source and exact scope.
    evidence_by_id = {}
    for row in evidence:
        eid = row.get("evidence_id")
        if not eid: errors.append("Evidence has no evidence_id"); continue
        if eid in evidence_by_id: errors.append(f"Duplicate evidence_id: {eid}"); continue
        evidence_by_id[eid] = row
        sid = row.get("source_id")
        source = source_by_id.get(sid)
        if source is None: errors.append(f"Evidence {eid}: unknown source_id {sid}"); continue
        if source.get("retrieval_status") in {"error", "skipped"}:
            errors.append(f"Evidence {eid}: cannot be produced from source status={source.get('retrieval_status')}")
        if not all(row.get(k) for k in ("kind", "locator", "excerpt_or_observation")):
            errors.append(f"Evidence {eid}: kind, locator and excerpt_or_observation required")
        if not valid_time(row.get("captured_at")): errors.append(f"Evidence {eid}: captured_at must be ISO-8601")
        if source.get("retrieval_status") == "empty" and row.get("kind") not in {"bounded_search_result", "empty_result"}:
            errors.append(f"Evidence {eid}: empty source only permits bounded_search_result")
        app = row.get("applicability")
        if not isinstance(app, dict) or not app.get("target_scope") or app.get("status") not in {"current", "historical", "unknown"}:
            errors.append(f"Evidence {eid}: applicability target_scope and status are required")
        elif app.get("status") == "current":
            target = manifest.get("target", {})
            if target.get("name") and app.get("target_name") != target["name"]:
                errors.append(f"Evidence {eid}: current applicability target_name missing or does not match manifest target")
            if target.get("version") and app.get("target_version") != target["version"]:
                errors.append(f"Evidence {eid}: current applicability target_version missing or does not match manifest target")

    # Claims and report traceability.
    claim_by_id, report_ids = {}, set(ID_RE.findall(report))
    internal_reviewed, unverified_facts = 0, 0
    for row in claims:
        cid = row.get("claim_id")
        if not cid: errors.append("Claim has no claim_id"); continue
        if cid in claim_by_id: errors.append(f"Duplicate claim_id: {cid}"); continue
        claim_by_id[cid] = row
        ctype, state = row.get("type"), row.get("status")
        if not row.get("statement") or ctype not in CLAIM_TYPES: errors.append(f"Claim {cid}: statement/type invalid")
        if not row.get("scope"): errors.append(f"Claim {cid}: scope required")
        refs = row.get("evidence_ids", [])
        if not isinstance(refs, list): errors.append(f"Claim {cid}: evidence_ids must be array"); refs = []
        linked = [evidence_by_id.get(x) for x in refs]
        for eid, ev in zip(refs, linked):
            if ev is None: errors.append(f"Claim {cid}: unknown evidence_id {eid}")
        if ctype in {"FACT", "OBSERVATION"} and not refs: errors.append(f"Claim {cid}: factual/observational claim needs Evidence")
        if ctype == "INFERENCE" and (not refs or not row.get("reasoning")):
            errors.append(f"Claim {cid}: INFERENCE needs Evidence and reasoning")
        if state not in CLAIM_STATES: errors.append(f"Claim {cid}: invalid status")
        if row.get("confidence") not in {"high", "medium", "low"}: errors.append(f"Claim {cid}: confidence invalid")
        for ev in (x for x in linked if x is not None):
            source = source_by_id.get(ev.get("source_id"), {})
            rs = source.get("retrieval_status")
            if rs in {"error", "skipped"}: errors.append(f"Claim {cid}: relies on source status={rs}")
            if rs == "empty":
                if row.get("polarity") != "negative" or not row.get("negative_scope"):
                    errors.append(f"Claim {cid}: empty requires bounded negative polarity/scope")
                if ctype not in {"OBSERVATION", "UNKNOWN"}:
                    errors.append(f"Claim {cid}: empty result cannot support a general FACT/INFERENCE")
            if source.get("coverage") in {"partial", "unknown"} and not row.get("scope_limitations"):
                errors.append(f"Claim {cid}: partial source coverage requires scope_limitations")
            app = ev.get("applicability", {})
            if app.get("status") in {"historical", "unknown"} and state == "VERIFIED":
                errors.append(f"Claim {cid}: historical/unknown Evidence cannot verify current claim")
        if row.get("include_in_report", True) and cid not in report_ids:
            errors.append(f"Claim {cid}: include_in_report=true but missing from report.md")
        material_claim = ctype in {"FACT", "OBSERVATION", "INFERENCE"}
        review = row.get("verification")
        if material_claim and state != "VERIFIED":
            unverified_facts += 1
            partial.append(f"Claim {cid} is not VERIFIED")
        if material_claim and state == "VERIFIED":
            if not isinstance(review, dict):
                errors.append(f"Claim {cid}: VERIFIED requires an internal reviewer record")
                continue
            mode = review.get("mode")
            if mode != "internal_reviewer":
                errors.append(f"Claim {cid}: VERIFIED requires mode=internal_reviewer; external review is optional and cannot replace the internal pass")
                continue
            if review.get("reviewer_relationship") != "internal":
                errors.append(f"Claim {cid}: reviewer_relationship must be internal")
            execution_mode = review.get("execution_mode")
            if execution_mode not in {"subagent", "adversarial_second_pass"}:
                errors.append(f"Claim {cid}: execution_mode must be subagent or adversarial_second_pass")
            if not review.get("reviewer_id") or not review.get("review_session_id") or not valid_time(review.get("checked_at")):
                errors.append(f"Claim {cid}: internal reviewer id, session and checked_at are required")
            checks = review.get("checks", {})
            required_checks = ("source_reopened", "exact_locator_checked", "scope_version_checked", "quote_or_observation_matches")
            missing = [name for name in required_checks if checks.get(name) is not True]
            if missing:
                errors.append(f"Claim {cid}: internal reviewer failed required checks: {', '.join(missing)}")
            review_rel = review.get("review_artifact_path")
            review_path = inside(root, str(review_rel)) if review_rel else None
            if review_path is None or not review_path.is_file():
                errors.append(f"Claim {cid}: VERIFIED requires an existing internal review_artifact_path")
            else:
                try:
                    review_doc = json.loads(review_path.read_text(encoding="utf-8"))
                    if not isinstance(review_doc, dict):
                        raise ValueError("review artifact must be a JSON object")
                    expected = {
                        "claim_id": cid,
                        "claim_statement": row.get("statement"),
                        "claim_scope": row.get("scope"),
                        "evidence_ids": refs,
                        "independent_source_ids": review.get("independent_source_ids", []),
                        "independent_evidence_ids": review.get("independent_evidence_ids", []),
                        "reviewer_id": review.get("reviewer_id"),
                        "reviewer_session_id": review.get("review_session_id"),
                        "reviewer_mode": "internal_reviewer",
                        "reviewer_relationship": "internal",
                        "execution_mode": execution_mode,
                        "decision": "confirm",
                    }
                    for field, value in expected.items():
                        if review_doc.get(field) != value:
                            errors.append(f"Claim {cid}: internal review artifact field {field} does not match verification record")
                    if not valid_time(review_doc.get("checked_at")):
                        errors.append(f"Claim {cid}: internal review artifact checked_at must be ISO-8601")
                    artifact_checks = review_doc.get("checks", {})
                    for check_name, expected_value in checks.items():
                        if artifact_checks.get(check_name) != expected_value:
                            errors.append(f"Claim {cid}: internal review artifact check {check_name} does not match verification record")
                    for check in required_checks:
                        if artifact_checks.get(check) is not True:
                            errors.append(f"Claim {cid}: internal review artifact failed check {check}")
                    if review_doc.get("decision") != "confirm":
                        errors.append(f"Claim {cid}: VERIFIED requires internal reviewer decision=confirm")
                except (OSError, json.JSONDecodeError, ValueError) as exc:
                    errors.append(f"Claim {cid}: invalid internal review artifact: {exc}")
            internal_reviewed += 1
            if row.get("criticality") in {"critical", "high"} or row.get("numeric_claim") is True:
                if checks.get("counter_evidence_search") is not True or checks.get("numbers_units_rechecked") is not True:
                    errors.append(f"Claim {cid}: high/critical/numeric claim needs counter-evidence and number/unit checks")
                primary = {ev.get("source_id") for ev in linked if ev}
                primary_groups = {
                    source_by_id[sid].get("independence_group")
                    for sid in primary if sid in source_by_id and source_by_id[sid].get("independence_group")
                }
                independent_source_ids = review.get("independent_source_ids", [])
                independent_evidence_ids = review.get("independent_evidence_ids", [])
                if not isinstance(independent_source_ids, list) or not isinstance(independent_evidence_ids, list):
                    errors.append(f"Claim {cid}: independent_source_ids and independent_evidence_ids must be arrays")
                    independent_source_ids, independent_evidence_ids = [], []
                corroboration_by_source = {}
                for eid in independent_evidence_ids:
                    corroborating = evidence_by_id.get(eid)
                    if not corroborating:
                        errors.append(f"Claim {cid}: missing corroborating Evidence {eid}")
                        continue
                    sid = corroborating.get("source_id")
                    corroboration_by_source.setdefault(sid, []).append(eid)
                    other = source_by_id.get(sid, {})
                    if sid not in independent_source_ids:
                        errors.append(f"Claim {cid}: corroborating Evidence {eid} source is not listed in independent_source_ids")
                    if other.get("retrieval_status") != "ok":
                        errors.append(f"Claim {cid}: corroborating source {sid} was not retrieved successfully")
                    if corroborating.get("applicability", {}).get("status") != "current":
                        errors.append(f"Claim {cid}: corroborating Evidence {eid} is not current")
                independent_groups = set()
                for sid in independent_source_ids:
                    other = source_by_id.get(sid)
                    if not other:
                        errors.append(f"Claim {cid}: unknown independent source {sid}")
                        continue
                    if not corroboration_by_source.get(sid):
                        errors.append(f"Claim {cid}: independent source {sid} has no linked corroborating Evidence")
                    if sid not in primary and other.get("retrieval_status") == "ok":
                        candidate_group = other.get("independence_group")
                        if not candidate_group:
                            errors.append(f"Claim {cid}: independent source {sid} requires independence_group")
                        elif candidate_group not in primary_groups:
                            independent_groups.add(candidate_group)
                if not independent_groups and not review.get("single_source_rationale"):
                    errors.append(f"Claim {cid}: needs independent source with Evidence or justified single_source_rationale")

    for rid in report_ids:
        prefix = rid[0]
        known = claim_by_id if prefix == "C" else ({x.get("unknown_id") for x in unknowns} if prefix == "U" else {x.get("evidence_id") for x in evidence})
        if rid not in known: errors.append(f"Report references unknown ID: {rid}")
    for heading in HEADINGS:
        if heading not in report: errors.append(f"report.md missing section: {heading}")
    if "validation-report.json" not in report: errors.append("report.md must name validation-report.json")

    # Unknowns and their links.
    unknown_ids = set()
    for row in unknowns:
        uid = row.get("unknown_id")
        if not uid: errors.append("Unknown record has no unknown_id"); continue
        if uid in unknown_ids: errors.append(f"Duplicate unknown_id: {uid}"); continue
        unknown_ids.add(uid)
        if row.get("include_in_report", True) and uid not in report_ids:
            errors.append(f"Unknown {uid}: include_in_report=true but missing from report.md")
        if not row.get("question") or row.get("priority") not in {"critical", "high", "medium", "low"}:
            errors.append(f"Unknown {uid}: question and priority required")
        if row.get("status") not in {"open", "in_progress", "resolved", "blocked"}:
            errors.append(f"Unknown {uid}: invalid status")
        for eid in row.get("supporting_evidence_ids", []) + row.get("contradicting_evidence_ids", []):
            if eid not in evidence_by_id: errors.append(f"Unknown {uid}: missing Evidence {eid}")
        if row.get("priority") == "critical" and row.get("status") != "resolved":
            partial.append(f"Critical unknown remains open: {uid}")

    # Coverage: the user-facing research questions cannot disappear.
    questions = coverage_doc.get("questions")
    if not isinstance(questions, list) or not questions:
        errors.append("coverage.json must contain non-empty questions"); questions = []
    question_ids, applicable, passed = set(), 0, 0
    for row in questions:
        qid = row.get("question_id")
        if not qid or qid in question_ids: errors.append(f"Missing/duplicate question_id: {qid}"); continue
        question_ids.add(qid)
        if not row.get("question"): errors.append(f"Question {qid}: text required")
        state, applies = row.get("status"), row.get("applicability")
        if applies == "not_applicable":
            if state != "NOT_APPLICABLE" or not row.get("reason"): errors.append(f"Question {qid}: NOT_APPLICABLE needs reason")
            continue
        if applies != "applicable": errors.append(f"Question {qid}: invalid applicability")
        applicable += 1
        if state not in {"PASS", "PARTIAL", "BLOCKED", "NOT_STARTED"}: errors.append(f"Question {qid}: invalid status")
        if state == "PASS":
            passed += 1
            if not row.get("evidence_ids") and not row.get("claim_ids"):
                errors.append(f"Question {qid}: PASS requires evidence_ids or claim_ids")
            for cid in row.get("claim_ids", []):
                claim = claim_by_id.get(cid)
                if claim is not None and claim.get("status") != "VERIFIED":
                    errors.append(f"Question {qid}: PASS cannot rely on Claim {cid} with status={claim.get('status')}")
            if row.get("evidence_ids") and not row.get("claim_ids"):
                for eid in row.get("evidence_ids", []):
                    item = evidence_by_id.get(eid)
                    if item is not None:
                        source = source_by_id.get(item.get("source_id"), {})
                        if source.get("retrieval_status") in {"error", "skipped"}:
                            errors.append(f"Question {qid}: PASS relies on Evidence {eid} from source status={source.get('retrieval_status')}")
        else:
            partial.append(f"Question {qid} is {state}")
            if not row.get("reason"): errors.append(f"Question {qid}: non-PASS requires reason")
        for sid in row.get("source_ids", []):
            if sid not in source_by_id: errors.append(f"Question {qid}: missing source {sid}")
        for eid in row.get("evidence_ids", []):
            if eid not in evidence_by_id: errors.append(f"Question {qid}: missing evidence {eid}")
        for cid in row.get("claim_ids", []):
            if cid not in claim_by_id: errors.append(f"Question {qid}: missing claim {cid}")

    # Execution checklist: every stage must exist, and N/A must be justified.
    pipeline = manifest.get("pipeline")
    if not isinstance(pipeline, list): errors.append("manifest.pipeline must be a list"); pipeline = []
    pipeline_ids = [x.get("step_id") for x in pipeline if isinstance(x, dict)]
    if len(pipeline_ids) != len(set(pipeline_ids)):
        errors.append("manifest.pipeline contains duplicate step_id values")
    by_step = {x.get("step_id"): x for x in pipeline if isinstance(x, dict)}
    for step in STEPS:
        item = by_step.get(step)
        if not item: errors.append(f"manifest.pipeline missing step: {step}"); continue
        state = item.get("status")
        if state not in {"PASS", "PARTIAL", "BLOCKED", "NOT_STARTED", "NOT_APPLICABLE"}:
            errors.append(f"Pipeline {step}: invalid status")
        elif state == "NOT_APPLICABLE" and not item.get("reason"):
            errors.append(f"Pipeline {step}: NOT_APPLICABLE needs reason")
        elif state not in {"PASS", "NOT_APPLICABLE"}:
            partial.append(f"Pipeline {step} is {state}")
        elif state == "PASS":
            outputs = item.get("result_artifacts")
            if not isinstance(outputs, list) or not outputs:
                errors.append(f"Pipeline {step}: PASS requires result_artifacts")
            else:
                for rel in outputs:
                    target = inside(root, str(rel))
                    if target is None or not target.is_file():
                        errors.append(f"Pipeline {step}: result artifact missing or outside archive: {rel}")

    pct = round(passed * 100 / applicable) if applicable else 100
    if research_state == "PARTIAL": partial.append("manifest.research_status is PARTIAL")
    if research_state == "BLOCKED": partial.append("manifest.research_status is BLOCKED")
    gate = "BLOCKED" if errors else ("PARTIAL" if partial or warnings else "PASS")
    source_status_counts = {status: sum(1 for x in sources if x.get("retrieval_status") == status) for status in sorted(RETRIEVAL)}
    question_status_counts = {status: sum(1 for x in questions if x.get("status") == status) for status in ("PASS", "PARTIAL", "BLOCKED", "NOT_STARTED", "NOT_APPLICABLE")}
    claim_status_counts = {status: sum(1 for x in claims if x.get("status") == status) for status in sorted(CLAIM_STATES)}
    review_counts = {
        "internal_reviewer": sum(1 for x in claims if isinstance(x.get("verification"), dict) and x["verification"].get("mode") == "internal_reviewer"),
        "external_review_completed": sum(1 for x in claims if isinstance(x.get("verification"), dict) and isinstance(x["verification"].get("external_review"), dict) and x["verification"]["external_review"].get("status") == "COMPLETED"),
        "external_review_pending": sum(1 for x in claims if isinstance(x.get("verification"), dict) and isinstance(x["verification"].get("external_review"), dict) and x["verification"]["external_review"].get("status") == "PENDING"),
    }
    raw_artifact_count = sum(1 for x in sources if x.get("artifact_path") and str(x["artifact_path"]).startswith("raw/"))
    reference_only_count = sum(1 for x in sources if x.get("retrieval_status") == "ok" and not x.get("artifact_path"))
    return {"validator": "Engineer Hunter Research Validator", "validator_version": VERSION,
            "research_id": manifest.get("research_id"), "final_gate": gate,
            "structural_status": "FAIL" if errors else "PASS",
            "traceability_status": "FAIL" if errors else "PASS",
            "semantic_verification_status": "PARTIAL" if unverified_facts else ("PASS" if internal_reviewed else ("NOT_APPLICABLE" if not any(x.get("type") in {"FACT", "OBSERVATION", "INFERENCE"} for x in claims) else "PARTIAL")),
            "coverage_pct": pct,
            "counts": {"sources": len(sources), "evidence": len(evidence), "claims": len(claims), "unknowns": len(unknowns), "questions": len(questions),
                       "source_status": source_status_counts, "question_status": question_status_counts, "claim_status": claim_status_counts,
                       "review_modes": review_counts, "internal_reviewer_passes": internal_reviewed, "raw_artifacts": raw_artifact_count, "reference_only_sources": reference_only_count},
            "errors": errors, "warnings": warnings, "partial_reasons": partial, "generated_at": now()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="path to research/<target-slug>")
    parser.add_argument("--refresh-manifest", action="store_true", help="recalculate SHA-256 before validation")
    parser.add_argument("--output", type=Path, help="validation JSON output path")
    args = parser.parse_args()
    root = args.archive.resolve()
    try:
        if args.refresh_manifest: refresh_manifest(root)
        result = validate(root)
        output = args.output or root / "validation-report.json"
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        keys = ("final_gate", "structural_status", "decision_status", "action_gate", "counts", "errors", "warnings", "partial_reasons", "owner_summary") if result.get("schema_version") in SUPPORTED_SCHEMA_VERSIONS else ("final_gate", "structural_status", "semantic_verification_status", "coverage_pct", "counts", "errors", "warnings", "partial_reasons")
        summary = {k: result.get(k) for k in keys}
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0 if result.get("final_gate") == "PASS" else 1
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"validator error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

# Stable callable name for external test harnesses.
validate_archive = validate
