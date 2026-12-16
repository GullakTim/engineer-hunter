"""Regressions for the schema 2.2 traceability closure (EH-GAP-006 / EH-TASK-003).

Covers: per-question Coverage closure (Claim -> Evidence -> Source), typed
owner_question links, and the canonical Unknowns table in report.md.

Note on scenario 2: the full EH-LIVE-004 archive is not present in this checkout and
must never be rewritten. The regression is an isolated minimal fixture that reproduces
the confirmed audit facts: Q-009 lists Evidence E-038..E-041, every one of them points
to Source S-010, while Q-009.source_ids lists S-005/S-006/S-007 and omits S-010.
"""
from __future__ import annotations
import hashlib
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = ROOT / "skills" / "engineer-hunter" / "scripts"
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from _test_support import cleanup_test_root, make_test_root  # noqa: E402
from _v2_fixture import NOW, build, dump_json, dump_jsonl, unknowns_table  # noqa: E402
from validate_research import refresh_manifest, validate_archive  # noqa: E402

SCHEMA_FILES = ("manifest.json", "brief.json", "coverage.json", "options.json", "decision.json")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


class TraceabilityTestCase(unittest.TestCase):
    def make_archive(self):
        root = make_test_root("traceability")
        build(root)
        refresh_manifest(root)
        self.addCleanup(cleanup_test_root, root)
        return root

    def set_schema(self, root, schema_version):
        for name in SCHEMA_FILES:
            path = root / name
            value = load(path)
            value["schema_version"] = schema_version
            dump_json(path, value)

    def validate(self, root):
        refresh_manifest(root)
        return validate_archive(root)

    def assertBlockedBy(self, result, *fragments):
        self.assertEqual(result["final_gate"], "BLOCKED", result["errors"])
        self.assertEqual(result["structural_status"], "FAIL")
        text = "\n".join(result["errors"])
        for fragment in fragments:
            self.assertIn(fragment, text, result["errors"])

    def assertNoTraceErrors(self, result):
        markers = (
            "evidence_ids omits", "source_ids omits", "but no Evidence in this question",
            "has kind=empty_result", "references unknown", "canonical Unknowns table",
            "does not match unknowns.jsonl", "exactly once", "not registered in unknowns.jsonl",
        )
        offenders = [error for error in result["errors"] if any(marker in error for marker in markers)]
        self.assertEqual(offenders, [], result["errors"])

    def rewrite_report(self, root, transform):
        path = root / "report.md"
        path.write_text(transform(path.read_text(encoding="utf-8")), encoding="utf-8")

    # ---------- scenario 1: a fully closed 2.2 chain passes ----------
    def test_valid_2_2_archive_with_closed_chain_passes(self):
        root = self.make_archive()
        result = self.validate(root)
        self.assertEqual(result["schema_version"], "2.2")
        self.assertEqual(result["final_gate"], "PASS", result["errors"])
        self.assertEqual(result["errors"], [])
        self.assertNoTraceErrors(result)

    # ---------- scenario 2/3: the real EH-LIVE-004 Q-009 defect ----------
    def _live_004_fixture(self):
        """Minimal isolated reproduction of the confirmed EH-LIVE-004 Q-009 defect."""
        root = make_test_root("eh-live-004-q009")
        (root / "raw" / "sources").mkdir(parents=True)
        (root / "raw" / "inputs").mkdir(parents=True)
        (root / "reviews").mkdir(parents=True)

        def artifact(source_id):
            path = root / "raw" / "sources" / (source_id + ".txt")
            path.write_text(f"Captured page for {source_id}\n", encoding="utf-8")
            return path.relative_to(root).as_posix(), str(hashlib.sha256(path.read_bytes()).hexdigest())

        def source(source_id, status="ok", **extra):
            row = {
                "source_id": source_id, "title": f"Source {source_id}",
                "locator": f"https://example.invalid/{source_id}", "scope": "Product datasheet and market page",
                "access_method": "web_fetch", "captured_at": NOW, "retrieval_status": status,
                "coverage": "partial", "source_type": "manufacturer", "authority": "primary",
                "independence_group": source_id.lower(), "query_or_request": "model page",
                "freshness_status": "current",
            }
            if status == "ok":
                rel, digest = artifact(source_id)
                row.update({"artifact_path": rel, "artifact_sha256": digest, "capture_policy": "verbatim text capture"})
            else:
                row["reason"] = f"{status} retrieval recorded for {source_id}"
            row.update(extra)
            return row
        sources = [
            source("S-005"), source("S-006"), source("S-007"),
            source("S-010", "ok"),
            source("S-011", "error"),
            source("S-012", "skipped"),
            source("S-013", "empty", coverage="unknown"),
        ]
        evidence = []
        for index, evidence_id, source_id, kind in (
            (1, "E-038", "S-010", "quote"), (2, "E-039", "S-010", "quote"),
            (3, "E-040", "S-010", "observation"), (4, "E-041", "S-010", "document"),
            (8, "E-004", "S-005", "quote"), (9, "E-005", "S-006", "quote"), (10, "E-006", "S-007", "observation"),
            (35, "E-035", "S-013", "empty_result"),
        ):
            evidence.append({
                "evidence_id": evidence_id, "source_id": source_id, "kind": kind,
                "locator": f"section {index}", "excerpt_or_observation": f"Observation {evidence_id}.",
                "context": "Synthetic EH-LIVE-004 regression fixture.", "captured_at": NOW,
                "applicability": {"status": "current", "target_scope": "thread engagement longevity"},
            })
        checks = {
            "source_reopened": True, "exact_locator_checked": True, "scope_version_checked": True,
            "quote_or_observation_matches": True, "counter_evidence_search": True, "numbers_units_rechecked": True,
        }
        claims = [
            {
                "claim_id": "C-020", "type": "FACT", "status": "PARTIALLY_VERIFIED",
                "statement": "The listed threads and the plastic anchor engagement are documented.",
                "scope": "Manufacturer documentation, 2026-11-29", "origin": "external", "method": "reported",
                "decision_relevant": False, "numeric_claim": False,
                "evidence_ids": ["E-038", "E-039", "E-040", "E-041"],
                "applicability": {"status": "current"},
            },
            {
                "claim_id": "C-021", "type": "FACT", "status": "PARTIALLY_VERIFIED",
                "statement": "Retailers advertise the receiver at the listed prices.",
                "scope": "Ukrainian retail pages, 2026-11-29", "origin": "external", "method": "observed",
                "decision_relevant": False, "numeric_claim": True,
                "evidence_ids": ["E-004", "E-005"], "applicability": {"status": "current"},
            },
            {
                "claim_id": "C-022", "type": "OBSERVATION", "status": "VERIFIED",
                "statement": "A bounded search for the plastic anchor durability data returned no result.",
                "scope": "Bounded search, 2026-11-29", "origin": "external", "method": "observed",
                "decision_relevant": False, "numeric_claim": False, "evidence_ids": ["E-035"],
                "applicability": {"status": "current"},
                "verification": {
                    "mode": "internal_reviewer", "reviewer_id": "review-agent",
                    "review_session_id": "fresh-review-session", "reviewer_relationship": "internal",
                    "execution_mode": "fresh_context", "review_artifact_path": "reviews/C-022.json",
                    "checked_at": NOW, "checks": dict(checks),
                },
            },
        ]
        unknowns = [
            {
                "unknown_id": "U-008", "type": "unknown",
                "question": "How long does the plastic anchor keep its grip under cyclic load?",
                "status": "open", "priority": "high", "blocking": {"scope": "none", "ids": []},
                "include_in_report": True,
            },
            {
                "unknown_id": "U-015", "type": "unknown",
                "question": "What is the actual thread engagement length in the delivered kit?",
                "status": "in_progress", "priority": "medium", "blocking": {"scope": "none", "ids": []},
                "include_in_report": True,
            },
        ]
        raw = root / "raw" / "inputs" / "IN-001.txt"
        raw.write_text("Continue the radio receiver audit.", encoding="utf-8")

        def question(question_id, source_ids, evidence_ids, claim_ids, status="PARTIAL", text=None):
            return {
                "question_id": question_id, "question": text or f"Research question {question_id}.",
                "priority": "high", "applicability": "applicable", "status": status,
                "criterion": "Traceable answer", "bar": "closed Claim -> Evidence -> Source chain",
                "source_ids": source_ids, "evidence_ids": evidence_ids, "claim_ids": claim_ids,
                "reason": "Partial coverage in this regression fixture." if status != "PASS" else None,
            }

        coverage = {"schema_version": "2.2", "questions": [
            # The defect: the question lists S-005/S-006/S-007 and omits S-010,
            # although every Evidence it lists (E-038..E-041) points to S-010.
            question("Q-009", ["S-005", "S-006", "S-007"], ["E-038", "E-039", "E-040", "E-041"], ["C-020"]),
            question("Q-010", ["S-005", "S-006"], ["E-004", "E-005"], ["C-021"]),
            # A failed and a skipped attempt may stay in source_ids without Evidence.
            question("Q-011", ["S-011", "S-012"], [], []),
            # An empty search needs its empty_result Evidence.
            question("Q-012", ["S-013"], ["E-035"], ["C-022"]),
        ], "owner_questions": []}
        options = {"schema_version": "2.2", "research_id": "EH-LIVE-004", "observed_at": NOW,
                   "comparison_not_applicable_reason": "Regression fixture: comparison is not modelled.", "options": []}
        decision = {
            "schema_version": "2.2", "decision_id": "DEC-004", "created_at": NOW, "updated_at": NOW,
            "status": "PRELIMINARY", "mode": "analysis", "outcome": "inform",
            "chosen_option_id": None, "leading_option_id": None, "price_leader_option_id": None,
            "no_action_reason": "analysis", "action_gate": "blocked", "blocking_unknown_ids": [],
            "claim_ids": ["C-020"], "conditions": [], "residual_risks": ["Fixture."],
            "action": {"type": "no_action", "option_id": None, "currency": None, "upfront_action_cost": 0,
                       "description": "Analysis only."},
            "decision_right": {"level": "D0", "authority": "agent", "rationale": "Research only."},
            "action_authority": {"level": "D0", "authority": "agent", "rationale": "No action."},
            "summary": "Analysis fixture for the Q-009 traceability defect.",
        }
        brief = {
            "schema_version": "2.2", "brief_version": 1, "research_id": "EH-LIVE-004",
            "created_at": NOW, "updated_at": NOW, "story_raw": {"input_id": "IN-001"},
            "need_statement": "Continue the radio receiver audit.", "target": {"name": "Radio receiver"},
            "objective": "Explain the receiver and the plastic anchor durability question.",
            "owner_inputs": [{
                "input_id": "IN-001", "kind": "initial_brief", "received_at": NOW, "language": "en",
                "raw_path": "raw/inputs/IN-001.txt",
                "raw_sha256": hashlib.sha256(raw.read_bytes()).hexdigest(),
                "bytes": raw.stat().st_size, "verbatim": True, "extraction": None, "delegation": None,
                "risk_acceptance": None, "affected_ids": [], "impact_id": None,
            }],
            "fields": {"region": "UA"}, "constraints": ["No purchase."], "success_criteria": ["Traceable answer."],
            "risk": {"class": "R2", "rationale": "Electronics analysis.", "evidence_regime": "E2",
                     "safety_or_legal": False, "risk_authority": "owner", "confirmed_by": "owner"},
            "thresholds": {"status": "unconfigured", "p0_purchase": None, "p1_purchase": None,
                           "r2_financial": None, "r3_financial": None},
            "status": "research_ready",
        }
        manifest = {
            "schema_version": "2.2", "validator_version": "2.5.0", "skill_version": "1.8.0",
            "research_id": "EH-LIVE-004", "researcher_id": "researcher", "target": {"name": "Radio receiver"},
            "created_at": NOW, "updated_at": NOW, "research_status": "PARTIAL", "profile": "P2",
            "support_scope": "P2_ENGINEERING_ANALYSIS",
            "progress": {"stage": "S5", "completed_steps": ["S0", "S1", "S2", "S3", "S4"],
                         "remaining_steps": ["S5", "S6"], "next_action": {"type": "report", "description": "Continue."},
                         "waiting_for_user": None, "last_impact_id": None, "stale_evidence_ids": [],
                         "updated_at": NOW},
            "pipeline": [], "artifacts": [],
        }
        report = (
            "# Report\n\n## 0. Краткий ответ\n\nDEC-004 is PRELIMINARY analysis with action_gate=blocked.\n\n"
            "## 1. Главный вывод\n\nPartial.\n\n## 2. Паспорт объекта и границы исследования\n\nReceiver.\n\n"
            "## 3. Методика и фактическое покрытие\n\nPartial.\n\n"
            "## 4. Подтверждённые факты и доказательства\n\nC-020 and C-021 are partial.\n\n"
            "## 5. Анализ, выводы и практический результат\n\nPartial comparison.\n\n"
            + unknowns_table(unknowns, heading="## 6. Неизвестное, противоречия и ограничения")
            + "## 7. Контроль выполнения и финальная валидация\n\nPending.\n\n## 8. Решение\n\nAnalysis only.\n"
        )
        for claim in claims:
            if claim["claim_id"] == "C-022":
                dump_json(root / "reviews" / "C-022.json", {
                    "claim_id": "C-022", "claim_statement": claim["statement"], "claim_scope": claim["scope"],
                    "evidence_ids": list(claim["evidence_ids"]), "reviewer_id": "review-agent",
                    "reviewer_session_id": "fresh-review-session", "reviewer_mode": "internal_reviewer",
                    "reviewer_relationship": "internal", "execution_mode": "fresh_context", "decision": "confirm",
                    "checked_at": NOW, "checks": dict(checks), "independent_source_ids": ["S-013"],
                    "independent_evidence_ids": ["E-035"],
                })
        dump_json(root / "brief.json", brief)
        dump_json(root / "coverage.json", coverage)
        dump_json(root / "options.json", options)
        dump_json(root / "decision.json", decision)
        dump_json(root / "manifest.json", manifest)
        dump_jsonl(root / "sources.jsonl", sources)
        dump_jsonl(root / "evidence.jsonl", evidence)
        dump_jsonl(root / "claims.jsonl", claims)
        dump_jsonl(root / "unknowns.jsonl", unknowns)
        dump_json(root / "tool-preflight.json", {
            "platform": "test-harness", "checked_at": NOW,
            "capabilities": [{"capability": "python3", "required": True, "status": "AVAILABLE_NOT_TESTED"}],
        })
        (root / "README.md").write_text("# EH-LIVE-004 regression fixture\n", encoding="utf-8")
        (root / "plan.md").write_text("# Plan\nReproduce the Q-009 defect.\n", encoding="utf-8")
        (root / "report.md").write_text(report, encoding="utf-8")
        refresh_manifest(root)
        self.addCleanup(cleanup_test_root, root)
        return root

    def test_eh_live_004_q009_source_mismatch_is_blocked(self):
        root = self._live_004_fixture()
        result = self.validate(root)
        self.assertBlockedBy(
            result,
            "coverage.questions.Q-009.source_ids omits S-010",
            "Source of Evidence E-038",
        )
        self.assertTrue(
            any("Q-009" in error and "S-010" in error and "E-041" in error for error in result["errors"]),
            result["errors"],
        )
        # The retired false assumption: the failure must come from traceability, not IDs.
        for error in result["errors"]:
            self.assertNotIn("references unknown", error)

    def test_eh_live_004_q009_with_corrected_source_is_accepted(self):
        root = self._live_004_fixture()
        path = root / "coverage.json"
        coverage = load(path)
        for question in coverage["questions"]:
            if question["question_id"] == "Q-009":
                question["source_ids"] = ["S-010"]
        dump_json(path, coverage)
        result = self.validate(root)
        self.assertNoTraceErrors(result)
        self.assertEqual(result["errors"], [], result["errors"])

    # ---------- scenario 4: Evidence -> Source absent from the question ----------
    def test_evidence_source_missing_from_question_is_blocked(self):
        root = self.make_archive()
        path = root / "coverage.json"
        coverage = load(path)
        coverage["questions"][1]["source_ids"] = ["S-001", "S-002"]
        dump_json(path, coverage)
        result = self.validate(root)
        self.assertBlockedBy(result, "coverage.questions.Q-002.source_ids omits S-003", "Source of Evidence E-003")

    # ---------- scenario 5: Claim Evidence omitted from the question ----------
    def test_question_omitting_claim_evidence_is_blocked(self):
        root = self.make_archive()
        path = root / "coverage.json"
        coverage = load(path)
        for question in coverage["questions"]:
            if question["question_id"] == "Q-002":
                question["evidence_ids"] = ["E-001", "E-002"]
        dump_json(path, coverage)
        result = self.validate(root)
        self.assertBlockedBy(result, "coverage.questions.Q-002.evidence_ids omits E-003", "Evidence of linked claim C-002")

    # ---------- scenario 6: successful Source without Evidence ----------
    def test_ok_source_without_evidence_is_blocked(self):
        root = self.make_archive()
        path = root / "coverage.json"
        coverage = load(path)
        coverage["questions"][1]["source_ids"] = ["S-001", "S-002", "S-003", "S-extra-unused"]
        dump_json(path, coverage)
        # Add a real, successful source that the question lists but never backs with Evidence.
        sources_path = root / "sources.jsonl"
        sources = load_jsonl(sources_path)
        extra = dict(next(row for row in sources if row["source_id"] == "S-003"))
        extra.update({"source_id": "S-004", "title": "Manufacturer FAQ", "locator": "https://manufacturer.example/test-vacuum-x/faq",
                      "independence_group": "manufacturer-faq"})
        artifact = root / "raw" / "sources" / "S-004.txt"
        artifact.write_text("Manufacturer FAQ capture\n", encoding="utf-8")
        extra["artifact_path"] = artifact.relative_to(root).as_posix()
        extra["artifact_sha256"] = hashlib.sha256(artifact.read_bytes()).hexdigest()
        sources.append(extra)
        dump_jsonl(sources_path, sources)
        coverage["questions"][1]["source_ids"] = ["S-001", "S-002", "S-003", "S-004"]
        dump_json(path, coverage)
        result = self.validate(root)
        self.assertBlockedBy(result, "coverage.questions.Q-002.source_ids lists S-004 with retrieval_status=ok")

    def test_archive_evidence_unused_by_any_question_is_allowed(self):
        """Standalone Evidence need not belong to a Coverage question."""
        root = self.make_archive()
        evidence_path = root / "evidence.jsonl"
        evidence = load_jsonl(evidence_path)
        evidence.append({
            "evidence_id": "E-004", "source_id": "S-001", "kind": "observation",
            "locator": "Delivery block", "excerpt_or_observation": "Delivery terms are listed but not used.",
            "context": "Standalone observation kept for later classification.", "captured_at": NOW,
            "applicability": {"status": "current", "region": "UA"},
        })
        dump_jsonl(evidence_path, evidence)
        result = self.validate(root)
        self.assertNoTraceErrors(result)
        self.assertEqual(result["errors"], [], result["errors"])

    # ---------- scenario 7: error/skipped Source without Evidence is allowed ----------
    def _add_source(self, root, source_id, retrieval_status, reason_required=True):
        sources_path = root / "sources.jsonl"
        sources = load_jsonl(sources_path)
        row = dict(next(r for r in sources if r["source_id"] == "S-003"))
        row.update({"source_id": source_id, "title": f"Attempt {source_id}", "locator": f"https://example.invalid/{source_id}",
                    "independence_group": source_id.lower(), "retrieval_status": retrieval_status,
                    "coverage": "unknown"})
        row.pop("artifact_path", None)
        row.pop("artifact_sha256", None)
        row.pop("capture_policy", None)
        if reason_required:
            row["reason"] = f"{retrieval_status} attempt recorded with its cause"
        sources.append(row)
        dump_jsonl(sources_path, sources)
        return row

    def test_failed_or_skipped_source_without_evidence_is_allowed(self):
        root = self.make_archive()
        self._add_source(root, "S-011", "error")
        self._add_source(root, "S-012", "skipped")
        path = root / "coverage.json"
        coverage = load(path)
        coverage["questions"][1]["source_ids"] = ["S-001", "S-002", "S-003", "S-011", "S-012"]
        dump_json(path, coverage)
        result = self.validate(root)
        self.assertNoTraceErrors(result)
        self.assertEqual(result["errors"], [], result["errors"])

    def test_failed_source_without_reason_still_needs_its_reason(self):
        root = self.make_archive()
        self._add_source(root, "S-011", "error", reason_required=False)
        path = root / "coverage.json"
        coverage = load(path)
        coverage["questions"][1]["source_ids"] = ["S-001", "S-002", "S-003", "S-011"]
        dump_json(path, coverage)
        result = self.validate(root)
        self.assertBlockedBy(result, "S-011: error requires reason")

    # ---------- scenario 8: empty Source without empty_result Evidence ----------
    def _add_empty_source(self, root, evidence_kind=None):
        self._add_source(root, "S-013", "empty")
        if evidence_kind is None:
            return
        evidence_path = root / "evidence.jsonl"
        evidence = load_jsonl(evidence_path)
        evidence.append({
            "evidence_id": "E-005", "source_id": "S-013", "kind": evidence_kind,
            "locator": "Search results", "excerpt_or_observation": "Bounded search returned no matching listing.",
            "context": "Bounded negative result.", "captured_at": NOW,
            "applicability": {"status": "unknown", "target_scope": "bounded search"},
        })
        dump_jsonl(evidence_path, evidence)

    def test_empty_source_without_empty_result_evidence_is_blocked(self):
        root = self.make_archive()
        self._add_empty_source(root, evidence_kind="observation")
        path = root / "coverage.json"
        coverage = load(path)
        coverage["questions"][1]["source_ids"] = ["S-001", "S-002", "S-003", "S-013"]
        coverage["questions"][1]["evidence_ids"] = ["E-001", "E-002", "E-003", "E-005"]
        dump_json(path, coverage)
        result = self.validate(root)
        self.assertBlockedBy(result, "Q-002.source_ids lists empty Source S-013", "kind=empty_result")

    def test_empty_source_with_empty_result_evidence_is_accepted(self):
        root = self.make_archive()
        self._add_empty_source(root, evidence_kind="empty_result")
        path = root / "coverage.json"
        coverage = load(path)
        coverage["questions"][1]["source_ids"] = ["S-001", "S-002", "S-003", "S-013"]
        coverage["questions"][1]["evidence_ids"] = ["E-001", "E-002", "E-003", "E-005"]
        dump_json(path, coverage)
        result = self.validate(root)
        self.assertNoTraceErrors(result)
        self.assertEqual(result["errors"], [], result["errors"])

    # ---------- scenario 9: typed owner_question links ----------
    def _owner_question(self, **links):
        row = {
            "question_id": "Q-101", "class": "blocking", "round": "R0", "status": "waiting",
            "text": "Which model should be chosen?", "why_now": "Material fork.",
            "impact_if_unanswered": "No choice.", "resume_action": "Continue after answer.",
            "basis_event_ids": [], "linked_unknown_ids": [], "linked_field_ids": [],
            "linked_decision_question_ids": [], "linked_option_ids": [], "blocks_ids": [],
            "answer_input_ids": [], "batch_id": "B-002", "fingerprint": "f-101",
            "can_continue_meanwhile": True, "blocking_scope": "decision",
            "information_value": {"uncertainty": 0.8, "impact_weight": 0.8, "irreversibility_weight": 0.7, "score": 0.7},
            "default": {"kind": "none"}, "created_at": NOW,
        }
        row.update(links)
        return row

    def _set_owner_question(self, root, owner_question):
        path = root / "coverage.json"
        coverage = load(path)
        coverage["owner_questions"] = [owner_question]
        dump_json(path, coverage)
        manifest_path = root / "manifest.json"
        manifest = load(manifest_path)
        manifest["progress"]["waiting_for_user"] = {"question_id": owner_question["question_id"]}
        dump_json(manifest_path, manifest)

    def test_valid_owner_question_links_are_accepted(self):
        root = self.make_archive()
        self._set_owner_question(root, self._owner_question(
            linked_unknown_ids=["U-001"], linked_decision_question_ids=["Q-002"],
            linked_option_ids=["O-001"], answer_input_ids=["IN-001"],
            linked_field_ids=["fields.budget"], basis_event_ids=["EVT-001"], blocks_ids=["Q-002"],
        ))
        result = self.validate(root)
        self.assertNoTraceErrors(result)
        self.assertEqual(result["errors"], [], result["errors"])

    def test_owner_question_broken_links_are_blocked(self):
        cases = {
            "linked_unknown_ids": ("U-999", "unknowns.unknown_id"),
            "linked_decision_question_ids": ("Q-999", "coverage.questions[].question_id"),
            "linked_option_ids": ("O-999", "options.options[].option_id"),
            "answer_input_ids": ("IN-999", "brief.owner_inputs[].input_id"),
        }
        for key, (value, target) in cases.items():
            with self.subTest(key=key):
                root = self.make_archive()
                self._set_owner_question(root, self._owner_question(**{key: [value]}))
                result = self.validate(root)
                self.assertBlockedBy(
                    result,
                    f"coverage.owner_questions.Q-101.{key} references unknown '{value}'",
                    target,
                )

    def test_owner_question_typed_links_are_not_checked_for_schema_2_1(self):
        root = self.make_archive()
        self._set_owner_question(root, self._owner_question(linked_unknown_ids=["U-999"]))
        self.set_schema(root, "2.1")
        result = self.validate(root)
        self.assertEqual(result["schema_version"], "2.1")
        self.assertFalse(any("references unknown U-999" in error for error in result["errors"]), result["errors"])

    # ---------- scenario 10: canonical Unknowns table matches the registry ----------
    def test_canonical_unknowns_table_matching_registry_passes(self):
        root = self.make_archive()
        result = self.validate(root)
        self.assertEqual(result["final_gate"], "PASS", result["errors"])
        self.assertFalse(any("Unknowns table" in error for error in result["errors"]), result["errors"])

    def test_canonical_table_allows_formatting_and_extra_columns(self):
        """Architect input: extra columns and formatting-only Markdown are tolerated."""
        root = self.make_archive()
        unknowns = load_jsonl(root / "unknowns.jsonl")
        table = [
            "## 6. Неизвестное, противоречия и ограничения",
            "",
            "| **Unknown ID** | Влияние | Вопрос / конфликт | Что разрешит | **Статус** |",
            "|---|---|---|---|---|",
        ]
        for row in unknowns:
            # Bold the whole question and widen inner whitespace: both are formatting only.
            words = row["question"].split(" ")
            spaced = "  ".join(words)
            question = f"**{spaced}**"
            table.append(f"| [{row['unknown_id']}] | важно | {question} | owner follow-up | {row['status'].upper()} |")
        self.rewrite_report(root, lambda text: text.replace(
            text[text.index("## 6."):text.index("## 7.")], "\n".join(table) + "\n\n"))
        result = self.validate(root)
        self.assertEqual(result["errors"], [], result["errors"])

    def test_canonical_table_heading_number_may_change(self):
        """Architect input: the heading is found by its Unknowns wording, not by section number."""
        root = self.make_archive()
        path = root / "report.md"
        text = path.read_text(encoding="utf-8")
        start, end = text.index("## 6."), text.index("## 7.")
        table_lines = text[start:end].splitlines()
        header = [line for line in table_lines if line.startswith("|")]
        report = (
            text[:start]
            + "## 9. Unknowns, contradictions and limitations\n\n"
            + "\n".join(header) + "\n\n## 10. Контроль выполнения и финальная валидация"
            + text[end + len("## 7. Контроль выполнения и финальная валидация"):]
        )
        # Pre-existing report checks still demand fixed "## 6."/"## 7." headings; keep
        # placeholders so this test isolates the Unknowns-table lookup.
        legacy_headings = ""
        for number in range(6, 9):
            if f"## {number}." not in report:
                legacy_headings += f"## {number}. legacy placeholder\n\n"
        report = report.replace("# Report\n\n", "# Report\n\n" + legacy_headings, 1)
        path.write_text(report, encoding="utf-8")
        result = self.validate(root)
        self.assertEqual(result["errors"], [], result["errors"])

    def test_empty_registry_still_needs_the_canonical_table(self):
        root = self.make_archive()
        (root / "unknowns.jsonl").write_text("", encoding="utf-8")
        options_path = root / "options.json"
        options = load(options_path)
        options["options"][0]["unknown_ids"] = []
        options["options"][2]["unknown_ids"] = ["U-002"]
        options["options"][2]["cost_model"]["tco_components"][1]["unknown_id"] = "U-002"
        options["options"][2]["cost_model"]["unknown_cost_ids"] = ["U-002"]
        dump_json(options_path, options)
        decision_path = root / "decision.json"
        decision = load(decision_path)
        dump_json(decision_path, decision)
        self.rewrite_report(root, lambda text: text.replace(
            text[text.index("## 6."):text.index("## 7.")],
            "## 6. Неизвестное, противоречия и ограничения\n\nNone are recorded.\n\n"))
        result = self.validate(root)
        self.assertBlockedBy(result, "canonical Unknowns pipe table")

    def test_empty_registry_with_header_only_table_passes(self):
        """An empty registry still needs the heading+header table, but no data rows."""
        root = self.make_archive()
        (root / "unknowns.jsonl").write_text("", encoding="utf-8")
        self.rewrite_report(root, lambda text: text.replace(
            text[text.index("## 6."):text.index("## 7.")],
            "## 6. Неизвестное, противоречия и ограничения\n\n"
            "| Unknown ID | Вопрос / конфликт | Статус |\n|---|---|---|\n\n"))
        result = self.validate(root)
        table_errors = [error for error in result["errors"] if "Unknowns table" in error or "report.md:" in error]
        self.assertEqual(table_errors, [], result["errors"])

    # ---------- scenario 11: wrong question text for U-008 ----------
    def test_wrong_question_text_is_blocked(self):
        root = self._live_004_fixture()
        self.rewrite_report(root, lambda text: text.replace(
            "How long does the plastic anchor keep its grip under cyclic load?",
            "What is the thread engagement length of the plastic anchor?"))
        result = self.validate(root)
        self.assertBlockedBy(result, "canonical Unknowns table row U-008", "does not match unknowns.jsonl.question")

    # ---------- scenario 12: duplicate U-015 row ----------
    def test_duplicate_unknown_row_is_blocked(self):
        root = self._live_004_fixture()
        self.rewrite_report(root, lambda text: text.replace(
            "| U-015 | What is the actual thread engagement length in the delivered kit? | see section 5 | owner follow-up | in_progress |",
            "| U-015 | What is the actual thread engagement length in the delivered kit? | see section 5 | owner follow-up | in_progress |\n"
            "| U-015 | What is the actual thread engagement length in the delivered kit? | see section 5 | owner follow-up | in_progress |"))
        result = self.validate(root)
        self.assertBlockedBy(result, "duplicate row for U-015")

    # ---------- scenario 13: missing ID, unknown ID, wrong status ----------
    def test_missing_canonical_row_is_blocked(self):
        root = self._live_004_fixture()
        self.rewrite_report(root, lambda text: text.replace(
            "| U-015 | What is the actual thread engagement length in the delivered kit? | see section 5 | owner follow-up | in_progress |\n", ""))
        result = self.validate(root)
        self.assertBlockedBy(result, "missing canonical row for U-015")

    def test_unknown_u_id_row_or_prose_mention_is_blocked(self):
        root = self._live_004_fixture()
        self.rewrite_report(root, lambda text: text.replace(
            "| U-015 |", "| U-099 | Stray unknown row. | see section 5 | owner follow-up | open |\n| U-015 |"))
        result = self.validate(root)
        self.assertBlockedBy(result, "table row U-099: U-099 is not registered in unknowns.jsonl")

        root = self._live_004_fixture()
        self.rewrite_report(root, lambda text: text + "\nSee also U-077 for later work.\n")
        result = self.validate(root)
        self.assertBlockedBy(result, "mentions U-077, which does not exist in unknowns.jsonl")

    def test_repeated_prose_mention_of_known_unknown_is_allowed(self):
        root = self._live_004_fixture()
        self.rewrite_report(root, lambda text: text + "\nU-008 remains open; see U-008 again.\n")
        result = self.validate(root)
        # Only the intentionally preserved Q-009 defect may remain; no Unknown-level error.
        self.assertEqual(
            [error for error in result["errors"] if "canonical Unknowns table" in error or "report.md:" in error],
            [],
            result["errors"],
        )

    def test_wrong_status_is_blocked(self):
        root = self._live_004_fixture()
        self.rewrite_report(root, lambda text: text.replace(
            "| U-008 | How long does the plastic anchor keep its grip under cyclic load? | see section 5 | owner follow-up | open |",
            "| U-008 | How long does the plastic anchor keep its grip under cyclic load? | see section 5 | owner follow-up | resolved |"))
        result = self.validate(root)
        self.assertBlockedBy(result, "canonical Unknowns table row U-008", "does not match unknowns.jsonl.status")

    def test_status_column_case_is_tolerated(self):
        root = self._live_004_fixture()
        self.rewrite_report(root, lambda text: text.replace("| owner follow-up | open |", "| owner follow-up | OPEN |"))
        result = self.validate(root)
        status_errors = [error for error in result["errors"] if "does not match unknowns.jsonl.status" in error]
        self.assertEqual(status_errors, [], result["errors"])

    # ---------- schema-scope guarantees ----------
    def test_schema_2_1_keeps_the_old_traceability_behaviour(self):
        """2.1 must not retro-block: broken closure/owner links and an old table shape pass as before."""
        root = self._live_004_fixture()
        coverage_path = root / "coverage.json"
        coverage = load(coverage_path)
        coverage["questions"][0]["source_ids"] = ["S-005", "S-006", "S-007"]
        dump_json(coverage_path, coverage)
        self.rewrite_report(root, lambda text: text.replace(
            text[text.index("## 6."):text.index("## 7.")],
            "## 6. Неизвестное, противоречия и ограничения\n\n| ID | Неизвестность |\n|---|---|\n| U-008 | Paraphrased. |\n\n"))
        self.set_schema(root, "2.1")
        result = self.validate(root)
        self.assertEqual(result["schema_version"], "2.1")
        self.assertNoTraceErrors(result)
        self.assertEqual(result["errors"], [], result["errors"])

    def test_schema_2_0_keeps_the_old_traceability_behaviour(self):
        root = self._live_004_fixture()
        coverage_path = root / "coverage.json"
        coverage = load(coverage_path)
        coverage["questions"][0]["source_ids"] = []
        dump_json(coverage_path, coverage)
        self.set_schema(root, "2.0")
        result = self.validate(root)
        self.assertEqual(result["schema_version"], "2.0")
        self.assertNoTraceErrors(result)
        self.assertEqual(
            [error for error in result["errors"] if "canonical Unknowns table" in error],
            [],
            result["errors"],
        )

    # ---------- review round 1: findings that were not covered by the first pass ----------

    def _unknowns_block(self, root):
        path = root / "report.md"
        text = path.read_text(encoding="utf-8")
        return text[text.index("## 6."):text.index("## 7.")]

    def test_table_outside_the_unknowns_section_is_not_accepted(self):
        """Finding 1, repro A: the table must live in the Unknowns section, not in section 7."""
        root = self.make_archive()

        def move(text):
            block = text[text.index("## 6."):text.index("## 7.")]
            section = text[text.index("## 7."):]
            head, _, table = block.partition("| Unknown ID")
            relocated = "## 7. Контроль выполнения и финальная валидация\n\nPending validation.\n\n| Unknown ID" + table
            rest = section[len("## 7. Контроль выполнения и финальная валидация"):]
            return text.replace(block, head).replace(section, relocated + rest)

        self.rewrite_report(root, move)
        result = self.validate(root)
        self.assertBlockedBy(result, "must be followed by the canonical Unknowns pipe table")

    def test_second_unknowns_heading_is_blocked(self):
        """Finding 1, repro B: a second Unknowns table must not be silently ignored."""
        root = self.make_archive()

        def append(text):
            return text + (
                "\n## 9. Unknowns again\n\n| Unknown ID | Вопрос / конфликт | Статус |\n|---|---|---|\n"
                "| U-001 | Totally different question | resolved |\n"
                "| U-001 | Totally different question | resolved |\n"
            )

        self.rewrite_report(root, append)
        result = self.validate(root)
        self.assertBlockedBy(result, "also names Unknowns", "one source of truth")

    def test_table_without_outer_pipes_is_accepted(self):
        """Finding 2: a bare GFM pipe table is legitimate Markdown."""
        root = self.make_archive()

        def strip_pipes(text):
            block = self._unknowns_block(root)
            rebuilt = []
            for line in block.splitlines():
                if line.strip().startswith("|"):
                    line = line.strip()
                    line = line[1:] if line.startswith("|") else line
                    line = line[:-1] if line.endswith("|") else line
                    line = line.replace("|", " | ")
                rebuilt.append(line)
            return text.replace(block, "\n".join(rebuilt) + "\n\n")

        self.rewrite_report(root, strip_pipes)
        result = self.validate(root)
        self.assertEqual(result["errors"], [], result["errors"])

    def test_extra_source_id_column_does_not_shadow_unknown_id(self):
        """Finding 3: column resolution must not depend on column order."""
        root = self.make_archive()

        def widen(text):
            block = self._unknowns_block(root)
            rebuilt = ["## 6. Неизвестное, противоречия и ограничения", "",
                       "| Source ID | Unknown ID | Вопрос / конфликт | Статус |", "|---|---|---|---|"]
            for line in block.splitlines():
                stripped = line.strip()
                if not stripped.startswith("| U-"):
                    continue
                cells = [cell for cell in stripped.strip("|").split("|")]
                uid, question, status = cells[0].strip(), cells[1].strip(), cells[-1].strip()
                rebuilt.append(f"| S-001 | {uid} | {question} | {status} |")
            return text.replace(block, "\n".join(rebuilt) + "\n\n")

        self.rewrite_report(root, widen)
        result = self.validate(root)
        self.assertEqual(result["errors"], [], result["errors"])

    def test_null_collections_do_not_crash_the_validator(self):
        """Finding 4: a malformed 2.2 archive must return BLOCKED, never raise."""
        for field in ("owner_inputs", "questions", "options"):
            with self.subTest(field=field):
                root = self.make_archive()
                if field == "owner_inputs":
                    path = root / "brief.json"
                    document = load(path)
                    document["owner_inputs"] = None
                elif field == "questions":
                    path = root / "coverage.json"
                    document = load(path)
                    document["questions"] = None
                else:
                    path = root / "options.json"
                    document = load(path)
                    document["options"] = None
                dump_json(path, document)
                result = self.validate(root)
                self.assertEqual(result["final_gate"], "BLOCKED", result["errors"])

    def test_duplicate_link_ids_are_blocked_in_schema_2_2(self):
        """Spec 4.2.1: a question may not list the same source/evidence/claim twice."""
        for key, prefix in (("source_ids", "S"), ("evidence_ids", "E")):
            with self.subTest(key=key):
                root = self.make_archive()
                path = root / "coverage.json"
                document = load(path)
                target = None
                for question in document["questions"]:
                    if question.get(key):
                        target = question
                        break
                self.assertIsNotNone(target, key)
                doubled = target[key] + [target[key][0]]
                target[key] = doubled
                dump_json(path, document)
                result = self.validate(root)
                self.assertBlockedBy(
                    result,
                    f"coverage.questions.{target['question_id']}.{key} must list each ID once",
                )

    def test_duplicate_link_ids_are_tolerated_before_schema_2_2(self):
        """The uniqueness rule is a 2.2 contract; 2.1 archives keep their old result."""
        root = self.make_archive()
        path = root / "coverage.json"
        document = load(path)
        target = next(q for q in document["questions"] if q.get("source_ids"))
        target["source_ids"] = target["source_ids"] + [target["source_ids"][0]]
        dump_json(path, document)
        self.set_schema(root, "2.1")
        result = self.validate(root)
        self.assertEqual(result["final_gate"], "PASS", result["errors"])


if __name__ == "__main__":
    unittest.main()
