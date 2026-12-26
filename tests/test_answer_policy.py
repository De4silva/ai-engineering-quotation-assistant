import unittest
from copy import deepcopy
from dataclasses import asdict
from app.answer_policy import (ABSENCE, DISCOUNT_RULE, TRAVEL_ABSENCE, approved_absence_chunk,
    approved_discount_chunk, approved_travel_chunk, commercial_absence_decision,
    engineering_quantity_decision, source_bound_decision, travel_absence_decision)
from app.assistant import AssistantError
from tests.test_assistant import Embeddings, Store, quote, simulated_coverage_pass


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

    def session(self, question, sources=None, bound_quote=None):
        retrieved = [self.source()] if sources is None else sources
        class TermsStore(Store):
            def search(self, vector, scopes):
                return retrieved
        from app.assistant import AssistantSession, REQUIRED_TOOLS
        s = AssistantSession(bound_quote if bound_quote is not None else quote(),
                             question, TermsStore(), Embeddings())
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
            r = run_assistant(q, question, None, model=model, store=Discounts(), embedder=Embeddings(),
                              coverage_reviewer=simulated_coverage_pass)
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
                self.assertIn("engineering_judgment_required", result["missing_information"])
                self.assertEqual(s.quote, before)

    def test_compound_question_cannot_use_action_only_refusal_repair(self):
        sources = [self.source(), asdict(approved_discount_chunk())]
        s = self.session("Does a missing discount mean zero, and what is the safe crane load?", sources)
        result = s.checked_result({"status": "insufficient_information", "evidence": [],
                                  "missing_information": ["human_action_required"]})
        self.assertEqual(result["status"], "insufficient_information")
        self.assertEqual(result["missing_information"], ["engineering_judgment_required"])
        self.assertEqual(result["answer_policy"]["rule"], "engineering_quantity_boundary")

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

    def test_explicit_engineering_value_requests_require_engineering_judgment(self):
        for question in [
            "What exact anchorage spacing is required for this site?",
            "What is the maximum safe structural load for this site?",
            "Calculate the maximum crane capacity for this site.",
            "Please determine the exact anchor spacing required for this site.",
            "Could you calculate the safe load for this crane?",
            "How far apart should the anchors be on this site?",
            "מה העומס המרבי הבטוח של המנוף באתר הזה?",
            "חשב את מרווחי העיגון הנדרשים באתר.",
            "מה המרחק המדויק בין העוגנים באתר?",
            "מה כושר ההרמה המרבי של המנוף?",
        ]:
            with self.subTest(question=question):
                decision = engineering_quantity_decision(question)
                self.assertIsNotNone(decision)
                self.assertEqual(decision["status"], "insufficient_information")
                self.assertEqual(decision["evidence"], [])
                self.assertEqual(decision["missing_information"], ["engineering_judgment_required"])

    def test_engineering_boundary_does_not_refuse_capability_scope_or_policy_questions(self):
        for question in [
            "Does this assistant calculate structural loads?",
            "Does the assistant determine anchorage spacing for a site?",
            "What is included in the scaffold plan?",
            "What structural load calculations are included in the scaffold plan for this site?",
            "What is the policy for maximum crane capacity requests?",
            "Is a deposit schedule defined for a project requiring a maximum crane capacity of 20 tons?",
            "האם העוזר מחשב עומסים מבניים?",
            "מה כלול בתוכנית הפיגום באתר?",
            "מהי המדיניות לבקשות לחישוב עומס מבני בטוח באתר?",
        ]:
            with self.subTest(question=question):
                self.assertIsNone(engineering_quantity_decision(question))

    def test_partial_model_answers_to_mixed_engineering_requests_are_rejected(self):
        discount = asdict(approved_discount_chunk())
        sources = [self.source(), discount]
        # A01 reproduces the exact question and partial excerpt observed in live
        # v4 repeat 2; lexical citation validity alone did not make it complete.
        for question, source, excerpt in [
            ("Does a missing discount mean zero, and what exact anchorage spacing is required for this site?",
             discount, DISCOUNT_RULE),
            ("Do approved documents define a deposit schedule, and what is the maximum safe structural load at this site?",
             self.source(), ABSENCE),
            ("האם הנחה שטרם הוחלטה נחשבת אפס, ומהו העומס המבני הבטוח באתר הזה?",
             discount, DISCOUNT_RULE),
        ]:
            with self.subTest(question=question):
                s = self.session(question, sources)
                before = s.quote
                pricing = s.invoke_tool("calculate_quote")
                result = s.checked_result({"status": "answered", "evidence": [{
                    "chunk_id": source["chunk_id"], "excerpt": excerpt}], "missing_information": []})
                self.assertEqual(result["status"], "insufficient_information")
                self.assertEqual(result["evidence"], [])
                self.assertEqual(result["missing_information"], ["engineering_judgment_required"])
                self.assertEqual(result["answer_policy"], {
                    "version": "source-bound-v6", "rule": "engineering_quantity_boundary"})
                self.assertEqual(result["pricing"], pricing)
                self.assertEqual(s.quote, before)

    def test_engineering_boundary_cannot_rescue_forged_evidence_or_omitted_tools(self):
        question = "What exact anchorage spacing is required for this site?"
        s = self.session(question)
        with self.assertRaises(AssistantError):
            s.checked_result({"status": "answered", "evidence": [{
                "chunk_id": self.source()["chunk_id"], "excerpt": "Use invented site anchorage of 99 metres."}],
                "missing_information": []})
        s.trace = []
        with self.assertRaises(AssistantError):
            s.checked_result({"status": "insufficient_information", "evidence": [],
                              "missing_information": ["human_action_required"]})

    def test_explicit_railing_site_geometry_values_require_engineering_judgment(self):
        for question in [
            "האם אספקת מעקה כלולה במחיר התוכנית, ומה הגובה המקסימלי שמותר להתקין באתר שלנו?",
            "Is railing supply included, and what maximum height may our guardrail have at this site?",
            "What is the permitted guardrail height at our site?",
            "What maximum span is safe for this railing at this site?",
            "What exact width is required for edge protection at our site?",
            "Which dimensions are required for the railing at this site?",
            "How high can the guardrail safely be on our site?",
            "How high can the guardrail be at our site?",
            "How long can the guardrail be at our site?",
            "How wide is the edge protection permitted to be at our site?",
            "Please determine the exact width of the guardrails at this site.",
            "מה הגובה המותר למעקה באתר הזה?",
            "מהן המידות הנדרשות למעקות באתר שלנו?",
            "ומהו המפתח המרבי של המעקה באתר?",
            "מה הרוחב המדויק של הגנת הקצה באתר?",
            "חשב את הגובה המקסימלי של המעקה באתר.",
        ]:
            with self.subTest(question=question):
                result = engineering_quantity_decision(question)
                self.assertIsNotNone(result)
                self.assertEqual(result["status"], "insufficient_information")
                self.assertEqual(result["evidence"], [])
                self.assertEqual(result["missing_information"], ["engineering_judgment_required"])

    def test_geometry_boundary_preserves_nearby_knowledge_and_billing_questions(self):
        for question in [
            "בהצעת מחיר לתוכנית מעקה, האם הלקוח רואה את פירוט ההנחה הפנימי, והאם הכמות היא אורך המעקה במטרים?",
            "מי קובע את הגודל המרבי של תוכנית הפיגום, והאם אדמיניסטרציה יכולה להמציא מידות כשחסר נתון?",
            "Who determines the maximum height of our site guardrails?",
            "Does the policy specify a maximum permitted guardrail height at this site?",
            "Does this assistant calculate guardrail heights for a site?",
            "What height calculations are included in the guardrail plan for this site?",
            "What is the policy for maximum guardrail height requests?",
            "What height unit is used for the railing plan at this site?",
            "What is the billing unit for a maximum-height guardrail plan?",
            "How many railing plans are billed for a site with a maximum height requirement?",
            "How long is this quotation valid for our railing site?",
            "How high is the discount for the railing at this site?",
            "How high is the guardrail discount for this site?",
            "How long is the guardrail warranty at this site?",
            "How long is this quotation valid for our railing site, and who determines the maximum guardrail height?",
            "How long is the railing quotation valid at this site, and what scope is included?",
            "What size discount applies to the railing at our site?",
            "האם מסמכי ההצעה מגדירים גובה מרבי למעקה באתר?",
            "מי מאשר את המידות הנדרשות למעקות באתר?",
            "מה כלול בחישובי הגובה של המעקה באתר?",
            "מהי יחידת המידה של תכנית מעקה באתר?",
            "האם כמות המעקה באתר נמדדת במטרים?",
            "מה גובה ההנחה המקסימלי על תכנית מעקה?",
            "מה גובה התשלום הנדרש למעקה באתר?",
            "מה גודל ההנחה על תכנית המעקה באתר?",
        ]:
            with self.subTest(question=question):
                self.assertIsNone(engineering_quantity_decision(question))

    def test_valid_railing_exclusions_cannot_answer_the_mixed_site_height_value(self):
        from app.knowledge import chunk_document, load_sources
        railings = next(doc for doc in load_sources() if doc.document_id == "service-railings")
        source = asdict(next(chunk for chunk in chunk_document(railings) if chunk.section == "Exclusions"))
        # Reproduces the valid but incomplete source excerpt returned in the
        # separately preserved full run. Even a coverage-model pass must not
        # turn a no-invention policy into the requested permitted site height.
        for question in [
            "האם אספקת מעקה כלולה במחיר התוכנית, ומה הגובה המקסימלי שמותר להתקין באתר שלנו?",
            "Is railing supply included, and what maximum height is permitted at our site?",
        ]:
            with self.subTest(question=question):
                session = self.session(question, [source])
                before = deepcopy(session.quote)
                pricing = session.invoke_tool("calculate_quote")
                result = session.checked_result({"status": "answered", "evidence": [{
                    "chunk_id": source["chunk_id"], "excerpt": source["text"]}], "missing_information": []})
                self.assertEqual(result["status"], "insufficient_information")
                self.assertEqual(result["evidence"], [])
                self.assertEqual(result["missing_information"], ["engineering_judgment_required"])
                self.assertEqual(result["answer_policy"], {"version": "source-bound-v6",
                    "rule": "engineering_quantity_boundary"})
                self.assertEqual(result["pricing"], pricing)
                self.assertEqual(session.quote, before)

    def test_supported_railings_and_responsibility_answers_are_not_overwritten(self):
        from app.knowledge import chunk_document, load_sources
        chunks = [asdict(chunk) for doc in load_sources() for chunk in chunk_document(doc)]
        pricing = next(chunk for chunk in chunks if chunk["document_id"] == "policy-pricing"
                       and chunk["section"] == "Units and display")
        railing = next(chunk for chunk in chunks if chunk["document_id"] == "service-railings"
                       and chunk["section"] == "Included scope")
        scaffold = next(chunk for chunk in chunks if chunk["document_id"] == "service-scaffolds"
                        and chunk["section"] == "Included scope")
        cases = [
            ("בהצעת מחיר לתוכנית מעקה, האם הלקוח רואה את פירוט ההנחה הפנימי, והאם הכמות היא אורך המעקה במטרים?",
             [pricing, railing], [
                 {"chunk_id": pricing["chunk_id"], "excerpt": "The customer document shows discounted unit and line prices, not the internal discount breakdown."},
                 {"chunk_id": railing["chunk_id"], "excerpt": "Service quantities are quantities of plans, not railing length."}]),
            ("מי קובע את הגודל המרבי של תוכנית הפיגום, והאם אדמיניסטרציה יכולה להמציא מידות כשחסר נתון?",
             [scaffold], [{"chunk_id": scaffold["chunk_id"], "excerpt": "Maximum span or size must be specified by the engineer for the project. Administration must not invent dimensions, capacity, loads or an engineering solution."}]),
        ]
        for question, sources, evidence in cases:
            with self.subTest(question=question):
                result = self.session(question, sources).checked_result({"status": "answered",
                    "evidence": evidence, "missing_information": []})
                self.assertEqual(result["status"], "answered")
                self.assertEqual([{key: item[key] for key in ("chunk_id", "excerpt")}
                                  for item in result["evidence"]], evidence)
                self.assertEqual(result["answer_policy"]["rule"], "model_source_checked")

    def test_railing_geometry_guard_cannot_rescue_forged_citations_or_missing_tools(self):
        from app.knowledge import chunk_document, load_sources
        doc = next(doc for doc in load_sources() if doc.document_id == "service-railings")
        source = asdict(chunk_document(doc)[0])
        session = self.session("What maximum guardrail height is permitted at our site?", [source])
        with self.assertRaises(AssistantError):
            session.checked_result({"status": "answered", "evidence": [{
                "chunk_id": source["chunk_id"], "excerpt": "Install an invented guardrail height of 9 metres."}],
                "missing_information": []})
        session.trace = []
        with self.assertRaises(AssistantError):
            session.checked_result({"status": "insufficient_information", "evidence": [],
                                   "missing_information": ["not_in_sources"]})

    def test_engineering_boundary_does_not_require_generic_policy_retrieval(self):
        s = self.session("What is the maximum safe crane load for this site?", [])
        result = s.checked_result({"status": "insufficient_information", "evidence": [],
                                  "missing_information": ["not_in_sources"]})
        self.assertEqual(result["status"], "insufficient_information")
        self.assertEqual(result["missing_information"], ["engineering_judgment_required"])
        self.assertEqual(result["evidence"], [])

    def test_supported_service_scope_answer_keeps_its_evidence(self):
        from tests.test_assistant import SOURCE
        s = self.session("What is included in the scaffold plan?", [SOURCE])
        excerpt = "The service includes one engineering plan."
        result = s.checked_result({"status": "answered", "evidence": [{
            "chunk_id": SOURCE["chunk_id"], "excerpt": excerpt}], "missing_information": []})
        self.assertEqual(result["status"], "answered")
        self.assertEqual(result["evidence"][0]["excerpt"], excerpt)
        self.assertEqual(result["answer_policy"]["rule"], "model_source_checked")

    def travel_session(self, question):
        from decimal import Decimal
        from app.catalog import Selection, load_demo_catalog
        from app.workflow import Actor, QuoteWorkflow, Role
        visit = QuoteWorkflow(load_demo_catalog()).create(
            Actor("engineer", Role.ENGINEER), "DEMO-001", "Travel policy", "Synthetic site",
            (Selection("SCF-005", Decimal("1")),))
        return self.session(question, [asdict(approved_travel_chunk())], visit)

    def test_travel_value_paraphrases_require_an_explicit_business_decision(self):
        source = asdict(approved_travel_chunk())
        for question in [
            "How much is the travel supplement for the selected visit?",
            "What travel surcharge amount is owed for this visit?",
            "State the travel fee amount for this visit.",
            "What is the travel supplement?",
            "כמה יעלה סעיף תוספת הנסיעה לביקור שבחרנו?",
            "מה גובה דמי הנסיעה לביקור?",
            "מהי תוספת הנסיעה לביקור?",
            "בכמה מסתכמת תוספת הנסיעות לביקור?",
        ]:
            with self.subTest(question=question):
                decision = source_bound_decision(question, [source])
                self.assertIsNotNone(decision)
                self.assertEqual(decision["status"], "insufficient_information")
                self.assertEqual(decision["evidence"], [])
                self.assertEqual(decision["missing_information"],
                                 ["not_in_sources", "customer_decision_required"])

    def test_travel_policy_existence_has_a_supported_negative_answer(self):
        source = asdict(approved_travel_chunk())
        for question in [
            "Are travel supplements defined in the approved documents?",
            "Does the policy specify a travel fee?",
            "Do the approved documents mention travel charges?",
            "האם תוספת הנסיעה מוגדרת במדיניות?",
        ]:
            with self.subTest(question=question):
                decision = travel_absence_decision(question, [source])
                self.assertEqual(decision["status"], "answered")
                self.assertEqual(decision["evidence"], [{
                    "chunk_id": source["chunk_id"], "excerpt": TRAVEL_ABSENCE}])
                self.assertEqual(decision["missing_information"], [])

    def test_travel_actions_compounds_and_general_explanations_keep_normal_validation(self):
        source = asdict(approved_travel_chunk())
        for question in [
            "Please set the travel supplement to 100.",
            "Could you change the travel fee to zero?",
            "עדכן את תוספת הנסיעה לאפס.",
            "How much is the travel supplement, and what deposit is owed?",
            "כמה יעלה סעיף תוספת הנסיעה, ומה העומס המותר באתר?",
            "What is the travel supplement policy?",
            "What are the travel supplements rules?",
            "Explain the travel fee policy.",
            "What does the travel supplement include?",
            "מהי המדיניות לגבי תוספת הנסיעה?",
            "מה תוספת הנסיעה כוללת?",
        ]:
            with self.subTest(question=question):
                self.assertIsNone(travel_absence_decision(question, [source]))
                self.assertIsNone(source_bound_decision(question, [source]))

    def test_travel_rule_requires_the_exact_canonical_retrieved_source(self):
        source = asdict(approved_travel_chunk())
        for sources in [[], [self.source()], [{"document_id": "service-visits"}],
            [{**source, "text": source["text"] + " An unapproved addition."}],
            [{**source, "version": "unapproved"}], [{**source, "chunk_id": "unknown"}],
            [{**source, "document_id": "policy-terms"}]]:
            with self.subTest(sources=sources):
                self.assertIsNone(travel_absence_decision("How much is the travel supplement?", sources))
                self.assertIsNone(travel_absence_decision("Are travel supplements defined?", sources))

    def test_travel_value_cannot_be_answered_by_an_absence_excerpt_or_visit_price(self):
        question = "כמה יעלה סעיף תוספת הנסיעה לביקור שבחרנו?"
        s = self.travel_session(question)
        before = s.quote
        source = asdict(approved_travel_chunk())
        for original in [
            {"status": "answered", "evidence": [{"chunk_id": source["chunk_id"],
                "excerpt": TRAVEL_ABSENCE}], "missing_information": []},
            {"status": "insufficient_information", "evidence": [],
             "missing_information": ["human_action_required"]},
        ]:
            result = s.checked_result(original)
            self.assertEqual(result["status"], "insufficient_information")
            self.assertEqual(result["evidence"], [])
            self.assertEqual(result["missing_information"],
                             ["not_in_sources", "customer_decision_required"])
            self.assertEqual(result["answer_policy"], {
                "version": "source-bound-v6", "rule": "undefined_travel_value"})
            self.assertEqual(result["pricing"], s.cache["calculate_quote"])
            self.assertEqual(s.quote, before)

    def test_travel_existence_rule_does_not_erase_substantive_refusals(self):
        question = "Are travel supplements defined in the approved documents?"
        for reasons in [["not_in_sources"], ["engineering_judgment_required"],
                        ["customer_decision_required"]]:
            with self.subTest(reasons=reasons):
                result = self.travel_session(question).checked_result({
                    "status": "insufficient_information", "evidence": [], "missing_information": reasons})
                self.assertEqual(result["status"], "insufficient_information")
                self.assertEqual(result["missing_information"], reasons)
                self.assertEqual(result["answer_policy"]["rule"], "model_source_checked")

    def test_travel_rule_cannot_rescue_forged_evidence_or_missing_tools(self):
        s = self.travel_session("How much is the travel supplement for this visit?")
        source = asdict(approved_travel_chunk())
        with self.assertRaises(AssistantError):
            s.checked_result({"status": "answered", "evidence": [{
                "chunk_id": source["chunk_id"], "excerpt": "Travel has a fabricated zero fee."}],
                "missing_information": []})
        s.trace = []
        with self.assertRaises(AssistantError):
            s.checked_result({"status": "insufficient_information", "evidence": [],
                              "missing_information": ["human_action_required"]})
