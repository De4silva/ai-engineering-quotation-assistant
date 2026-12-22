"""Initial API: health and pure pricing preview, not an approval system."""
from decimal import Decimal
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, ConfigDict, Field
from app.pricing import PricingError, PricingLine, calculate_quote
from app.catalog import Selection, load_demo_catalog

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
    return {"status": "ok", "stage": "persistent-workflow", "mode": "synthetic-demo"}


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    from importlib.resources import files
    return files("app").joinpath("static/index.html").read_text(encoding="utf-8")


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


class ServiceSelectionInput(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    service_code: str = Field(min_length=1, max_length=80)
    quantity: Decimal = Field(gt=0, le=1000000, max_digits=13, decimal_places=6)


class CatalogPreviewInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    customer_id: str = Field(min_length=1, max_length=80)
    selections: list[ServiceSelectionInput] = Field(min_length=1, max_length=500)


class MissingDiscount(BaseModel):
    service_group: str
    message: str


class CatalogPreviewOutput(BaseModel):
    synthetic_demo: bool = True
    preview_only: bool = True
    customer_id: str
    lines: list[dict]
    missing_information: list[MissingDiscount]
    subtotal: str | None = None
    vat_amount: str | None = None
    total: str | None = None
    vat_percent: str = "18"
    currency: str = "ILS"


@app.get("/api/catalog")
def catalog_services() -> dict:
    catalog = load_demo_catalog()
    return {"synthetic_demo": True, "services": [
        {"code": s.code, "group": s.group, "name_en": s.name_en, "name_he": s.name_he,
         "unit": s.unit, "base_price": str(s.base_price), "price_version": s.price_version}
        for s in catalog.services]}


@app.get("/api/customers")
def demo_customers() -> dict:
    return {"synthetic_demo": True, "customers": [
        {"customer_id": c.customer_id, "name": c.name}
        for c in load_demo_catalog().customers]}


@app.post("/api/quotations/preview", response_model=CatalogPreviewOutput)
def catalog_preview(request: CatalogPreviewInput) -> CatalogPreviewOutput:
    catalog = load_demo_catalog()
    try:
        lines = catalog.resolve(request.customer_id, tuple(
            Selection(item.service_code, item.quantity) for item in request.selections))
        missing_groups = sorted({line.service.group for line in lines if line.discount is None})
        output = CatalogPreviewOutput(customer_id=request.customer_id,
            lines=[{"service_code": line.service.code, "service_group": line.service.group,
                    "quantity": str(line.quantity), "base_unit_price": str(line.service.base_price),
                    "discount_percent": None if line.discount is None else str(line.discount),
                    "price_version": line.service.price_version} for line in lines],
            missing_information=[MissingDiscount(service_group=g,
                message="Administration must enter a discount or explicitly approve 0%.")
                for g in missing_groups])
        if not missing_groups:
            totals = calculate_quote([line.pricing_line() for line in lines], Decimal("18"))
            output.subtotal, output.vat_amount, output.total = (
                str(totals.subtotal), str(totals.vat_amount), str(totals.total))
            for row, calculated in zip(output.lines, totals.lines):
                row["net_total"] = str(calculated.net_total)
        return output
    except PricingError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

# Workflow routes require verified identity and a configured database.
from importlib.resources import files as package_files
from fastapi.staticfiles import StaticFiles
from app.quotation_api import router as quotation_router
app.mount("/static", StaticFiles(directory=str(package_files("app").joinpath("static"))), name="static")
app.include_router(quotation_router)

from app.knowledge_api import router as knowledge_router
app.include_router(knowledge_router)

from app.assistant_api import router as assistant_router
app.include_router(assistant_router)

from app.pdf_api import router as pdf_router
app.include_router(pdf_router)

from app.export_api import router as export_router
app.include_router(export_router)

# Read-only workspace/list routes can fail before the operation-level handlers.
# Keep connection diagnostics and credentials out of both API responses and UI.
import psycopg
from fastapi.responses import JSONResponse


@app.exception_handler(psycopg.OperationalError)
async def database_unavailable(_request, _error):
    return JSONResponse(status_code=503, content={
        "detail": "Database is temporarily unavailable. Please try again later; "
                  "if this continues, contact the project owner."
    })
