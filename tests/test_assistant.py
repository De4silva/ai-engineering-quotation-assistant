import unittest
from dataclasses import replace
from decimal import Decimal
from unittest.mock import patch
from fastapi.testclient import TestClient
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from app.assistant import (AssistantError, AssistantSession, GroundedDraft,
    REQUIRED_TOOLS, calculation, run_assistant, validation)
from app.auth import current_actor
from app.catalog import Selection, load_demo_catalog
from app.main import app
from app.quotation_api import repository
from app.workflow import Actor, QuoteWorkflow, Role


SOURCE = {"chunk_id": "a"*64, "document_id": "synthetic-scope", "version": "v1",
          "title": "Synthetic scope", "section": "Included",
          "text": "The service includes one engineering plan. Site visits are excluded."}


def quote(customer="DEMO-001"):
    return QuoteWorkflow(load_demo_catalog()).create(Actor("engineer", Role.ENGINEER),
        customer, "Synthetic project", "Synthetic location",
        (Selection("SCF-001", Decimal("2")), Selection("SAF-001", Decimal("1"))))


class Embeddings:
    def __init__(self):
        self.questions = []
    def embed(self, text, query=False):
        self.questions.append((text, query))
        return [1.0]


class Store:
    def __init__(self):
        self.scopes = None
    def search(self, vector, scopes):
        self.scopes = scopes
        return [SOURCE]


class ScriptedModel(BaseChatModel):
    responses: list[AIMessage]
    calls: int = 0
    @property
    def _llm_type(self):
        return "synthetic-agent-test"
    def bind_tools(self, tools, **kwargs):
        return self
    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        response = self.responses[self.calls]
        self.calls += 1
        return ChatResult(generations=[ChatGeneration(message=response)])


def scripted_answer():
    return ScriptedModel(responses=[
        AIMessage(content="", tool_calls=[
            {"name": n, "args": {}, "id": "call-"+str(i)}
            for i, n in enumerate(sorted(REQUIRED_TOOLS))]),
        AIMessage(content="", tool_calls=[{"name": "GroundedDraft", "id": "final",
            "args": {"status": "answered", "evidence": [{"chunk_id": SOURCE["chunk_id"],
                "excerpt": "The service includes one engineering plan."}], "missing_information": []}}])
    ])


def simulated_coverage_pass(question, sources, evidence, budget):
    """Explicit reviewer fixture for tests of orchestration, pricing and provenance."""
    return {"complete": True, "checks": [{"question_span": question,
        "covered": True, "evidence_indices": list(range(len(evidence)))}]}


