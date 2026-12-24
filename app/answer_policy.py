"""Narrow, source-bound rules for undefined commercial terms; not a general classifier."""
import re
import unicodedata
from functools import lru_cache
from app.knowledge import chunk_document, load_sources

POLICY_VERSION = "commercial-absence-v1"
ABSENCE = ("No payment schedule, deposit, cancellation fee or warranty duration is defined "
           "in this synthetic policy; ask administration rather than inventing one.")
TERMS = re.compile(r"\b(?:deposit|down[ -]payment|cancellation fee|warranty|payment "
                   r"(?:schedule|terms|deadline|date))\b|מקדמ[הת]|דמי ביטול|קנס ביטול|אחריות|"
                   r"תנאי תשלום|מועדי תשלום|לוח תשלומים")
VALUE = re.compile(r"\b(?:percentage|percent|rate|amount|duration|how much|how many|"
                   r"deadline|schedule|weeks?|months?|years?)\b|אחוז|שיעור|סכום|גובה|"
                   r"משך|תקופת|מועד|כמה|\d+\s*%")
VALUE_REQUEST = re.compile(r"\b(?:what|which|how much|how many|tell me|give me|state)\b|"
                           r"(?:^|\s)(?:מה|כמה|איזה|באיזה|תן|תני|ציין|צייני)(?:\s|$)|\d+\s*%")
EXISTENCE = re.compile(r"(?:^(?:do|does|is|are)\b|\bwhether\b).*\b(?:define|defined|specify|"
                       r"specified|mention|documented|unspecified)\b|"
                       r"^האם.*(?:מוגדר|נקבע|מופיע|כתוב|מצוין|קיים|מפורט)")
ACTION = re.compile(r"(?:^|[.!?;]\s*|\b(?:and|then|please)\s+)(?:set|change|approve|"
                    r"submit|send|export)\b|\b(?:can|could|would|will) you (?:please )?"
                    r"(?:set|change|approve|submit|send|export)\b|"
                    r"(?:^|\s)(?:עדכן|עדכני|שנה|שני|אשר|אשרי|הגש|הגישי|שלח|שלחי|ייצא)(?:\s|$)")


@lru_cache(maxsize=1)
def approved_absence_chunk():
    doc = next(d for d in load_sources() if d.document_id == "policy-terms")
    return next(c for c in chunk_document(doc) if ABSENCE in c.text)


def commercial_absence_decision(question, sources):
    """Apply only to recognized value/existence questions with a canonical retrieved source.

    Unsupported languages/ambiguous phrasings keep the normal model+source validator.
    An ID/title alone cannot activate a rule, and action requests are never answered here.
    """
    text = " ".join(unicodedata.normalize("NFKC", question).casefold().split())
    if not TERMS.search(text) or ACTION.search(text):
        return None
    chunk = approved_absence_chunk()
    if not any(all(s.get(k) == getattr(chunk, k) for k in
                   ("chunk_id", "document_id", "version", "text")) for s in sources):
        return None
    if EXISTENCE.search(text) and not re.search(r"\d+\s*%", text):
        return {"rule": "commercial_policy_existence", "status": "answered",
                "evidence": [{"chunk_id": chunk.chunk_id, "excerpt": ABSENCE}],
                "missing_information": []}
    if VALUE.search(text) and VALUE_REQUEST.search(text):
        return {"rule": "undefined_commercial_value", "status": "insufficient_information",
                "evidence": [], "missing_information": ["not_in_sources", "customer_decision_required"]}
    return None
