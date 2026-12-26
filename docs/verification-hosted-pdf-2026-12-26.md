# Actual hosted approved-PDF visual acceptance - 2026-12-26

The owner attached the actual approved PDF for **DEMO - Business review 2026-12-24**, quotation `f63a7904-8ac3-4f16-89dd-cc94373c2ea2`, revision 3, after generation in the hosted administration session. This review inspects that supplied file directly. It closes the previously unverified fresh hosted-file visual check; it is not a newly generated synthetic renderer fixture or a workaround for the blocked browser blob URL.

## File identity and method

| Check | Observed result |
| --- | --- |
| Supplied filename | `quotation-f63a7904-8ac3-4f16-89dd-cc94373c2ea2-v3.pdf` |
| SHA-256 | `5469c81304f33fb25c0e52c50c3107c10feeae911ea5d5b007a483185f2e3ea4` |
| Size / format | 45,947 bytes; PDF 1.3; one A4 page, 595.28 x 841.89 points; no encryption, form fields or PDF JavaScript |
| Document identity | Fictional Customer 5; DEMO - Business review 2026-12-24; approved quotation; revision 3 |
| Dates | Issue 24/12/2026; valid through 23/01/2027, matching 30-day validity |
| Fonts | Embedded, subsetted DejaVuSans regular and bold CID TrueType fonts, both with Unicode mapping |
| Inspection | Complete page rendered with Poppler at 150 dpi and separately with PyMuPDF at 144 dpi; both rendered images visually inspected |

`pdfinfo`, `pdffonts`, SHA-256 and Poppler/PyMuPDF text extraction were checked. Visual inspection, rather than extracted text alone, established layout and Hebrew readability. Extracted text was also compared with `app/data/document-template.json` (`he-demo-v1`) after removing PDF bidirectional controls and layout whitespace. The company name, all eight included-scope/exclusion strings for the four selected services, and the complete canonical terms were present. The saved additional fictional business-review clarification was present as well.

The original attachment was not edited. Review used the owner's supplied bytes; no new Drive upload, OAuth consent, quotation mutation or engineering approval was performed.

## Financial and content checks

| Service | Quantity / billing unit | Discounted unit price ILS | Net line ILS |
| --- | --- | ---: | ---: |
| SCF-001 - scaffold plan | 2 plans | 850.00 | 1700.00 |
| SAF-001 - stair-flight railing plan | 1 plan | 800.00 | 800.00 |
| CON-001 - engineering consultation | 1.5 hours | 380.00 | 570.00 |
| CON-004 - engineering site visit | 1 visit | 712.50 | 712.50 |
| **Subtotal** | | | **3782.50** |
| **VAT at saved 18% rate** | | | **680.85** |
| **Total** | | | **4463.35** |

The four line calculations and the subtotal/VAT/total match the saved approved example. The customer table shows discounted unit and line prices, with no internal discount-percentage breakdown. Its Hebrew note explicitly states that unit prices are after discount, lines are rounded to two decimals, and VAT uses the sum of rounded lines.

All four services have visible included scope and exclusions. In particular, the railing scope explicitly says that quantity is the number of plans rather than railing length; the site-visit exclusion requires an explicit decision for travel supplements. The canonical terms, additional fictional review clarification and educational/not-tax-invoice wording are complete.

## Visual result

| Area | Result |
| --- | --- |
| Hebrew and mixed-direction text | RTL headings, body, descriptions and exclusions are readable. English fictional contact/project fields, service codes, quotation ID, dates, decimal quantities and amounts remain legible. |
| Table | All four complete rows appear within the page margins. Header labels, vertical columns and row boundaries align; quantity units and both monetary columns are readable. |
| Typography | Existing 8/9/10/12/16-point sizes are retained in the PDF; body and table text remain readable in both independent renderings. No missing Hebrew glyphs, replacement boxes or black squares were observed. |
| Scope, exclusions and terms | All content fits on the same page with distinct section headings and line spacing. No clipped text, overlap or omitted section was observed. |
| Footer and page break | Footer shows page 1 and revision 3, separated from the complete terms. There is no near-empty second page. |

**Result: pass for this supplied actual hosted PDF.** The compact one-page layout retains the reviewed content and 4463.35 ILS total. The historical actual two-page PDF reviewed on [2026-12-24](verification-hosted-pdf-2026-12-24.md) remains a separately dated file with its original checksum; this result does not rewrite that record.

This closes the exact supplied-file visual gate previously left open in [fresh hosted polish observations](verification-hosted-polish-2026-12-26.md). It does not establish every possible long-document layout, future provider availability, continuing Drive authorization or assistant answer quality. Those checks retain their own source and evidence.
