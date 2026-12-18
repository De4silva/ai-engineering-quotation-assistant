-- Private RAG tables; additive initialization, no quotation data changes.
CREATE SCHEMA IF NOT EXISTS extensions;
CREATE EXTENSION IF NOT EXISTS vector WITH SCHEMA extensions;
CREATE TABLE IF NOT EXISTS quotation_app.knowledge_documents (
    document_id text NOT NULL,
    version text NOT NULL,
    content_hash text NOT NULL,
    active boolean NOT NULL DEFAULT false,
    PRIMARY KEY(document_id,version)
);
CREATE UNIQUE INDEX IF NOT EXISTS knowledge_one_active_version
ON quotation_app.knowledge_documents(document_id) WHERE active;
CREATE TABLE IF NOT EXISTS quotation_app.knowledge_chunks (
    chunk_id text PRIMARY KEY,
    document_id text NOT NULL,
    version text NOT NULL,
    title text NOT NULL,
    scope_key text NOT NULL,
    section text NOT NULL,
    content text NOT NULL,
    model text NOT NULL,
    embedding vector(768) NOT NULL,
    FOREIGN KEY(document_id,version)
      REFERENCES quotation_app.knowledge_documents(document_id,version)
);
REVOKE ALL ON quotation_app.knowledge_documents,quotation_app.knowledge_chunks FROM PUBLIC;
