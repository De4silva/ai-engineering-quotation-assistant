"""Initial API: health and pure pricing preview, not an approval system."""
from decimal import Decimal
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, ConfigDict, Field
from app.pricing import PricingError, PricingLine, calculate_quote

app = FastAPI(title="AI Engineering Quotation Assistant", version="0.1.0")


class LineInput(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    service_code: str = Field(min_length=1, max_length=80)
    base_unit_price: Decimal = Field(ge=0, le=1000000000, max_digits=16, decimal_places=6)
    quantity: Decimal = Field(gt=0, le=1000000, max_digits=13, decimal_places=6)
    discount_percent: Decimal | None = Field(default=None, ge=0, le=100, max_digits=9, decimal_places=6)


class PreviewInput(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    lines: list[LineInput] = Field(min_length=1, max_length=500)
    vat_percent: Decimal = Field(default=Decimal("18"), ge=0, le=100, max_digits=9, decimal_places=6)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "stage": "foundation", "mode": "synthetic-demo"}


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    return """<!doctype html><html lang="en"><meta charset="utf-8">
<title>AI Engineering Quotation Assistant</title>
<h1>AI Engineering Quotation Assistant</h1>
<p>Educational prototype. Synthetic data only.</p>
<p>Foundation stage: pricing preview is available; AI, approval workflow,
authentication, database persistence, and PDF export are not implemented yet.</p>
<p><a href="/docs">Open API documentation</a></p></html>"""


@app.post("/api/pricing/preview")
def pricing_preview(request: PreviewInput) -> dict:
    # Preview accepts explicit prices for testing. Future saved quotations must
    # use authoritative server-side catalog lookups and role-checked decisions.
    try:
        result = calculate_quote(
            [PricingLine(**line.model_dump()) for line in request.lines],
            request.vat_percent,
        )
    except PricingError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {
        "preview_only": True,
        "currency": result.currency,
        "calculation_policy": result.calculation_policy,
        "lines": [{"service_code": line.service_code, "net_total": str(line.net_total)}
                  for line in result.lines],
        "subtotal": str(result.subtotal),
        "vat_percent": str(result.vat_percent),
        "vat_amount": str(result.vat_amount),
        "total": str(result.total),
    }
