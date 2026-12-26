"""Narrow, source-bound rules for undefined commercial terms; not a general classifier."""
import re
import unicodedata
from functools import lru_cache
from app.knowledge import chunk_document, load_sources

POLICY_VERSION = "source-bound-v5"
DISCOUNT_RULE = ("Missing means undecided and must never become zero automatically. "
                 "Administration must enter a value or explicitly approve zero before submission.")
ABSENCE = ("No payment schedule, deposit, cancellation fee or warranty duration is defined "
           "in this synthetic policy; ask administration rather than inventing one.")
TRAVEL_ABSENCE = ("Travel supplements are not specified in this demo policy and require an "
                  "explicit business decision rather than an invented fee.")
TRAVEL_TERM = (r"(?:\btravel\s+(?:supplements?|surcharges?|fees?|charges?|costs?)|"
               r"(?:תוספת|דמי|עלות|מחיר|תעריף)\s+ה?נסיע(?:ה|ות))(?!\w)")
TRAVEL_TERMS = re.compile(TRAVEL_TERM)
TRAVEL_VALUE = re.compile(r"\b(?:amount|price|cost|rate|pay|payable|owed|how much)\b|"
                          r"כמה|סכום|מחיר|עלות|תעריף|גובה|יעלה|לשלם|לתשלום")
DIRECT_TRAVEL_VALUE = re.compile(
    r"\b(?:what|which)\s+(?:(?:is|are|the|exact|applicable|required|agreed|current)\s+){0,6}"
    + TRAVEL_TERM + r"(?!\s+(?:policy|rules?|procedures?|questions?))|"
    r"(?:^|\s)(?:מה|מהו|מהי)\s+ה?" + TRAVEL_TERM + r"(?!\s+(?:כולל|כוללת|מדיניות))")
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
MISSING = re.compile(r"\b(?:missing|undecided|blank|unknown|not decided)\b|חסר|ריק|"
                     r"אין.*החלטה|לא.*הוחלט")
DISCOUNT_QUESTION = re.compile(r"\b(?:does|is|what|why|must|can|may|should)\b|האם|מה.*(?:צריכ|נדרש|חייב)")
COMPOUND = re.compile(r"\b(?:and|also|additionally|plus)\b|"
                      r"\bor\s+(?:what|which|how|who|where|when|why)\b|"
                      r"(?:^|[\s,;!?])(?:ומה(?:ו|י|ם|ן)?|וכמה|ומי|ואיך|והאם|ולמה|ומתי|"
                      r"ואיפה|והיכן|ומדוע|ואיזה|ואילו|וגם|וכן|בנוסף)(?=[\s,;!?:]|$)")
ENGINEERING_SUBJECT = re.compile(r"\b(?:anchorage|anchors?|structural|scaffold(?:ing)?|crane)\b|"
                                 r"עיגון|עוגנ|מבני|פיגו[םמ]|מנו[ףפ]")
ENGINEERING_QUANTITY = re.compile(r"\b(?:spacing|distances?|loads?|capacity|capacities|far apart)\b|"
                                  r"מרווח|מרחק|עומס|כושר (?:ה)?הרמה|יכולת (?:ה)?הרמה")
ENGINEERING_CONTEXT = re.compile(r"\b(?:site|safe|safely|maximum|max|minimum|min|exact|required|"
                                 r"allowable|permitted)\b|אתר|בטוח|מרבי|מירבי|מקסימלי|מדויק|נדרש|מותר")
ENGINEERING_REQUEST = re.compile(
    r"\b(?:what|which)\s+(?:(?:is|are|should|the|exact|safe|maximum|minimum|max|required|"
    r"allowable|permitted|structural|crane|scaffold|scaffolding|anchor|anchorage)\s+){0,10}"
    r"(?:spacing|distances?|loads?|capacity|capacities)\b(?!\s+(?:calculations?|policy|questions?|requests?))|"
    r"\bhow\s+(?:much|many|far)\b|"
    r"(?:^|[.!?;]\s*|\b(?:and|then|please)\s+)(?:calculate|compute|determine|design)\b|"
    r"\b(?:can|could|would|will) you (?:please )?(?:calculate|compute|determine|design)\b|"
    r"(?:^|[\s,;.!?])(?:ו?מה(?:ו|י)?|ו?כמה)\s+ה?(?:מרווח|מרחק|עומס|כושר (?:ה)?הרמה|יכולת (?:ה)?הרמה)|"
    r"(?:^|[\s,;.!?])(?:ו?חשב[י]?|ו?קבע[י]?|ו?תכנן|ו?תכנני)(?:\s|$)|"
    r"(?:תוכל|תוכלי|אפשר|ניתן)\s+(?:בבקשה\s+)?ל(?:חשב|קבוע|תכנן)")


