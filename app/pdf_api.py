"""Authenticated draft preview/final PDF; rendering never changes the quotation."""
from threading import BoundedSemaphore
from uuid import UUID
import psycopg
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from app.auth import current_actor
from app.document_content import DocumentError
from app.pdf_document import PdfError, render_document
from app.quotation_api import repository
from app.workflow import Role, Status, WorkflowError

router = APIRouter()
PDF_SLOTS = BoundedSemaphore(2)


@router.get("/api/quotes/{quote_id}/document.pdf")
def quotation_pdf(quote_id: UUID, expected_revision: int = Query(ge=1), draft: bool = True,
                  actor=Depends(current_actor), repo=Depends(repository)):
    if not PDF_SLOTS.acquire(blocking=False):
        raise HTTPException(429, "PDF renderer is busy; retry later")
    try:
        quote, _ = repo.read(str(quote_id))
        if quote.revision != expected_revision:
            raise HTTPException(409, "Stale revision; reload the quotation")
        if not draft:
            if actor.role != Role.ADMINISTRATION:
                raise HTTPException(403, "administration role required")
            if quote.status != Status.APPROVED or not quote.approved_by:
                raise HTTPException(409, "Current engineering approval is required")
        payload = render_document(quote, draft=draft)
        current, _ = repo.read(str(quote_id))
        if current != quote:
            raise HTTPException(409, "Quotation changed during PDF generation; reload and retry")
        filename = "quotation-" + str(quote_id) + "-v" + str(quote.revision)
        filename += "-DRAFT.pdf" if draft else ".pdf"
        return Response(payload, media_type="application/pdf", headers={
            "Content-Disposition": 'inline; filename="' + filename + '"',
            "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"})
    except WorkflowError:
        raise HTTPException(404, "Unknown quotation") from None
    except DocumentError as exc:
        raise HTTPException(409, str(exc)) from None
    except PdfError as exc:
        raise HTTPException(503, str(exc)) from None
    except psycopg.Error:
        raise HTTPException(503, "Quotation database is unavailable") from None
    finally:
        PDF_SLOTS.release()
