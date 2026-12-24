"""Versioned synthetic knowledge; text retrieval is never financial authority."""
import hashlib
import json
import math
import os
import re
from dataclasses import dataclass
from importlib.resources import files
import httpx
from pydantic import BaseModel, ConfigDict, Field

EMBEDDING_MODEL = "gemini-embedding-001"
DIMENSIONS = 768


class KnowledgeError(RuntimeError):
    def __init__(self, message, *, code=None):
        super().__init__(message)
        self.code = code


class SourceDocument(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    document_id: str = Field(pattern=r"^[a-z0-9-]+$")
    version: str = Field(min_length=1, max_length=80)
    title: str = Field(min_length=1)
    scope_key: str
    text: str = Field(min_length=1)
    synthetic_demo: bool


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    document_id: str
    version: str
    title: str
    scope_key: str
    section: str
    text: str


def load_sources() -> tuple[SourceDocument, ...]:
    raw = json.loads(files("app").joinpath("data/knowledge.json").read_text(encoding="utf-8"))
    docs = tuple(SourceDocument.model_validate(d) for d in raw)
    if not docs or len({d.document_id for d in docs}) != len(docs):
        raise ValueError("Knowledge corpus needs unique document identifiers")
    if not all(d.synthetic_demo for d in docs):
        raise ValueError("Only synthetic demo sources are permitted")
    return docs


def chunk_document(doc: SourceDocument, max_words=420, overlap=60) -> tuple[Chunk, ...]:
    # Word windows approximate 400-700 tokens; short sections are kept intact.
    # This is not a model-token count, and never truncates source content.
    if not 0 <= overlap < max_words or max_words < 1:
        raise ValueError("Invalid chunk window")
    chunks = []
    section, body = "Overview", []
    def emit():
        words = " ".join(body).split()
        start, part = 0, 0
        while start < len(words):
            text = " ".join(words[start:start + max_words])
            key = f"{doc.document_id}:{doc.version}:{section}:{part}:{text}"
            cid = hashlib.sha256(key.encode()).hexdigest()
            chunks.append(Chunk(cid, doc.document_id, doc.version, doc.title,
                                doc.scope_key, section, text))
            if start + max_words >= len(words):
                break
            start += max_words - overlap
            part += 1
    for line in doc.text.splitlines():
        if line.startswith("## "):
            emit()
            section, body = line[3:].strip(), []
        else:
            body.append(line)
    emit()
    return tuple(chunks)


def normalize_vector(values) -> list[float]:
    if not isinstance(values, (list, tuple)) or len(values) != DIMENSIONS:
        raise KnowledgeError("Embedding dimension mismatch")
    try:
        vector = [float(v) for v in values]
    except (TypeError, ValueError, OverflowError):
        raise KnowledgeError("Invalid embedding values") from None
    if not all(math.isfinite(v) for v in vector):
        raise KnowledgeError("Nonfinite embedding")
    norm = math.sqrt(sum(v * v for v in vector))
    if not math.isfinite(norm) or norm <= 0:
        raise KnowledgeError("Invalid embedding norm")
    return [v / norm for v in vector]


def vector_literal(values) -> str:
    return "[" + ",".join(str(v) for v in normalize_vector(values)) + "]"


class GeminiEmbedder:
    """One bounded request per text. Keys are headers, never URL parameters."""
    def __init__(self, api_key: str | None = None, transport=None, *, budget=None):
        self.key = api_key if api_key is not None else os.getenv("GEMINI_API_KEY", "")
        if not self.key:
            raise KnowledgeError("GEMINI_API_KEY is not configured")
        self.transport = transport
        self.budget = budget

    def embed(self, text: str, *, query=False) -> list[float]:
        if not text.strip() or len(text) > 20000:
            raise ValueError("Embedding text is empty or too long")
        body = {"model": "models/" + EMBEDDING_MODEL,
                "content": {"parts": [{"text": text}]},
                "taskType": "RETRIEVAL_QUERY" if query else "RETRIEVAL_DOCUMENT",
                "outputDimensionality": DIMENSIONS}
        def request():
            with httpx.Client(transport=self.transport, timeout=15) as client:
                response = client.post(
                    "https://generativelanguage.googleapis.com/v1beta/models/"
                    + EMBEDDING_MODEL + ":embedContent",
                    headers={"x-goog-api-key": self.key}, json=body)
            if response.status_code != 200:
                raise KnowledgeError(f"Embedding provider returned status {response.status_code}",
                                     code=response.status_code)
            return normalize_vector(response.json()["embedding"]["values"])
        try:
            return self.budget.run(request) if self.budget is not None else request()
        except (httpx.HTTPError, KeyError, TypeError, ValueError):
            raise KnowledgeError("Embedding service failed or returned invalid data") from None


class KnowledgeStore:
    def __init__(self, repository):
        self.repository = repository

    @staticmethod
    def configure(conn):
        conn.execute("SET LOCAL search_path = quotation_app, extensions, public")

    def initialize(self):
        with self.repository.connect() as conn:
            self.configure(conn)
            conn.execute(files("app").joinpath("data/knowledge.sql").read_text())

    def ingest(self, docs, embedder):
        docs = tuple(docs)
        if not docs or len({d.document_id for d in docs}) != len(docs):
            raise ValueError("Ingestion needs unique documents")
        # Build all vectors before transaction/activation. Partial provider failures
        # leave the currently active corpus unchanged.
        prepared = []
        for doc in docs:
            if not doc.synthetic_demo:
                raise ValueError("Only synthetic demo sources are permitted")
            digest = hashlib.sha256(doc.model_dump_json().encode()).hexdigest()
            chunks = chunk_document(doc)
            if not chunks:
                raise ValueError("Empty knowledge document")
            prepared.append((doc, digest, [(c, vector_literal(
                embedder.embed(doc.title + "\n" + c.section + "\n" + c.text))) for c in chunks]))
        with self.repository.connect() as conn:
            self.configure(conn)
            conn.execute("SELECT pg_advisory_xact_lock(63218401)")
            for doc, digest, chunks in prepared:
                existing = conn.execute(
                    "SELECT content_hash FROM quotation_app.knowledge_documents "
                    "WHERE document_id=%s AND version=%s", (doc.document_id, doc.version)).fetchone()
                if existing and existing[0] != digest:
                    raise KnowledgeError("Source changed without a new document version")
                conn.execute("INSERT INTO quotation_app.knowledge_documents "
                    "(document_id,version,content_hash,active) VALUES (%s,%s,%s,false) "
                    "ON CONFLICT DO NOTHING", (doc.document_id, doc.version, digest))
                for chunk, vector in chunks:
                    conn.execute("INSERT INTO quotation_app.knowledge_chunks "
                        "(chunk_id,document_id,version,title,scope_key,section,content,model,embedding) "
                        "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s::vector) ON CONFLICT DO NOTHING",
                        (chunk.chunk_id, doc.document_id, doc.version, doc.title, doc.scope_key,
                         chunk.section, chunk.text, EMBEDDING_MODEL, vector))
            conn.execute("UPDATE quotation_app.knowledge_documents SET active=false")
            for doc, _, _ in prepared:
                conn.execute("UPDATE quotation_app.knowledge_documents SET active=true "
                             "WHERE document_id=%s AND version=%s", (doc.document_id, doc.version))
        return sum(len(chunks) for _, _, chunks in prepared)

    def search(self, vector, scope_keys=(), limit=5, min_similarity=0.55):
        if not 1 <= limit <= 5 or not 0 <= min_similarity <= 1:
            raise ValueError("Invalid retrieval limits")
        scopes = sorted(set(scope_keys) | {"global"})
        literal = vector_literal(vector)
        with self.repository.connect() as conn:
            self.configure(conn)
            rows = conn.execute("""
                SELECT c.chunk_id,c.document_id,c.version,c.title,c.scope_key,c.section,
                       c.content, 1 - (c.embedding <=> %s::vector) AS similarity
                FROM quotation_app.knowledge_chunks c
                JOIN quotation_app.knowledge_documents d USING(document_id,version)
                WHERE d.active AND c.model=%s AND c.scope_key=ANY(%s)
                  AND 1 - (c.embedding <=> %s::vector) >= %s
                ORDER BY c.embedding <=> %s::vector,c.chunk_id LIMIT %s
                """, (literal, EMBEDDING_MODEL, scopes, literal,
                      min_similarity, literal, limit)).fetchall()
        return [{"chunk_id": r[0], "document_id": r[1], "version": r[2],
                 "title": r[3], "scope_key": r[4], "section": r[5],
                 "text": r[6], "similarity": float(r[7])} for r in rows]


if __name__ == "__main__":
    import argparse
    from app.database import PostgresRepository
    parser = argparse.ArgumentParser()
    parser.add_argument("--init", action="store_true")
    parser.add_argument("--ingest-demo", action="store_true")
    args = parser.parse_args()
    if not (args.init or args.ingest_demo):
        parser.error("Use --init or --ingest-demo explicitly")
    store = KnowledgeStore(PostgresRepository.from_environment())
    if args.init:
        store.initialize()
    if args.ingest_demo:
        count = store.ingest(load_sources(), GeminiEmbedder())
        print(json.dumps({"ingested_chunks": count, "model": EMBEDDING_MODEL}))
