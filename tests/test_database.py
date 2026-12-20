"""Integration tests use only TEST_DATABASE_URL, never a production DSN."""
import os
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal as D
from threading import Barrier
import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from app.catalog import Selection
from app.database import PostgresRepository
from app.main import app
from app.auth import current_actor
from app.quotation_api import repository
from app.workflow import Actor, Role, WorkflowError

ENGINEER = Actor("engineer-db-test", Role.ENGINEER)
ADMIN = Actor("admin-db-test", Role.ADMINISTRATION)
DSN = os.getenv("TEST_DATABASE_URL", "")


@unittest.skipUnless(DSN, "TEST_DATABASE_URL required for PostgreSQL integration")
class DatabaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.repo = PostgresRepository(DSN)
        cls.repo.initialize()

    def setUp(self):
        # This test DSN points to a disposable CI database.
        with self.repo.connect() as conn:
            conn.execute("TRUNCATE quotation_app.exports, quotation_app.quotations, quotation_app.master_catalog")
        self.repo.initialize(seed_demo=True)

    def create(self, customer="DEMO-001", service="SCF-001"):
        return self.repo.execute("create", ENGINEER, customer_id=customer,
            project_name="Synthetic Test", project_location="Demo Location",
            selections=(Selection(service, D("1")),))

    def test_snapshot_survives_new_repository_instance(self):
        q = self.create()
        fresh = PostgresRepository(DSN)
        read, events = fresh.read(q.quote_id)
        self.assertEqual(read.totals().total, D("1144.60"))
        self.assertEqual(events[0].actor_id, ENGINEER.user_id)
        self.assertEqual(fresh.list_quotes()[0].quote_id, q.quote_id)

    def test_document_revision_roundtrip_and_audit(self):
        q = self.create()
        content = q.document
        self.repo.execute("set_document", ADMIN, q.quote_id, expected_revision=1,
            issued_on=content.issued_on, validity_days=45, terms_he=content.terms_he,
            document_lines=content.lines, reason="Reviewed demo wording")
        latest, events = PostgresRepository(DSN).read(q.quote_id)
        self.assertEqual(latest.document.validity_days, 45)
        self.assertEqual(latest.revision, 2)
        self.assertEqual(events[-1].action, "document_changed")
        old, _ = self.repo.read(q.quote_id, 1)
        self.assertEqual(old.document.validity_days, 30)

    def test_profile_save_atomic_with_quote_and_audit(self):
        q = self.create()
        updated = self.repo.execute("set_discount", ADMIN, q.quote_id,
            expected_revision=1, group="scaffolding", discount=D("12"),
            reason="New demo agreement", save_to_profile=True)
        self.assertEqual(updated.revision, 2)
        self.assertEqual(self.repo.catalog().customer("DEMO-001").discount_for("scaffolding"), D("12"))
        old, _ = self.repo.read(q.quote_id, 1)
        self.assertEqual(old.lines[0].discount, D("3"))
        latest, events = self.repo.read(q.quote_id)
        self.assertEqual(latest.lines[0].discount, D("12"))
        self.assertTrue(events[-1].saved_to_profile)

    def test_failure_does_not_change_database(self):
        q = self.create()
        with patch("app.workflow.QuoteWorkflow._event", side_effect=RuntimeError("Simulated failure")):
            with self.assertRaises(RuntimeError):
                self.repo.execute("set_discount", ADMIN, q.quote_id,
                    expected_revision=1, group="scaffolding", discount=D("12"),
                    reason="Must roll back", save_to_profile=True)
        self.assertEqual(self.repo.read(q.quote_id)[0].revision, 1)
        self.assertEqual(self.repo.catalog().customer("DEMO-001").discount_for("scaffolding"), D("3"))

    def test_concurrent_edit_rejects_one_stale_revision(self):
        q = self.create()
        barrier = Barrier(2)
        def change(rate):
            barrier.wait()
            try:
                self.repo.execute("set_discount", ADMIN, q.quote_id, expected_revision=1,
                    group="scaffolding", discount=D(rate), reason="Concurrent test")
                return "updated"
            except WorkflowError:
                return "stale"
        with ThreadPoolExecutor(max_workers=2) as executor:
            results = list(executor.map(change, ("10", "12")))
        self.assertCountEqual(results, ["updated", "stale"])
        self.assertEqual(self.repo.read(q.quote_id)[0].revision, 2)

    def test_complete_review_and_revision_roundtrip(self):
        q = self.create()
        self.repo.execute("submit", ADMIN, q.quote_id, expected_revision=1)
        self.repo.execute("approve", ENGINEER, q.quote_id, expected_revision=1)
        approved, _ = self.repo.read(q.quote_id)
        self.assertEqual(approved.approved_by, ENGINEER.user_id)
        self.repo.execute("revise", ADMIN, q.quote_id, expected_revision=1, reason="Revision")
        self.assertIsNone(self.repo.read(q.quote_id)[0].approved_by)
        self.assertEqual(self.repo.read(q.quote_id, 1)[0].approved_by, ENGINEER.user_id)

    def test_authenticated_api_workflow_and_role_enforcement(self):
        app.dependency_overrides[repository] = lambda: self.repo
        app.dependency_overrides[current_actor] = lambda: ENGINEER
        client = TestClient(app)
        try:
            self.assertEqual(len(client.get("/api/workspace").json()["services"]), 15)
            response = client.post("/api/quotes", json={"customer_id": "DEMO-001",
                "project_name": "API demo", "project_location": "Demo",
                "selections": [{"service_code": "SCF-001", "quantity": "1"}]})
            self.assertEqual(response.status_code, 201, response.text)
            quote_id = response.json()["quote_id"]
            app.dependency_overrides[current_actor] = lambda: ADMIN
            self.assertEqual(client.post(f"/api/quotes/{quote_id}/approve",
                json={"expected_revision": 1}).status_code, 403)
            self.assertEqual(client.post(f"/api/quotes/{quote_id}/submit",
                json={"expected_revision": 1}).status_code, 200)
            app.dependency_overrides[current_actor] = lambda: ENGINEER
            self.assertEqual(client.post(f"/api/quotes/{quote_id}/approve",
                json={"expected_revision": 1}).status_code, 200)
            read = client.get(f"/api/quotes/{quote_id}").json()
            self.assertEqual(read["lines"][0]["net_total"], "970.00")
            self.assertEqual(read["approved_by"], ENGINEER.user_id)
        finally:
            app.dependency_overrides.clear()


class ApiBoundaryTests(unittest.TestCase):
    def test_workflow_never_accepts_anonymous_role_spoofing(self):
        client = TestClient(app)
        response = client.post("/api/quotes", json={"role": "engineer",
            "customer_id": "DEMO-001", "project_name": "X", "project_location": "X",
            "selections": [{"service_code": "SCF-001", "quantity": "1"}]})
        self.assertEqual(response.status_code, 401)
