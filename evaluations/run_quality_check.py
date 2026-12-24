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
        row.update({"completed": False, "failure_category": failure_category(exc),
            "status_matches": False, "expected_sources_cited": False,
            "reason_matches": False, "pricing_matches": False})
    row["elapsed_seconds"] = round(time.monotonic() - started, 2)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", default="evaluations/quality-cases-v2.json")
    parser.add_argument("--output", required=True)
    parser.add_argument("--pause", type=float, default=15)
    args = parser.parse_args()
    if not 0 <= args.pause <= 60:
        parser.error("Pause must be between zero and sixty seconds")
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
        "dataset_sha256": hashlib.sha256(raw).hexdigest(),
        "corpus_manifest_sha256": corpus_guard(repo),
        "started_at": datetime.now(timezone.utc).isoformat(), "cases": [],
        "held_out": False, "tuned_after_v1_review": True, "independent_review": "pending"}
    for case in cases:
        row = evaluate_case(case, repo)
        report["cases"].append(row)
        stop = row.get("failure_category", "").startswith("provider_")
        rows = report["cases"]
        report["summary"] = {"planned": len(cases), "attempted": len(rows),
            "completed": sum(r["completed"] for r in rows),
            **{key: sum(r[key] for r in rows) for key in (
                "status_matches", "expected_sources_cited", "reason_matches", "pricing_matches")},
            "semantic_accuracy_established": False}
        report["finished"] = len(rows) == len(cases)
        report["stopped_for_provider"] = stop
        report["updated_at"] = datetime.now(timezone.utc).isoformat()
        output.parent.mkdir(parents=True, exist_ok=True)
        temporary = output.with_suffix(output.suffix + ".tmp")
        temporary.write_text(json.dumps(report, ensure_ascii=False, indent=2))
        temporary.replace(output)
        print(json.dumps({"id": row["id"], "completed": row["completed"],
            "status_matches": row["status_matches"], "reason_matches": row["reason_matches"],
            "failure_category": row.get("failure_category")}), flush=True)
        if stop:
            break  # Preserve failed attempt, without an automatic retry/quota loop.
        if len(rows) < len(cases):
            time.sleep(args.pause)


if __name__ == "__main__":
    main()
