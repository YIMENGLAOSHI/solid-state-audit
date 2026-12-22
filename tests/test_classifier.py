# -*- coding: utf-8 -*-
"""solid_state_classifier 判定器单元测试（零依赖，python -m unittest）"""
import json
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(os.path.dirname(HERE), "tools")
sys.path.insert(0, TOOLS)

from solid_state_classifier import classify  # noqa: E402


class TestClassifier(unittest.TestCase):
    def test_all_solid_pass(self):
        r = classify(3.2, 0.28, claim_category="全固态", evidence_level="E2", independent_evidence_count=3)
        self.assertEqual(r["category"], "全固态")
        self.assertTrue(r["all_solid_qualified"])
        self.assertEqual(r["claim_grade"], "A")
        self.assertEqual(r["violations"], [])

    def test_all_solid_loss_fail(self):
        r = classify(3.2, 0.8, claim_category="全固态")
        self.assertEqual(r["category_code"], "BELOW_SOLID")
        self.assertFalse(r["all_solid_qualified"])
        self.assertTrue(any("不达全固态判据" in v for v in r["violations"]))

    def test_hybrid(self):
        r = classify(10.0, 0.2)
        self.assertEqual(r["category"], "混合固液")

    def test_liquid_is_assumption(self):
        r = classify(25.0, 0.2)
        self.assertEqual(r["category"], "液态")
        self.assertTrue(any("假设" in n for n in r["notes"]))

    def test_missing_metrics_is_e0(self):
        r = classify(None, None, claim_category="全固态")
        self.assertEqual(r["category"], "无法判定（E0）")
        self.assertEqual(r["claim_grade"], "E0")

    def test_partial_missing_is_e0(self):
        r = classify(3.0, None)
        self.assertEqual(r["claim_grade"], "E0")

    def test_forbidden_term(self):
        r = classify(8.0, 0.2, claim_category="半固态")
        self.assertTrue(any("禁用称谓" in v for v in r["violations"]))

    def test_claim_mismatch(self):
        r = classify(10.0, 0.2, claim_category="全固态")
        self.assertTrue(any("不符" in v for v in r["violations"]))

    def test_grade_b_without_indep(self):
        r = classify(3.2, 0.28, evidence_level="E2", independent_evidence_count=1)
        self.assertEqual(r["claim_grade"], "B")

    def test_boundary_values(self):
        self.assertEqual(classify(4.99, 0.5)["category"], "全固态")
        self.assertEqual(classify(5.0, 0.5)["category"], "混合固液")
        self.assertEqual(classify(20.0, 0.5)["category"], "混合固液")

    def test_cli_json(self):
        out = subprocess.run(
            [sys.executable, os.path.join(TOOLS, "solid_state_classifier.py"),
             "--electrolyte", "3.2", "--loss", "0.28", "--claim", "全固态",
             "--evidence", "E2", "--indep", "3"],
            capture_output=True, text=True, check=True)
        data = json.loads(out.stdout)
        self.assertEqual(data[0]["claim_grade"], "A")

    def test_cli_batch_claims_file(self):
        csv_path = os.path.join(os.path.dirname(HERE), "ledger", "claims.csv")
        out = subprocess.run(
            [sys.executable, os.path.join(TOOLS, "solid_state_classifier.py"),
             "--claims-file", csv_path],
            capture_output=True, text=True, check=True)
        data = json.loads(out.stdout)
        self.assertGreaterEqual(len(data), 10)
        e0 = [d for d in data if d["claim_grade"] == "E0"]
        self.assertGreaterEqual(len(e0), 6, "六厂商缺国标指标 -> 大量 E0 是预期结论")


if __name__ == "__main__":
    unittest.main()
