"""Checks the post-fix live P2 run as a separate evidence class."""
from __future__ import annotations

import hashlib
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = ROOT / "skills" / "engineer-hunter" / "scripts"
sys.path.insert(0, str(SCRIPTS))

from validate_research import validate  # noqa: E402

ARCHIVE = ROOT / "pilots" / "EH-LIVE-001"


class LivePilotTests(unittest.TestCase):
    def test_live_run_is_structurally_valid_but_not_verified(self):
        result = validate(ARCHIVE)
        self.assertEqual(result["structural_status"], "PASS")
        self.assertEqual(result["final_gate"], "PARTIAL")
        self.assertEqual(result["errors"], [])
        self.assertEqual(result["decision_status"], "PRELIMINARY")
        self.assertEqual(result["action_gate"], "requires_owner_decision")

    def test_live_decision_is_preliminary_and_canonical(self):
        decision = json.loads((ARCHIVE / "decision.json").read_text(encoding="utf-8"))
        self.assertIsNone(decision["chosen_option_id"])
        self.assertEqual(decision["leading_option_id"], "O-001")
        self.assertEqual(decision["outcome"], "undecided")
        self.assertEqual(decision["no_action_reason"], "preliminary")
        self.assertEqual(decision["action"], {
            "type": "buy",
            "option_id": "O-001",
            "currency": "UAH",
            "upfront_action_cost": 8499,
            "description": decision["action"]["description"],
        })

    def test_live_timestamps_are_honest(self):
        from datetime import datetime
        manifest = json.loads((ARCHIVE / "manifest.json").read_text(encoding="utf-8"))
        parse = lambda value: datetime.fromisoformat(value.replace("Z", "+00:00"))
        created = parse(manifest["created_at"])
        updated = parse(manifest["updated_at"])
        progress = parse(manifest["progress"]["updated_at"])
        self.assertGreaterEqual(updated, created)
        self.assertGreaterEqual(progress, created)
        self.assertLessEqual(progress, updated)
        for source in (json.loads(line) for line in (ARCHIVE / "sources.jsonl").read_text(encoding="utf-8").splitlines() if line):
            captured = parse(source["captured_at"])
            self.assertGreaterEqual(captured, created, source["source_id"])
            self.assertLessEqual(captured, updated, source["source_id"])
            self.assertEqual(source["captured_at_precision"], "approximate")
        for stage in manifest["pipeline"]:
            self.assertEqual(stage["time_precision"], "unknown", stage["stage"])
            self.assertIsNone(stage["started_at"], stage["stage"])
            self.assertIsNone(stage["finished_at"], stage["stage"])

    def test_live_sources_match_saved_artifacts(self):
        sources = [json.loads(line) for line in (ARCHIVE / "sources.jsonl").read_text(encoding="utf-8").splitlines() if line]
        self.assertEqual(len(sources), 4)
        for source in sources:
            artifact = ARCHIVE / source["artifact_path"]
            self.assertEqual(hashlib.sha256(artifact.read_bytes()).hexdigest(), source["artifact_sha256"], source["source_id"])
            self.assertEqual(source["retrieval_status"], "ok")
            self.assertFalse(source["locator"].startswith("https://https://"), source["source_id"])

    def test_live_zip_is_pinned(self):
        import hashlib
        expected = "a9dde040ccb70ffbe3df02042a907b872cfbcda8751c627c06c2436998451744"
        actual = hashlib.sha256((ROOT / "pilots" / "EH-LIVE-001.zip").read_bytes()).hexdigest()
        self.assertEqual(actual, expected)

    def test_review_artifacts_are_real_and_respected(self):
        reviews = ARCHIVE / "reviews"
        self.assertTrue((reviews / "README.md").is_file())
        manifest = json.loads((ARCHIVE / "manifest.json").read_text(encoding="utf-8"))
        claims = {row["claim_id"]: row for row in (json.loads(line) for line in (ARCHIVE / "claims.jsonl").read_text(encoding="utf-8").splitlines() if line)}
        expected = {"C-010": "reject", "C-011": "confirm", "C-012": "confirm", "C-013": "confirm", "C-020": "confirm", "C-021": "confirm"}
        for claim_id, decision in expected.items():
            artifact = json.loads((reviews / f"{claim_id}.json").read_text(encoding="utf-8"))
            self.assertEqual(artifact["claim_id"], claim_id)
            self.assertEqual(artifact["decision"], decision)
            self.assertNotEqual(artifact["reviewer_id"], manifest["researcher_id"])
            self.assertEqual(artifact["reviewer_mode"], "internal_reviewer")
            self.assertEqual(artifact["execution_mode"], "fresh_context")
            self.assertEqual(artifact["reviewer_model"], "deepai/qwen-3.8-flash")
            self.assertGreaterEqual(len(artifact["checks"]), 8)
            self.assertTrue(artifact["source_checks"])
            if decision == "confirm":
                self.assertEqual(claims[claim_id]["status"], "VERIFIED")
                self.assertEqual(claims[claim_id]["verification"]["review_artifact_path"], f"reviews/{claim_id}.json")
            else:
                self.assertEqual(claims[claim_id]["status"], "PARTIALLY_VERIFIED")
        report = (ARCHIVE / "report.md").read_text(encoding="utf-8")
        self.assertNotIn("Нет независимого fresh-context review", report)
        self.assertIn("OutOfStock", report)

    def test_live_stock_failure_is_not_hidden(self):
        report = (ARCHIVE / "report.md").read_text(encoding="utf-8")
        decision = json.loads((ARCHIVE / "decision.json").read_text(encoding="utf-8"))
        self.assertIn("OutOfStock", report)
        self.assertIn("не покупка сегодня", report)
        self.assertIn("OutOfStock", decision["summary"])
        self.assertIn("not met", decision["conditions"][1]["text"])
        self.assertEqual(decision["leading_option_id"], "O-001")
        self.assertEqual(decision["action_gate"], "requires_owner_decision")


if __name__ == "__main__":
    unittest.main()
