import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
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

    def run_script(self, failure):
        from evaluations.run_quality_check import main
        with TemporaryDirectory() as folder:
            dataset, output = Path(folder)/"cases.json", Path(folder)/"result.json"
            dataset.write_text(json.dumps([self.cases()[0]]))
            failed = {"id":"C1", "completed":False, "status_matches":False,
                "expected_sources_cited":False, "reason_matches":False,
                "pricing_matches":False, "failure_category":failure}
            complete = {"id":"C1", "completed":True, "status_matches":True,
                "expected_sources_cited":True, "reason_matches":True, "pricing_matches":True,
                "result":{"status":"answered","missing_information":[],
                          "evidence":[{"document_id":"policy-discounts"}]}}
            with patch("sys.argv", ["quality", "--dataset", str(dataset), "--output", str(output),
                "--repeats", "2", "--pause", "0", "--continue-provider-errors"]), \
                patch("evaluations.run_quality_check.git", side_effect=lambda *a: "" if a[0]=="status" else "synthetic"), \
                patch("evaluations.run_quality_check.PostgresRepository.from_environment", return_value=object()), \
                patch("evaluations.run_quality_check.corpus_guard", return_value="synthetic-manifest"), \
                patch("evaluations.run_quality_check.evaluate_case", side_effect=[failed,complete]):
                main()
            return json.loads(output.read_text())

    def test_continuation_records_provider_failure_without_claiming_repeat_consistency(self):
        report = self.run_script("provider_availability")
        self.assertTrue(report["finished"])
        self.assertEqual(report["summary"]["planned"], 2)
        self.assertEqual(report["summary"]["completed"], 1)
        self.assertEqual(report["summary"]["provider_failures"], 1)
        self.assertEqual(report["summary"]["repeated_cases_assessed"], 0)
        self.assertEqual([c["repeat"] for c in report["cases"]], [1,2])

    def test_quota_failure_stops_even_when_continuation_requested(self):
        report = self.run_script("provider_rate_limit")
        self.assertFalse(report["finished"])
        self.assertTrue(report["stopped_for_provider"])
        self.assertEqual(report["summary"]["attempted"], 1)


if __name__ == "__main__":
    unittest.main()
