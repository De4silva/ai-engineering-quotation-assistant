# Actual hosted approved-PDF visual acceptance — 2026-12-24

The owner supplied the actual **DEMO — Business review 2026-12-24** PDF after its generation in the hosted administration session. This closes the previously pending exact-document visual gate; it is not the separate synthetic renderer fixture.

The original attachment was read directly, text-extracted with Poppler and rendered as **both A4 pages**. Both pages were also independently rendered with PyMuPDF and visually inspected. No document contents were changed. Both DejaVuSans regular/bold fonts are embedded subsets with Unicode mapping. Attachment SHA-256: `f0ed8c711631959c649194d82720be8e4cf8ef8867f2ca78d6dd83f90003a1a5`. The application source associated with generation was the deployed `5cf10f7e9e1aaaf440ba6daae663a6f4d0b5b126`; the later assistant-only policy fix does not change the renderer.

| Check | Observed result |
| --- | --- |
| Identity | Fictional Customer 5; DEMO — Business review 2026-12-24; approved quotation; revision 3 |
| Dates | Issue 24/12/2026; validity through 23/01/2027, matching the saved 30-day validity |
| Scaffold plan | 2 plans × net unit 850.00 = 1700.00 ILS |
| Railing plan | 1 plan × net unit 800.00 = 800.00 ILS; explicit approved zero discount |
| Consultation | 1.5 hours × net unit 380.00 = 570.00 ILS |
| Site visit | 1 visit × net unit 712.50 = 712.50 ILS |
| Totals | Subtotal 3782.50; VAT 680.85 at the saved 18% rate; total **4463.35 ILS** |
| Price interpretation | Hebrew note explicitly says unit price is after discount; line rounding and VAT basis are stated |
| Hebrew / mixed text | RTL descriptions and scope/exclusions readable; service codes, dates, decimals and fictional English contact/project fields legible |
| Layout | Four complete table rows, aligned cells; no observed clipping, overlap, missing Hebrew glyphs or black squares |
| Multipage | Scope/exclusions visible on page 1; terms on page 2; numbered footer and revision visible on both pages |
| Scope | Engineering services only; each service has included scope and exclusions; quantities are plans/hours/visits, not fabricated construction measurements |
| Educational status | Fictional company and educational-only/not-tax-invoice wording visible |

The second page has substantial whitespace because terms flow to the next page. This is a cosmetic density limitation, not missing content or a failure of the quotation calculation. One-page packing is not a course requirement and was not achieved by shrinking or deleting terms.

This verifies the supplied document and the corresponding saved business example. It does not prove every possible long quotation layout or future tax correctness. Broader multipage/renderer cases remain in automated tests. No new Drive upload, OAuth consent, billing or permissions were requested or changed.
