"""Deterministic Hebrew PDF rendering; no remote resources or LLM calls."""
import os
from datetime import datetime, time, timedelta, timezone
from decimal import Decimal, localcontext
from pathlib import Path
from fpdf import FPDF
from fpdf.fonts import FontFace
from fontTools.ttLib import TTFont
from app.document_content import DocumentError, validate_document, validate_text
from app.pricing import PricingError, calculate_quote
from app.workflow import Status


class PdfError(RuntimeError):
    pass


def exact_unit_net(line):
    if line.discount is None:
        return None
    with localcontext() as ctx:
        ctx.prec = 60
        return line.service.base_price * (1 - line.discount / Decimal("100"))


def decimal_text(value):
    if value is None:
        return "טרם נקבע"
    raw = format(value, "f")
    if "." in raw:
        raw = raw.rstrip("0").rstrip(".")
    if "." not in raw:
        raw += ".00"
    elif len(raw.split(".")[1]) < 2:
        raw += "0"
    return raw


def quantity_text(line):
    units = {"plan": ("תכנית", "תכניות"), "visit": ("ביקור", "ביקורים"),
             "hour": ("שעה", "שעות")}
    if line.service.unit not in units:
        raise DocumentError("Unsupported billing unit in customer document")
    singular, plural = units[line.service.unit]
    return format(line.quantity, "f") + " " + (singular if line.quantity == 1 else plural)


class QuotationPdf(FPDF):
    def __init__(self, quote, draft, regular, bold):
        super().__init__(format="A4")
        self.quote, self.draft = quote, draft
        self.set_margins(15, 14, 15)
        self.set_auto_page_break(True, margin=20)
        self.add_font("Quotation", fname=str(regular))
        self.add_font("Quotation", style="B", fname=str(bold))
        self.set_text_shaping(True, direction="rtl")
        self.set_creation_date(datetime.combine(quote.document.issued_on, time(), timezone.utc))
        self.set_title("Synthetic engineering service quotation")
        self.set_author(quote.document.company_name_he)
        self.set_creator("Engineering Quotation Assistant")

    def paragraph(self, text, *, bold=False, size=10, height=4.5):
        # Keep the body at 10 pt; compact leading avoids near-empty spill pages.
        self.set_x(self.l_margin)
        self.set_font("Quotation", style="B" if bold else "", size=size)
        self.multi_cell(0, height, text, align="R", new_x="LMARGIN", new_y="NEXT")

    def header(self):
        self.set_text_color(20, 49, 72)
        self.paragraph(self.quote.document.company_name_he, bold=True, size=16, height=7)
        self.paragraph("הצעת מחיר לשירותי הנדסה", bold=True, size=12, height=6)
        self.set_text_color(140, 70, 0) if self.draft else self.set_text_color(70, 80, 90)
        self.paragraph("טיוטה - לא להפצה" if self.draft else "הצעת מחיר מאושרת",
                       bold=True, size=10)
        self.set_text_color(30, 40, 50)
        self.ln(3)

    def footer(self):
        self.set_y(-15)
        self.set_text_color(95, 105, 115)
        self.set_font("Quotation", size=8)
        self.cell(0, 5, "חברה פיקטיבית - הדגמה לימודית בלבד | עמוד " + str(self.page_no())
                  + " | גרסה " + str(self.quote.revision), align="C")


