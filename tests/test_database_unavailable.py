"""Connection failures must be safe JSON, including read-only workspace routes."""
import unittest
from unittest.mock import Mock
import psycopg
from fastapi.testclient import TestClient
from app.main import app
from app.auth import current_actor
from app.quotation_api import repository
from app.workflow import Actor, Role


class DatabaseUnavailableTests(unittest.TestCase):
    def setUp(self):
        self.previous_overrides = dict(app.dependency_overrides)
        self.repo = Mock()
        for name in ("catalog", "list_quotes", "read"):
            getattr(self.repo, name).side_effect = psycopg.OperationalError(
                "password authentication failed; private-host private-user private-password")
        app.dependency_overrides[repository] = lambda: self.repo
        app.dependency_overrides[current_actor] = lambda: Actor("synthetic-test-user", Role.ADMINISTRATION)
        self.client = TestClient(app)

    def tearDown(self):
        app.dependency_overrides.clear()
        app.dependency_overrides.update(self.previous_overrides)

    def test_workspace_list_and_read_return_safe_json_on_connection_failure(self):
        for path in ("/api/workspace", "/api/quotes",
                     "/api/quotes/00000000-0000-4000-8000-000000000001"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 503)
                self.assertEqual(response.headers["content-type"], "application/json")
                self.assertIn("temporarily unavailable", response.json()["detail"])
                self.assertNotIn("private-", response.text)
                self.assertNotIn("password authentication", response.text)

    def test_health_is_liveness_not_database_readiness(self):
        self.assertEqual(self.client.get("/health").status_code, 200)
        self.repo.catalog.assert_not_called()

    def test_unavailable_database_does_not_bypass_sign_in(self):
        del app.dependency_overrides[current_actor]
        self.assertEqual(self.client.get("/api/quotes").status_code, 401)
        self.repo.list_quotes.assert_not_called()
