"""Create fictional PDF layout samples in memory; no DB, provider or owner data.

Run with ``python -m evaluations.render_polish_pdf_samples --output-dir tmp/pdfs/polish``.
Render every output page with Poppler or PyMuPDF before accepting layout changes.
"""
import argparse
from dataclasses import replace
from datetime import date
from decimal import Decimal as D
from pathlib import Path

from app.catalog import Selection, load_demo_catalog
from app.pdf_document import render_document
from app.workflow import Actor, QuoteWorkflow, Role


def samples():
    flow = QuoteWorkflow(load_demo_catalog())
    engineer = Actor("synthetic-pdf-polish-engineer", Role.ENGINEER)
    admin = Actor("synthetic-pdf-polish-administration", Role.ADMINISTRATION)

    def review(q, *, long=False):
        c = q.document
        terms = c.terms_he
        lines = c.lines
        if long:
            lines = tuple(replace(line, scope_he=line.scope_he + " "
                          + ("תיאור שירות נוסף לבדיקה. " * 35)) for line in c.lines)
            terms += " " + ("תנאים ארוכים להדגמה בלבד. " * 80)
        else:
            terms += " הצעה פיקטיבית לבדיקת תהליך תמחור והחלטת הנחה מפורשת."
        q = flow.set_document(admin, q.quote_id, q.revision, date(2026, 12, 24),
                              30, terms, lines, "Synthetic PDF layout review")
        flow.submit(admin, q.quote_id, q.revision)
        return flow.approve(engineer, q.quote_id, q.revision)

    one = flow.create(engineer, "DEMO-005", "פרויקט הדגמה 22 - One service",
                      "אתר לדוגמה", (Selection("SCF-001", D("1")),))
    yield "one-service-approved", review(one)

    four = flow.create(engineer, "DEMO-005", "DEMO — Business review 2026-12-24",
                       "Fictional site — final business acceptance", (
                           Selection("SCF-001", D("2")), Selection("SAF-001", D("1")),
                           Selection("CON-001", D("1.5")), Selection("CON-004", D("1"))))
    four = flow.set_discount(admin, four.quote_id, four.revision, "safety", D("0"),
                             "Explicit synthetic zero decision")
    yield "four-service-approved", review(four)

    long = flow.create(engineer, "DEMO-001", "פרויקט הדגמה ארוך - All 15 services",
                       "אתר הדגמה עם תוכן ארוך", tuple(
                           Selection(service.code, D("1"))
                           for service in flow.catalog.services))
    yield "long-approved", review(long, long=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path("tmp/pdfs/polish"))
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for name, quote in samples():
        payload = render_document(quote, draft=False)
        path = args.output_dir / (name + ".pdf")
        path.write_bytes(payload)
        totals = quote.totals()
        print(f"{path}: {len(quote.lines)} services, revision {quote.revision}, "
              f"subtotal {totals.subtotal:.2f}, VAT {totals.vat_amount:.2f}, "
              f"total {totals.total:.2f}")


if __name__ == "__main__":
    main()
