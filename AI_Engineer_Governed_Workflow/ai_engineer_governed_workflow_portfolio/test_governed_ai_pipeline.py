"""Author: Helia Niroomand Rad (helia.n.rad@gmail.com)"""

import unittest
from governed_ai_pipeline import run_governed_workflow


class TestGovernedAIPipeline(unittest.TestCase):
    def test_compliant_high_risk_workflow_succeeds(self):
        payload = {
            "workflow_id": "wf-01",
            "ai": {"risk_tier": "high_risk", "human_oversight": True},
            "data": {"classification": "Internal", "contains_pii": False},
            "compliance": {},
            "prompt": "Check data retention policy.",
        }
        result = run_governed_workflow(payload)
        self.assertEqual(result["status"], "APPROVED_AND_EXECUTED")
        self.assertTrue(result["requires_human_review"])

    def test_missing_oversight_blocks_high_risk_workflow(self):
        payload = {
            "workflow_id": "wf-02",
            "ai": {"risk_tier": "high_risk", "human_oversight": False},
            "data": {"classification": "Internal", "contains_pii": False},
            "compliance": {},
            "prompt": "Run automated scoring.",
        }
        result = run_governed_workflow(payload)
        self.assertEqual(result["status"], "BLOCKED_BY_GOVERNANCE")


if __name__ == "__main__":
    unittest.main()
