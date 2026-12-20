"""Current-approved-only Drive export with durable ID and byte reservations."""
import hashlib
from datetime import datetime, timezone
from importlib.resources import files
from psycopg.types.json import Jsonb
from app.database import AUDIT, REVISIONS
from app.document_content import validate_document
from app.pdf_document import render_document
from app.workflow import AuditEvent, Role, Status, WorkflowError


def require_approved(quote, actor, expected_revision):
    if actor.role != Role.ADMINISTRATION or not actor.user_id.strip():
        raise PermissionError("administration role required")
    if quote.revision != expected_revision:
        raise WorkflowError("Stale revision; reload the current quotation")
    if quote.status != Status.APPROVED or not quote.approved_by:
        raise WorkflowError("Current engineering approval is required for export")
    validate_document(quote.document, quote.lines)
    quote.totals()


class ExportService:
    def __init__(self, repository, drive):
        self.repo, self.drive = repository, drive

    def _lock(self, conn, quote_id, actor, expected_revision):
        row = conn.execute("SELECT payload FROM quotation_app.quotations WHERE quote_id=%s FOR UPDATE",
                           (quote_id,)).fetchone()
        if not row:
            raise WorkflowError("Unknown quotation")
        quote = REVISIONS.validate_python(row[0]["revisions"])[-1]
        require_approved(quote, actor, expected_revision)
        return quote, row[0]

    def export(self, actor, quote_id, expected_revision):
        # Check role/status before external calls; reserve provider ID and exact PDF
        # in a committed transaction before attempting upload.
        quote, _ = self.repo.read(quote_id)
        require_approved(quote, actor, expected_revision)
        with self.repo.connect() as conn:
            self._lock(conn, quote_id, actor, expected_revision)
            row = conn.execute("SELECT file_id FROM quotation_app.exports WHERE quote_id=%s AND revision=%s",
                               (quote_id, expected_revision)).fetchone()
            if not row:
                payload = render_document(quote, draft=False)
                digest = hashlib.sha256(payload).hexdigest()
                file_id = self.drive.generate_id()
                conn.execute("INSERT INTO quotation_app.exports(quote_id,revision,file_id,filename,payload,sha256,status,created_by) "
                    "VALUES (%s,%s,%s,%s,%s,%s,'pending',%s)", (quote_id, expected_revision, file_id,
                    f"quotation-{quote_id}-v{expected_revision}.pdf", payload, digest, actor.user_id))
        # Serializes concurrent attempts and prevents a new draft during upload.
        # External calls are bounded; pending reservation survives rollback here.
        with self.repo.connect() as conn:
            _, aggregate = self._lock(conn, quote_id, actor, expected_revision)
            row = conn.execute("SELECT file_id,filename,payload,sha256,status FROM quotation_app.exports "
                               "WHERE quote_id=%s AND revision=%s FOR UPDATE", (quote_id, expected_revision)).fetchone()
            file_id, filename, payload, digest, status = row
            if status == "complete":
                return {"file_id": file_id, "url": "https://drive.google.com/file/d/" + file_id + "/view",
                        "quote_id": quote_id, "revision": expected_revision, "sha256": digest, "reused": True}
            result = self.drive.upload_pdf(file_id, filename, bytes(payload),
                {"quotation_id": quote_id, "revision": str(expected_revision), "sha256": digest})
            conn.execute("UPDATE quotation_app.exports SET status='complete',completed_at=now() "
                         "WHERE quote_id=%s AND revision=%s", (quote_id, expected_revision))
            event = AuditEvent(quote_id, expected_revision, "exported_to_drive", actor.user_id,
                datetime.now(timezone.utc).isoformat(), reason="Approved PDF SHA256 " + digest)
            aggregate["audit"].append(AUDIT.dump_python([event], mode="json")[0])
            conn.execute("UPDATE quotation_app.quotations SET payload=%s,updated_at=now() WHERE quote_id=%s",
                         (Jsonb(aggregate), quote_id))
            return {**result, "quote_id": quote_id, "revision": expected_revision,
                    "sha256": digest, "reused": False}
