import copy
import unittest
from dataclasses import asdict
from unittest.mock import patch
from langchain_core.messages import AIMessage
from pydantic import ValidationError
from app.answer_coverage import CoverageReview, review_answer_coverage
from app.assistant import AssistantError, AssistantSession, REQUIRED_TOOLS, run_assistant
from app.knowledge import chunk_document, load_sources
from app.provider_resilience import ProviderBudget
from tests.test_assistant import Embeddings, ScriptedModel, Store, quote


QUESTION = "בהצעת מחיר לתוכנית מעקה, האם הלקוח רואה את פירוט ההנחה הפנימי, והאם הכמות היא אורך המעקה במטרים?"
DISPLAY = "The customer document shows discounted unit and line prices, not the internal discount breakdown."
GENERAL_QUANTITY = "Plans and visits require positive whole quantities."
RAILING_UNIT = "Service quantities are quantities of plans, not railing length."


def source(document_id, section):
    doc = next(doc for doc in load_sources() if doc.document_id == document_id)
    return asdict(next(chunk for chunk in chunk_document(doc) if chunk.section == section))


def draft(evidence):
    return {"status": "answered", "evidence": evidence, "missing_information": []}


def structured(name, value, call_id="final"):
    return AIMessage(content="", tool_calls=[{"name": name, "id": call_id, "args": value}])


def tool_calls(prefix):
    return AIMessage(content="", tool_calls=[
        {"name": name, "args": {}, "id": prefix + str(index)}
        for index, name in enumerate(sorted(REQUIRED_TOOLS))])


def complete_review(question, evidence):
    return {"complete": True, "checks": [{"question_span": question,
        "covered": True, "evidence_indices": list(range(len(evidence)))}]}


def incomplete_review():
    first, second = QUESTION.split(" והאם ", 1)
    return {"complete": False, "checks": [
        {"question_span": first, "covered": True, "evidence_indices": [0]},
        {"question_span": "והאם " + second, "covered": False, "evidence_indices": []}]}


