"""Authenticated, bounded, read-only quotation assistance."""
from threading import BoundedSemaphore
from uuid import UUID
import psycopg
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from app.auth import current_actor
from app.quotation_api import repository
from app.workflow import WorkflowError
from app.assistant import AssistantError, run_assistant

router = APIRouter()
SLOTS = BoundedSemaphore(2)


class AssistantQuery(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_revision: int = Field(ge=1)
    question: str = Field(min_length=1, max_length=2000)


@router.post("/api/quotes/{quote_id}/assist")
def assist(quote_id: UUID, data: AssistantQuery, actor=Depends(current_actor), repo=Depends(repository)):
    if not data.question.strip():
        raise HTTPException(422, "Question must not be blank")
    if not SLOTS.acquire(blocking=False):
        raise HTTPException(429, "Assistant is busy; retry later")
    try:
        quote, _ = repo.read(str(quote_id))
        if quote.revision != data.expected_revision:
            raise HTTPException(409, "Stale revision; reload the quotation")
        result = run_assistant(quote, data.question, repo)
        current, _ = repo.read(str(quote_id))
        if current != quote:
            raise HTTPException(409, "Quotation changed while preparing assistance; reload and retry")
        return result
    except WorkflowError:
        raise HTTPException(404, "Unknown quotation") from None
    except AssistantError as exc:
        raise HTTPException(503, str(exc)) from None
    except psycopg.Error:
        raise HTTPException(503, "Quotation database is unavailable") from None
    finally:
        SLOTS.release()
