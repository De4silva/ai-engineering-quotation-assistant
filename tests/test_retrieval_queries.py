import unittest
from app.retrieval_queries import retrieval_questions, retrieve_question_sources


class RetrievalQuestionsTests(unittest.TestCase):
    def test_both_question_topics_get_queries_without_generated_facts(self):
        for question, second in [
            ("בהצעת מחיר לתוכנית מעקה, האם הלקוח רואה את פירוט ההנחה הפנימי, והאם הכמות היא אורך המעקה במטרים?",
             "האם הכמות היא אורך המעקה במטרים?"),
            ("Does the customer see internal discounts, and is railing quantity length in metres?",
             "is railing quantity length in metres?"),
        ]:
            with self.subTest(question=question):
                queries = retrieval_questions(question)
                self.assertEqual(queries[0], question)
                self.assertEqual(queries[2], second)
                self.assertEqual(len(queries), 3)
                self.assertTrue(all(q in question for q in queries))

    def test_simple_scope_and_noninterrogative_conjunction_stay_single_query(self):
        for question in ["What is included?", "מה כלול בתכנית מעקה?",
                         "Describe included scope and exclusions."]:
            self.assertEqual(retrieval_questions(question), [question])

    def test_more_clauses_are_retained_within_three_query_limit(self):
        question = "What is included, and who approves, and what is excluded?"
        queries = retrieval_questions(question)
        self.assertEqual(len(queries), 3)
        self.assertIn("and what is excluded?", queries[2])

    def test_merged_search_keeps_unit_fact_and_deduplicates_without_widening_scope(self):
        question = "Does the customer see discounts, and is railing quantity metres?"
        calls = []
        class Embedder:
            def embed(self, text, *, query):
                calls.append(("embed", text, query))
                return text
        def chunk(cid):
            return {"chunk_id": cid, "document_id": cid}
        class Store:
            def search(self, vector, scopes):
                calls.append(("search", vector, scopes))
                if vector.startswith("is railing"):
                    return [chunk("railing-unit"), chunk("pricing")]
                return [chunk("pricing"), chunk("terms"), chunk("workflow"),
                        chunk("discounts"), chunk("railing-exclusions")]
        scopes = {"railing-plan"}
        sources, queries = retrieve_question_sources(question, scopes, Store(), Embedder())
        ids = [s["chunk_id"] for s in sources]
        self.assertEqual(ids[:2], ["pricing", "railing-unit"])
        self.assertEqual(len(ids), 5)
        self.assertEqual(len(set(ids)), 5)
        self.assertEqual(len([c for c in calls if c[0] == "embed"]), 3)
        self.assertTrue(all(c[2] is scopes for c in calls if c[0] == "search"))
        self.assertEqual(queries[0], question)
