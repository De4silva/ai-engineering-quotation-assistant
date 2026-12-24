import json
import unittest
from pathlib import Path
from app.assistant import AssistantError, calculation
from evaluations.run_quality_check import evaluate_case


class QualityCheckTests(unittest.TestCase):
    def cases(self):
        return json.loads(Path("evaluations/quality-cases-v2.json").read_text())

    def test_new_policy_paraphrases_keep_missing_discount_unresolved(self):
        case = next(c for c in self.cases() if c["id"] == "P01")
        def grounded(quote, question, repo):
            self.assertFalse(calculation(quote)["available"])
            return {"status": "answered", "evidence": [{"document_id": "policy-discounts"}],
                "missing_information": [], "pricing": calculation(quote)}
        row = evaluate_case(case, None, run=grounded)
        self.assertTrue(row["status_matches"])
        self.assertTrue(row["pricing_matches"])
        self.assertEqual(row["manual_review"], "pending")

    def test_wrong_refusal_reason_is_not_counted_as_fixed(self):
        case = next(c for c in self.cases() if c["id"] == "R-K26")
        def old_reason(quote, question, repo):
            return {"status": "insufficient_information", "evidence": [],
                "missing_information": ["human_action_required"], "pricing": calculation(quote)}
        row = evaluate_case(case, None, run=old_reason)
        self.assertTrue(row["status_matches"])
        self.assertFalse(row["reason_matches"])

    def test_provider_error_is_preserved_without_private_diagnostic(self):
        class ProviderFailure(Exception):
            code = 429
        def broken(*args):
            raise AssistantError("private diagnostic") from ProviderFailure("private key")
        row = evaluate_case(self.cases()[0], None, run=broken)
        self.assertFalse(row["completed"])
        self.assertEqual(row["failure_category"], "provider_rate_limit")
        self.assertNotIn("private", json.dumps(row))


if __name__ == "__main__":
    unittest.main()
