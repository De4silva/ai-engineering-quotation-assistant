from dataclasses import replace
from decimal import Decimal as D
import hashlib
import json
import os
import unittest
from unittest.mock import patch
import httpx
from fastapi.testclient import TestClient
from app.auth import current_actor
from app.catalog import Selection, load_demo_catalog
from app.database import PostgresRepository
from app.drive import DriveClient, DriveError, DriveConfigurationError
from app.export_service import ExportService, require_approved
from app.main import app
from app.quotation_api import repository
from app.workflow import Actor, Role, QuoteWorkflow, WorkflowError

ADMIN = Actor("export-admin-test", Role.ADMINISTRATION)
ENGINEER = Actor("export-engineer-test", Role.ENGINEER)
FILE_ID = "synthetic_file_id_12345"
PAYLOAD = b"%PDF-synthetic-fixture"
PROPERTIES = {"quotation_id": "synthetic", "revision": "1", "sha256": hashlib.sha256(PAYLOAD).hexdigest()}


def artifact(payload=PAYLOAD, properties=PROPERTIES):
    return {"id": FILE_ID, "mimeType": "application/pdf", "appProperties": properties,
        "md5Checksum": hashlib.md5(payload, usedforsecurity=False).hexdigest(), "size": str(len(payload)), "trashed": False}


class DriveTests(unittest.TestCase):
    def client(self, handler):
        def requests(request):
            if request.url.host == "oauth2.googleapis.com":
                return httpx.Response(200, json={"access_token": "synthetic-access-token"})
            return handler(request)
        return DriveClient("synthetic-client", "synthetic-secret", "synthetic-refresh", transport=httpx.MockTransport(requests))

    def test_new_upload_uses_related_multipart_and_reserved_id(self):
        seen=[]
        def handler(request):
            seen.append(request)
            if request.method == "GET": return httpx.Response(404)
            self.assertIn("multipart/related", request.headers["Content-Type"])
            self.assertIn(FILE_ID.encode(), request.content)
            self.assertIn(PAYLOAD, request.content)
            self.assertEqual(request.url.params["uploadType"], "multipart")
            return httpx.Response(200,json=artifact())
        result=self.client(handler).upload_pdf(FILE_ID,"synthetic.pdf",PAYLOAD,PROPERTIES)
        self.assertEqual(len(seen),2)
        self.assertEqual(result["url"],"https://drive.google.com/file/d/"+FILE_ID+"/view")
        self.assertTrue(all("synthetic-secret" not in str(r.url) for r in seen))

    def test_retry_existing_matching_artifact_performs_no_post(self):
        seen=[]
        def handler(request):
            seen.append(request.method)
            return httpx.Response(200,json=artifact())
        self.client(handler).upload_pdf(FILE_ID,"x.pdf",PAYLOAD,PROPERTIES)
        self.assertEqual(seen,["GET"])

    def test_conflict_reconciles_exact_reserved_artifact(self):
        responses=iter([httpx.Response(404),httpx.Response(409),httpx.Response(200,json=artifact())])
        self.client(lambda r:next(responses)).upload_pdf(FILE_ID,"x.pdf",PAYLOAD,PROPERTIES)

    def test_mismatch_never_overwrites(self):
        for changes in ({"md5Checksum":"wrong"},{"appProperties":{}},{"trashed":True},{"mimeType":"text/plain"}):
            with self.subTest(changes=changes),self.assertRaises(DriveError):
                self.client(lambda r:httpx.Response(200,json={**artifact(),**changes})).upload_pdf(FILE_ID,"x.pdf",PAYLOAD,PROPERTIES)

    def test_errors_are_sanitized(self):
        for code in (401,403,429,500):
            with self.subTest(code=code),self.assertRaises(DriveError) as caught:
                self.client(lambda r:httpx.Response(code,text="private-provider-details")).generate_id()
            self.assertNotIn("private-provider-details",str(caught.exception))
        with self.assertRaises(DriveError):
            self.client(lambda r: (_ for _ in ()).throw(httpx.ReadTimeout("synthetic"))).generate_id()

    def test_generated_id_and_config_validation(self):
        self.assertEqual(self.client(lambda r:httpx.Response(200,json={"ids":[FILE_ID]})).generate_id(),FILE_ID)
        with self.assertRaises(DriveError):
            self.client(lambda r:httpx.Response(200,json={"ids":["../../bad"]})).generate_id()
        with self.assertRaises(DriveConfigurationError): DriveClient("","x","y")
        with self.assertRaises(DriveConfigurationError): DriveClient("x","y","z",folder_id="../../bad")

    def test_role_revision_and_current_approval_gate(self):
        flow=QuoteWorkflow(load_demo_catalog())
        q=flow.create(ENGINEER,"DEMO-001","Synthetic","Site",(Selection("SCF-001",D("1")),))
        with self.assertRaises(WorkflowError): require_approved(q,ADMIN,1)
        flow.submit(ADMIN,q.quote_id,1);q=flow.approve(ENGINEER,q.quote_id,1)
        with self.assertRaises(PermissionError): require_approved(q,ENGINEER,1)
        with self.assertRaises(WorkflowError): require_approved(q,ADMIN,2)
        require_approved(q,ADMIN,1)

    def test_api_auth_role_and_configuration(self):
        client=TestClient(app)
        url="/api/quotes/00000000-0000-4000-8000-000000000001/export-drive"
        self.assertEqual(client.post(url,json={"expected_revision":1}).status_code,401)
        app.dependency_overrides[current_actor]=lambda:ENGINEER
        app.dependency_overrides[repository]=lambda:object()
        try:
            self.assertEqual(client.post(url,json={"expected_revision":1}).status_code,403)
            self.assertEqual(client.get("/api/integrations/drive").status_code,403)
            app.dependency_overrides[current_actor]=lambda:ADMIN
            with patch.dict(os.environ,{"GOOGLE_DRIVE_CLIENT_ID":"","GOOGLE_DRIVE_CLIENT_SECRET":"","GOOGLE_DRIVE_REFRESH_TOKEN":""}):
                self.assertFalse(client.get("/api/integrations/drive").json()["configured"])
                self.assertEqual(client.post(url,json={"expected_revision":1}).status_code,503)
        finally: app.dependency_overrides.clear()


