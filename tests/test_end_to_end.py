"""Complete HTTP flow with real JWT verification and disposable PostgreSQL.

Google/Supabase HTTP providers are simulated. No production auth override or
credentials are used, and this is not evidence of a new live provider login.
"""
from datetime import datetime, timedelta, timezone
from email import policy
from email.parser import BytesParser
import hashlib
import json
import os
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from cryptography.hazmat.primitives.asymmetric import rsa
import httpx
import jwt
from fastapi.testclient import TestClient
from app.database import PostgresRepository
from app.drive import DriveClient
from app.main import app
from app.quotation_api import repository

DSN = os.getenv("TEST_DATABASE_URL", "")


@unittest.skipUnless(DSN, "Disposable TEST_DATABASE_URL required")
class EndToEndTests(unittest.TestCase):
    def test_signed_session_missing_decision_document_approval_pdf_and_drive(self):
        repo = PostgresRepository(DSN)
        repo.initialize()
        with repo.connect() as conn:
            conn.execute("TRUNCATE quotation_app.exports, quotation_app.quotations, quotation_app.master_catalog")
        repo.initialize(seed_demo=True)
        key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        issuer = "https://auth.synthetic.invalid"
        now = datetime.now(timezone.utc)
        def token(role):
            return jwt.encode({"sub": "synthetic-" + role, "iat": now,
                "exp": now + timedelta(minutes=10), "iss": issuer + "/auth/v1",
                "aud": "authenticated", "app_metadata": {"quotation_role": role}}, key, algorithm="RS256")
        def login_provider(url, **kwargs):
            role = kwargs["json"]["email"].split("@")[0]
            return httpx.Response(200, json={"access_token": token(role), "expires_in": 600,
                "refresh_token": "must-not-reach-browser"})
        file_id = "synthetic_e2e_drive_file_123"
        remote, requests = {}, []
        def drive_provider(request):
            requests.append((request.method, request.url.path))
            if request.url.host == "oauth2.googleapis.com":
                return httpx.Response(200, json={"access_token": "synthetic-drive-access"})
            if request.url.path.endswith("generateIds"):
                return httpx.Response(200, json={"ids": [file_id]})
            if request.method == "GET":
                return httpx.Response(200, json=remote) if remote else httpx.Response(404)
            message = BytesParser(policy=policy.default).parsebytes(
                b"Content-Type: " + request.headers["Content-Type"].encode() + b"\r\nMIME-Version: 1.0\r\n\r\n" + request.content)
            parts = list(message.iter_parts())
            metadata = json.loads(parts[0].get_payload(decode=True))
            payload = parts[1].get_payload(decode=True)
            remote.update(id=metadata["id"], mimeType=metadata["mimeType"], appProperties=metadata["appProperties"],
                md5Checksum=hashlib.md5(payload, usedforsecurity=False).hexdigest(), size=str(len(payload)), trashed=False)
            return httpx.Response(200, json=remote)
        drive = DriveClient("synthetic-client", "synthetic-secret", "synthetic-refresh", transport=httpx.MockTransport(drive_provider))
        app.dependency_overrides[repository] = lambda: repo
        client = TestClient(app)
        try:
            with patch.dict(os.environ, {"SUPABASE_URL": issuer, "SUPABASE_PUBLISHABLE_KEY": "synthetic-public"}), \
                 patch("app.auth.key_client", return_value=SimpleNamespace(get_signing_key_from_jwt=lambda t: SimpleNamespace(key=key.public_key()))), \
                 patch("app.quotation_api.httpx.post", side_effect=login_provider), \
                 patch("app.export_api.DriveClient.from_environment", return_value=drive):
                def session(role):
                    response = client.post("/api/session/login", json={"email": role + "@example.invalid", "password": "synthetic-test-only"})
                    self.assertEqual(response.status_code, 200)
                    self.assertNotIn("refresh_token", response.json())
                    return {"Authorization": "Bearer " + response.json()["access_token"]}
                engineer, admin = session("engineer"), session("administration")
                self.assertEqual(client.get("/api/session/me", headers=admin).json()["role"], "administration")
                created = client.post("/api/quotes", headers=engineer, json={"customer_id": "DEMO-005",
                    "project_name": "Synthetic signed-JWT E2E", "project_location": "Cloud CI",
                    "selections": [{"service_code": "SAF-001", "quantity": "1"}]})
                self.assertEqual(created.status_code, 201, created.text)
                q = created.json(); base = "/api/quotes/" + q["quote_id"]
                self.assertEqual(client.post(base + "/submit", headers=admin, json={"expected_revision": 1}).status_code, 409)
                q = client.post(base + "/discount", headers=admin, json={"expected_revision": 1, "group": "safety",
                    "discount": "0", "reason": "Explicit synthetic zero decision", "save_to_profile": False}).json()
                c = q["document"]
                q = client.post(base + "/document", headers=admin, json={"expected_revision": q["revision"],
                    "reason": "Reviewed synthetic Hebrew content", "issued_on": c["issued_on"], "validity_days": 30,
                    "terms_he": c["terms_he"], "lines": c["lines"]}).json()
                rev = q["revision"]
                self.assertEqual(client.post(base + "/submit", headers=admin, json={"expected_revision": rev}).status_code, 200)
                self.assertEqual(client.post(base + "/approve", headers=admin, json={"expected_revision": rev}).status_code, 403)
                self.assertEqual(client.post(base + "/approve", headers=engineer, json={"expected_revision": rev}).status_code, 200)
                pdf = client.get(base + f"/document.pdf?expected_revision={rev}&draft=false", headers=admin)
                self.assertEqual(pdf.status_code, 200)
                self.assertTrue(pdf.content.startswith(b"%PDF-"))
                self.assertEqual(client.get(base, headers=admin).json()["totals"]["total"], "944.00")
                first = client.post(base + "/export-drive", headers=admin, json={"expected_revision": rev})
                self.assertEqual(first.status_code, 200, first.text)
                second = client.post(base + "/export-drive", headers=admin, json={"expected_revision": rev})
                self.assertTrue(second.json()["reused"])
                self.assertEqual(first.json()["file_id"], second.json()["file_id"])
                self.assertEqual(sum(method == "POST" and "upload" in path for method,path in requests), 1)
                self.assertEqual(sum(e.action == "exported_to_drive" for e in repo.read(q["quote_id"])[1]), 1)
                client.post(base + "/revise", headers=admin, json={"expected_revision": rev, "reason": "Synthetic change"})
                self.assertEqual(client.post(base + "/export-drive", headers=admin, json={"expected_revision": rev}).status_code, 409)
        finally:
            app.dependency_overrides.clear()
