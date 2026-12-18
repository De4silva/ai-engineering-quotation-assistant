"""Authenticated context retrieval. This endpoint does not generate an answer."""
import psycopg
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from app.auth import current_actor
from app.quotation_api import repository
from app.knowledge import GeminiEmbedder, KnowledgeStore, KnowledgeError

router = APIRouter()


class KnowledgeQuery(BaseModel):
    model_config = ConfigDict(extra="forbid")
    question: str = Field(min_length=1, max_length=2000)
    service_codes: list[str] = Field(default_factory=list, max_length=15)


@router.post("/api/knowledge/search")
def search(data: KnowledgeQuery, actor=Depends(current_actor), repo=Depends(repository)):
    if not data.question.strip():
        raise HTTPException(422, "Question must not be blank")
    try:
        services = {s.code: s for s in repo.catalog().services}
        if any(code not in services for code in data.service_codes):
            raise HTTPException(422, "Unknown selected service code")
        scopes = {services[code].scope_key for code in data.service_codes}
        vector = GeminiEmbedder().embed(data.question, query=True)
        sources = KnowledgeStore(repo).search(vector, scopes)
        return {"status": "retrieved_context" if sources else "insufficient_evidence",
                "sources": sources, "synthetic_demo": True, "answer_generated": False,
                "warning": "Retrieved text is context, not a price source or engineering approval."}
    except KnowledgeError as exc:
        raise HTTPException(503, str(exc)) from None
    except psycopg.Error:
        raise HTTPException(503, "Knowledge store is unavailable or not initialized") from None