class CoverageTests(unittest.TestCase):
    def setUp(self):
        self.pricing = source("policy-pricing", "Units and display")
        self.railings = source("service-railings", "Included scope")
        self.sources = [self.pricing, self.railings]
        self.partial = draft([
            {"chunk_id": self.pricing["chunk_id"], "excerpt": DISPLAY},
            {"chunk_id": self.pricing["chunk_id"], "excerpt": GENERAL_QUANTITY}])
        self.complete = draft([
            {"chunk_id": self.pricing["chunk_id"], "excerpt": DISPLAY},
            {"chunk_id": self.railings["chunk_id"], "excerpt": RAILING_UNIT}])

    def store(self):
        sources = self.sources
        class FixtureStore(Store):
            def search(self, vector, scopes):
                self.scopes = scopes
                return sources
        return FixtureStore()

    def model(self, initial, corrected=None, repeat_tools=False):
        responses = [tool_calls("initial-"), structured("GroundedDraft", initial)]
        if corrected is not None:
            if repeat_tools:
                responses.append(tool_calls("cached-"))
            responses.append(structured("GroundedDraft", corrected, "corrected"))
        return ScriptedModel(responses=responses)

    def test_default_reviewer_uses_separate_structured_pass(self):
        model = self.model(self.complete)
        model.responses.append(structured("CoverageReview",
            complete_review(QUESTION, self.complete["evidence"]), "coverage"))
        result = run_assistant(quote(), QUESTION, None, model=model,
                               store=self.store(), embedder=Embeddings())
        self.assertEqual(model.calls, 3)
        self.assertEqual(result["answer_coverage"], {"version": "evidence-coverage-v1",
            "status": "passed", "reviews": 1, "corrections": 0})
        self.assertEqual(len(result["tool_trace"]), 4)
        self.assertEqual({item["document_id"] for item in result["retrieval_sources"]},
                         {"policy-pricing", "service-railings"})
        self.assertTrue(all(set(item) == {"chunk_id", "document_id", "version", "section"}
                            for item in result["retrieval_sources"]))

    def test_recorded_partial_is_corrected_once_and_rechecked(self):
        observed, budget_ids = [], []
        def reviewer(question, sources, evidence, budget):
            observed.append(copy.deepcopy(evidence))
            budget_ids.append(id(budget))
            return (incomplete_review() if len(observed) == 1 else
                    complete_review(question, evidence))
        q, model, embeddings = quote(), self.model(self.partial, self.complete, True), Embeddings()
        before = copy.deepcopy(q)
        result = run_assistant(q, QUESTION, None, model=model,
            store=self.store(), embedder=embeddings, coverage_reviewer=reviewer)
        self.assertEqual(model.calls, 4)
        self.assertEqual(len(observed), 2)
        self.assertEqual(observed[0][1]["excerpt"], GENERAL_QUANTITY)
        self.assertEqual(observed[1][1]["excerpt"], RAILING_UNIT)
        self.assertEqual(result["answer_coverage"]["corrections"], 1)
        self.assertEqual(result["answer_coverage"]["reviews"], 2)
        self.assertEqual(len(set(budget_ids)), 1)
        self.assertEqual(embeddings.questions[0], (QUESTION, True))
        self.assertEqual(len(embeddings.questions), result["retrieval_query_count"])
        self.assertLessEqual(len(embeddings.questions), 3)
        self.assertEqual(len(result["tool_trace"]), 8)
        self.assertTrue(all(item["cached"] for item in result["tool_trace"][4:]))
        self.assertEqual(q, before)
        self.assertEqual(result["revision"], before.revision)
        self.assertFalse(result["validation"]["approval_changed"])
        self.assertEqual(result["pricing"]["total"], "3157.68")

    def test_repeated_partial_fails_closed_without_third_attempt(self):
        model, reviews = self.model(self.partial, self.partial), []
        def reviewer(*args):
            reviews.append(args)
            return incomplete_review()
        with self.assertRaises(AssistantError) as caught:
            run_assistant(quote(), QUESTION, None, model=model, store=self.store(),
                          embedder=Embeddings(), coverage_reviewer=reviewer)
        self.assertEqual(caught.exception.category, "unverified_response")
        self.assertEqual(model.calls, 3)
        self.assertEqual(len(reviews), 2)

    def test_five_initial_tool_calls_leave_four_cached_correction_calls(self):
        model = ScriptedModel(responses=[tool_calls("initial-"),
            AIMessage(content="", tool_calls=[{"name": "get_pricing_context", "args": {},
                "id": "initial-cached-repeat"}]), structured("GroundedDraft", self.partial),
            tool_calls("correction-cached-"), structured("GroundedDraft", self.complete)])
        reviews = []
        def reviewer(question, sources, evidence, budget):
            reviews.append(True)
            return incomplete_review() if len(reviews) == 1 else complete_review(question, evidence)
        embeddings = Embeddings()
        result = run_assistant(quote(), QUESTION, None, model=model, store=self.store(),
                              embedder=embeddings, coverage_reviewer=reviewer)
        self.assertEqual(model.calls, 5)
        self.assertEqual(len(result["tool_trace"]), 9)
        self.assertTrue(result["tool_trace"][4]["cached"])
        self.assertTrue(all(item["cached"] for item in result["tool_trace"][5:]))
        self.assertEqual(len(embeddings.questions), result["retrieval_query_count"])
        self.assertEqual(result["answer_coverage"]["corrections"], 1)

    def test_correction_phase_has_four_cached_calls_and_cannot_reopen(self):
        session = AssistantSession(quote(), QUESTION, self.store(), Embeddings())
        for name in sorted(REQUIRED_TOOLS):
            session.invoke_tool(name)
        # Preserve the original eight-call ceiling before correction begins.
        for _ in range(4):
            session.invoke_tool("get_pricing_context")
        with self.assertRaises(AssistantError):
            session.invoke_tool("validate_quote")
        self.assertEqual(len(session.trace), 8)
        session.begin_correction()
        embeddings_before = list(session.embedder.questions)
        for name in sorted(REQUIRED_TOOLS):
            session.invoke_tool(name)
        self.assertEqual(len(session.trace), 12)
        self.assertTrue(all(item["cached"] for item in session.trace[8:]))
        self.assertEqual(session.embedder.questions, embeddings_before)
        with self.assertRaises(AssistantError):
            session.invoke_tool("get_pricing_context")
        with self.assertRaises(AssistantError):
            session.begin_correction()

    def test_fifth_correction_tool_call_rejects_whole_graph_result(self):
        correction_calls = tool_calls("correction-").tool_calls
        correction_calls.append({"name": "get_pricing_context", "args": {},
                                 "id": "fifth-correction-call"})
        model = ScriptedModel(responses=[tool_calls("initial-"),
            structured("GroundedDraft", self.partial),
            AIMessage(content="", tool_calls=correction_calls),
            structured("GroundedDraft", self.complete)])
        reviews = []
        def reviewer(*args):
            reviews.append(True)
            return incomplete_review()
        with self.assertRaises(AssistantError) as caught:
            run_assistant(quote(), QUESTION, None, model=model, store=self.store(),
                          embedder=Embeddings(), coverage_reviewer=reviewer)
        self.assertIn("Correction tool budget exceeded", str(caught.exception))
        self.assertEqual(model.calls, 3)
        self.assertEqual(len(reviews), 1)

    def test_correction_never_computes_missing_tool_data(self):
        session = AssistantSession(quote(), QUESTION, self.store(), Embeddings())
        for name in sorted(REQUIRED_TOOLS):
            session.invoke_tool(name)
        session.begin_correction()
        session.cache.pop("retrieve_service_knowledge")
        embeddings_before = list(session.embedder.questions)
        with self.assertRaises(AssistantError):
            session.invoke_tool("retrieve_service_knowledge")
        self.assertEqual(session.embedder.questions, embeddings_before)
        self.assertEqual(len(session.trace), 4)

    def test_missing_support_requires_whole_question_refusal(self):
        self.sources = [self.pricing]
        refusal = {"status": "insufficient_information", "evidence": [],
                   "missing_information": ["not_in_sources"]}
        calls = []
        def reviewer(*args):
            calls.append(args)
            return incomplete_review()
        result = run_assistant(quote(), QUESTION, None,
            model=self.model(self.partial, refusal), store=self.store(),
            embedder=Embeddings(), coverage_reviewer=reviewer)
        self.assertEqual(result["status"], "insufficient_information")
        self.assertEqual(result["evidence"], [])
        self.assertEqual(len(calls), 1)
        self.assertEqual(result["answer_coverage"]["status"], "not_applicable")
        self.assertEqual(result["answer_coverage"]["corrections"], 1)

    def test_substantive_refusal_skips_answer_review(self):
        refusal = {"status": "insufficient_information", "evidence": [],
                   "missing_information": ["engineering_judgment_required"]}
        def forbidden(*args):
            raise AssertionError("Refusals must not be relabeled by answer review")
        result = run_assistant(quote(), "What safe load is permitted at this scaffold site?", None,
            model=self.model(refusal), store=self.store(), embedder=Embeddings(),
            coverage_reviewer=forbidden)
        self.assertEqual(result["status"], "insufficient_information")
        self.assertEqual(result["answer_coverage"]["reviews"], 0)

    def test_fabricated_initial_or_corrected_citation_never_passes_review(self):
        forged = draft([{"chunk_id": self.pricing["chunk_id"],
                         "excerpt": "The customer is entitled to an invented free service."}])
        for initial, corrected, expected_reviews in [(forged, None, 0),
                                                    (self.partial, forged, 1)]:
            reviews = []
            def reviewer(*args):
                reviews.append(args)
                return incomplete_review()
            with self.subTest(corrected=corrected is not None):
                with self.assertRaises(AssistantError):
                    run_assistant(quote(), QUESTION, None, model=self.model(initial, corrected),
                        store=self.store(), embedder=Embeddings(), coverage_reviewer=reviewer)
                self.assertEqual(len(reviews), expected_reviews)

    def test_invalid_audit_fails_closed_without_correction(self):
        invalid_reviews = [{"complete": True, "checks": []},
            {"complete": True, "checks": [{"question_span": "different question",
                "covered": True, "evidence_indices": [0]}]},
            {"complete": True, "checks": [{"question_span": QUESTION,
                "covered": True, "evidence_indices": [2]}]}]
        for invalid in invalid_reviews:
            model = self.model(self.complete)
            with self.subTest(invalid=invalid):
                with self.assertRaises(AssistantError) as caught:
                    run_assistant(quote(), QUESTION, None, model=model, store=self.store(),
                        embedder=Embeddings(), coverage_reviewer=lambda *args: invalid)
                self.assertEqual(caught.exception.category, "unverified_response")
                self.assertEqual(model.calls, 2)

    def test_review_shares_deadline_and_hides_diagnostics(self):
        now = [0.0]
        budget = ProviderBudget(clock=lambda: now[0], sleep=lambda delay: None)
        def expired(question, sources, evidence, received_budget):
            self.assertIs(received_budget, budget)
            now[0] = 76
            return complete_review(question, evidence)
        with patch("app.assistant.ProviderBudget", return_value=budget):
            with self.assertRaises(AssistantError) as caught:
                run_assistant(quote(), QUESTION, None, model=self.model(self.complete),
                    store=self.store(), embedder=Embeddings(), coverage_reviewer=expired)
        self.assertEqual(caught.exception.category, "provider_deadline")
        def broken(*args):
            raise RuntimeError("private-review-diagnostic")
        with self.assertRaises(AssistantError) as caught:
            run_assistant(quote(), QUESTION, None, model=self.model(self.complete),
                store=self.store(), embedder=Embeddings(), coverage_reviewer=broken)
        self.assertNotIn("private-review-diagnostic", str(caught.exception))

    def test_review_retry_updates_shared_retry_count(self):
        class Unavailable(RuntimeError):
            code = 503
        calls = []
        def reviewer(question, sources, evidence, budget):
            def transient():
                calls.append(True)
                if len(calls) == 1:
                    raise Unavailable("private provider details")
                return complete_review(question, evidence)
            return budget.run(transient)
        budget = ProviderBudget(sleep=lambda delay: None)
        with patch("app.assistant.ProviderBudget", return_value=budget):
            result = run_assistant(quote(), QUESTION, None, model=self.model(self.complete),
                store=self.store(), embedder=Embeddings(), coverage_reviewer=reviewer)
        self.assertEqual(len(calls), 2)
        self.assertEqual(result["provider_retry_count"], 1)

    def test_review_cannot_skip_question_or_cite_unselected_source(self):
        evidence = self.complete["evidence"]
        first = QUESTION.split(" והאם ", 1)[0]
        review = CoverageReview.model_validate({"complete": True, "checks": [
            {"question_span": first, "covered": True, "evidence_indices": [0]}]})
        with self.assertRaises(ValueError):
            review.validate_for(QUESTION, evidence)
        review = CoverageReview.model_validate(complete_review(QUESTION, evidence))
        with self.assertRaises(ValueError):
            review.validate_for(QUESTION, evidence[:1])
        with self.assertRaises(ValidationError):
            CoverageReview.model_validate({"complete": True, "checks": [
                {"question_span": QUESTION, "covered": True, "evidence_indices": [True]}]})

    def test_invalid_default_structured_review_is_not_retried(self):
        model = ScriptedModel(responses=[structured("CoverageReview",
            {"complete": True, "checks": []}, "invalid-review")])
        with self.assertRaises(Exception):
            review_answer_coverage(QUESTION, self.sources, self.complete["evidence"],
                                   ProviderBudget(), model=model)
        self.assertEqual(model.calls, 1)
