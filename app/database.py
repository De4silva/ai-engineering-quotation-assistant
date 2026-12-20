"""Transactional PostgreSQL adapter for a single fictional company.

Small-demo design: master data uses a singleton lock; a quotation's immutable
content revisions and audit events are stored as a typed JSONB aggregate.
All application writes go through this adapter. Not an event-sourcing platform.
"""
import argparse
import json
import os
from importlib.resources import files
from pydantic import TypeAdapter
import psycopg
from psycopg.types.json import Jsonb
from app.catalog import Catalog, Customer, Service, load_demo_catalog
from app.workflow import AuditEvent, QuoteRevision, QuoteWorkflow

SERVICES = TypeAdapter(tuple[Service, ...])
CUSTOMERS = TypeAdapter(tuple[Customer, ...])
REVISIONS = TypeAdapter(list[QuoteRevision])
AUDIT = TypeAdapter(list[AuditEvent])


def catalog_payload(catalog: Catalog) -> dict:
    return {"services": SERVICES.dump_python(catalog.services, mode="json"),
            "customers": CUSTOMERS.dump_python(catalog.customers, mode="json")}


def payload_catalog(payload: dict) -> Catalog:
    return Catalog(SERVICES.validate_python(payload["services"]),
                   CUSTOMERS.validate_python(payload["customers"]))


class PostgresRepository:
    def __init__(self, dsn: str):
        if not dsn:
            raise RuntimeError("DATABASE_URL is not configured")
        self.dsn = dsn

    @classmethod
    def from_environment(cls):
        dsn = os.getenv("DATABASE_URL", "")
        if dsn:
            return cls(dsn)
        required = ("PGHOST", "PGUSER", "PGDATABASE", "PGPASSWORD")
        if not all(os.getenv(name) for name in required):
            raise RuntimeError("Database connection environment is incomplete")
        # libpq consumes PGPASSWORD directly; never concatenate it into a URI.
        dsn = psycopg.conninfo.make_conninfo(
            host=os.environ["PGHOST"], user=os.environ["PGUSER"],
            dbname=os.environ["PGDATABASE"], port=os.getenv("PGPORT", "5432"),
            sslmode=os.getenv("PGSSLMODE", "require"))
        return cls(dsn)

    def connect(self):
        connection = psycopg.connect(self.dsn, connect_timeout=10)
        try:
            # Apply after connection for compatibility with session poolers.
            connection.execute("SET statement_timeout = '15s'")
            connection.execute("SET lock_timeout = '10s'")
        except Exception:
            connection.close()
            raise
        return connection

    def initialize(self, seed_demo: bool = False) -> None:
        sql = files("app").joinpath("data/schema.sql").read_text(encoding="utf-8")
        with self.connect() as conn:
            conn.execute(sql)
            conn.execute(files("app").joinpath("data/exports.sql").read_text(encoding="utf-8"))
            if seed_demo:
                conn.execute("INSERT INTO quotation_app.master_catalog(singleton, payload) "
                             "VALUES (true, %s) ON CONFLICT DO NOTHING",
                             (Jsonb(catalog_payload(load_demo_catalog())),))

    def catalog(self) -> Catalog:
        with self.connect() as conn:
            row = conn.execute("SELECT payload FROM quotation_app.master_catalog "
                               "WHERE singleton = true").fetchone()
            if not row:
                raise RuntimeError("Catalog is not initialized")
            return payload_catalog(row[0])

    def execute(self, operation: str, actor, quote_id: str | None = None, **kwargs) -> QuoteRevision:
        allowed = {"create", "set_discount", "refresh_prices", "submit", "approve",
                   "request_changes", "revise", "set_document"}
        if operation not in allowed:
            raise ValueError("Unsupported workflow operation")
        with self.connect() as conn:
            # Fixed lock order serializes demo master-data edits and makes profile
            # saving + quotation snapshot + audit one atomic transaction.
            master = conn.execute("SELECT payload FROM quotation_app.master_catalog "
                                  "WHERE singleton = true FOR UPDATE").fetchone()
            if not master:
                raise RuntimeError("Catalog is not initialized")
            workflow = QuoteWorkflow(payload_catalog(master[0]))
            if operation != "create":
                row = conn.execute("SELECT payload FROM quotation_app.quotations "
                                   "WHERE quote_id = %s FOR UPDATE", (quote_id,)).fetchone()
                if not row:
                    from app.workflow import WorkflowError
                    raise WorkflowError("Unknown quotation")
                workflow._versions[quote_id] = REVISIONS.validate_python(row[0]["revisions"])
                workflow._audit = AUDIT.validate_python(row[0]["audit"])
            method = getattr(workflow, operation)
            if operation == "create":
                result = method(actor, **kwargs)
            else:
                result = method(actor, quote_id=quote_id, **kwargs)
            payload = {
                "revisions": REVISIONS.dump_python(workflow._versions[result.quote_id], mode="json"),
                "audit": AUDIT.dump_python(list(workflow.audit), mode="json"),
            }
            conn.execute("INSERT INTO quotation_app.quotations(quote_id,current_revision,payload) "
                         "VALUES (%s,%s,%s) ON CONFLICT (quote_id) DO UPDATE SET "
                         "current_revision=EXCLUDED.current_revision,payload=EXCLUDED.payload,updated_at=now()",
                         (result.quote_id, result.revision, Jsonb(payload)))
            if operation == "set_discount" and kwargs.get("save_to_profile"):
                conn.execute("UPDATE quotation_app.master_catalog SET payload=%s WHERE singleton=true",
                             (Jsonb(catalog_payload(workflow.catalog)),))
            return result

    def read(self, quote_id: str, revision: int | None = None) -> tuple[QuoteRevision, list[AuditEvent]]:
        with self.connect() as conn:
            row = conn.execute("SELECT payload FROM quotation_app.quotations WHERE quote_id=%s",
                               (quote_id,)).fetchone()
            if not row:
                from app.workflow import WorkflowError
                raise WorkflowError("Unknown quotation")
            versions = REVISIONS.validate_python(row[0]["revisions"])
            if revision is not None and not 1 <= revision <= len(versions):
                from app.workflow import WorkflowError
                raise WorkflowError("Unknown revision")
            return (versions[-1] if revision is None else versions[revision - 1],
                    AUDIT.validate_python(row[0]["audit"]))

    def list_quotes(self) -> list[QuoteRevision]:
        with self.connect() as conn:
            rows = conn.execute("SELECT payload FROM quotation_app.quotations "
                                "ORDER BY updated_at DESC LIMIT 100").fetchall()
            return [REVISIONS.validate_python(row[0]["revisions"])[-1] for row in rows]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--init-demo", action="store_true", help="Initialize synthetic demo data")
    args = parser.parse_args()
    if not args.init_demo:
        parser.error("Use --init-demo explicitly for this educational database")
    PostgresRepository.from_environment().initialize(seed_demo=True)
    print(json.dumps({"schema": 1, "seed": "synthetic-demo", "status": "ready"}))