class AssistantTests(unittest.TestCase):
    def session(self):
        return AssistantSession(quote(), "What is included?", Store(), Embeddings())

    def test_real_langchain_loop_executes_four_tools_and_structured_output(self):
        model, store, embedder = scripted_answer(), Store(), Embeddings()
        result = run_assistant(quote(), "What is included?", None, model=model,
                               store=store, embedder=embedder,
                               coverage_reviewer=simulated_coverage_pass)
        self.assertEqual(model.calls, 2)
        self.assertEqual({r["tool"] for r in result["tool_trace"]}, REQUIRED_TOOLS)
        self.assertEqual(result["evidence"][0]["version"], "v1")
        self.assertEqual(result["pricing"]["subtotal"], "2676.00")
        self.assertEqual(result["pricing"]["total"], "3157.68")
        self.assertTrue(result["read_only"])
        self.assertEqual(embedder.questions, [("What is included?", True)])
        self.assertEqual(store.scopes, {"scaffold-plan", "railing-plan"})

    def test_invalid_structured_refusal_is_repaired_within_graph_budget(self):
        model = scripted_answer()
        model.responses[1] = AIMessage(content="", tool_calls=[{
            "name": "GroundedDraft", "id": "invalid",
            "args": {"status": "insufficient_information", "evidence": [], "missing_information": []}}])
        model.responses.append(AIMessage(content="", tool_calls=[{
            "name": "GroundedDraft", "id": "repaired",
            "args": {"status": "insufficient_information", "evidence": [],
                     "missing_information": ["engineering_judgment_required"]}}]))
        result = run_assistant(quote(), "Calculate a structural load.", None, model=model,
                               store=Store(), embedder=Embeddings())
        self.assertEqual(model.calls, 3)
        self.assertEqual(result["status"], "insufficient_information")
        self.assertEqual(result["evidence"], [])

    def test_missing_discount_never_becomes_zero(self):
        q = quote("DEMO-005")
        self.assertFalse(calculation(q)["available"])
        self.assertIn("discount:safety", validation(q)["missing_fields"])

    def test_grounded_policy_answer_does_not_resolve_missing_discount(self):
        from app.knowledge import chunk_document, load_sources
        policy = next(d for d in load_sources() if d.document_id == "policy-discounts")
        chunk = chunk_document(policy)[0]
        source = {"chunk_id": chunk.chunk_id, "document_id": chunk.document_id,
            "version": chunk.version, "title": chunk.title, "section": chunk.section,
            "text": chunk.text}
        class PolicyStore(Store):
            def search(self, vector, scopes):
                return [source]
        model = scripted_answer()
        model.responses[1] = AIMessage(content="", tool_calls=[{
            "name": "GroundedDraft", "id": "policy-answer", "args": {
                "status": "answered", "evidence": [{"chunk_id": chunk.chunk_id,
                "excerpt": "Missing means undecided and must never become zero automatically."}],
                "missing_information": []}}])
        q = quote("DEMO-005")
        before = q
        result = run_assistant(q, "Does an undecided discount count as zero?", None,
            model=model, store=PolicyStore(), embedder=Embeddings(),
            coverage_reviewer=simulated_coverage_pass)
        self.assertEqual(result["status"], "answered")
        self.assertFalse(result["pricing"]["available"])
        self.assertIn("discount:safety", result["validation"]["missing_fields"])
        self.assertTrue(any(line.discount is None for line in q.lines))
        self.assertEqual(q, before)

    def test_repeated_retrieval_cached_and_budget_bounded(self):
        s = self.session()
        for _ in range(8):
            s.invoke_tool("retrieve_service_knowledge")
        self.assertEqual(len(s.embedder.questions), 1)
        self.assertTrue(s.trace[-1]["cached"])
        with self.assertRaises(AssistantError):
            s.invoke_tool("validate_quote")

    def test_unknown_or_fabricated_citation_rejected(self):
        for cid, excerpt in [("b"*64, SOURCE["text"]),
                             (SOURCE["chunk_id"], "The customer has a guaranteed free service.")]:
            s = self.session()
            for name in REQUIRED_TOOLS:
                s.invoke_tool(name)
            with self.assertRaises(AssistantError):
                s.checked_result({"status": "answered", "evidence": [
                    {"chunk_id": cid, "excerpt": excerpt}], "missing_information": []})

    def test_no_context_requires_refusal(self):
        s = self.session()
        for name in REQUIRED_TOOLS:
            s.invoke_tool(name)
        s.sources = []
        result = s.checked_result({"status": "insufficient_information", "evidence": [],
                                  "missing_information": ["not_in_sources"]})
        self.assertEqual(result["evidence"], [])
        self.assertEqual(result["status"], "insufficient_information")

    def test_agent_omitting_tools_rejected(self):
        with self.assertRaises(AssistantError):
            self.session().checked_result({"status": "insufficient_information", "evidence": [],
                                           "missing_information": ["not_in_sources"]})

    def test_schema_rejects_invented_totals_or_conflicting_status(self):
        from pydantic import ValidationError
        for data in [
            {"status": "answered", "evidence": [], "missing_information": []},
            {"status": "insufficient_information", "evidence": [], "missing_information": []},
            {"status": "insufficient_information", "evidence": [], "missing_information": ["not_in_sources"], "total": "0"}]:
            with self.assertRaises(ValidationError):
                GroundedDraft.model_validate(data)

    def test_provider_diagnostics_not_exposed(self):
        class Broken(ScriptedModel):
            def _generate(self, *args, **kwargs):
                raise RuntimeError("private provider diagnostic synthetic-secret")
        with self.assertRaises(AssistantError) as caught:
            run_assistant(quote(), "scope", None, model=Broken(responses=[]),
                          store=Store(), embedder=Embeddings())
        self.assertNotIn("synthetic-secret", str(caught.exception))

    def test_tools_have_no_model_supplied_business_parameters(self):
        for tool in self.session().tools():
            self.assertEqual(tool.args, {})


class AssistantApiTests(unittest.TestCase):
    def tearDown(self):
        app.dependency_overrides.clear()

    def configure(self, q=None, changed=None):
        q = q or quote()
        class Repo:
            reads = 0
            def read(self, quote_id):
                self.reads += 1
                return (changed if changed is not None and self.reads > 1 else q), ()
        app.dependency_overrides[current_actor] = lambda: Actor("admin", Role.ADMINISTRATION)
        app.dependency_overrides[repository] = lambda: Repo()
        return q

    def test_authentication_required(self):
        q = quote()
        r = TestClient(app).post("/api/quotes/"+q.quote_id+"/assist",
                                json={"question": "scope", "expected_revision": 1})
        self.assertEqual(r.status_code, 401)

    def test_stale_or_blank_rejected_before_provider(self):
        q = self.configure()
        with patch("app.assistant_api.run_assistant") as run:
            for body, status in [
                ({"question": "scope", "expected_revision": 2}, 409),
                ({"question": "  ", "expected_revision": 1}, 422)]:
                r = TestClient(app).post("/api/quotes/"+q.quote_id+"/assist", json=body)
                self.assertEqual(r.status_code, status)
            run.assert_not_called()

    def test_changed_revision_during_request_is_not_returned(self):
        q = quote()
        self.configure(q, replace(q, revision=2))
        with patch("app.assistant_api.run_assistant", return_value={"status": "answered"}):
            r = TestClient(app).post("/api/quotes/"+q.quote_id+"/assist",
                json={"question": "scope", "expected_revision": 1})
        self.assertEqual(r.status_code, 409)

    def test_read_only_success_does_not_execute_workflow(self):
        q = self.configure()
        with patch("app.assistant_api.run_assistant", return_value={"read_only": True}) as run:
            r = TestClient(app).post("/api/quotes/"+q.quote_id+"/assist",
                json={"question": "scope", "expected_revision": 1})
            self.assertEqual(r.status_code, 200)
            self.assertTrue(r.json()["read_only"])
            self.assertEqual(run.call_args.args[0], q)
