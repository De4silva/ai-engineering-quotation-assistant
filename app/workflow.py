"""Role-checked domain workflow using an in-memory test/demo repository.

Actor identities must come from verified backend authentication before these
operations are exposed through HTTP. Caller-provided roles are not authentication.
Persistence and cross-process concurrency are intentionally not implemented here.
"""
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from decimal import Decimal
from enum import StrEnum
from uuid import uuid4
from app.catalog import Catalog, Customer, Selection, ServiceSnapshot
from app.pricing import PricingError, QuoteTotals, calculate_quote, validate_decimal
from app.document_content import (DocumentContent, DocumentLine, DocumentError,
    default_document, validate_document)
from datetime import date


class WorkflowError(ValueError):
    pass


class Role(StrEnum):
    ENGINEER = "engineer"
    ADMINISTRATION = "administration"


class Status(StrEnum):
    DRAFT = "Draft"
    PENDING = "Pending Review"
    CHANGES = "Changes Requested"
    APPROVED = "Approved"


@dataclass(frozen=True)
class Actor:
    user_id: str
    role: Role


@dataclass(frozen=True)
class QuoteRevision:
    quote_id: str
    revision: int
    customer: Customer
    project_name: str
    project_location: str
    lines: tuple[ServiceSnapshot, ...]
    vat_percent: Decimal
    status: Status = Status.DRAFT
    approved_by: str | None = None
    approved_at: str | None = None
    document: DocumentContent | None = None

    def totals(self) -> QuoteTotals:
        return calculate_quote([line.pricing_line() for line in self.lines], self.vat_percent)


@dataclass(frozen=True)
class AuditEvent:
    quote_id: str
    revision: int
    action: str
    actor_id: str
    timestamp: str
    reason: str = ""
    group: str | None = None
    previous: tuple[str | None, ...] = ()
    replacement: str | None = None
    saved_to_profile: bool = False


