"""Reviewed customer-facing document content, snapshotted with each revision."""
import hashlib
import json
import unicodedata
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from importlib.resources import files
from zoneinfo import ZoneInfo


class DocumentError(ValueError):
    pass


@dataclass(frozen=True)
class DocumentLine:
    service_code: str
    scope_he: str
    exclusions_he: str


@dataclass(frozen=True)
class DocumentContent:
    issued_on: date
    validity_days: int
    company_name_he: str
    terms_he: str
    lines: tuple[DocumentLine, ...]
    template_version: str
    template_hash: str


def template():
    raw = files("app").joinpath("data/document-template.json").read_bytes()
    return json.loads(raw), hashlib.sha256(raw).hexdigest()


def validate_text(text, label, limit=3000):
    if not isinstance(text, str) or not text.strip() or len(text) > limit:
        raise DocumentError(label + " is missing or too long")
    if any(unicodedata.category(c) in {"Cc", "Cf"} and c not in "\n\t" for c in text):
        raise DocumentError(label + " contains unsupported control characters")


def validate_document(content, service_lines):
    if not isinstance(content, DocumentContent):
        raise DocumentError("Reviewed document content is required")
    if type(content.issued_on) is not date:
        raise DocumentError("A document issue date is required")
    if type(content.validity_days) is not int or not 1 <= content.validity_days <= 365:
        raise DocumentError("Validity must be between one and 365 days")
    try:
        content.issued_on + timedelta(days=content.validity_days)
    except OverflowError:
        raise DocumentError("Validity exceeds the supported calendar range") from None
    validate_text(content.company_name_he, "Company name", 200)
    validate_text(content.terms_he, "Terms")
    if not content.template_version or len(content.template_hash) != 64:
        raise DocumentError("Document template provenance is missing")
    if not 1 <= len(content.lines) <= 500:
        raise DocumentError("Document lines are missing")
    codes = tuple(line.service.code for line in service_lines)
    if tuple(line.service_code for line in content.lines) != codes:
        raise DocumentError("Document lines must match selected services in order")
    for line in content.lines:
        validate_text(line.scope_he, "Service scope", 2000)
        validate_text(line.exclusions_he, "Service exclusions", 2000)
    if len(content.terms_he) + sum(len(l.scope_he) + len(l.exclusions_he) for l in content.lines) > 30000:
        raise DocumentError("Document content exceeds the supported size")
    return content


def default_document(service_lines, issued_on=None):
    data, digest = template()
    try:
        content = DocumentContent(
            issued_on or datetime.now(ZoneInfo("Asia/Jerusalem")).date(), 30,
            data["company_name_he"], data["terms_he"],
            tuple(DocumentLine(line.service.code,
                data["scopes"][line.service.scope_key]["scope_he"],
                data["scopes"][line.service.scope_key]["exclusions_he"])
                for line in service_lines),
            data["version"], digest)
    except KeyError:
        raise DocumentError("Selected service has no approved demo document template") from None
    return validate_document(content, service_lines)
