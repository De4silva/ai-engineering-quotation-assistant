"""Synthetic catalog and exact lookups. Production persistence is a later adapter."""
import csv
from dataclasses import dataclass, replace
from decimal import Decimal
from importlib.resources import files
from app.pricing import PricingError, PricingLine, validate_decimal


@dataclass(frozen=True)
class Service:
    code: str
    group: str
    name_en: str
    name_he: str
    unit: str
    base_price: Decimal
    price_version: str
    scope_key: str


@dataclass(frozen=True)
class Customer:
    customer_id: str
    name: str
    contact: str
    email: str
    discounts: tuple[tuple[str, Decimal], ...]

    def discount_for(self, group: str) -> Decimal | None:
        return dict(self.discounts).get(group)


@dataclass(frozen=True)
class Selection:
    service_code: str
    quantity: Decimal


@dataclass(frozen=True)
class ServiceSnapshot:
    service: Service
    quantity: Decimal
    original_discount: Decimal | None
    discount: Decimal | None
    override_reason: str | None = None

    def pricing_line(self) -> PricingLine:
        return PricingLine(self.service.code, self.service.base_price, self.quantity, self.discount)


class Catalog:
    def __init__(self, services: tuple[Service, ...], customers: tuple[Customer, ...]):
        self._services = {item.code: item for item in services}
        self._customers = {item.customer_id: item for item in customers}
        if len(self._services) != len(services) or len(self._customers) != len(customers):
            raise PricingError("Duplicate catalog identifiers")

    @property
    def services(self) -> tuple[Service, ...]:
        return tuple(self._services.values())

    @property
    def customers(self) -> tuple[Customer, ...]:
        return tuple(self._customers.values())

    def customer(self, customer_id: str) -> Customer:
        try:
            return self._customers[customer_id]
        except KeyError:
            raise PricingError("Unknown customer") from None

    def resolve(self, customer_id: str, selections: tuple[Selection, ...]) -> tuple[ServiceSnapshot, ...]:
        customer = self.customer(customer_id)
        if not 1 <= len(selections) <= 500:
            raise PricingError("Select between 1 and 500 services")
        if len({s.service_code for s in selections}) != len(selections):
            raise PricingError("Combine repeated service codes into a single quantity")
        snapshots = []
        for selection in selections:
            service = self._services.get(selection.service_code)
            if service is None:
                raise PricingError("Unknown service code")
            validate_decimal(selection.quantity, "Quantity", Decimal("0.000001"), Decimal("1000000"))
            if service.unit != "hour" and selection.quantity != selection.quantity.to_integral_value():
                raise PricingError("Plans and visits require whole quantities")
            discount = customer.discount_for(service.group)
            snapshots.append(ServiceSnapshot(service, selection.quantity, discount, discount))
        return tuple(snapshots)

    def save_discount(self, customer_id: str, group: str, discount: Decimal) -> None:
        if group not in {item.group for item in self.services}:
            raise PricingError("Unknown service group")
        validate_decimal(discount, "Discount", Decimal("0"), Decimal("100"))
        customer = self.customer(customer_id)
        updated = dict(customer.discounts)
        updated[group] = discount
        self._customers[customer_id] = replace(customer, discounts=tuple(sorted(updated.items())))

    def update_base_price(self, code: str, price: Decimal, version: str) -> None:
        if code not in self._services or not version.strip():
            raise PricingError("Unknown service or missing price version")
        validate_decimal(price, "Price", Decimal("0"), Decimal("1000000000"))
        self._services[code] = replace(self._services[code], base_price=price, price_version=version)


def load_demo_catalog() -> Catalog:
    resource = files("app").joinpath("data/services.csv")
    with resource.open("r", encoding="utf-8", newline="") as handle:
        services = tuple(Service(
            row["code"], row["group"], row["name_en"], row["name_he"], row["unit"],
            Decimal(row["base_price"]), row["price_version"], row["scope_key"]
        ) for row in csv.DictReader(handle))
    groups = ("scaffolding", "safety", "consultation")
    customers = tuple(Customer(
        f"DEMO-{i:03}", f"Fictional Customer {i}", f"Demo Contact {i}",
        f"customer{i}@example.invalid",
        tuple((group, Decimal(str((i * 3 + j * 5) % 20))) for j, group in enumerate(groups)
              if not (i == 5 and group == "safety"))
    ) for i in range(1, 6))
    return Catalog(services, customers)
