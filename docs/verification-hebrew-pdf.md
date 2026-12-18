# Reviewed Hebrew quotation documents and PDF verification

## Content and approval

Each new quotation stores a Hebrew educational template snapshot: company name, scope and exclusions for each selected service, terms, issue date, validity and template version/hash. Administration changes require an audit reason and a new draft revision. Engineering approval applies to that revision's saved content and prices. Pending/approved content cannot be edited in place. A legacy quotation without a document snapshot remains readable but cannot be submitted, approved or rendered as a final document until content is saved and reviewed.

The draft PDF is available to authenticated workspace roles. Only administration can request the current approved final PDF. The route rejects stale revisions and rechecks the saved quotation after rendering. Generation is read-only; it does not sign, email, export to Drive or mutate the quotation. Final output is an educational quotation, not an engineering signature or tax invoice.

## Rendering and executed checks

The implementation uses fpdf2, HarfBuzz text shaping and embedded DejaVu Sans regular/bold fonts. It loads no remote resources. Unsupported characters and control characters are rejected instead of silently omitted. The document uses saved Decimal totals; discounted unit values retain exact precision and line totals follow the existing half-up policy. Internal base prices and discount percentages are not included in the customer PDF.

Cloud unit/API checks passed eight document/PDF cases. Full CI at `8c2e413` passed 94 tests with disposable PostgreSQL, JavaScript syntax, Compose configuration, Docker build and health smoke. This branch was based on the pre-evaluation main; the combined main suite additionally includes the benchmark tests. Final-head CI remains the merge gate.

Visual fixtures were generated in memory without managed database writes using:
```sh
python -m pip install 'pymupdf>=1.26,<2'
python -m evaluations.render_pdf_samples
```
PyMuPDF is an optional verification tool, not an application runtime dependency. Generated PDFs were rasterized and inspected through a private Codespaces preview. Observed: readable RTL Hebrew, correct mixed English/email/service codes and numbers, table columns and currency, scopes/exclusions, fictional footer, draft warning, and missing-discount text without a final total. The approved example showed subtotal 3158.00, VAT 568.44 and total 3726.44 ILS. Normal approved/draft/incomplete examples were one page; the extended text example occupied three pages with repeated headers, margins and page numbering.

## Limits and remaining acceptance

Visual inspection is by the project assistant, not independent business/engineering review. The approved visual fixture used synthetic in-memory actors; it is not evidence of a new real-user engineering sign-in or managed end-to-end approval. Real authenticated editing, renewed engineering approval and final PDF download still require browser acceptance. Extremely long unbroken identifiers and unusually large tables are not exhaustively covered. Customer-facing Hebrew wording requires business review before any real use.

Drive upload, durable export records, duplicate prevention, hosting and final deliverable acceptance remain separate milestones. No customer document was sent externally.
