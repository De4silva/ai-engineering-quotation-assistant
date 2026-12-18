import json
import math
import os
import unittest
from unittest.mock import patch
import httpx
from fastapi.testclient import TestClient
from app.knowledge import (Chunk, DIMENSIONS, EMBEDDING_MODEL, GeminiEmbedder,
    KnowledgeError, KnowledgeStore, SourceDocument, chunk_document, load_sources,
    normalize_vector)
from app.catalog import load_demo_catalog
from app.database import PostgresRepository
from app.main import app
from app.auth import current_actor
from app.quotation_api import repository
from app.workflow import Actor, Role


def basis(index=0):
    v = [0.0] * DIMENSIONS
    v[index] = 1.0
    return v


def document(version="test-v1", text="## Scope\nOnly a fictional test scope.", scope="global"):
    return SourceDocument(document_id="test-source", version=version, title="Test",
                          scope_key=scope, text=text, synthetic_demo=True)


class KnowledgeUnitTests(unittest.TestCase):
    def test_corpus_covers_every_catalog_scope(self):
        docs = load_sources()
        scopes = {d.scope_key for d in docs}
        self.assertTrue({s.scope_key for s in load_demo_catalog().services} <= scopes)
        self.assertEqual(len(docs), 11)
        self.assertTrue(all(d.synthetic_demo for d in docs))

    def test_section_boundaries_and_stable_citations(self):
        doc = document(text="## Included\nA B C.\n## Excluded\nD E F.")
        chunks = chunk_document(doc)
        self.assertEqual([c.section for c in chunks], ["Included", "Excluded"])
        self.assertEqual(chunks, chunk_document(doc))
        self.assertNotEqual(chunks[0].chunk_id, chunk_document(document("test-v2",
            text=doc.text))[0].chunk_id)

    def test_window_preserves_words_and_overlap(self):
        chunks = chunk_document(document(text="## Long\n" + " ".join(map(str, range(25)))),
                                max_words=10, overlap=2)
        self.assertEqual(chunks[0].text.split()[-2:], chunks[1].text.split()[:2])
        self.assertEqual(chunks[-1].text.split()[-1], "24")
        self.assertTrue(all(len(c.text.split()) <= 10 for c in chunks))

    def test_invalid_window(self):
        for size, overlap in [(0, 0), (10, 10), (10, -1)]:
            with self.assertRaises(ValueError):
                chunk_document(document(), size, overlap)

    def test_vectors_reject_nonfinite_zero_wrong_dimension(self):
        for values in [[], [0.0]*DIMENSIONS, [float("nan")]*DIMENSIONS,
                       [float("inf")]*DIMENSIONS]:
            with self.assertRaises(KnowledgeError):
                normalize_vector(values)
        self.assertAlmostEqual(sum(v*v for v in normalize_vector([2]*DIMENSIONS)), 1)

    def test_embed_request_uses_header_and_task(self):
        requests = []
        def handler(request):
            requests.append(request)
            return httpx.Response(200, json={"embedding": {"values": basis()}})
        embedder = GeminiEmbedder("synthetic-test-key", httpx.MockTransport(handler))
        embedder.embed("document")
        embedder.embed("שאלה", query=True)
        self.assertEqual(json.loads(requests[0].content)["taskType"], "RETRIEVAL_DOCUMENT")
        self.assertEqual(json.loads(requests[1].content)["taskType"], "RETRIEVAL_QUERY")
        self.assertEqual(json.loads(requests[1].content)["outputDimensionality"], DIMENSIONS)
        self.assertEqual(requests[0].headers["x-goog-api-key"], "synthetic-test-key")
        self.assertNotIn("synthetic-test-key", str(requests[0].url))

    def test_embed_failure_is_sanitized(self):
        e = GeminiEmbedder("synthetic-test-key", httpx.MockTransport(
            lambda r: httpx.Response(429, text="private provider diagnostic")))
        with self.assertRaisesRegex(KnowledgeError, "status 429") as caught:
            e.embed("question", query=True)
        self.assertNotIn("private", str(caught.exception))

    def test_missing_api_key(self):
        with self.assertRaises(KnowledgeError):
            GeminiEmbedder("")

    def test_search_requires_auth(self):
        self.assertEqual(TestClient(app).post("/api/knowledge/search",
                         json={"question": "scope"}).status_code, 401)

    def test_unknown_service_rejected_before_provider_call(self):
        class Repo:
            def catalog(self):
                return load_demo_catalog()
        app.dependency_overrides[current_actor] = lambda: Actor("test", Role.ENGINEER)
        app.dependency_overrides[repository] = lambda: Repo()
        try:
            with patch("app.knowledge_api.GeminiEmbedder") as embedder:
                result = TestClient(app).post("/api/knowledge/search",
                    json={"question": "scope", "service_codes": ["UNKNOWN"]})
                self.assertEqual(result.status_code, 422)
                embedder.assert_not_called()
        finally:
            app.dependency_overrides.clear()


@unittest.skipUnless(os.getenv("TEST_DATABASE_URL"), "Disposable test database required")
class KnowledgePostgresTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.repo = PostgresRepository(os.environ["TEST_DATABASE_URL"])
        cls.repo.initialize(seed_demo=True)
        cls.store = KnowledgeStore(cls.repo)
        cls.store.initialize()

    def setUp(self):
        # Never use DATABASE_URL here: this table cleanup is test-only.
        with self.repo.connect() as conn:
            conn.execute("TRUNCATE quotation_app.knowledge_chunks, "
                         "quotation_app.knowledge_documents")

    @staticmethod
    def embedder(vector=None):
        class Fake:
            def embed(self, text):
                return basis() if vector is None else vector
        return Fake()

    def test_vector_search_and_scope_filter(self):
        self.store.ingest([document(scope="scaffold-plan")], self.embedder())
        self.assertEqual(self.store.search(basis()), [])
        hit = self.store.search(basis(), ["scaffold-plan"])[0]
        self.assertEqual(hit["version"], "test-v1")
        self.assertEqual(hit["section"], "Scope")
        self.assertAlmostEqual(hit["similarity"], 1)

    def test_idempotent_data_and_changed_version_rejected(self):
        self.store.ingest([document()], self.embedder())
        self.store.ingest([document()], self.embedder())
        self.assertEqual(len(self.store.search(basis())), 1)
        with self.assertRaises(KnowledgeError):
            self.store.ingest([document(text="Changed without new version")], self.embedder())
        self.assertEqual(self.store.search(basis())[0]["text"], "Only a fictional test scope.")

    def test_new_version_activates_and_history_remains(self):
        self.store.ingest([document()], self.embedder())
        self.store.ingest([document("test-v2")], self.embedder())
        self.assertEqual(self.store.search(basis())[0]["version"], "test-v2")
        with self.repo.connect() as conn:
            self.assertEqual(conn.execute("SELECT count(*) FROM "
                "quotation_app.knowledge_documents").fetchone()[0], 2)

    def test_provider_failure_leaves_active_corpus(self):
        self.store.ingest([document()], self.embedder())
        class Broken:
            def embed(self, text):
                raise KnowledgeError("Synthetic provider failure")
        with self.assertRaises(KnowledgeError):
            self.store.ingest([document("test-v2")], Broken())
        self.assertEqual(self.store.search(basis())[0]["version"], "test-v1")

    def test_low_similarity_returns_no_evidence(self):
        self.store.ingest([document()], self.embedder())
        self.assertEqual(self.store.search(basis(1)), [])


if __name__ == "__main__":
    unittest.main()
