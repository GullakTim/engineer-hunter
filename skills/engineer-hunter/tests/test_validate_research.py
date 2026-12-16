from __future__ import annotations
import contextlib, hashlib, io, json, subprocess, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from validate_research import refresh_manifest, validate_archive
from _test_support import cleanup_test_root, make_test_root

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


def script_validator(root: Path):
    """Run the legacy checker as its own process so its v1 rules keep their code."""
    return subprocess.run(
        [sys.executable, str(SCRIPTS / "validate_research.py"), str(root), "--output", str(root / "validation-report.json")],
        capture_output=True, text=True, encoding="utf-8",
    )

NOW = "2026-11-27T12:00:00Z"
HEADINGS = [
    "## 1. Главный вывод",
    "## 2. Паспорт объекта и границы исследования",
    "## 3. Методика и фактическое покрытие",
    "## 4. Подтверждённые факты и доказательства",
    "## 5. Анализ, выводы и практический результат",
    "## 6. Неизвестное, противоречия и ограничения",
    "## 7. Контроль выполнения и финальная валидация",
]

def dump_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def dump_jsonl(path, rows):
    path.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in rows), encoding="utf-8")

class ResearchValidatorTests(unittest.TestCase):
    def setUp(self):
        self.root = make_test_root()
        (self.root / "raw").mkdir()
        raw = self.root / "raw" / "source-1.txt"
        raw.write_text("Manufacturer specification: rated voltage 12 V.", encoding="utf-8")
        raw_hash = hashlib.sha256(raw.read_bytes()).hexdigest()
        (self.root / "README.md").write_text("# Demo dossier\n", encoding="utf-8")
        dump_json(self.root / "tool-preflight.json", {
            "platform": "test-harness", "checked_at": NOW,
            "capabilities": [
                {"capability": "python3", "required": True, "status": "AVAILABLE_VERIFIED",
                 "verification_method": "python3 --version", "observed_result": "Python 3.12", "verification_artifact_path": "logs/tool-preflight/python3.txt"},
                {"capability": "persistent_file_write", "required": True, "status": "AVAILABLE_VERIFIED",
                 "verification_method": "temporary file write/read", "observed_result": "Read-back matched.", "verification_artifact_path": "logs/tool-preflight/persistent-file-write.txt"}
            ]
        })
        (self.root / "logs" / "tool-preflight").mkdir(parents=True)
        (self.root / "logs" / "tool-preflight" / "python3.txt").write_text("$ python3 --version\nPython 3.12\nexit_code=0\n", encoding="utf-8")
        (self.root / "logs" / "tool-preflight" / "persistent-file-write.txt").write_text("Temporary write/read smoke-check: read-back matched.\n", encoding="utf-8")
        (self.root / "analysis").mkdir()
        (self.root / "analysis" / "object-model.md").write_text("# Model\nVerified object model.\n", encoding="utf-8")
        dump_json(self.root / "brief.json", {"target": "Device X", "objective": "Verify its rated voltage"})
        (self.root / "plan.md").write_text("# Plan\nVerify the manufacturer specification and check contradictions.\n", encoding="utf-8")
        dump_json(self.root / "coverage.json", {"questions": [{
            "question_id": "Q-001", "question": "What is the rated voltage?", "priority": "critical",
            "applicability": "applicable", "status": "PASS", "source_ids": ["S-001"],
            "evidence_ids": ["E-001"], "claim_ids": ["C-001"]
        }]})
        dump_jsonl(self.root / "sources.jsonl", [{
            "source_id": "S-001", "title": "Manufacturer specification", "locator": "https://example.invalid/spec#voltage",
            "scope": "Rated voltage section", "access_method": "browser", "captured_at": NOW,
            "retrieval_status": "ok", "coverage": "complete", "query_or_request": "Open rated voltage section",
            "capture_policy": "raw_artifact", "artifact_path": "raw/source-1.txt", "artifact_sha256": raw_hash,
            "authority": "primary", "independence_group": "manufacturer-docs"
        }])
        dump_jsonl(self.root / "evidence.jsonl", [{
            "evidence_id": "E-001", "source_id": "S-001", "kind": "quote",
            "locator": "https://example.invalid/spec#voltage, paragraph 2", "captured_at": NOW,
            "excerpt_or_observation": "Rated voltage: 12 V.",
            "applicability": {"target_scope": "Device X, revision 1", "target_name": "Device X", "target_version": "revision 1", "status": "current"}
        }])
        (self.root / "reviews").mkdir()
        dump_json(self.root / "reviews" / "C-001.json", {
            "claim_id": "C-001", "claim_statement": "Device X has a rated voltage of 12 V.",
            "claim_scope": "Device X, revision 1", "evidence_ids": ["E-001"],
            "independent_source_ids": [], "independent_evidence_ids": [],
            "reviewer_id": "internal-reviewer", "reviewer_session_id": "internal-review-session-1",
            "reviewer_mode": "internal_reviewer", "reviewer_relationship": "internal",
            "execution_mode": "adversarial_second_pass", "decision": "confirm", "checked_at": NOW,
            "checks": {"source_reopened": True, "exact_locator_checked": True,
                       "scope_version_checked": True, "quote_or_observation_matches": True,
                       "counter_evidence_search": True, "numbers_units_rechecked": True}
        })
        dump_jsonl(self.root / "claims.jsonl", [{
            "claim_id": "C-001", "statement": "Device X has a rated voltage of 12 V.",
            "type": "FACT", "evidence_ids": ["E-001"], "scope": "Device X, revision 1",
            "status": "VERIFIED", "confidence": "high", "include_in_report": True,
            "verification": {
                "mode": "internal_reviewer", "reviewer_id": "internal-reviewer", "review_session_id": "internal-review-session-1",
                "reviewer_relationship": "internal", "execution_mode": "adversarial_second_pass",
                "review_artifact_path": "reviews/C-001.json", "checked_at": NOW,
                "checks": {"source_reopened": True, "exact_locator_checked": True,
                           "scope_version_checked": True, "quote_or_observation_matches": True,
                           "counter_evidence_search": True, "numbers_units_rechecked": True},
                "independent_source_ids": [],
                "single_source_rationale": "The manufacturer datasheet is the authoritative primary specification for its own rated value."
            }
        }])
        dump_jsonl(self.root / "unknowns.jsonl", [{
            "unknown_id": "U-001", "question": "Does the value differ by regional model?",
            "priority": "medium", "status": "open", "supporting_evidence_ids": [],
            "contradicting_evidence_ids": [], "what_would_resolve": "Regional model datasheet"
        }])
        report = "# Research report\n\n" + "\n\n".join(HEADINGS)
        report += "\n\nThe rated voltage is 12 V [C-001]. Regional differences remain open [U-001].\n\nThe generated validation-report.json is the machine validation record.\n"
        (self.root / "report.md").write_text(report, encoding="utf-8")
        dump_json(self.root / "manifest.json", {
            "schema_version": "1.0", "research_id": "demo-001", "target": {"name": "Device X", "version": "revision 1"},
            "created_at": NOW, "updated_at": NOW, "research_status": "COMPLETE", "skill_version": "1.3.2",
            "researcher_id": "research-agent", "research_session_id": "research-session-1",
            "pipeline": [
                {"step_id": "scope", "status": "PASS", "result_artifacts": ["brief.json"]}, {"step_id": "plan", "status": "PASS", "result_artifacts": ["plan.md"]},
                {"step_id": "tool_preflight", "status": "PASS", "result_artifacts": ["tool-preflight.json"]}, {"step_id": "reconnaissance", "status": "PASS", "result_artifacts": ["sources.jsonl"]},
                {"step_id": "normalization", "status": "NOT_APPLICABLE", "reason": "A single specification value requires no normalized dataset."},
                {"step_id": "specialist_analysis", "status": "PASS", "result_artifacts": ["analysis/object-model.md"]}, {"step_id": "claim_verification", "status": "PASS", "result_artifacts": ["claims.jsonl"]},
                {"step_id": "archive", "status": "PASS", "result_artifacts": ["manifest.json"]}, {"step_id": "report_generation", "status": "PASS", "result_artifacts": ["report.md"]}
            ], "artifacts": []
        })
        refresh_manifest(self.root)

    def tearDown(self):
        cleanup_test_root(self.root)

    def test_cli_generates_machine_validation_report_and_pass_exit(self):
        script = Path(__file__).resolve().parents[1] / "scripts" / "validate_research.py"
        result = subprocess.run(
            [sys.executable, str(script), str(self.root), "--refresh-manifest"],
            capture_output=True, text=True, check=False
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        output = self.root / "validation-report.json"
        self.assertTrue(output.is_file())
        report = json.loads(output.read_text(encoding="utf-8"))
        self.assertEqual(report["final_gate"], "PASS")

    def test_valid_archive_passes(self):
        result = validate_archive(self.root)
        self.assertEqual(result["final_gate"], "PASS", result["errors"])
        self.assertEqual(result["structural_status"], "PASS")
        self.assertEqual(result["semantic_verification_status"], "PASS")

    def test_legacy_schema_1_0_keeps_its_prior_check_contract(self):
        claims = [json.loads(x) for x in (self.root / "claims.jsonl").read_text().splitlines()]
        verification = claims[0]["verification"]
        verification["checks"].pop("counter_evidence_search")
        verification["checks"].pop("numbers_units_rechecked")
        dump_jsonl(self.root / "claims.jsonl", claims)
        review = json.loads((self.root / "reviews" / "C-001.json").read_text())
        review["checks"].pop("counter_evidence_search")
        review["checks"].pop("numbers_units_rechecked")
        dump_json(self.root / "reviews" / "C-001.json", review)
        refresh_manifest(self.root)
        result = validate_archive(self.root)
        self.assertEqual(result["final_gate"], "PASS", result["errors"])
        self.assertEqual(result["errors"], [])

    def test_artifact_hash_change_blocks_gate(self):
        (self.root / "raw" / "source-1.txt").write_text("tampered", encoding="utf-8")
        result = validate_archive(self.root)
        self.assertEqual(result["final_gate"], "BLOCKED")
        self.assertTrue(any("SHA-256 mismatch" in e for e in result["errors"]))

    def test_checked_out_line_endings_do_not_break_recorded_hashes(self):
        """A CRLF record must survive a checkout that writes LF, without hiding edits."""
        source = self.root / "raw" / "source-1.txt"
        source.write_bytes(source.read_bytes().replace(b"\n", b"\r\n"))
        refresh_manifest(self.root)
        recorded_source_rows = (self.root / "sources.jsonl").read_bytes()
        recorded_manifest = (self.root / "manifest.json").read_bytes()
        source.write_bytes(source.read_bytes().replace(b"\r\n", b"\n"))
        result = validate_archive(self.root)
        self.assertEqual(result["errors"], [], result["errors"])
        self.assertEqual(result["final_gate"], "PASS", result["errors"])

        legacy = script_validator(self.root)
        self.assertEqual(legacy.returncode, 0, legacy.stdout + legacy.stderr)

        source.write_bytes(source.read_bytes() + b"edited\n")
        (self.root / "sources.jsonl").write_bytes(recorded_source_rows)
        (self.root / "manifest.json").write_bytes(recorded_manifest)
        edited = validate_archive(self.root)
        self.assertEqual(edited["final_gate"], "BLOCKED")
        self.assertTrue(any("SHA-256 mismatch" in e for e in edited["errors"]), edited["errors"])
        self.assertTrue(any("artifact SHA-256 mismatch" in e for e in edited["errors"]), edited["errors"])

        legacy = script_validator(self.root)
        self.assertNotEqual(legacy.returncode, 0, legacy.stdout)

    def test_error_source_cannot_support_fact(self):
        rows = [json.loads(x) for x in (self.root / "sources.jsonl").read_text().splitlines()]
        rows[0]["retrieval_status"] = "error"; rows[0]["reason"] = "HTTP 503"
        dump_jsonl(self.root / "sources.jsonl", rows); refresh_manifest(self.root)
        result = validate_archive(self.root)
        self.assertEqual(result["final_gate"], "BLOCKED")
        self.assertTrue(any("cannot be produced from source status=error" in e for e in result["errors"]))

    def test_current_evidence_for_wrong_version_blocks_gate(self):
        rows = [json.loads(x) for x in (self.root / "evidence.jsonl").read_text().splitlines()]
        rows[0]["applicability"]["target_version"] = "revision 0"
        dump_jsonl(self.root / "evidence.jsonl", rows); refresh_manifest(self.root)
        result = validate_archive(self.root)
        self.assertEqual(result["final_gate"], "BLOCKED")
        self.assertTrue(any("target_version missing or does not match" in e for e in result["errors"]))

    def test_missing_reviewer_artifact_blocks_gate(self):
        claims = [json.loads(x) for x in (self.root / "claims.jsonl").read_text().splitlines()]
        claims[0]["verification"].pop("review_artifact_path", None)
        dump_jsonl(self.root / "claims.jsonl", claims); refresh_manifest(self.root)
        result = validate_archive(self.root)
        self.assertEqual(result["final_gate"], "BLOCKED")
        self.assertTrue(any("requires an existing internal review_artifact_path" in e for e in result["errors"]))

    def test_claim_cannot_be_changed_after_reviewer_confirmation(self):
        claims = [json.loads(x) for x in (self.root / "claims.jsonl").read_text().splitlines()]
        claims[0]["statement"] = "Device X has a rated voltage of 24 V."
        dump_jsonl(self.root / "claims.jsonl", claims); refresh_manifest(self.root)
        result = validate_archive(self.root)
        self.assertEqual(result["final_gate"], "BLOCKED")
        self.assertTrue(any("review artifact field claim_statement does not match" in e for e in result["errors"]))

    def test_reviewer_artifact_must_match_claim_and_reviewer(self):
        dump_json(self.root / "reviews" / "C-001.json", {
            "claim_id": "C-OTHER", "reviewer_id": "reviewer-agent", "reviewer_session_id": "review-session-2",
            "reviewer_mode": "internal_reviewer", "reviewer_relationship": "internal", "execution_mode": "adversarial_second_pass", "decision": "confirm", "checked_at": NOW,
            "checks": {"source_reopened": True, "exact_locator_checked": True,
                       "scope_version_checked": True, "quote_or_observation_matches": True}
        })
        refresh_manifest(self.root)
        result = validate_archive(self.root)
        self.assertEqual(result["final_gate"], "BLOCKED")
        self.assertTrue(any("review artifact field claim_id does not match" in e for e in result["errors"]))

    def test_reviewer_artifact_requires_reviewer_session_id_name(self):
        review_doc = json.loads((self.root / "reviews" / "C-001.json").read_text())
        review_doc["review_session_id"] = review_doc.pop("reviewer_session_id")
        dump_json(self.root / "reviews" / "C-001.json", review_doc)
        refresh_manifest(self.root)
        result = validate_archive(self.root)
        self.assertEqual(result["final_gate"], "BLOCKED")
        self.assertTrue(any(
            "internal review artifact field reviewer_session_id does not match verification record" in e
            for e in result["errors"]
        ))

    def test_internal_reviewer_can_use_same_research_session(self):
        claims = [json.loads(x) for x in (self.root / "claims.jsonl").read_text().splitlines()]
        claims[0]["verification"]["reviewer_id"] = "research-agent/internal-reviewer"
        claims[0]["verification"]["review_session_id"] = "research-session-1"
        dump_jsonl(self.root / "claims.jsonl", claims)
        review_doc = json.loads((self.root / "reviews" / "C-001.json").read_text())
        review_doc["reviewer_id"] = "research-agent/internal-reviewer"
        review_doc["reviewer_session_id"] = "research-session-1"
        dump_json(self.root / "reviews" / "C-001.json", review_doc)
        refresh_manifest(self.root)
        result = validate_archive(self.root)
        self.assertEqual(result["final_gate"], "PASS", result.get("errors"))

    def test_external_review_is_not_required_for_pass(self):
        result = validate_archive(self.root)
        self.assertEqual(result["final_gate"], "PASS", result.get("errors"))
        review = json.loads((self.root / "claims.jsonl").read_text().splitlines()[0])["verification"]
        self.assertNotIn("external_review", review)
        self.assertEqual(result["counts"]["review_modes"]["internal_reviewer"], 1)

    def test_external_reviewer_mode_cannot_replace_internal_review(self):
        claims = [json.loads(x) for x in (self.root / "claims.jsonl").read_text().splitlines()]
        claims[0]["verification"]["mode"] = "independent_agent"
        dump_jsonl(self.root / "claims.jsonl", claims); refresh_manifest(self.root)
        result = validate_archive(self.root)
        self.assertEqual(result["final_gate"], "BLOCKED")
        self.assertTrue(any("VERIFIED requires mode=internal_reviewer" in e for e in result["errors"]))

    def test_internal_review_artifact_must_identify_internal_role(self):
        review_doc = json.loads((self.root / "reviews" / "C-001.json").read_text())
        review_doc["reviewer_relationship"] = "external"
        dump_json(self.root / "reviews" / "C-001.json", review_doc); refresh_manifest(self.root)
        result = validate_archive(self.root)
        self.assertEqual(result["final_gate"], "BLOCKED")
        self.assertTrue(any("reviewer_relationship" in e for e in result["errors"]))

    def test_empty_result_only_supports_bounded_negative_observation(self):
        sources = [json.loads(x) for x in (self.root / "sources.jsonl").read_text().splitlines()]
        sources[0].update({"retrieval_status": "empty", "query_or_request": "Exact search on this one page", "capture_policy": "bounded_result"})
        dump_jsonl(self.root / "sources.jsonl", sources)
        evidence = [json.loads(x) for x in (self.root / "evidence.jsonl").read_text().splitlines()]
        evidence[0].update({"kind": "bounded_search_result", "excerpt_or_observation": "The exact query returned zero matches within the support page."})
        dump_jsonl(self.root / "evidence.jsonl", evidence)
        claims = [json.loads(x) for x in (self.root / "claims.jsonl").read_text().splitlines()]
        claims[0].update({"type": "OBSERVATION", "polarity": "negative", "negative_scope": "No exact matches returned for the stated query on the support page only."})
        dump_jsonl(self.root / "claims.jsonl", claims); refresh_manifest(self.root)
        self.assertNotEqual(validate_archive(self.root)["final_gate"], "BLOCKED")

    def test_empty_result_cannot_support_general_fact(self):
        sources = [json.loads(x) for x in (self.root / "sources.jsonl").read_text().splitlines()]
        sources[0].update({"retrieval_status": "empty", "query_or_request": "Search model page", "capture_policy": "bounded_result"})
        dump_jsonl(self.root / "sources.jsonl", sources)
        evidence = [json.loads(x) for x in (self.root / "evidence.jsonl").read_text().splitlines()]
        evidence[0]["kind"] = "bounded_search_result"
        dump_jsonl(self.root / "evidence.jsonl", evidence); refresh_manifest(self.root)
        result = validate_archive(self.root)
        self.assertEqual(result["final_gate"], "BLOCKED")
        self.assertTrue(any("empty result cannot support a general FACT/INFERENCE" in e for e in result["errors"]))

    def test_report_must_reference_reported_claim(self):
        path = self.root / "report.md"
        path.write_text(path.read_text().replace("[C-001]", "[C-999]"), encoding="utf-8")
        refresh_manifest(self.root)
        result = validate_archive(self.root)
        self.assertEqual(result["final_gate"], "BLOCKED")
        self.assertTrue(any("include_in_report=true" in e for e in result["errors"]))

    def test_not_applicable_requires_reason(self):
        doc = json.loads((self.root / "coverage.json").read_text())
        doc["questions"][0].update({"applicability": "not_applicable", "status": "NOT_APPLICABLE"})
        doc["questions"][0].pop("reason", None)
        dump_json(self.root / "coverage.json", doc); refresh_manifest(self.root)
        result = validate_archive(self.root)
        self.assertEqual(result["final_gate"], "BLOCKED")
        self.assertTrue(any("NOT_APPLICABLE needs reason" in e for e in result["errors"]))

    def test_internal_reviewer_pass_does_not_force_partial(self):
        claims = [json.loads(x) for x in (self.root / "claims.jsonl").read_text().splitlines()]
        claims[0]["verification"]["reviewer_id"] = "research-agent/internal-reviewer"
        claims[0]["verification"]["review_session_id"] = "research-session-1"
        dump_jsonl(self.root / "claims.jsonl", claims)
        review_doc = json.loads((self.root / "reviews" / "C-001.json").read_text())
        review_doc["reviewer_id"] = "research-agent/internal-reviewer"
        review_doc["reviewer_session_id"] = "research-session-1"
        dump_json(self.root / "reviews" / "C-001.json", review_doc)
        refresh_manifest(self.root)
        result = validate_archive(self.root)
        self.assertEqual(result["final_gate"], "PASS", result.get("errors"))
        self.assertEqual(result["semantic_verification_status"], "PASS")

    def test_missing_required_pipeline_step_blocks(self):
        doc = json.loads((self.root / "manifest.json").read_text())
        doc["pipeline"] = [x for x in doc["pipeline"] if x["step_id"] != "claim_verification"]
        dump_json(self.root / "manifest.json", doc); refresh_manifest(self.root)
        result = validate_archive(self.root)
        self.assertEqual(result["final_gate"], "BLOCKED")
        self.assertTrue(any("missing step: claim_verification" in e for e in result["errors"]))

    def test_available_verified_tool_requires_smoke_check_artifact(self):
        doc = json.loads((self.root / "tool-preflight.json").read_text())
        doc["capabilities"][0].pop("verification_artifact_path", None)
        dump_json(self.root / "tool-preflight.json", doc); refresh_manifest(self.root)
        result = validate_archive(self.root)
        self.assertEqual(result["final_gate"], "BLOCKED")
        self.assertTrue(any("requires an existing verification_artifact_path" in e for e in result["errors"]))

    def test_required_tool_cannot_be_marked_not_required(self):
        doc = json.loads((self.root / "tool-preflight.json").read_text())
        doc["capabilities"][0].update({"status": "NOT_REQUIRED", "reason": "Contradictory flag"})
        dump_json(self.root / "tool-preflight.json", doc); refresh_manifest(self.root)
        result = validate_archive(self.root)
        self.assertEqual(result["final_gate"], "BLOCKED")
        self.assertTrue(any("required capability cannot be NOT_REQUIRED" in e for e in result["errors"]))

    def test_required_tool_not_verified_makes_archive_partial(self):
        doc = json.loads((self.root / "tool-preflight.json").read_text())
        doc["capabilities"][0].update({"status": "AVAILABLE_NOT_TESTED", "reason": "Runtime call not tested"})
        doc["capabilities"][0].pop("verification_method", None)
        doc["capabilities"][0].pop("observed_result", None)
        dump_json(self.root / "tool-preflight.json", doc); refresh_manifest(self.root)
        result = validate_archive(self.root)
        self.assertEqual(result["final_gate"], "PARTIAL")
        self.assertTrue(any("Required capability python3 is AVAILABLE_NOT_TESTED" in e for e in result["partial_reasons"]))

    def test_available_verified_tool_requires_observed_result(self):
        doc = json.loads((self.root / "tool-preflight.json").read_text())
        doc["capabilities"][0].pop("observed_result", None)
        dump_json(self.root / "tool-preflight.json", doc); refresh_manifest(self.root)
        result = validate_archive(self.root)
        self.assertEqual(result["final_gate"], "BLOCKED")
        self.assertTrue(any("AVAILABLE_VERIFIED requires verification_method and observed_result" in e for e in result["errors"]))

    def test_pass_question_cannot_rely_on_unverified_claim(self):
        claims = [json.loads(x) for x in (self.root / "claims.jsonl").read_text().splitlines()]
        claims[0]["status"] = "PARTIALLY_VERIFIED"
        dump_jsonl(self.root / "claims.jsonl", claims); refresh_manifest(self.root)
        result = validate_archive(self.root)
        self.assertEqual(result["final_gate"], "BLOCKED")
        self.assertTrue(any("PASS cannot rely on Claim C-001" in e for e in result["errors"]))

    def test_pass_pipeline_step_requires_real_output_artifact(self):
        doc = json.loads((self.root / "manifest.json").read_text())
        step = next(x for x in doc["pipeline"] if x["step_id"] == "reconnaissance")
        step.pop("result_artifacts", None)
        dump_json(self.root / "manifest.json", doc); refresh_manifest(self.root)
        result = validate_archive(self.root)
        self.assertEqual(result["final_gate"], "BLOCKED")
        self.assertTrue(any("PASS requires result_artifacts" in e for e in result["errors"]))

    def test_untracked_file_blocks_manifest_integrity(self):
        (self.root / "raw" / "untracked.txt").write_text("not in manifest", encoding="utf-8")
        result = validate_archive(self.root)
        self.assertEqual(result["final_gate"], "BLOCKED")
        self.assertTrue(any("Untracked artifact missing from manifest" in e for e in result["errors"]))

    def test_independent_source_id_without_evidence_is_not_corroboration(self):
        sources = [json.loads(x) for x in (self.root / "sources.jsonl").read_text().splitlines()]
        second = dict(sources[0])
        second.update({"source_id": "S-002", "title": "Independent source", "locator": "https://independent.invalid/spec",
                       "independence_group": "independent-publisher", "artifact_path": None,
                       "artifact_sha256": None, "retention_reason": "Reference only"})
        sources.append(second); dump_jsonl(self.root / "sources.jsonl", sources)
        claims = [json.loads(x) for x in (self.root / "claims.jsonl").read_text().splitlines()]
        claims[0]["verification"]["independent_source_ids"] = ["S-002"]
        claims[0]["verification"].pop("single_source_rationale", None)
        claims[0]["criticality"] = "high"
        claims[0]["numeric_claim"] = True
        review_doc = json.loads((self.root / "reviews" / "C-001.json").read_text())
        review_doc["independent_source_ids"] = ["S-002"]
        dump_json(self.root / "reviews" / "C-001.json", review_doc)
        dump_jsonl(self.root / "claims.jsonl", claims); refresh_manifest(self.root)
        result = validate_archive(self.root)
        self.assertEqual(result["final_gate"], "BLOCKED")
        self.assertTrue(any("no linked corroborating Evidence" in e for e in result["errors"]))

    def test_same_origin_duplicate_does_not_count_as_independent(self):
        sources = [json.loads(x) for x in (self.root / "sources.jsonl").read_text().splitlines()]
        second = dict(sources[0])
        second.update({"source_id": "S-002", "title": "Mirror copy", "locator": "https://mirror.invalid/copied-spec",
                       "independence_group": "manufacturer-docs", "artifact_path": None,
                       "artifact_sha256": None, "retention_reason": "Reference only; same origin"})
        sources.append(second); dump_jsonl(self.root / "sources.jsonl", sources)
        evidence = [json.loads(x) for x in (self.root / "evidence.jsonl").read_text().splitlines()]
        corroborating = dict(evidence[0])
        corroborating.update({"evidence_id": "E-002", "source_id": "S-002",
                              "locator": "https://mirror.invalid/copied-spec#voltage"})
        evidence.append(corroborating); dump_jsonl(self.root / "evidence.jsonl", evidence)
        claims = [json.loads(x) for x in (self.root / "claims.jsonl").read_text().splitlines()]
        claims[0]["verification"]["independent_source_ids"] = ["S-002"]
        claims[0]["verification"]["independent_evidence_ids"] = ["E-002"]
        claims[0]["verification"].pop("single_source_rationale", None)
        review_doc = json.loads((self.root / "reviews" / "C-001.json").read_text())
        review_doc["independent_source_ids"] = ["S-002"]
        review_doc["independent_evidence_ids"] = ["E-002"]
        dump_json(self.root / "reviews" / "C-001.json", review_doc)
        claims[0]["criticality"] = "high"
        claims[0]["numeric_claim"] = True
        dump_jsonl(self.root / "claims.jsonl", claims); refresh_manifest(self.root)
        result = validate_archive(self.root)
        self.assertEqual(result["final_gate"], "BLOCKED")
        self.assertTrue(any("needs independent source with Evidence or justified single_source_rationale" in e for e in result["errors"]))

    def test_critical_open_unknown_makes_result_partial(self):
        rows = [json.loads(x) for x in (self.root / "unknowns.jsonl").read_text().splitlines()]
        rows[0]["priority"] = "critical"
        dump_jsonl(self.root / "unknowns.jsonl", rows); refresh_manifest(self.root)
        result = validate_archive(self.root)
        self.assertEqual(result["final_gate"], "PARTIAL")
        self.assertTrue(any("Critical unknown" in x for x in result["partial_reasons"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
