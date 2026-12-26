"""Bounded retrieval for explicit English/Hebrew compound questions.

Queries are original question spans, never generated answers or wider scopes.
Every search keeps the store's active-version, service-scope and score filters.
"""
import re


CLAUSE_BOUNDARY = re.compile(
    r"(?:\s*[,;]\s*|\s+)(?:and\s+(?=(?:do|does|is|are|can|may|must|should|"
    r"what|which|how|who|whether)\b)|ו(?=(?:האם|מה(?:ו|י)?|כמה|מי|איך|מתי|איזה|למה)\b))",
    re.IGNORECASE,
)


def retrieval_questions(question):
    """Keep the full question and at most two explicit interrogative spans.

    This narrow split improves candidate coverage, not semantic completeness.
    Unrecognized phrasing keeps the original single-query behavior. A second
    conjunction stays in the second span so no original clause is discarded.
    """
    parts = [part.strip() for part in CLAUSE_BOUNDARY.split(question, maxsplit=1)]
    if len(parts) != 2 or any(len(part) < 8 for part in parts):
        return [question]
    queries = []
    for query in [question, *parts]:
        if query not in queries:
            queries.append(query)
    return queries


def retrieve_question_sources(question, scopes, store, embedder):
    """Round-robin up to five unique chunks from at most three searches."""
    queries = retrieval_questions(question)
    ranked = [store.search(embedder.embed(query, query=True), scopes) for query in queries]
    selected, seen = [], set()
    for rank in range(max((len(rows) for rows in ranked), default=0)):
        for rows in ranked:
            if rank >= len(rows):
                continue
            source = rows[rank]
            key = source["chunk_id"]
            if key not in seen:
                selected.append(source)
                seen.add(key)
                if len(selected) == 5:
                    return selected, queries
    return selected, queries
