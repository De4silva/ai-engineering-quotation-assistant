"""Authenticated workflow API. Roles come exclusively from verified identity."""
import os
from decimal import Decimal
from typing import Annotated
from uuid import UUID
import httpx
import psycopg
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field, TypeAdapter
from app.auth import current_actor
from app.catalog import Selection
from app.database import PostgresRepository, SERVICES, CUSTOMERS, AUDIT
from app.pricing import PricingError
from app.workflow import Actor, QuoteRevision, WorkflowError

router = APIRouter()
REVISION = TypeAdapter(QuoteRevision)


def repository() -> PostgresRepository:
    try:
        return PostgresRepository.from_environment()
    except RuntimeError:
        raise HTTPException(503, "Database is not configured") from None


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


class Selected(Input):
    service_code: str = Field(min_length=1, max_length=80)
    quantity: Decimal = Field(gt=0, le=1000000, max_digits=13, decimal_places=6)


class CreateQuote(Input):
    customer_id: str = Field(min_length=1, max_length=80)
    project_name: str = Field(min_length=1, max_length=200)
    project_location: str = Field(min_length=1, max_length=300)
    selections: list[Selected] = Field(min_length=1, max_length=500)


class Version(Input):
    expected_revision: int = Field(ge=1)


class Reason(Version):
    reason: str = Field(min_length=1, max_length=1000)


class Discount(Reason):
    group: str = Field(min_length=1, max_length=80)
    discount: Decimal = Field(ge=0, le=100, max_digits=9, decimal_places=6)
    save_to_profile: bool = False


class Login(Input):
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=1, max_length=1024)


def serialized(quote: QuoteRevision) -> dict:
    data = REVISION.dump_python(quote, mode="json")
    try:
        totals = quote.totals()
        data["totals"] = {"subtotal": str(totals.subtotal), "vat_amount": str(totals.vat_amount),
                          "total": str(totals.total), "currency": totals.currency}
        data["missing_discounts"] = []
        for line, calculated in zip(data["lines"], totals.lines):
            line["net_total"] = str(calculated.net_total)
    except PricingError:
        data["totals"] = None
        data["missing_discounts"] = sorted({s.service.group for s in quote.lines if s.discount is None})
    return data


def execute(repo, operation, actor, quote_id=None, **kwargs) -> dict:
    try:
        return serialized(repo.execute(operation, actor, quote_id=quote_id, **kwargs))
    except PermissionError as exc:
        raise HTTPException(403, str(exc)) from exc
    except (PricingError, WorkflowError) as exc:
        raise HTTPException(409, str(exc)) from exc
    except psycopg.Error:
        raise HTTPException(503, "Database operation failed; no changes committed") from None


@router.post("/api/session/login")
def login(data: Login):
    url = os.getenv("SUPABASE_URL", "").rstrip("/")
    public_key = os.getenv("SUPABASE_PUBLISHABLE_KEY", "")
    if not url.startswith("https://") or not public_key:
        raise HTTPException(503, "Supabase sign-in is not configured")
    try:
        response = httpx.post(url + "/auth/v1/token?grant_type=password",
            headers={"apikey": public_key}, json={"email": data.email, "password": data.password},
            timeout=15)
        if response.status_code != 200:
            raise HTTPException(401, "Sign-in failed")
        payload = response.json()
        # Do not return refresh tokens. UI keeps only access token in memory.
        return {"access_token": payload["access_token"], "expires_in": payload["expires_in"]}
    except httpx.HTTPError:
        raise HTTPException(503, "Sign-in service is unavailable") from None


@router.get("/api/session/me")
def me(actor: Actor = Depends(current_actor)):
    return {"user_id": actor.user_id, "role": actor.role}


@router.get("/api/workspace")
def workspace(actor: Actor = Depends(current_actor), repo=Depends(repository)):
    catalog = repo.catalog()
    return {"services": SERVICES.dump_python(catalog.services, mode="json"),
            "customers": CUSTOMERS.dump_python(catalog.customers, mode="json"),
            "role": actor.role}


@router.get("/api/quotes")
def quotes(actor: Actor = Depends(current_actor), repo=Depends(repository)):
    return [serialized(q) for q in repo.list_quotes()]


@router.post("/api/quotes", status_code=201)
def create(data: CreateQuote, actor: Actor = Depends(current_actor), repo=Depends(repository)):
    return execute(repo, "create", actor, customer_id=data.customer_id,
        project_name=data.project_name, project_location=data.project_location,
        selections=tuple(Selection(s.service_code, s.quantity) for s in data.selections))


@router.get("/api/quotes/{quote_id}")
def read(quote_id: UUID, actor: Actor = Depends(current_actor), repo=Depends(repository)):
    try:
        q, audit = repo.read(str(quote_id))
        return {**serialized(q), "audit": AUDIT.dump_python(audit, mode="json")}
    except WorkflowError as exc:
        raise HTTPException(404, str(exc)) from exc


@router.post("/api/quotes/{quote_id}/discount")
def discount(quote_id: UUID, data: Discount, actor: Actor = Depends(current_actor), repo=Depends(repository)):
    return execute(repo, "set_discount", actor, str(quote_id), **data.model_dump())


@router.post("/api/quotes/{quote_id}/submit")
def submit(quote_id: UUID, data: Version, actor: Actor = Depends(current_actor), repo=Depends(repository)):
    return execute(repo, "submit", actor, str(quote_id), **data.model_dump())


@router.post("/api/quotes/{quote_id}/approve")
def approve(quote_id: UUID, data: Version, actor: Actor = Depends(current_actor), repo=Depends(repository)):
    return execute(repo, "approve", actor, str(quote_id), **data.model_dump())


@router.post("/api/quotes/{quote_id}/request-changes")
def changes(quote_id: UUID, data: Reason, actor: Actor = Depends(current_actor), repo=Depends(repository)):
    return execute(repo, "request_changes", actor, str(quote_id), **data.model_dump())


@router.post("/api/quotes/{quote_id}/revise")
def revise(quote_id: UUID, data: Reason, actor: Actor = Depends(current_actor), repo=Depends(repository)):
    return execute(repo, "revise", actor, str(quote_id), **data.model_dump())


@router.post("/api/quotes/{quote_id}/refresh-prices")
def refresh(quote_id: UUID, data: Reason, actor: Actor = Depends(current_actor), repo=Depends(repository)):
    return execute(repo, "refresh_prices", actor, str(quote_id), **data.model_dump())
