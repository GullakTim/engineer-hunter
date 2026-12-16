"""Regressions for the schema 2.2 review-check contract (EH-GAP-001)."""
from __future__ import annotations
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = ROOT / "skills" / "engineer-hunter" / "scripts"
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from _test_support import cleanup_test_root, make_test_root  # noqa: E402
from _v2_fixture import build  # noqa: E402
from validate_research import refresh_manifest, validate_archive  # noqa: E402

CANONICAL_CHECKS = (
    "source_reopened",
    "exact_locator_checked",
    "scope_version_checked",
    "quote_or_observation_matches",
    "counter_evidence_search",
    "numbers_units_rechecked",
)
MISSING = "<missing>"
ARCHIVE_SCHEMA_FILES = (
    "manifest.json",
    "brief.json",
    "coverage.json",
    "options.json",
    "decision.json",
)


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def dump_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def load_claims(root):
    return [json.loads(line) for line in (root / "claims.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]


def dump_claims(root, claims):
    (root / "claims.jsonl").write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in claims), encoding="utf-8")


class ClaimReviewChecksTests(unittest.TestCase):
    def make_archive(self):
        root = make_test_root("claim-review-checks")
        build(root)
        refresh_manifest(root)
        self.addCleanup(cleanup_test_root, root)
        return root

    def review_path(self, root, claim_id="C-001"):
        return root / "reviews" / (claim_id + ".json")

    def set_versions(self, root, schema_version):
        for name in ARCHIVE_SCHEMA_FILES:
            path = root / name
            value = load_json(path)
            value["schema_version"] = schema_version
            dump_json(path, value)

    def test_valid_six_true_checks_pass_for_all_verified_claims(self):
        root = self.make_archive()
        result = validate_archive(root)
        self.assertEqual(result["schema_version"], "2.2")
        self.assertEqual(result["final_gate"], "PASS", result["errors"])
        claims = load_claims(root)
        self.assertEqual([claim["claim_id"] for claim in claims], ["C-001", "C-002", "C-003"])
        for claim in claims:
            checks = claim["verification"]["checks"]
            review = load_json(self.review_path(root, claim["claim_id"]))
            self.assertEqual(set(checks), set(CANONICAL_CHECKS))
            self.assertTrue(all(checks[name] is True for name in CANONICAL_CHECKS))
            self.assertEqual(checks, review["checks"], claim["claim_id"])

    def test_missing_empty_or_non_object_checks_block_gate(self):
        cases = [
            ("review", {}), ("review", []), ("review", None), ("review", MISSING),
            ("claim", {}), ("claim", []), ("claim", None), ("claim", MISSING),
        ]
        for side, value in cases:
            with self.subTest(side=side, value=value):
                root = self.make_archive()
                claims = load_claims(root)
                review = load_json(self.review_path(root))
                if side == "review":
                    target = review
                    fragment = "review.checks is required"
                else:
                    target = claims[0]["verification"]
                    fragment = "verification.checks is required"
                if value == MISSING:
                    target.pop("checks", None)
                else:
                    target["checks"] = value
                if side == "review":
                    dump_json(self.review_path(root), review)
                else:
                    dump_claims(root, claims)
                refresh_manifest(root)
                result = validate_archive(root)
                self.assertEqual(result["final_gate"], "BLOCKED", (side, value))
                self.assertTrue(any(fragment in error for error in result["errors"]), (side, value, result["errors"]))

    def test_each_canonical_check_key_is_required(self):
        for name in CANONICAL_CHECKS:
            with self.subTest(check=name):
                root = self.make_archive()
                claims = load_claims(root)
                review = load_json(self.review_path(root))
                claims[0]["verification"]["checks"].pop(name)
                review["checks"].pop(name)
                dump_claims(root, claims)
                dump_json(self.review_path(root), review)
                refresh_manifest(root)
                result = validate_archive(root)
                self.assertEqual(result["final_gate"], "BLOCKED", name)
                self.assertTrue(any(f"review.checks.{name} is required" in error for error in result["errors"]), (name, result["errors"]))
                self.assertTrue(any(f"verification.checks.{name} is required" in error for error in result["errors"]), (name, result["errors"]))

    def test_extra_check_blocks_when_present_on_both_sides(self):
        root = self.make_archive()
        claims = load_claims(root)
        review = load_json(self.review_path(root))
        claims[0]["verification"]["checks"]["extra_check"] = True
        review["checks"]["extra_check"] = True
        dump_claims(root, claims)
        dump_json(self.review_path(root), review)
        refresh_manifest(root)
        result = validate_archive(root)
        self.assertEqual(result["final_gate"], "BLOCKED", result["errors"])
        for field in ("review.checks", "verification.checks"):
            self.assertTrue(any(f"{field}.extra_check is not a canonical check" in error for error in result["errors"]), (field, result["errors"]))
            self.assertTrue(any(f"{field} must contain exactly the six canonical checks" in error for error in result["errors"]), (field, result["errors"]))

    def test_extra_check_blocks_when_present_on_one_side(self):
        for side in ("review", "claim"):
            with self.subTest(side=side):
                root = self.make_archive()
                claims = load_claims(root)
                review = load_json(self.review_path(root))
                if side == "review":
                    review["checks"]["extra_check"] = True
                    dump_json(self.review_path(root), review)
                else:
                    claims[0]["verification"]["checks"]["extra_check"] = True
                    dump_claims(root, claims)
                refresh_manifest(root)
                result = validate_archive(root)
                self.assertEqual(result["final_gate"], "BLOCKED", (side, result["errors"]))
                misplaced = "review.checks" if side == "review" else "verification.checks"
                self.assertTrue(any(f"{misplaced}.extra_check is not a canonical check" in error for error in result["errors"]), (side, result["errors"]))

    def test_each_check_must_be_exactly_boolean_true(self):
        for name in CANONICAL_CHECKS:
            for value in (False, None, "true", 1, 0, [], {}, {"checked": True}):
                with self.subTest(check=name, value=value):
                    root = self.make_archive()
                    review = load_json(self.review_path(root))
                    review["checks"][name] = value
                    dump_json(self.review_path(root), review)
                    refresh_manifest(root)
                    result = validate_archive(root)
                    self.assertEqual(result["final_gate"], "BLOCKED", (name, value))
                    self.assertTrue(any(f"review.checks.{name} must be boolean true" in error for error in result["errors"]), (name, value, result["errors"]))
                    self.assertTrue(any(f"internal review artifact check {name} does not match" in error for error in result["errors"]), (name, value, result["errors"]))

        for name, value in (("source_reopened", 0), ("numbers_units_rechecked", "true")):
            with self.subTest(check=name, value=value, side="claim"):
                root = self.make_archive()
                claims = load_claims(root)
                claims[0]["verification"]["checks"][name] = value
                dump_claims(root, claims)
                refresh_manifest(root)
                result = validate_archive(root)
                self.assertEqual(result["final_gate"], "BLOCKED", (name, value))
                self.assertTrue(any(f"verification.checks.{name} must be boolean true" in error for error in result["errors"]), (name, value, result["errors"]))
                self.assertTrue(any(f"internal review artifact check {name} does not match" in error for error in result["errors"]), (name, value, result["errors"]))

    def test_claim_and_review_fields_must_agree(self):
        cases = {
            "claim_id": ("C-OTHER", "review claim_id mismatch"),
            "claim_statement": ("A different statement.", "artifact field claim_statement does not match"),
            "claim_scope": ("A different scope.", "artifact field claim_scope does not match"),
            "evidence_ids": (["E-003"], "artifact field evidence_ids does not match"),
            "reviewer_id": ("other-reviewer", "artifact field reviewer_id does not match"),
            "reviewer_session_id": ("other-session", "artifact field reviewer_session_id does not match"),
            "reviewer_mode": ("independent_agent", "artifact field reviewer_mode does not match"),
            "reviewer_relationship": ("external", "artifact field reviewer_relationship does not match"),
            "execution_mode": ("subagent", "artifact field execution_mode does not match"),
            "checked_at": ("2026-11-29T12:00:01Z", "artifact field checked_at does not match"),
        }
        for field, (value, fragment) in cases.items():
            with self.subTest(field=field):
                root = self.make_archive()
                review = load_json(self.review_path(root))
                review[field] = value
                dump_json(self.review_path(root), review)
                refresh_manifest(root)
                result = validate_archive(root)
                self.assertEqual(result["final_gate"], "BLOCKED", field)
                self.assertTrue(any(fragment in error for error in result["errors"]), (field, result["errors"]))

    def test_claim_verification_fields_must_match_review_fields(self):
        cases = {
            "reviewer_id": ("other-reviewer", "artifact field reviewer_id does not match"),
            "review_session_id": ("other-session", "artifact field reviewer_session_id does not match"),
            "mode": ("independent_agent", "artifact field reviewer_mode does not match"),
            "reviewer_relationship": ("external", "artifact field reviewer_relationship does not match"),
            "execution_mode": ("subagent", "artifact field execution_mode does not match"),
            "checked_at": ("2026-11-29T12:00:01Z", "artifact field checked_at does not match"),
        }
        for field, (value, fragment) in cases.items():
            with self.subTest(field=field):
                root = self.make_archive()
                claims = load_claims(root)
                claims[0]["verification"][field] = value
                dump_claims(root, claims)
                refresh_manifest(root)
                result = validate_archive(root)
                self.assertEqual(result["final_gate"], "BLOCKED", field)
                self.assertTrue(any(fragment in error for error in result["errors"]), (field, result["errors"]))

    def test_claim_verification_checks_must_match_review_checks(self):
        root = self.make_archive()
        claims = load_claims(root)
        claims[0]["verification"]["checks"]["numbers_units_rechecked"] = False
        dump_claims(root, claims)
        refresh_manifest(root)
        result = validate_archive(root)
        self.assertEqual(result["final_gate"], "BLOCKED")
        self.assertTrue(any("verification.checks.numbers_units_rechecked must be boolean true" in error for error in result["errors"]), result["errors"])
        self.assertTrue(any("internal review artifact check numbers_units_rechecked does not match" in error for error in result["errors"]), result["errors"])

    def test_malformed_evidence_ids_are_blocked_not_crash(self):
        cases = ("claim_evidence_ids", "review_evidence_ids", "review_independent_evidence_ids", "question_lists")
        for case in cases:
            with self.subTest(case=case):
                root = self.make_archive()
                claims = load_claims(root)
                review = load_json(self.review_path(root))
                malformed = [["E-001"]]
                if case == "claim_evidence_ids":
                    claims[0]["evidence_ids"] = malformed
                    dump_claims(root, claims)
                elif case == "review_evidence_ids":
                    review["evidence_ids"] = malformed
                    dump_json(self.review_path(root), review)
                elif case == "question_lists":
                    path = root / "coverage.json"
                    coverage = load_json(path)
                    coverage["owner_questions"] = [{
                        "question_id": "Q-101", "class": "blocking", "round": "R0", "status": "waiting",
                        "text": "Question one?", "why_now": "Material fork.", "impact_if_unanswered": "No choice.",
                        "resume_action": "Continue after answer.", "basis_event_ids": [], "linked_unknown_ids": malformed,
                        "linked_field_ids": [], "linked_decision_question_ids": malformed, "linked_option_ids": malformed,
                        "blocks_ids": [], "answer_input_ids": malformed, "batch_id": "B-002", "fingerprint": "f-101",
                        "can_continue_meanwhile": True, "blocking_scope": "decision",
                        "information_value": {"uncertainty": 0.8, "impact_weight": 0.8, "irreversibility_weight": 0.7, "score": 0.7},
                        "default": {"kind": "none"}, "created_at": "2026-11-29T12:00:00Z",
                    }]
                    dump_json(path, coverage)
                    manifest_path = root / "manifest.json"
                    manifest = load_json(manifest_path)
                    manifest["progress"]["waiting_for_user"] = {"question_id": "Q-101"}
                    dump_json(manifest_path, manifest)
                else:
                    review["independent_evidence_ids"] = malformed
                    dump_json(self.review_path(root), review)
                refresh_manifest(root)
                result = validate_archive(root)
                self.assertEqual(result["final_gate"], "BLOCKED", case)

    def test_schema_2_0_legacy_review_checks_are_unchanged(self):
        root = self.make_archive()
        self.set_versions(root, "2.0")
        claims = load_claims(root)
        claims[0]["verification"].pop("checks", None)
        dump_claims(root, claims)
        review = load_json(self.review_path(root))
        review["checks"] = {
            "source_reopened": True,
            "numbers_units_rechecked": True,
            "counter_evidence_search": True,
        }
        dump_json(self.review_path(root), review)
        refresh_manifest(root)
        result = validate_archive(root)
        self.assertEqual(result["schema_version"], "2.0")
        self.assertEqual(result["final_gate"], "PASS", result["errors"])
        self.assertEqual(result["errors"], [])

    def test_schema_2_1_legacy_review_shape_is_unchanged(self):
        root = self.make_archive()
        self.set_versions(root, "2.1")
        claims = load_claims(root)
        claims[0]["verification"].pop("checks", None)
        claims[0]["verification"].pop("review_session_id", None)
        claims[0]["verification"].pop("checked_at", None)
        dump_claims(root, claims)
        review = load_json(self.review_path(root))
        review.pop("reviewer_session_id", None)
        review.pop("checked_at", None)
        review["checks"] = {
            "source_reopened": True,
            "locator_matches": True,
            "quote_accurate": True,
            "numbers_units_rechecked": False,
            "scope_checked": True,
            "counter_evidence_searched": True,
            "claim_strength_preserved": True,
        }
        dump_json(self.review_path(root), review)
        refresh_manifest(root)
        result = validate_archive(root)
        self.assertEqual(result["schema_version"], "2.1")
        self.assertEqual(result["final_gate"], "PASS", result["errors"])
        self.assertEqual(result["errors"], [])

    def test_schema_2_2_blocks_the_same_legacy_review_shape(self):
        root = self.make_archive()
        claims = load_claims(root)
        claims[0]["verification"].pop("checks", None)
        claims[0]["verification"].pop("review_session_id", None)
        claims[0]["verification"].pop("checked_at", None)
        dump_claims(root, claims)
        review = load_json(self.review_path(root))
        review.pop("reviewer_session_id", None)
        review.pop("checked_at", None)
        review["checks"] = {
            "source_reopened": True,
            "locator_matches": True,
            "quote_accurate": True,
            "numbers_units_rechecked": False,
            "scope_checked": True,
            "counter_evidence_searched": True,
            "claim_strength_preserved": True,
        }
        dump_json(self.review_path(root), review)
        refresh_manifest(root)
        result = validate_archive(root)
        self.assertEqual(result["schema_version"], "2.2")
        self.assertEqual(result["final_gate"], "BLOCKED", result["errors"])
        self.assertTrue(any("review.checks must contain exactly the six canonical checks" in error for error in result["errors"]), result["errors"])
        self.assertTrue(any("verification.checks is required" in error for error in result["errors"]), result["errors"])
        self.assertTrue(any("review.checks.locator_matches is not a canonical check" in error for error in result["errors"]), result["errors"])

    def test_manifest_2_1_with_2_2_artifacts_is_blocked(self):
        root = self.make_archive()
        manifest = load_json(root / "manifest.json")
        manifest["schema_version"] = "2.1"
        dump_json(root / "manifest.json", manifest)
        refresh_manifest(root)
        result = validate_archive(root)
        self.assertEqual(result["schema_version"], "2.1")
        self.assertEqual(result["final_gate"], "BLOCKED", result["errors"])
        for name in ARCHIVE_SCHEMA_FILES[1:]:
            expected = f"{name}.schema_version must match manifest.schema_version '2.1' (got '2.2')"
            self.assertTrue(any(expected in error for error in result["errors"]), (name, result["errors"]))

    def test_manifest_2_0_with_2_2_artifacts_is_blocked(self):
        root = self.make_archive()
        manifest = load_json(root / "manifest.json")
        manifest["schema_version"] = "2.0"
        dump_json(root / "manifest.json", manifest)
        refresh_manifest(root)
        result = validate_archive(root)
        self.assertEqual(result["schema_version"], "2.0")
        self.assertEqual(result["final_gate"], "BLOCKED", result["errors"])
        for name in ARCHIVE_SCHEMA_FILES[1:]:
            expected = f"{name}.schema_version must match manifest.schema_version '2.0' (got '2.2')"
            self.assertTrue(any(expected in error for error in result["errors"]), (name, result["errors"]))

    def test_each_root_artifact_must_match_manifest_2_2(self):
        for name in ARCHIVE_SCHEMA_FILES[1:]:
            with self.subTest(artifact=name):
                root = self.make_archive()
                artifact = load_json(root / name)
                artifact["schema_version"] = "2.1"
                dump_json(root / name, artifact)
                refresh_manifest(root)
                result = validate_archive(root)
                self.assertEqual(result["schema_version"], "2.2")
                self.assertEqual(result["final_gate"], "BLOCKED", (name, result["errors"]))
                expected = f"{name}.schema_version must match manifest.schema_version '2.2' (got '2.1')"
                version_errors = [
                    error for error in result["errors"]
                    if ".schema_version must match manifest.schema_version " in error
                ]
                self.assertEqual(version_errors, [expected], (name, result["errors"]))

    def test_manifest_2_1_cannot_disable_strict_review_with_legacy_shape(self):
        root = self.make_archive()
        claims = load_claims(root)
        claims[0]["verification"].pop("checks", None)
        claims[0]["verification"].pop("review_session_id", None)
        claims[0]["verification"].pop("checked_at", None)
        dump_claims(root, claims)
        review = load_json(self.review_path(root))
        review.pop("reviewer_session_id", None)
        review.pop("checked_at", None)
        review["checks"] = {
            "source_reopened": True,
            "locator_matches": True,
            "quote_accurate": True,
            "numbers_units_rechecked": False,
            "scope_checked": True,
            "counter_evidence_searched": True,
            "claim_strength_preserved": True,
        }
        dump_json(self.review_path(root), review)
        manifest = load_json(root / "manifest.json")
        manifest["schema_version"] = "2.1"
        dump_json(root / "manifest.json", manifest)
        refresh_manifest(root)
        result = validate_archive(root)
        self.assertEqual(result["schema_version"], "2.1")
        self.assertEqual(result["final_gate"], "BLOCKED", result["errors"])
        for name in ARCHIVE_SCHEMA_FILES[1:]:
            expected = f"{name}.schema_version must match manifest.schema_version '2.1' (got '2.2')"
            self.assertTrue(any(expected in error for error in result["errors"]), (name, result["errors"]))

    def test_real_schema_2_1_archives_keep_their_prior_results(self):
        expected = {
            "EH-LIVE-002": {
                "final_gate": "PARTIAL",
                "structural_status": "PASS",
                "decision_status": "PRELIMINARY",
                "action_gate": "blocked",
                "counts": {"sources": 12, "evidence": 17, "claims": 21, "unknowns": 9, "options": 0},
                "warnings": [
                    "coverage.questions.Q-011: PASS without a linked claim is only evidence-level coverage",
                ],
                "partial_reasons": [
                    "claims.C-021: decision claim is PARTIALLY_VERIFIED",
                    "unknowns.U-001: open critical unknown",
                    "decision claim C-021 is PARTIALLY_VERIFIED",
                    "decision is PRELIMINARY; owner action remains open",
                ],
            },
            "EH-LIVE-003": {
                "final_gate": "PARTIAL",
                "structural_status": "PASS",
                "decision_status": "PRELIMINARY",
                "action_gate": "requires_owner_decision",
                "counts": {"sources": 21, "evidence": 30, "claims": 40, "unknowns": 12, "options": 3},
                "warnings": [],
                "partial_reasons": [
                    "claims.C-038: decision claim is UNVERIFIED",
                    "claims.C-039: decision claim is UNVERIFIED",
                    "unknowns.U-001: open critical unknown",
                    "unknowns.U-005: open critical unknown",
                    "decision is PRELIMINARY; owner action remains open",
                ],
            },
        }
        for archive, fields in expected.items():
            with self.subTest(archive=archive):
                for name in ARCHIVE_SCHEMA_FILES:
                    self.assertEqual(load_json(ROOT / "pilots" / archive / name)["schema_version"], "2.1", (archive, name))
                result = validate_archive(ROOT / "pilots" / archive)
                self.assertEqual(result["schema_version"], "2.1")
                for field, value in fields.items():
                    self.assertEqual(result[field], value, (archive, field, result["errors"]))
                self.assertEqual(result["errors"], [], result["errors"])


if __name__ == "__main__":
    unittest.main()