class QuoteWorkflow:
    def __init__(self, catalog: Catalog):
        self.catalog = catalog
        self._versions: dict[str, list[QuoteRevision]] = {}
        self._audit: list[AuditEvent] = []

    @property
    def audit(self) -> tuple[AuditEvent, ...]:
        return tuple(self._audit)

    def _require(self, actor: Actor, role: Role) -> None:
        if not actor.user_id.strip() or actor.role != role:
            raise PermissionError(f"{role} role required")

    def get(self, quote_id: str, revision: int | None = None) -> QuoteRevision:
        versions = self._versions.get(quote_id)
        if not versions or (revision is not None and not 1 <= revision <= len(versions)):
            raise WorkflowError("Unknown quotation or revision")
        return versions[-1] if revision is None else versions[revision - 1]

    def _current(self, quote_id: str, expected_revision: int) -> QuoteRevision:
        current = self.get(quote_id)
        if current.revision != expected_revision:
            raise WorkflowError("Stale revision; reload the current quotation")
        return current

    def _event(self, quote: QuoteRevision, actor: Actor, action: str, **kwargs) -> None:
        self._audit.append(AuditEvent(quote.quote_id, quote.revision, action,
            actor.user_id, datetime.now(timezone.utc).isoformat(), **kwargs))

    def _new_revision(self, old: QuoteRevision, **changes) -> QuoteRevision:
        new = replace(old, revision=old.revision + 1, status=Status.DRAFT,
                      approved_by=None, approved_at=None, **changes)
        self._versions[old.quote_id].append(new)
        return new

    def _set_status(self, quote: QuoteRevision, status: Status, **changes) -> QuoteRevision:
        updated = replace(quote, status=status, **changes)
        self._versions[quote.quote_id][-1] = updated
        return updated

    def _editable(self, quote: QuoteRevision) -> None:
        if quote.status not in (Status.DRAFT, Status.CHANGES):
            raise WorkflowError("Quotation must be a draft or returned for changes")

    def create(self, actor: Actor, customer_id: str, project_name: str,
               project_location: str, selections: tuple[Selection, ...],
               vat_percent: Decimal = Decimal("18")) -> QuoteRevision:
        self._require(actor, Role.ENGINEER)
        validate_decimal(vat_percent, "VAT", Decimal("0"), Decimal("100"))
        lines = self.catalog.resolve(customer_id, selections)
        quote = QuoteRevision(str(uuid4()), 1, self.catalog.customer(customer_id),
                              project_name.strip(), project_location.strip(), lines, vat_percent,
                              document=default_document(lines))
        self._versions[quote.quote_id] = [quote]
        self._event(quote, actor, "created")
        return quote

    def set_discount(self, actor: Actor, quote_id: str, expected_revision: int,
                     group: str, discount: Decimal, reason: str,
                     save_to_profile: bool = False) -> QuoteRevision:
        self._require(actor, Role.ADMINISTRATION)
        quote = self._current(quote_id, expected_revision)
        self._editable(quote)
        validate_decimal(discount, "Discount", Decimal("0"), Decimal("100"))
        if not reason.strip():
            raise WorkflowError("Discount changes require a reason")
        matches = tuple(line for line in quote.lines if line.service.group == group)
        if not matches:
            raise WorkflowError("Group is absent from this quotation")
        lines = tuple(replace(line, discount=discount, override_reason=reason.strip())
                      if line.service.group == group else line for line in quote.lines)
        if save_to_profile:
            self.catalog.save_discount(quote.customer.customer_id, group, discount)
        updated = self._new_revision(quote, lines=lines)
        self._event(updated, actor, "discount_changed", reason=reason.strip(), group=group,
                    previous=tuple(None if line.discount is None else str(line.discount)
                                   for line in matches),
                    replacement=str(discount), saved_to_profile=save_to_profile)
        return updated

    def set_document(self, actor: Actor, quote_id: str, expected_revision: int,
                     issued_on: date, validity_days: int, terms_he: str,
                     document_lines: tuple[DocumentLine, ...], reason: str) -> QuoteRevision:
        self._require(actor, Role.ADMINISTRATION)
        quote = self._current(quote_id, expected_revision)
        self._editable(quote)
        if not reason.strip():
            raise WorkflowError("Document changes require a reason")
        # New reviewed content gets a new revision. Previous content stays immutable.
        content = replace(default_document(quote.lines, issued_on),
            validity_days=validity_days, terms_he=terms_he, lines=document_lines)
        validate_document(content, quote.lines)
        updated = self._new_revision(quote, document=content)
        self._event(updated, actor, "document_changed", reason=reason.strip())
        return updated

    def refresh_prices(self, actor: Actor, quote_id: str, expected_revision: int,
                       reason: str) -> QuoteRevision:
        self._require(actor, Role.ADMINISTRATION)
        quote = self._current(quote_id, expected_revision)
        self._editable(quote)
        if not reason.strip():
            raise WorkflowError("Refreshing master data requires a reason")
        lines = self.catalog.resolve(quote.customer.customer_id,
            tuple(Selection(line.service.code, line.quantity) for line in quote.lines))
        updated = self._new_revision(quote, lines=lines)
        self._event(updated, actor, "pricing_refreshed", reason=reason.strip())
        return updated

    def submit(self, actor: Actor, quote_id: str, expected_revision: int) -> QuoteRevision:
        self._require(actor, Role.ADMINISTRATION)
        quote = self._current(quote_id, expected_revision)
        self._editable(quote)
        if not all((quote.project_name, quote.project_location, quote.customer.name,
                    quote.customer.contact, quote.customer.email)):
            raise WorkflowError("Missing required customer or project details")
        try:
            quote.totals()
        except PricingError as exc:
            raise WorkflowError(str(exc)) from exc
        validate_document(quote.document, quote.lines)
        updated = self._set_status(quote, Status.PENDING)
        self._event(updated, actor, "submitted")
        return updated

    def approve(self, actor: Actor, quote_id: str, expected_revision: int) -> QuoteRevision:
        self._require(actor, Role.ENGINEER)
        quote = self._current(quote_id, expected_revision)
        if quote.status != Status.PENDING:
            raise WorkflowError("Only a submitted revision can be approved")
        quote.totals()
        validate_document(quote.document, quote.lines)
        updated = self._set_status(quote, Status.APPROVED, approved_by=actor.user_id,
                                  approved_at=datetime.now(timezone.utc).isoformat())
        self._event(updated, actor, "approved")
        return updated

    def request_changes(self, actor: Actor, quote_id: str, expected_revision: int,
                        reason: str) -> QuoteRevision:
        self._require(actor, Role.ENGINEER)
        quote = self._current(quote_id, expected_revision)
        if quote.status != Status.PENDING or not reason.strip():
            raise WorkflowError("A pending review and explanation are required")
        updated = self._set_status(quote, Status.CHANGES)
        self._event(updated, actor, "changes_requested", reason=reason.strip())
        return updated

    def revise(self, actor: Actor, quote_id: str, expected_revision: int,
               reason: str) -> QuoteRevision:
        self._require(actor, Role.ADMINISTRATION)
        quote = self._current(quote_id, expected_revision)
        if quote.status != Status.APPROVED or not reason.strip():
            raise WorkflowError("An approved quotation and revision reason are required")
        updated = self._new_revision(quote)
        self._event(updated, actor, "revised", reason=reason.strip())
        return updated

    def require_exportable(self, actor: Actor, quote_id: str,
                           expected_revision: int) -> QuoteRevision:
        self._require(actor, Role.ADMINISTRATION)
        quote = self._current(quote_id, expected_revision)
        if quote.status != Status.APPROVED or not quote.approved_by:
            raise WorkflowError("The current revision must have engineering approval")
        validate_document(quote.document, quote.lines)
        return quote
