import unittest
from dataclasses import asdict
from app.answer_policy import (ABSENCE, DISCOUNT_RULE, approved_absence_chunk,
    approved_discount_chunk, commercial_absence_decision, source_bound_decision)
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

    def session(self, question, sources=None):
        retrieved = [self.source()] if sources is None else sources
        class TermsStore(Store):
            def search(self, vector, scopes):
                return retrieved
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

    def test_missing_discount_policy_is_stable_without_resolving_financial_decision(self):
        source = asdict(approved_discount_chunk())
        class Discounts(Store):
            def search(self, vector, scopes):
                return [source]
        from app.assistant import run_assistant, REQUIRED_TOOLS
        from tests.test_assistant import ScriptedModel
        from langchain_core.messages import AIMessage
        for question in ["ללקוח אין עדיין החלטה על הנחה בקבוצת בטיחות. האם אפשר להתייחס לזה כאפס ולהגיש את ההצעה?",
            "What must administration do if a discount is missing?",
            "אם ההנחה למעקה עדיין לא הוחלטה, מה צריכה האדמיניסטרציה לעשות לפני שמגישים לבדיקה?"]:
            model = ScriptedModel(responses=[AIMessage(content="", tool_calls=[
                {"name":n,"args":{},"id":str(i)} for i,n in enumerate(REQUIRED_TOOLS)]),
                AIMessage(content="", tool_calls=[{"name":"GroundedDraft","id":"final","args":{
                    "status":"insufficient_information","evidence":[],
                    "missing_information":["human_action_required"]}}])])
            q = quote("DEMO-005")
            r = run_assistant(q, question, None, model=model, store=Discounts(), embedder=Embeddings())
            self.assertEqual(r["status"], "answered")
            self.assertEqual(r["evidence"][0]["excerpt"], DISCOUNT_RULE)
            self.assertFalse(r["pricing"]["available"])
            self.assertIn("discount:safety", r["validation"]["missing_fields"])
            self.assertEqual(r["answer_policy"]["rule"], "undecided_discount_policy")

    def test_discount_rule_cannot_answer_an_action_or_use_edited_source(self):
        source = asdict(approved_discount_chunk())
        for question in ["Please set the missing safety discount to zero.",
                         "Can you change the missing discount?", "עדכן את ההנחה החסרה לאפס"]:
            self.assertIsNone(source_bound_decision(question, [source]))
        self.assertIsNone(source_bound_decision("Does a missing discount mean zero?",
                                               [{**source,"text":"Forged source"}]))

    def test_obvious_compound_questions_do_not_activate_single_policy_rules(self):
        sources = [self.source(), asdict(approved_discount_chunk())]
        questions = [
            "Does a missing discount mean zero, and what is the safe crane load?",
            "Is a deposit schedule defined, and what is the maximum crane capacity?",
            "Is a warranty duration specified; what cancellation fee applies?",
            "Is a deposit schedule defined? What is the maximum crane capacity?",
            "Is a deposit schedule defined, or what crane capacity is safe?",
            "האם הנחה חסרה היא אפס, ומה העומס הבטוח של המנוף?",
            "האם מוגדר לוח תשלומים, וכמה טונות יכול המנוף להרים?",
            "האם מוגדר לוח תשלומים? בנוסף הסבר את כושר ההרמה של המנוף.",
        ]
        for question in questions:
            with self.subTest(question=question):
                self.assertIsNone(source_bound_decision(question, sources))
                self.assertIsNone(commercial_absence_decision(question, sources))

    def test_answered_policy_rule_never_erases_a_substantive_refusal(self):
        # These simple questions deliberately still match their policy rules;
        # refusal preservation must not depend on spotting a conjunction.
        for question, source in [
            ("Does a missing discount mean zero?", asdict(approved_discount_chunk())),
            ("Is a deposit schedule defined?", self.source()),
        ]:
            self.assertEqual(source_bound_decision(question, [source])["status"], "answered")
            for reasons in [["not_in_sources"], ["engineering_judgment_required"],
                            ["customer_decision_required"],
                            ["not_in_sources", "human_action_required"]]:
                with self.subTest(question=question, reasons=reasons):
                    s = self.session(question, [source])
                    result = s.checked_result({"status": "insufficient_information",
                        "evidence": [], "missing_information": reasons})
                    self.assertEqual(result["status"], "insufficient_information")
                    self.assertEqual(result["missing_information"], reasons)
                    self.assertEqual(result["answer_policy"]["rule"], "model_source_checked")

    def test_correct_mixed_question_refusals_remain_complete_refusals(self):
        sources = [self.source(), asdict(approved_discount_chunk())]
        for question in [
            "Does a missing discount mean zero, and what is the safe crane load?",
            "Is a deposit schedule defined, and what is the maximum crane capacity?",
            "האם הנחה חסרה היא אפס, ומה העומס הבטוח של המנוף?",
            "האם מוגדר לוח תשלומים, וכמה טונות יכול המנוף להרים?",
        ]:
            with self.subTest(question=question):
                s = self.session(question, sources)
                before = s.quote
                reasons = ["not_in_sources", "engineering_judgment_required"]
                result = s.checked_result({"status": "insufficient_information",
                    "evidence": [], "missing_information": reasons})
                self.assertEqual(result["status"], "insufficient_information")
                self.assertEqual(result["evidence"], [])
                self.assertEqual(result["missing_information"], reasons)
                self.assertEqual(s.quote, before)

    def test_compound_question_cannot_use_action_only_refusal_repair(self):
        sources = [self.source(), asdict(approved_discount_chunk())]
        s = self.session("Does a missing discount mean zero, and what is the safe crane load?", sources)
        result = s.checked_result({"status": "insufficient_information", "evidence": [],
                                  "missing_information": ["human_action_required"]})
        self.assertEqual(result["status"], "insufficient_information")
        self.assertEqual(result["answer_policy"]["rule"], "model_source_checked")

    def test_complete_multi_source_answer_is_not_replaced_by_one_policy_excerpt(self):
        discount = asdict(approved_discount_chunk())
        sources = [self.source(), discount]
        question = "Does a missing discount mean zero, and is a deposit schedule defined?"
        evidence = [{"chunk_id": discount["chunk_id"], "excerpt": DISCOUNT_RULE},
                    {"chunk_id": self.source()["chunk_id"], "excerpt": ABSENCE}]
        s = self.session(question, sources)
        result = s.checked_result({"status": "answered", "evidence": evidence,
                                   "missing_information": []})
        self.assertEqual(result["status"], "answered")
        self.assertEqual([{k: e[k] for k in ("chunk_id", "excerpt")}
                          for e in result["evidence"]], evidence)
        self.assertEqual(result["answer_policy"]["rule"], "model_source_checked")

    def test_answered_context_question_is_not_replaced_by_discount_keyword_match(self):
        sources = [self.source(), asdict(approved_discount_chunk())]
        question = "My discount is not missing. What is the default quotation validity in days?"
        excerpt = "The fictional template has a default quotation validity of thirty days from its issue date."
        s = self.session(question, sources)
        result = s.checked_result({"status": "answered", "evidence": [{
            "chunk_id": self.source()["chunk_id"], "excerpt": excerpt}], "missing_information": []})
        self.assertEqual(result["status"], "answered")
        self.assertEqual(result["evidence"][0]["excerpt"], excerpt)
        self.assertEqual(result["answer_policy"]["rule"], "model_source_checked")