def engineering_quantity_decision(question):
    """Enforce the product boundary for recognized engineering value requests.

    Generic policy excerpts cannot supply site-specific engineering quantities.
    This narrow EN/HE detector does not classify every possible paraphrase and
    leaves capability, service-scope and policy questions to normal validation.
    """
    text = " ".join(unicodedata.normalize("NFKC", question).casefold().split())
    if all(pattern.search(text) for pattern in (ENGINEERING_SUBJECT, ENGINEERING_QUANTITY,
                                               ENGINEERING_CONTEXT, ENGINEERING_REQUEST)):
        return {"rule": "engineering_quantity_boundary", "status": "insufficient_information",
                "evidence": [], "missing_information": ["engineering_judgment_required"]}
    return None


def compound_question(text):
    """Conservatively leave obvious multi-request questions to model validation.

    This is a narrow lexical guard, not proof of semantic completeness. Falling
    back keeps complete multi-source answers and substantive refusals intact.
    """
    return bool(COMPOUND.search(text) or ";" in text or text.count("?") > 1)


@lru_cache(maxsize=1)
def approved_absence_chunk():
    doc = next(d for d in load_sources() if d.document_id == "policy-terms")
    return next(c for c in chunk_document(doc) if ABSENCE in c.text)


@lru_cache(maxsize=1)
def approved_discount_chunk():
    doc = next(d for d in load_sources() if d.document_id == "policy-discounts")
    return next(c for c in chunk_document(doc) if DISCOUNT_RULE in c.text)


@lru_cache(maxsize=1)
def approved_travel_chunk():
    doc = next(d for d in load_sources() if d.document_id == "service-visits")
    return next(c for c in chunk_document(doc) if TRAVEL_ABSENCE in c.text)


def canonical_retrieved(chunk, sources):
    return any(all(s.get(k) == getattr(chunk, k) for k in
                   ("chunk_id", "document_id", "version", "text")) for s in sources)


def source_bound_decision(question, sources):
    text = " ".join(unicodedata.normalize("NFKC", question).casefold().split())
    if ACTION.search(text) or compound_question(text):
        return None
    if (re.search(r"\bdiscount\b|הנח[הת]", text) and MISSING.search(text)
            and DISCOUNT_QUESTION.search(text)):
        chunk = approved_discount_chunk()
        if canonical_retrieved(chunk, sources):
            return {"rule": "undecided_discount_policy", "status": "answered",
                    "evidence": [{"chunk_id": chunk.chunk_id, "excerpt": DISCOUNT_RULE}],
                    "missing_information": []}
    return travel_absence_decision(question, sources) or commercial_absence_decision(question, sources)


def travel_absence_decision(question, sources):
    """Normalize recognized travel values/existence only with the approved source.

    A travel charge is not the selected visit price. General explanations,
    action requests and compound questions keep normal model/source validation.
    """
    text = " ".join(unicodedata.normalize("NFKC", question).casefold().split())
    if not TRAVEL_TERMS.search(text) or ACTION.search(text) or compound_question(text):
        return None
    chunk = approved_travel_chunk()
    if not canonical_retrieved(chunk, sources):
        return None
    if EXISTENCE.search(text) and not re.search(r"\d", text):
        return {"rule": "travel_policy_existence", "status": "answered",
                "evidence": [{"chunk_id": chunk.chunk_id, "excerpt": TRAVEL_ABSENCE}],
                "missing_information": []}
    value_request = (VALUE_REQUEST.search(text) or
                     re.search(r"(?:^|\s)(?:מהו|מהי|לכמה|בכמה)(?:\s|$)", text))
    if (value_request and TRAVEL_VALUE.search(text)) or DIRECT_TRAVEL_VALUE.search(text):
        return {"rule": "undefined_travel_value", "status": "insufficient_information",
                "evidence": [], "missing_information": ["not_in_sources", "customer_decision_required"]}
    return None


def commercial_absence_decision(question, sources):
    """Apply only to recognized value/existence questions with a canonical retrieved source.

    Unsupported languages/ambiguous phrasings keep the normal model+source validator.
    An ID/title alone cannot activate a rule, and action requests are never answered here.
    """
    text = " ".join(unicodedata.normalize("NFKC", question).casefold().split())
    if not TERMS.search(text) or ACTION.search(text) or compound_question(text):
        return None
    chunk = approved_absence_chunk()
    if not canonical_retrieved(chunk, sources):
        return None
    if EXISTENCE.search(text) and not re.search(r"\d+\s*%", text):
        return {"rule": "commercial_policy_existence", "status": "answered",
                "evidence": [{"chunk_id": chunk.chunk_id, "excerpt": ABSENCE}],
                "missing_information": []}
    if VALUE.search(text) and VALUE_REQUEST.search(text):
        return {"rule": "undefined_commercial_value", "status": "insufficient_information",
                "evidence": [], "missing_information": ["not_in_sources", "customer_decision_required"]}
    return None
