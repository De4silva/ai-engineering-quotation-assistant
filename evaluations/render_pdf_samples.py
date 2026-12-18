"""Generate only in-memory fictional PDFs for visual acceptance; no DB or credentials."""
from dataclasses import replace
from datetime import date
from decimal import Decimal as D
from pathlib import Path
from app.catalog import Selection, load_demo_catalog
from app.workflow import Actor, Role, QuoteWorkflow
from app.pdf_document import render_document

def main():
    out=Path("/tmp/quotation-pdf-review")
    out.mkdir(exist_ok=True)
    flow=QuoteWorkflow(load_demo_catalog())
    engineer=Actor("synthetic-review-engineer",Role.ENGINEER)
    admin=Actor("synthetic-review-admin",Role.ADMINISTRATION)
    q=flow.create(engineer,"DEMO-001","פרויקט הדגמה 22","אתר לדוגמה",
        (Selection("SCF-001",D("2")),Selection("SAF-001",D("1")),Selection("CON-001",D("1.5"))))
    q=flow.set_discount(admin,q.quote_id,1,"scaffolding",D("5"),"Synthetic visual fixture")
    c=q.document
    q=flow.set_document(admin,q.quote_id,q.revision,date(2026,12,18),30,c.terms_he,c.lines,"Fixed visual fixture date")
    (out/"draft.pdf").write_bytes(render_document(q))
    flow.submit(admin,q.quote_id,q.revision)
    q=flow.approve(engineer,q.quote_id,q.revision)
    (out/"approved.pdf").write_bytes(render_document(q,draft=False))
    long_lines=tuple(replace(l,scope_he=("תיאור שירות לבדיקה. "*75)) for l in q.document.lines)
    long_q=replace(q,document=replace(q.document,lines=long_lines,terms_he=("תנאים לדוגמה. "*120)))
    (out/"multipage.pdf").write_bytes(render_document(long_q))
    missing=flow.create(engineer,"DEMO-005","החלטת הנחה חסרה","אתר הדגמה",(Selection("SAF-001",D("1")),))
    (out/"missing-discount.pdf").write_bytes(render_document(missing))
    import pymupdf
    for path in out.glob("*.pdf"):
        with pymupdf.open(path) as pdf:
            for index,page in enumerate(pdf):
                page.get_pixmap(matrix=pymupdf.Matrix(1.5,1.5)).save(out/(path.stem+"-"+str(index+1)+".png"))
            print(path.name,len(pdf),"pages")
    (out/"index.html").write_text('<!doctype html><html lang="en"><meta charset="utf-8"><title>Synthetic PDF visual review</title><body><h1>Synthetic PDF visual review</h1>'+''.join('<h2>'+p.name+'</h2><img style="max-width:100%" src="'+p.name+'">' for p in sorted(out.glob("*.png")))+'</body></html>')
    print("Fictional review files:",out)

if __name__=="__main__": main()
