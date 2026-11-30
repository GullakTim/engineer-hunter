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

    def test_live_sources_match_saved_artifacts(self):
        sources = [json.loads(line) for line in (ARCHIVE / "sources.jsonl").read_text(encoding="utf-8").splitlines() if line]
        self.assertEqual(len(sources), 4)
        for source in sources:
            artifact = ARCHIVE / source["artifact_path"]
            self.assertEqual(hashlib.sha256(artifact.read_bytes()).hexdigest(), source["artifact_sha256"], source["source_id"])
            self.assertEqual(source["retrieval_status"], "ok")

    def test_live_zip_is_pinned(self):
        import hashlib
        expected = "4f07b91aef1e3544be7f6d42a6e826db4a7229f3b11da273868dfa7806b9b41c"
        actual = hashlib.sha256((ROOT / "pilots" / "EH-LIVE-001.zip").read_bytes()).hexdigest()
        self.assertEqual(actual, expected)

    def test_no_simulated_independent_review(self):
        self.assertFalse((ARCHIVE / "reviews").exists())
        claims = [json.loads(line) for line in (ARCHIVE / "claims.jsonl").read_text(encoding="utf-8").splitlines() if line]
        self.assertFalse(any(claim["status"] == "VERIFIED" for claim in claims))
        report = (ARCHIVE / "report.md").read_text(encoding="utf-8")
        self.assertIn("Нет независимого fresh-context review", report)


if __name__ == "__main__":
    unittest.main()
