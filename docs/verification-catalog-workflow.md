# Catalog and workflow verification

Tested commit: 448af6170c33e58257ab91abacddecbb5358c5bf

[Cloud test run](https://github.com/De4silva/ai-engineering-quotation-assistant/actions/runs/49508112355)

Observed outcome: all 35 unittest tests passed on GitHub-hosted Python 3.12.
Compose validation, Docker image build, and live container health smoke test passed.

Coverage includes:
- Fifteen services, five fictional customers, exact catalog lookup and group discounts.
- Rejection of caller-supplied prices/discounts on the catalog-preview endpoint.
- Missing discount differs from explicitly accepted 0%.
- Discount reasons and explicit optional profile saves, without modifying existing quote snapshots.
- Role guards inside the domain service; no unauthenticated approval route exposed.
- Submission, returned changes, engineering approval, new revisions, stale-revision rejection.
- Historical price/discount snapshots and explicit draft refresh.
- Whole plan/visit quantities and fractional consultation hours.
- Existing financial and API regression checks.

Limitations:
- Domain Actor objects do not establish user identity; Supabase Auth is pending.
- Workflow/audit state is in memory. PostgreSQL persistence, transactions, and concurrency tests remain pending.
- Only previews are accessible through HTTP; the complete workflow UI/API is pending.
- AI/RAG, agent tools, Hebrew PDF, external API integration and production deployment remain pending.

See [progress](progress.md) for course requirements and next work.
