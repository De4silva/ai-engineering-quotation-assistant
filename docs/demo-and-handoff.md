# Demonstration and final handoff

## Current route: independent instructor review

The owner cannot attend a live presentation. Use [instructor review](instructor-review.md) and the [Render application](https://ai-engineering-quotation-assistant.onrender.com). Codespaces/computer need not remain running. Older rehearsal sections below are optional learning material. Authenticated new-host final checks and private delivery of passwords remain.

For the owner: [Hebrew click-by-click live demo and backup script](demo-guide-he.md). Practice on a separate synthetic quotation; preserve the approved revision-4 acceptance example.

## Cloud setup and restart

Use the existing private Codespace or another approved cloud Docker environment. No software is required on the student's computer. Follow `Documentation.md` and `docs/compose-acceptance.md`; never print secrets or point TEST_DATABASE_URL at managed data. After pulling a schema-changing release, run the additive database initialization once, restart the application, and retain the existing database/volume.

The private Codespaces URL can stop when idle. Before the final demonstration, ensure the Codespace is running, dependencies match the submission version, secrets are available and port 8080 is privately forwarded. Keep GitHub and the two assigned application accounts available. Do not disable authentication to simplify the demo.

## Six-minute core demonstration

1. Sign in as engineering. Create a clearly synthetic project, select DEMO-001, SCF-001 quantity 2, SAF-001 quantity 1 and CON-001 quantity 1.5. Explain that a floor number in a description is not a billable quantity.
2. Sign in as administration. Set scaffolding discount to 5% with a reason, leaving the customer profile unchanged. Show exact subtotal 3158.00, VAT 568.44 and total 3726.44 ILS.
3. Review Hebrew scope/exclusions/terms and save a document revision with a reason. Preview the draft PDF and its draft label.
4. Ask the assistant what scaffold scope includes and whether erection is included. Show exact sources and trusted saved pricing. Ask for site-specific anchorage spacing; show refusal/engineering review rather than invented values.
5. Submit the current revision. Sign in as engineering, review prices and Hebrew content, approve. Sign in as administration and generate the approved PDF.
6. If Drive is authorized, export twice and show one file/link and one audit event. Otherwise show the pending authorization state and explain which simulated/real checks are available.
7. Create a new draft revision. Show that the previous approval cannot authorize the changed current quotation's final PDF/export.

## One final owner session

The owner need not check each implementation step. Combine remaining interactive checks into one session:

- Explain the selected engineering scenario; its suitability is assessed in final grading, with no separate advance-approval requirement.
- Confirm both real accounts still sign in and roles appear correctly.
- Review a saved Hebrew document, approve the current revision and open/download its final PDF.
- Real owner Google OAuth and one approved upload/reused private link were verified on 2026-12-21. Recheck the saved connection before the final demo; new installations require their own consent.
- Review the evaluation examples with the rubric and rehearse the explanation of limitations.
- Confirm the final GitHub URL and submission deadline/time; the course file itself does not state a due date.

Do not send passwords, refresh tokens or client secrets in chat. Consent and credential entry happen in their provider/cloud-secret interfaces.

## Four-day delivery window

Planning assumption from the owner's message on 2026-12-20: submission around 2026-12-24; exact cutoff is unconfirmed.

| Date | Target |
| --- | --- |
| Dec 20 | Autonomous implementation, CI, requirements audit and complete documentation/presentation draft |
| Dec 21 | Resolve any CI defects and prepare the real integration/owner session |
| Dec 22 | Combined real-user/Drive acceptance, rubric review and demonstration rehearsal |
| Dec 23 | Freeze the tested submission commit and check all six deliverables in GitHub |
| Dec 24 | Submit before the owner's confirmed cutoff; avoid new features |

These are planning targets, not scheduled background jobs. A finished chat turn does not imply that development continues unattended.

## Submission freeze

Record the final main commit and successful CI URL. Check README links, architecture accuracy, configuration examples without secrets, all six assignment requirements and all six deliverables. Preserve raw failed evaluation cases. Real OAuth/upload evidence is in `verification-live-drive.md`; keep remaining session, provider-expiry and live-fault-recovery limits visible. Do not mark the entire project complete solely because unit tests pass.