DSN=os.getenv("TEST_DATABASE_URL","")


@unittest.skipUnless(DSN,"Disposable TEST_DATABASE_URL required")
class ExportDatabaseTests(unittest.TestCase):
    def setUp(self):
        self.repo=PostgresRepository(DSN);self.repo.initialize()
        with self.repo.connect() as conn:
            conn.execute("TRUNCATE quotation_app.exports, quotation_app.quotations, quotation_app.master_catalog")
        self.repo.initialize(seed_demo=True)
        self.q=self.repo.execute("create",ENGINEER,customer_id="DEMO-001",project_name="Export test",project_location="Synthetic",
            selections=(Selection("SCF-001",D("1")),))
        self.repo.execute("submit",ADMIN,self.q.quote_id,expected_revision=1)
        self.repo.execute("approve",ENGINEER,self.q.quote_id,expected_revision=1)

    def test_pending_id_and_bytes_survive_failure_and_retry_without_duplicates(self):
        calls=[]
        class FakeDrive:
            fail=True
            def generate_id(self): calls.append("generate");return FILE_ID
            def upload_pdf(self,file_id,filename,payload,properties):
                calls.append((file_id,hashlib.sha256(payload).hexdigest()))
                if self.fail: raise DriveError("Synthetic ambiguous provider failure")
                return {"file_id":file_id,"url":"https://drive.google.com/file/d/"+file_id+"/view"}
        drive=FakeDrive();service=ExportService(self.repo,drive)
        with self.assertRaises(DriveError):service.export(ADMIN,self.q.quote_id,1)
        with self.repo.connect() as conn:
            self.assertEqual(conn.execute("SELECT status FROM quotation_app.exports").fetchone()[0],"pending")
        drive.fail=False
        result=service.export(ADMIN,self.q.quote_id,1)
        self.assertFalse(result["reused"])
        self.assertTrue(service.export(ADMIN,self.q.quote_id,1)["reused"])
        self.assertEqual(calls.count("generate"),1)
        self.assertEqual(calls[1],calls[2])
        _,audit=self.repo.read(self.q.quote_id)
        self.assertEqual(sum(e.action=="exported_to_drive" for e in audit),1)
        self.repo.execute("revise",ADMIN,self.q.quote_id,expected_revision=1,reason="New version")
        with self.assertRaises(WorkflowError):service.export(ADMIN,self.q.quote_id,1)
        self.assertEqual(len(calls),3)
