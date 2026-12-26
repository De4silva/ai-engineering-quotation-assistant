from dataclasses import replace
from datetime import date
from decimal import Decimal as D
from io import BytesIO
import unittest
from unittest.mock import patch
from pydantic import TypeAdapter
from pypdf import PdfReader
from fastapi.testclient import TestClient
from app.catalog import Selection, load_demo_catalog
from app.document_content import DocumentError, DocumentLine, validate_document
from app.workflow import Actor, Role, QuoteWorkflow, QuoteRevision, WorkflowError
from app.pdf_document import quantity_text, render_document
from app.main import app
from app.auth import current_actor
from app.quotation_api import repository

ENGINEER = Actor("pdf-engineer", Role.ENGINEER)
ADMIN = Actor("pdf-admin", Role.ADMINISTRATION)


class DocumentTests(unittest.TestCase):
    def setUp(self):
        self.flow = QuoteWorkflow(load_demo_catalog())
        self.q = self.flow.create(ENGINEER, "DEMO-001", "Synthetic Project", "Demo Site",
            (Selection("SCF-001", D("2")), Selection("CON-001", D("1.5"))))

    def edit(self, actor=ADMIN, revision=1, reason="Reviewed customer wording"):
        c = self.q.document
        return self.flow.set_document(actor, self.q.quote_id, revision, date(2026,12,18), 45,
            c.terms_he, c.lines, reason)

    def approved(self):
        self.flow.submit(ADMIN,self.q.quote_id,1)
        return self.flow.approve(ENGINEER,self.q.quote_id,1)

    def test_document_revision_and_approval_are_bound(self):
        old = self.q.document
        q = self.edit()
        self.assertEqual(q.revision,2)
        self.assertEqual(q.document.validity_days,45)
        self.assertEqual(self.flow.get(q.quote_id,1).document,old)
        self.assertEqual(self.flow.audit[-1].action,"document_changed")
        self.assertEqual(self.flow.audit[-1].reason,"Reviewed customer wording")
        with self.assertRaises(WorkflowError):
            self.edit(revision=1)
        self.flow.submit(ADMIN,q.quote_id,2)
        q = self.flow.approve(ENGINEER,q.quote_id,2)
        with self.assertRaises(WorkflowError):
            self.edit(revision=2)
        revised = self.flow.revise(ADMIN,q.quote_id,2,"New content request")
        self.assertEqual(revised.document,q.document)
        self.assertIsNone(revised.approved_by)

    def test_role_reason_and_line_identity(self):
        with self.assertRaises(PermissionError): self.edit(actor=ENGINEER)
        with self.assertRaises(WorkflowError): self.edit(reason=" ")
        for changes in ({"lines":tuple(reversed(self.q.document.lines))},
                        {"validity_days":0},{"terms_he":" "},
                        {"terms_he":"safe\u202etext"},
                        {"issued_on":date.max}):
            with self.subTest(changes=changes), self.assertRaises(DocumentError):
                validate_document(replace(self.q.document,**changes),self.q.lines)
        self.assertEqual(self.flow.get(self.q.quote_id).revision,1)

    def test_legacy_json_remains_readable_but_cannot_be_exported(self):
        data=TypeAdapter(QuoteRevision).dump_python(self.approved(),mode="json")
        data.pop("document")
        legacy=TypeAdapter(QuoteRevision).validate_python(data)
        self.assertIsNone(legacy.document)
        with self.assertRaises(DocumentError): render_document(legacy,draft=False)

    def test_pdf_is_real_embedded_font_and_preserves_exact_totals(self):
        q=self.approved()
        output=render_document(q,draft=False)
        self.assertTrue(output.startswith(b"%PDF-"))
        reader=PdfReader(BytesIO(output))
        text="\n".join(page.extract_text() for page in reader.pages)
        for value in ("1940.00","522.00","2462.00","443.16","2905.16","SCF-001","CON-001"):
            self.assertIn(value,text)
        fonts=reader.pages[0]["/Resources"]["/Font"]
        self.assertTrue(any("/FontFile2" in font.get_object()["/DescendantFonts"][0].get_object()["/FontDescriptor"]
            for font in fonts.values()))
        self.assertGreaterEqual(len(reader.pages),1)
        self.assertEqual(q,self.flow.get(q.quote_id))

    def test_four_service_business_quote_fits_without_losing_reviewed_content(self):
        q = self.flow.create(ENGINEER, "DEMO-005", "DEMO — Business review 2026-12-24",
            "Fictional site — final business acceptance", (
                Selection("SCF-001", D("2")), Selection("SAF-001", D("1")),
                Selection("CON-001", D("1.5")), Selection("CON-004", D("1"))))
        q = self.flow.set_discount(ADMIN, q.quote_id, q.revision, "safety", D("0"),
                                   "Explicit synthetic zero decision")
        c = q.document
        terms = c.terms_he + " הצעה פיקטיבית לבדיקת תהליך תמחור והחלטת הנחה מפורשת."
        q = self.flow.set_document(ADMIN, q.quote_id, q.revision, date(2026, 12, 24),
                                  30, terms, c.lines, "Reviewed synthetic business case")
        self.flow.submit(ADMIN, q.quote_id, q.revision)
        q = self.flow.approve(ENGINEER, q.quote_id, q.revision)
        output = render_document(q, draft=False)
        reader = PdfReader(BytesIO(output))
        self.assertEqual(len(reader.pages), 1)
        text = reader.pages[0].extract_text()
        for value in ("1700.00", "850.00", "800.00", "570.00", "380.00", "712.50",
                      "3782.50", "680.85", "4463.35", "24/12/2026", "23/01/2027"):
            self.assertIn(value, text)
        for line in q.lines:
            self.assertEqual(text.count(line.service.code), 2)  # Table and reviewed scope.
        normalized = "".join(text.split())
        for wording in q.document.lines:
            self.assertIn("".join(wording.scope_he.split()), normalized)
            self.assertIn("".join(wording.exclusions_he.split()), normalized)
        self.assertIn("".join(terms.split()), normalized)
        self.assertIn("הצעתמחירמאושרת", normalized)
        self.assertEqual(output, render_document(q, draft=False))
        self.assertEqual(q, self.flow.get(q.quote_id))

    def test_customer_quantity_labels_distinguish_plans_visits_and_hours(self):
        q = self.flow.create(ENGINEER, "DEMO-001", "Units", "Demo Site", (
            Selection("SCF-001", D("2")), Selection("CON-004", D("1")),
            Selection("CON-001", D("1.5"))))
        self.assertEqual([quantity_text(line) for line in q.lines],
                         ["2 תכניות", "1 ביקור", "1.5 שעות"])
        self.flow.submit(ADMIN, q.quote_id, 1)
        q = self.flow.approve(ENGINEER, q.quote_id, 1)
        reader = PdfReader(BytesIO(render_document(q, draft=False)))
        text = "\n".join(page.extract_text() for page in reader.pages)
        for code in ("SCF-001", "CON-004", "CON-001"):
            self.assertIn(code, text)
        self.assertIn(format(q.totals().total, ".2f"), text)

    def test_every_catalog_service_has_reviewed_document_content_and_known_unit(self):
        catalog = load_demo_catalog()
        for service in catalog.services:
            q = self.flow.create(ENGINEER, "DEMO-001", "Catalog scope", "Demo Site",
                                 (Selection(service.code, D("1")),))
            validate_document(q.document, q.lines)
            self.assertTrue(quantity_text(q.lines[0]).startswith("1 "))

    def test_missing_discount_allows_draft_but_blocks_final(self):
        q=self.flow.create(ENGINEER,"DEMO-005","Missing decision","Demo",
            (Selection("SAF-001",D("1")),))
        self.assertTrue(render_document(q).startswith(b"%PDF-"))
        with self.assertRaises(DocumentError): render_document(q,draft=False)
        with self.assertRaises(WorkflowError): self.flow.submit(ADMIN,q.quote_id,1)

    def test_long_hebrew_content_paginates_and_unsupported_glyph_rejected(self):
        c=self.q.document
        lines=tuple(replace(line,scope_he=line.scope_he + " " + ("תיאור שירות לבדיקה. "*75))
                    for line in c.lines)
        terms=c.terms_he + " " + ("תנאים לדוגמה. "*120)
        q=replace(self.q,document=replace(c,lines=lines,terms_he=terms))
        output=render_document(q)
        reader=PdfReader(BytesIO(output))
        self.assertGreater(len(reader.pages),1)
        # Remove the repeated header/footer before joining paragraphs split by pagination.
        body="\n".join("\n".join(page.extract_text().splitlines()[3:-1])
                       for page in reader.pages)
        normalized="".join(body.split())
        for wording in lines:
            self.assertIn("".join(wording.scope_he.split()),normalized)
            self.assertIn("".join(wording.exclusions_he.split()),normalized)
        self.assertIn("".join(terms.split()),normalized)
        self.assertIn(format(q.totals().total,".2f"),normalized)
        for page in reader.pages:
            page_text="".join(page.extract_text().split())
            self.assertIn("".join(c.company_name_he.split()),page_text)
            self.assertIn("טיוטה-לאלהפצה",page_text)
            self.assertIn("הדגמהלימודיתבלבד",page_text)
        self.assertEqual(output,render_document(q))
        bad=replace(self.q,project_name="Unsupported \U0001f680")
        with self.assertRaises(DocumentError): render_document(bad)

    def test_pdf_api_roles_stale_revision_and_concurrent_change(self):
        q=self.approved()
        class Repo:
            def read(self,quote_id): return q,[]
        repo=Repo()
        app.dependency_overrides[repository]=lambda:repo
        app.dependency_overrides[current_actor]=lambda:ENGINEER
        client=TestClient(app)
        url=f"/api/quotes/{q.quote_id}/document.pdf"
        try:
            self.assertEqual(client.get(url+"?expected_revision=1&draft=false").status_code,403)
            self.assertEqual(client.get(url+"?expected_revision=2").status_code,409)
            app.dependency_overrides[current_actor]=lambda:ADMIN
            response=client.get(url+"?expected_revision=1&draft=false")
            self.assertEqual(response.status_code,200,response.text[:200] if response.status_code!=200 else "")
            self.assertEqual(response.headers["cache-control"],"no-store")
            self.assertEqual(response.headers["content-type"],"application/pdf")
            with patch.object(repo,"read",side_effect=[(q,[]),(replace(q,revision=2),[])]):
                self.assertEqual(client.get(url+"?expected_revision=1").status_code,409)
        finally: app.dependency_overrides.clear()

    def test_document_input_rejects_spoofed_company_and_invalid_lines(self):
        app.dependency_overrides[repository]=lambda:object()
        app.dependency_overrides[current_actor]=lambda:ADMIN
        client=TestClient(app)
        body={"expected_revision":1,"reason":"Review","issued_on":"2026-12-18",
              "validity_days":30,"terms_he":"תנאים","lines":[],
              "company_name_he":"Spoofed company"}
        try:
            self.assertEqual(client.post(f"/api/quotes/{self.q.quote_id}/document",json=body).status_code,422)
        finally: app.dependency_overrides.clear()
