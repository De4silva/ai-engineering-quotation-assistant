"""Disposable Compose acceptance only; never connect this script to managed data."""
import json
import os
import sys
from decimal import Decimal as D
from pathlib import Path
import httpx
from psycopg.conninfo import conninfo_to_dict
from app.catalog import Selection
from app.database import PostgresRepository
from app.knowledge import KnowledgeStore, SourceDocument, DIMENSIONS
from app.pdf_document import render_document
from app.workflow import Actor, Role, Status


def main():
    if os.getenv("COMPOSE_DISPOSABLE_SMOKE") != "1":
        raise SystemExit("Explicit disposable Compose opt-in required")
    repo = PostgresRepository.from_environment()
    connection = conninfo_to_dict(repo.dsn)
    if (connection.get("host"), connection.get("dbname"), connection.get("user")) != (
            "db", "quotation_demo", "quotation"):
        raise SystemExit("Only the isolated Compose database is permitted")
    with httpx.Client(base_url="http://127.0.0.1:8080", timeout=10) as client:
        assert client.get("/health").status_code == 200
        assert client.get("/api/workspace").status_code == 401
    marker = Path("/tmp/quotation-compose-acceptance.json")
    if len(sys.argv) > 1 and sys.argv[1] == "verify":
        expected = json.loads(marker.read_text())
        q, audit = repo.read(expected["quote_id"])
        assert q.status == Status.APPROVED and q.revision == expected["revision"]
        assert str(q.totals().total) == "3726.44"
        assert len(audit) == expected["audit_events"]
        assert render_document(q, draft=False).startswith(b"%PDF-")
        print(json.dumps({"restart_persistence": "passed", **expected}))
        return
    engineer, admin = Actor("compose-engineer", Role.ENGINEER), Actor("compose-admin", Role.ADMINISTRATION)
    q = repo.execute("create", engineer, customer_id="DEMO-001",
        project_name="Synthetic Compose acceptance", project_location="Cloud-only demo",
        selections=(Selection("SCF-001", D("2")), Selection("SAF-001", D("1")), Selection("CON-001", D("1.5"))))
    q = repo.execute("set_discount", admin, q.quote_id, expected_revision=q.revision,
        group="scaffolding", discount=D("5"), reason="Synthetic CI fixture")
    c = q.document
    q = repo.execute("set_document", admin, q.quote_id, expected_revision=q.revision,
        issued_on=c.issued_on, validity_days=30, terms_he=c.terms_he,
        document_lines=c.lines, reason="Reviewed synthetic document")
    repo.execute("submit", admin, q.quote_id, expected_revision=q.revision)
    q = repo.execute("approve", engineer, q.quote_id, expected_revision=q.revision)
    assert str(q.totals().total) == "3726.44"
    assert render_document(q, draft=False).startswith(b"%PDF-")
    class SyntheticEmbedder:
        def embed(self, text, **kwargs):
            return [1.0] + [0.0] * (DIMENSIONS - 1)
    store = KnowledgeStore(repo)
    source = SourceDocument(document_id="compose-smoke", version="ci-v1", title="Synthetic CI",
        scope_key="global", text="## Scope\nSynthetic Compose retrieval fixture only.", synthetic_demo=True)
    store.ingest((source,), SyntheticEmbedder())
    evidence = store.search(SyntheticEmbedder().embed("scope"), scope_keys=["global"])
    assert evidence and evidence[0]["document_id"] == "compose-smoke"
    _, audit = repo.read(q.quote_id)
    result = {"quote_id": q.quote_id, "revision": q.revision, "audit_events": len(audit)}
    marker.write_text(json.dumps(result))
    print(json.dumps({"compose_workflow_pdf_vector": "passed", "external_model": "not_called", **result}))


if __name__ == "__main__":
    main()
