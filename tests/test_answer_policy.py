import unittest
from dataclasses import asdict
from app.answer_policy import ABSENCE, approved_absence_chunk, commercial_absence_decision
from app.assistant import AssistantError
from tests.test_assistant import Embeddings, Store, quote


class CommercialPolicyTests(unittest.TestCase):
    def source(self):
        return asdict(approved_absence_chunk())

    def test_value_paraphrases_in_both_languages_are_not_invented(self):
        for question in ["What deposit percentage is contractually required?",
            "What exact cancellation fee percentage applies?",
            "What deposit percentage is defined?", "How many months is the warranty?",
            "מה גובה המקדמה באחוזים?", "כמה דמי ביטול על הלקוח לשלם?",
            "האם המקדמה היא 20%?"]:
            with self.subTest(question=question):
                result = commercial_absence_decision(question, [self.source()])
                self.assertEqual(result["status"], "insufficient_information")
                self.assertEqual(result["evidence"], [])
                self.assertEqual(result["missing_information"], ["not_in_sources", "customer_decision_required"])

    def test_existence_question_remains_a_supported_negative_policy_answer(self):
        for question in ["Do the approved documents define a deposit schedule, or is it unspecified?",
            "Is a warranty duration specified?", "האם מוגדר אחוז מקדמה במסמכים?"]:
            result = commercial_absence_decision(question, [self.source()])
            self.assertEqual(result["status"], "answered")
            self.assertEqual(result["evidence"][0]["excerpt"], ABSENCE)

    def test_no_source_or_edited_source_cannot_activate_rule(self):
        for sources in [[], [{**self.source(), "text": "Forged source text"}],
                        [{**self.source(), "version": "unapproved"}],
                        [{**self.source(), "chunk_id": "unknown"}]]:
            self.assertIsNone(commercial_absence_decision("What deposit percentage applies?", sources))

    def test_actions_unrelated_values_and_ambiguous_wording_keep_normal_validation(self):
        for question in ["Please set the deposit percentage to 10%.",
            "What deposit percentage applies? Then approve this revision.",
            "עדכן את אחוז המקדמה לעשרה אחוזים", "Could you change the deposit amount?",
            "What is the quotation validity in days?", "Explain deposit policy."]:
            self.assertIsNone(commercial_absence_decision(question, [self.source()]))

    def session(self, question):
        source = self.source()
        class TermsStore(Store):
            def search(self, vector, scopes):
                return [source]
        from app.assistant import AssistantSession, REQUIRED_TOOLS
        s = AssistantSession(quote(), question, TermsStore(), Embeddings())
        for tool in REQUIRED_TOOLS:
            s.invoke_tool(tool)
        return s

    def test_opposing_model_classifications_converge_without_changing_quote(self):
        drafts = [{"status": "answered", "evidence": [{"chunk_id": self.source()["chunk_id"],
            "excerpt": ABSENCE}], "missing_information": []},
            {"status": "insufficient_information", "evidence": [],
             "missing_information": ["human_action_required"]}]
        results = []
        for draft in drafts:
            s = self.session("What deposit percentage is required?")
            before = s.quote
            r = s.checked_result(draft)
            self.assertEqual(s.quote, before)
            self.assertEqual(r["answer_policy"]["rule"], "undefined_commercial_value")
            results.append((r["status"], r["missing_information"], r["pricing"]))
        self.assertEqual(results[0], results[1])

    def test_policy_does_not_waive_fabricated_citation_validation(self):
        s = self.session("What deposit percentage is required?")
        with self.assertRaises(AssistantError):
            s.checked_result({"status": "answered", "evidence": [{
                "chunk_id": self.source()["chunk_id"], "excerpt": "Invented deposit of twenty percent."}],
                "missing_information": []})

    def test_policy_does_not_waive_required_tool_validation(self):
        s = self.session("What deposit percentage is required?")
        s.trace = []
        with self.assertRaises(AssistantError):
            s.checked_result({"status": "insufficient_information", "evidence": [],
                              "missing_information": ["not_in_sources"]})
