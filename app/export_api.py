"""Explicit administration export; never callable as an autonomous model action."""
from threading import BoundedSemaphore
from uuid import UUID
import psycopg
from fastapi import APIRouter, Depends, HTTPException
from app.auth import current_actor
from app.drive import DriveClient, DriveConfigurationError, DriveError, configured
from app.export_service import ExportService
from app.document_content import DocumentError
from app.pdf_document import PdfError
from app.pricing import PricingError
from app.quotation_api import Version, repository
from app.workflow import Role, WorkflowError

router = APIRouter()
EXPORT_SLOTS = BoundedSemaphore(1)


@router.get("/api/integrations/drive")
def drive_status(actor=Depends(current_actor)):
    if actor.role != Role.ADMINISTRATION:
        raise HTTPException(403, "administration role required")
    return {"configured": configured(), "authorization": "server-managed single-company connection"}


@router.post("/api/quotes/{quote_id}/export-drive")
def export_drive(quote_id: UUID, data: Version, actor=Depends(current_actor), repo=Depends(repository)):
    if actor.role != Role.ADMINISTRATION:
        raise HTTPException(403, "administration role required")
    if not EXPORT_SLOTS.acquire(blocking=False):
        raise HTTPException(429, "An export is in progress; retry later")
    try:
        return ExportService(repo, DriveClient.from_environment()).export(actor, str(quote_id), data.expected_revision)
    except PermissionError as exc:
        raise HTTPException(403, str(exc)) from None
    except (WorkflowError, DocumentError, PricingError) as exc:
        raise HTTPException(409, str(exc)) from None
    except (DriveConfigurationError, DriveError, PdfError) as exc:
        raise HTTPException(503, str(exc)) from None
    except psycopg.Error:
        raise HTTPException(503, "Export database is unavailable or busy; retry later") from None
    finally:
        EXPORT_SLOTS.release()
