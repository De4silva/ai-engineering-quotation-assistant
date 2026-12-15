"""Deterministic financial calculations, independent of LLMs and storage."""
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP, localcontext
from typing import Sequence

CENT = Decimal("0.01")
HUNDRED = Decimal("100")


class PricingError(ValueError):
    """Invalid or missing financial input."""


def validate_decimal(value: Decimal, name: str, minimum: Decimal, maximum: Decimal) -> None:
    if not isinstance(value, Decimal) or not value.is_finite():
        raise PricingError(f"{name} must be a finite Decimal")
    if not minimum <= value <= maximum:
        raise PricingError(f"{name} is outside the supported range")


@dataclass(frozen=True)
class PricingLine:
    service_code: str
    base_unit_price: Decimal
    quantity: Decimal
    discount_percent: Decimal | None


@dataclass(frozen=True)
class CalculatedLine:
    service_code: str
    base_unit_price: Decimal
    quantity: Decimal
    discount_percent: Decimal
    net_total: Decimal


@dataclass(frozen=True)
class QuoteTotals:
    lines: tuple[CalculatedLine, ...]
    subtotal: Decimal
    vat_percent: Decimal
    vat_amount: Decimal
    total: Decimal
    currency: str = "ILS"
    calculation_policy: str = "line-net-half-up-v1"


def calculate_quote(lines: Sequence[PricingLine], vat_percent: Decimal) -> QuoteTotals:
    if not lines or len(lines) > 500:
        raise PricingError("A quotation requires between 1 and 500 lines")
    validate_decimal(vat_percent, "VAT", Decimal("0"), HUNDRED)
    calculated = []
    with localcontext() as context:
        context.prec = 60
        for line in lines:
            if not line.service_code or not line.service_code.strip():
                raise PricingError("Service code is required")
            validate_decimal(line.base_unit_price, "Price", Decimal("0"), Decimal("1000000000"))
            validate_decimal(line.quantity, "Quantity", Decimal("0.000001"), Decimal("1000000"))
            if line.discount_percent is None:
                raise PricingError(f"Missing discount decision for {line.service_code}")
            validate_decimal(line.discount_percent, "Discount", Decimal("0"), HUNDRED)
            net = (line.base_unit_price * line.quantity *
                   (1 - line.discount_percent / HUNDRED)).quantize(CENT, rounding=ROUND_HALF_UP)
            calculated.append(CalculatedLine(
                line.service_code, line.base_unit_price, line.quantity, line.discount_percent, net
            ))
        subtotal = sum((line.net_total for line in calculated), Decimal("0.00"))
        vat = (subtotal * vat_percent / HUNDRED).quantize(CENT, rounding=ROUND_HALF_UP)
        return QuoteTotals(tuple(calculated), subtotal, vat_percent, vat, subtotal + vat)