def render_document(quote, *, draft=True):
    content = validate_document(quote.document, quote.lines)
    if not draft and (quote.status != Status.APPROVED or not quote.approved_by):
        raise DocumentError("Current engineering approval is required for final PDF")
    try:
        totals = quote.totals()
    except PricingError:
        if not draft:
            raise DocumentError("Complete pricing decisions before final PDF") from None
        totals = None
    font_dir = Path(os.getenv("QUOTATION_FONT_DIR", "/usr/share/fonts/truetype/dejavu"))
    regular, bold = font_dir / "DejaVuSans.ttf", font_dir / "DejaVuSans-Bold.ttf"
    if not regular.is_file() or not bold.is_file():
        raise PdfError("PDF font configuration is unavailable")
    # Reject missing glyphs instead of silently producing empty squares.
    visible_text = "\n".join([content.company_name_he, content.terms_he,
        quote.customer.name, quote.customer.contact, quote.customer.email,
        quote.project_name, quote.project_location,
        *[line.service.name_he for line in quote.lines],
        *[line.scope_he + "\n" + line.exclusions_he for line in content.lines]])
    validate_text(visible_text, "Document text", 50000)
    with TTFont(regular) as font:
        glyphs = font.getBestCmap()
        if any(ord(char) not in glyphs for char in visible_text if char not in "\n\t"):
            raise DocumentError("Document contains characters unsupported by the demo PDF font")
    pdf = QuotationPdf(quote, draft, regular, bold)
    pdf.add_page()
    pdf.paragraph("מספר הצעה: " + quote.quote_id + " | גרסה " + str(quote.revision), size=8)
    pdf.paragraph("תאריך: " + content.issued_on.strftime("%d/%m/%Y") + " | בתוקף עד: "
                  + (content.issued_on + timedelta(days=content.validity_days)).strftime("%d/%m/%Y"))
    pdf.ln(2)
    pdf.paragraph("לכבוד: " + (quote.customer.name or "לא צוין"), bold=True)
    pdf.paragraph("איש קשר: " + (quote.customer.contact or "לא צוין"))
    pdf.paragraph("דואר אלקטרוני: " + (quote.customer.email or "לא צוין"))
    pdf.paragraph("פרויקט: " + (quote.project_name or "לא צוין"), bold=True)
    pdf.paragraph("מיקום: " + (quote.project_location or "לא צוין"))
    pdf.ln(3)
    pdf.set_font("Quotation", size=9)
    heading = FontFace(emphasis="BOLD", color=(255, 255, 255), fill_color=(20, 49, 72))
    # Physical column order puts service description at the right of the RTL table.
    with pdf.table(col_widths=(32, 32, 22, 94), text_align="RIGHT", line_height=5,
                   padding=1.5, headings_style=heading, repeat_headings=1) as table:
        table.row(["סכום שורה (₪)", "מחיר יחידה (₪)", "כמות / יחידה", "תיאור השירות"])
        for line in quote.lines:
            net = None if line.discount is None else calculate_quote(
                [line.pricing_line()], quote.vat_percent).lines[0].net_total
            table.row([decimal_text(net), decimal_text(exact_unit_net(line)),
                       quantity_text(line), line.service.name_he + "\n" + line.service.code])
    pdf.ln(3)
    if totals is not None:
        pdf.paragraph('סה"כ לפני מע"מ: ' + format(totals.subtotal, ".2f") + " ₪", bold=True)
        pdf.paragraph('מע"מ (' + decimal_text(quote.vat_percent) + "%): "
                      + format(totals.vat_amount, ".2f") + " ₪")
        pdf.paragraph('סה"כ לתשלום: ' + format(totals.total, ".2f") + " ₪", bold=True, size=12)
    else:
        pdf.paragraph("לא ניתן לחשב סכום סופי - חסרה החלטת תמחור.", bold=True)
    pdf.paragraph("מחיר היחידה מוצג לאחר הנחה. כל סכום שורה מעוגל לשתי ספרות; המע״מ מחושב על סכום השורות המעוגלות.", size=8)
    pdf.ln(2)
    pdf.paragraph("תכולת השירות והחרגות", bold=True, size=12)
    for selected, wording in zip(quote.lines, content.lines):
        pdf.ln(1.5)
        pdf.paragraph(selected.service.name_he + " (" + selected.service.code + ")", bold=True)
        pdf.paragraph("תכולת השירות: " + wording.scope_he)
        pdf.paragraph("לא כלול בשירות: " + wording.exclusions_he)
    pdf.ln(2)
    pdf.paragraph("תנאים והבהרות", bold=True)
    pdf.paragraph(content.terms_he)
    if pdf.page_no() > 100:
        raise DocumentError("Document exceeds the supported PDF page limit")
    return bytes(pdf.output())
