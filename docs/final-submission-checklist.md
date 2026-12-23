# Final submission checklist

> Current checkpoint — 2026-12-23: database recovery, Gemini renewal and owner Hebrew PDF review passed. Renewed Drive consent, refresh-token deployment on 184d530, new approved PDF upload, same-file reuse and one export audit event passed. Remaining: grading-window confirmation, code-led recording/playback and private handoff. Earlier checkpoint pending lists are historical. [Post-renewal evidence](verification-renewed-drive-2026-12-23.md).

**Current status (2026-12-23): database recovery, fresh two-role/PDF/Drive workflow, renewed Gemini-key hosted answer/refusal checks and owner Hebrew PDF visual confirmation passed. Remaining: OAuth grading-window confirmation, code-led recording/playback and private instructor handoff.**

- [x] Supplemental Additional Info PDF audited against the original assignment; [mapping and operational gaps](additional-info-audit.md).
- [x] Restore database authentication and verify current hosted data loading (2026-12-23).
- [x] Prove currently configured Drive authorization through a new approved upload, repeat reuse and one completion event (2026-12-23).
- [x] Renew Gemini key in both cloud environments, deploy and repeat hosted answer/refusal checks with all four tools.
- [x] Owner confirms current Hebrew PDF appearance, table and total.
- [x] Replace Drive client secret in both cloud environments and deploy it on Render commit fbf9773.
- [x] Complete renewed consent, new refresh-token deployment and a new approved upload/reuse with one export audit event (2026-12-23).
- [ ] Confirm the grading window fits the seven-day Testing OAuth lifetime or complete an explicit lifecycle decision.

Updated 2026-12-23. The owner reports today as the final preparation day; the exact institutional submission cutoff has not been supplied. All required source and documentation are in this GitHub repository. No advance instructor approval or paid permanent hosting is required for the chosen course route.

## Implemented and verified

- [x] RAG ingestion/chunking, Gemini embeddings, persistent pgvector, versioned sources and explicit insufficient-information responses.
- [x] LangChain agent with four implemented tools, including a real external embedding API call.
- [x] Pydantic structured API/agent output with server-checked evidence.
- [x] Real external integration: owner OAuth, approved Hebrew PDF upload, repeated-file reuse, private Drive preview; read-only DB check confirms one completed export and one audit event.
- [x] FastAPI exposes the main workflow, assistant, PDF and integration functionality.
- [x] Dockerfile and cloud Compose web+pgvector workflow/restart acceptance.
- [x] Complete source, README, architecture, Compose YAML, Documentation, evaluation data and demo/presentation notes are in GitHub.
- [x] PR #18 passed 115 tests without skips plus JavaScript, Compose/restart and Chromium workflow/mobile/PDF/export/outage checks; CI 51174627181. Later documentation heads need their own checks.
- [x] All frozen 42 outputs received a labelled implementation-assistant rubric review; raw failures and independent-review blanks are preserved.
- [x] Student defense guide, English demo outline and Hebrew click-by-click full/short rehearsal scripts are prepared.

## Finish before handing in

- [x] PR #12 merged after checks passed. Accepted implementation/evidence baseline: `2e3032403bd072ea4fc7f0446506ea7c5b9ba1a4`; main CI [50885944364](https://github.com/De4silva/ai-engineering-quotation-assistant/actions/runs/50885944364) passed. Any later rehearsal-documentation changes need their own checks.
- [x] Owner reviewed current Hebrew PDF appearance, table and total.
- [ ] Owner rehearses the code-led explanation and records it. This is not a request to approve every implementation step.
- [x] Public repository visibility approved by owner and verified.
- [x] Free Render Docker deployment and unauthenticated access controls verified on 2026-12-22.
- [x] Hosted two-role workflow, exact pricing, Hebrew PDF and new/reused Drive export passed; [evidence and timeout/retry](verification-hosted-review.md).
- [x] Complete planned Gemini/Drive renewal and post-renewal provider checks.
- [ ] Deliver application passwords privately through the course.
- [ ] Instructor follows [independent review guide](instructor-review.md); no student attendance is required.
- [ ] Confirm the exact course deadline/time and submit the repository URL before it.
- [ ] Recheck free quotas and OAuth validity before submission; access must work independently of Codespaces.
- [ ] Optional: independent semantic review. It remains pending and is not presented as completed or as an extra original assignment requirement.

## Honest boundaries to mention

The data/company are synthetic; there is no measured real-company time saving, production hardening, structural engineering authority or financial profitability estimate. Frozen outputs include a Hebrew policy over-refusal (H02) and a less informative deposit-refusal reason (K26). Live network-failure recovery, load behavior and shared-drive configuration were not tested; controlled failure tests use simulated providers and disposable storage. A private Codespaces preview is not permanent hosting.

Start with the [code-led recording plan](code-walkthrough-he.md), [README](../README.md), [course mapping](requirements-traceability.md), [presentation](presentation.md), [student defense](student-defense-guide.md), [live Drive acceptance](verification-live-drive.md) and [demo](demo-and-handoff.md).

Use the [short Hebrew recording cue card](recording-cue-card-he.md): ten code stations, planned 4:45 with 15 seconds margin. The actual final recording/playback remains outstanding.
