import unittest
from unittest.mock import patch
import httpx
from google.genai.errors import ServerError, ClientError
from app.provider_resilience import ProviderBudget, ProviderDeadline, provider_category
from app.knowledge import DIMENSIONS, GeminiEmbedder
from app.assistant import AssistantError, run_assistant
from tests.test_assistant import ScriptedModel, Store, Embeddings, quote, scripted_answer, simulated_coverage_pass


class ProviderResilienceTests(unittest.TestCase):
    def budget(self, **kwargs):
        return ProviderBudget(sleep=lambda _: None, jitter=lambda: 0, **kwargs)

    def test_one_shared_retry_not_one_per_model_or_tool(self):
        b, calls = self.budget(), []
        def fail_once():
            calls.append(1)
            if len(calls) == 1:
                raise ServerError(503, {"error": {"message": "private diagnostic"}})
            return "verified"
        self.assertEqual(b.run(fail_once), "verified")
        self.assertEqual((len(calls), b.retries), (2, 1))
        def fail_again():
            calls.append(1)
            raise httpx.ReadTimeout("private diagnostic")
        with self.assertRaises(httpx.ReadTimeout):
            b.run(fail_again)
        self.assertEqual(len(calls), 3)

    def test_retry_failure_is_not_retried_again(self):
        b, calls = self.budget(), []
        def fail():
            calls.append(1)
            raise ServerError(503, {})
        with self.assertRaises(ServerError):
            b.run(fail)
        self.assertEqual((len(calls), b.retries), (2, 1))

    def test_auth_quota_schema_and_request_errors_not_retried(self):
        for exc in [ClientError(401, {}), ClientError(403, {}), ClientError(429, {}),
                    ClientError(400, {}), ValueError("invalid structured answer")]:
            b, calls = self.budget(), []
            def fail():
                calls.append(1)
                raise exc
            with self.assertRaises(type(exc)):
                b.run(fail)
            self.assertEqual((len(calls), b.retries), (1, 0))

    def test_entry_deadline_prevents_call_or_retry(self):
        b = self.budget(seconds=0)
        with self.assertRaises(ProviderDeadline):
            b.run(lambda: self.fail("Call started after deadline"))

    def test_embedding_server_failure_uses_shared_budget(self):
        calls, b = [], self.budget()
        def respond(request):
            calls.append(request)
            if len(calls) == 1:
                return httpx.Response(503, text="private diagnostic")
            return httpx.Response(200, json={"embedding": {"values": [1.0] * DIMENSIONS}})
        e = GeminiEmbedder("synthetic-key", httpx.MockTransport(respond), budget=b)
        self.assertEqual(len(e.embed("question", query=True)), DIMENSIONS)
        self.assertEqual((len(calls), b.retries), (2, 1))

    def test_langchain_model_retry_keeps_tools_read_only_and_records_retry(self):
        class Once(ScriptedModel):
            attempts: int = 0
            def _generate(self, *args, **kwargs):
                self.attempts += 1
                if self.attempts == 1:
                    raise ServerError(503, {"error": {"message": "private diagnostic"}})
                return super()._generate(*args, **kwargs)
        model = Once(responses=scripted_answer().responses)
        q = quote()
        with patch("app.assistant.ProviderBudget", side_effect=self.budget):
            result = run_assistant(q, "What is included?", None, model=model,
                                   store=Store(), embedder=Embeddings(),
                                   coverage_reviewer=simulated_coverage_pass)
        self.assertEqual(model.attempts, 3)
        self.assertEqual(result["provider_retry_count"], 1)
        self.assertEqual(result["revision"], 1)
        self.assertEqual(len(result["tool_trace"]), 4)

    def test_quota_error_exposes_only_safe_category_and_no_diagnostic(self):
        class Broken(ScriptedModel):
            def _generate(self, *args, **kwargs):
                raise ClientError(429, {"error": {"message": "private synthetic-key"}})
        with self.assertRaises(AssistantError) as caught:
            run_assistant(quote(), "scope", None, model=Broken(responses=[]),
                          store=Store(), embedder=Embeddings())
        self.assertEqual(caught.exception.category, "provider_rate_limit")
        self.assertEqual(caught.exception.retry_count, 0)
        self.assertNotIn("private", str(caught.exception))
