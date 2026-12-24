# Hosted business acceptance — 2026-12-24

## Release identity

- Application: https://ai-engineering-quotation-assistant.onrender.com
- Runtime commit: `9fec38c21f025a91ffd76206a60a65322171e5aa` (PR #23).
- Render Free deployment: `dep-dcmm6mss728c739ckv40`, succeeded in 49.5 seconds.
- Deployment started 2026-12-24 20:24:27 Israel time.
- Main push CI: [51643210820](https://github.com/De4silva/ai-engineering-quotation-assistant/actions/runs/51643210820), success. PR head CI 51642796227 also passed.
- Codespaces main was fast-forwarded to the same runtime commit. No credentials, permissions, billing plan or Drive consent were changed.

## Synthetic business fixture

A new example, **DEMO — Business review 2026-12-24**, uses Fictional Customer 5 and a fictional site. Four pre-existing approved examples remain preserved.

| Service | Billable quantity | Base unit price (ILS) | Discount decision | Net line (ILS) |
| --- | --- | --- | --- | --- |
| SCF-001 | 2 plans | 1000 | Customer default 15% | 1700.00 |
| SAF-001 | 1 plan | 800 | Initially missing; explicitly set to 0% for this quotation only | 800.00 |
| CON-001 | 1.5 hours | 400 | Customer default 5% | 570.00 |
| CON-004 | 1 visit | 750 | Customer default 5% | 712.50 |

Subtotal **3782.50 ILS**; VAT **680.85 ILS**; total **4463.35 ILS**. These differ from the separate local synthetic PDF fixture (4496.39 ILS) because the customer and discounts differ.

Before deployment, engineering created revision 1. Administration attempted submission with safety discount missing: the server returned `Missing discount decision for SAF-001`, and revision 1 stayed Draft with unavailable pricing. Administration then explicitly chose 0% without saving a future customer/group discount, producing revision 2 and the totals above. A Hebrew educational note was saved as revision 3.

## Hosted completion

After deployment the pages were reloaded to use the new assets. Authentication is held in each tab's memory; reloading requires sign-in again. This is not evidence of a database reset. Reauthentication and subsequent persisted-revision/review/PDF checks are pending until recorded below.

## Model-quality boundary

See [quality-and-business-review-2026-12-24.md](quality-and-business-review-2026-12-24.md) and its three preserved result files. The development attempts include classification variability and provider availability failures. No independent or general 100% accuracy claim is made. Monetary results and workflow permissions are deterministic and remain independent of LLM availability.

Drive continuity and consent renewal are explicitly deferred by the owner; no Drive export is required or claimed in this acceptance.
