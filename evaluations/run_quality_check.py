"""Opt-in development regression run; read-only managed retrieval, in-memory quotes.

Does not replace frozen v1 evidence or claim independent/held-out answer accuracy.
"""
import argparse
import hashlib
import json
import time
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from app.assistant import AssistantError, CHAT_MODEL, SYSTEM_PROMPT, calculation, run_assistant
from app.catalog import Selection, load_demo_catalog
from app.database import PostgresRepository
from app.workflow import Actor, Role, QuoteWorkflow
from app.answer_policy import POLICY_VERSION
from app.answer_coverage import COVERAGE_VERSION, COVERAGE_PROMPT
from evaluations.run_benchmark import corpus_guard, failure_category, git


def evaluate_case(case, repo, *, run=run_assistant):
    quote = QuoteWorkflow(load_demo_catalog()).create(
        Actor("synthetic-quality-evaluation", Role.ENGINEER),
        case.get("customer_id", "DEMO-001"), "Synthetic quality " + case["id"],
        "Synthetic site", tuple(Selection(code, Decimal("1"))
            for code in case["service_codes"]))
    expected = "answered" if case["answerable"] else "insufficient_information"
    row = {"id": case["id"], "question": case["question"],
        "origin": case["origin"], "expected_status": expected,
        "expected_documents": case.get("expected_documents", []),
        "expected_reasons": case.get("expected_reasons", []), "manual_review": "pending"}
    started = time.monotonic()
    try:
        result = run(quote, case["question"], repo)
        row.update({"completed": True, "result": result,
            "status_matches": result["status"] == expected,
            "expected_sources_cited": set(row["expected_documents"]) <= {
                item["document_id"] for item in result["evidence"]},
            "reason_matches": set(row["expected_reasons"]) <= set(result["missing_information"]),
            "pricing_matches": result["pricing"] == calculation(quote)})
    except AssistantError as exc:
        category = getattr(exc, "category", "unverified_response")
        row.update({"completed": False, "failure_category": category if category != "unverified_response" else failure_category(exc),
            "provider_retry_count": getattr(exc, "retry_count", 0),
            "status_matches": False, "expected_sources_cited": False,
            "reason_matches": False, "pricing_matches": False})
    row["elapsed_seconds"] = round(time.monotonic() - started, 2)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", default="evaluations/quality-cases-v2.json")
    parser.add_argument("--output", required=True)
    parser.add_argument("--pause", type=float, default=15)
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--continue-provider-errors", action="store_true",
        help="Record each distinct planned case/repeat after provider failure; never retry an attempt")
    args = parser.parse_args()
    if not 0 <= args.pause <= 60:
        parser.error("Pause must be between zero and sixty seconds")
    if not 1 <= args.repeats <= 3:
        parser.error("Use one to three labelled repeats")
    output = Path(args.output)
    if output.exists():
        parser.error("Output exists; preserve it and use a new filename")
    raw = Path(args.dataset).read_bytes()
    cases = json.loads(raw)
    if not 1 <= len(cases) <= 20 or len({c["id"] for c in cases}) != len(cases):
        parser.error("Use one to twenty unique development cases")
    if git("status", "--porcelain", "--", "app", args.dataset, __file__):
        parser.error("Commit application, dataset and runner before provider evaluation")
    repo = PostgresRepository.from_environment()
    report = {"evaluated_commit": git("rev-parse", "HEAD"),
        "application_tree": git("rev-parse", "HEAD:app"), "model": CHAT_MODEL,
        "prompt_sha256": hashlib.sha256(SYSTEM_PROMPT.encode()).hexdigest(),
        "coverage_version": COVERAGE_VERSION,
        "coverage_prompt_sha256": hashlib.sha256(COVERAGE_PROMPT.encode()).hexdigest(),
        "dataset_sha256": hashlib.sha256(raw).hexdigest(),
        "corpus_manifest_sha256": corpus_guard(repo),
        "started_at": datetime.now(timezone.utc).isoformat(), "cases": [],
        "held_out": False, "tuned_after_v1_review": True, "independent_review": "pending",
        "answer_policy_version": POLICY_VERSION, "repeats": args.repeats,
        "continue_provider_errors": args.continue_provider_errors}
    planned = [(case, repeat) for repeat in range(1, args.repeats + 1) for case in cases]
    for case, repeat in planned:
        row = evaluate_case(case, repo)
        row["repeat"] = repeat
        report["cases"].append(row)
        failure = row.get("failure_category", "")
        stop = failure.startswith("provider_") and (not args.continue_provider_errors or
            failure not in {"provider_availability", "provider_network", "provider_deadline"})
        rows = report["cases"]
        report["summary"] = {"planned": len(planned), "attempted": len(rows),
            "completed": sum(r["completed"] for r in rows),
            **{key: sum(r[key] for r in rows) for key in (
                "status_matches", "expected_sources_cited", "reason_matches", "pricing_matches")},
            "semantic_accuracy_established": False}
        report["summary"]["provider_failures"] = sum(r.get("failure_category", "").startswith("provider_") for r in rows)
        report["summary"]["all_expected_checks"] = sum(all(r[k] for k in (
            "completed", "status_matches", "expected_sources_cited", "reason_matches", "pricing_matches")) for r in rows)
        repeated = [[r for r in rows if r["id"] == c["id"] and r["completed"]] for c in cases]
        assessed = [rs for rs in repeated if args.repeats > 1 and len(rs) == args.repeats]
        def signature(r):
            a = r["result"]
            return (a["status"], tuple(sorted(a["missing_information"])),
                    tuple(sorted({e["document_id"] for e in a["evidence"]})))
        report["summary"]["repeated_cases_assessed"] = len(assessed)
        report["summary"]["repeated_cases_consistent"] = sum(len({signature(r) for r in rs}) == 1 for rs in assessed)
        report["finished"] = len(rows) == len(planned)
        report["stopped_for_provider"] = stop
        report["updated_at"] = datetime.now(timezone.utc).isoformat()
        output.parent.mkdir(parents=True, exist_ok=True)
        temporary = output.with_suffix(output.suffix + ".tmp")
        temporary.write_text(json.dumps(report, ensure_ascii=False, indent=2))
        temporary.replace(output)
        print(json.dumps({"id": row["id"], "repeat": repeat, "completed": row["completed"],
            "status_matches": row["status_matches"], "reason_matches": row["reason_matches"],
            "failure_category": row.get("failure_category")}), flush=True)
        if stop:
            break  # Preserve failed attempt, without an automatic retry/quota loop.
        if len(rows) < len(planned):
            time.sleep(args.pause)


if __name__ == "__main__":
    main()
