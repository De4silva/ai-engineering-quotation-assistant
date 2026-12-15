# Progress and next actions

This file is maintained at each implementation milestone. Status means implemented evidence, not predicted grading points. See verification.md for executed checks.

## Completed before this milestone

- Approved educational scope and fictional-company constraints recorded.
- Private GitHub repository and connector write access verified.
- FastAPI foundation, deterministic pricing, Docker/Compose, Codespaces configuration.
- Foundation CI: 11 tests passed, container build and HTTP health smoke test passed.

## Completed and cloud-verified in this milestone

- Fifteen synthetic catalog services in a packaged CSV; five synthetic customers.
- Customer/service-group discount lookup, including an intentionally missing discount.
- Catalog-backed pricing preview with a Pydantic response and explicit missing information.
- Immutable pricing/customer snapshots and role-checked approval domain operations.
- Required discount reasons, explicit optional profile saving, and audit events.
- Revision checks, review/return/approve logic, export eligibility guard.
- Financial, catalog/API, and domain workflow tests.

Cloud verification: [35 passing tests, Compose validation, Docker build and health smoke test](https://github.com/De4silva/ai-engineering-quotation-assistant/actions/runs/49508112355), commit 448af6170c33e58257ab91abacddecbb5358c5bf.

## Important implementation boundary

Workflow state and audit events are currently in-memory test/demo objects.
No quotation creation/approval HTTP endpoints are exposed before real authentication
and persistent transactions are implemented. A domain Actor is not authentication.
No AI structured-output requirement is claimed complete by the preview schema.

## Course requirement tracker

| Requirement / grading area | Current evidence | Remaining |
| --- | --- | --- |
| RAG (20%) | Design recorded | Source docs, chunking, embeddings, storage, retrieval, citations, insufficient-evidence behavior, evaluation |
| LangChain agent/tools (20%) | Tool responsibilities designed; calculation domain exists | Real LangChain agent, >=3 registered tools, agent execution tests |
| Pydantic output | Typed catalog preview | Validated agent structured output |
| External integration (20%) | Drive export designed | OAuth setup, real API upload, UI link, end-to-end and retry tests |
| FastAPI/architecture/Docker (20%) | API previews, diagram, Docker and foundation cloud CI | Persistent PostgreSQL, authentication, workflow endpoints/UI, full Compose and deployment |
| Size/unnecessary code (10%) | One application; domain separated from delivery | Keep scope constrained through completion |
| Presentation/documentation (10%) | README, Documentation.md, architecture and progress files | Final verified setup guide, implementation decisions, demo script, results |
| Deliverables | Repository and initial required document/config files exist | Complete implementation and update all deliverables to final behavior |

## Next implementation sequence

1. Persistent PostgreSQL schema/migrations and transaction-safe revisions/audit.
2. Verified identity and server-side roles; workflow API and engineer/administration UI.
3. RAG knowledge fixtures, embeddings/retrieval, and agent with Pydantic output.
4. Hebrew PDF, Drive API, managed deployment, end-to-end validation and documentation.

Credentials for managed services and budget remain unconfigured. Codespaces has
not been started. GitHub Actions provides the verified cloud test environment.
No development work is required on the student's computer.
