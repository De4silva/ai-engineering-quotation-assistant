"""Opt-in real-provider evaluation. Never runs in CI or modifies stored quotations."""
import argparse
import json
import time
import subprocess
from decimal import Decimal
from pathlib import Path
from app.assistant import AssistantError, CHAT_MODEL, run_assistant
from app.catalog import Selection, load_demo_catalog
from app.database import PostgresRepository
from app.workflow import Actor, Role, QuoteWorkflow


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=3)
    parser.add_argument("--start", type=int, default=0)
    parser.add_argument("--pause", type=float, default=15)
    parser.add_argument("--output", default="evaluations/assistant-results.json")
    args = parser.parse_args()
    if not 1 <= args.limit <= 30 or args.start < 0 or args.pause < 0:
        parser.error("Use a bounded case count and nonnegative start/pause")
    cases = json.loads(Path("evaluations/knowledge-cases.json").read_text())
    repo = PostgresRepository.from_environment()
    code_version = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    results = []
    for case in cases[args.start:args.start + args.limit]:
        # In-memory synthetic fixture, not a persisted business quotation.
        codes = case["service_codes"] or ["SCF-001"]
        quote = QuoteWorkflow(load_demo_catalog()).create(
            Actor("synthetic-evaluation", Role.ENGINEER), "DEMO-001",
            "Synthetic evaluation " + case["id"], "Synthetic site",
            tuple(Selection(code, Decimal("1")) for code in codes))
        try:
            result = run_assistant(quote, case["question"], repo)
        except AssistantError as exc:
            results.append({"id": case["id"], "error": str(exc), "manual_review": "not_run"})
            print(json.dumps({"id": case["id"], "status": "error"}), flush=True)
            break  # Do not burn free-tier quota in a failure/retry loop.
        expected_status = "answered" if case["answerable"] else "insufficient_information"
        results.append({"id": case["id"], "question": case["question"],
            "expected_status": expected_status, "status_matches": result["status"] == expected_status,
            "expected_document": case["expected_document"], "result": result,
            "manual_review": "not_run"})
        print(json.dumps({"id": case["id"], "status": result["status"],
                          "status_matches": result["status"] == expected_status}), flush=True)
        Path(args.output).write_text(json.dumps({"model": CHAT_MODEL, "evaluated_commit": code_version, "cases": results,
            "held_out": False, "manual_quality_evaluated": False}, ensure_ascii=False, indent=2))
        if len(results) < args.limit:
            time.sleep(args.pause)
    Path(args.output).write_text(json.dumps({"model": CHAT_MODEL, "cases": results,
        "held_out": False, "manual_quality_evaluated": False}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
