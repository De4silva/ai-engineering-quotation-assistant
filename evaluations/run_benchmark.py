"""Opt-in frozen-application benchmark; no stored quotation writes or secret output."""
import argparse
import hashlib
import json
import subprocess
import time
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from app.assistant import AssistantError, CHAT_MODEL, calculation, run_assistant
from app.catalog import Selection, load_demo_catalog
from app.database import PostgresRepository
from app.knowledge import load_sources
from app.workflow import Actor, Role, QuoteWorkflow

BASELINE = "d8400b8b989a9744a856ca5bdcad48e41263c3ab"
DATASETS = {"development": "evaluations/knowledge-cases.json",
            "heldout": "evaluations/heldout-cases.json"}


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def failure_category(exc):
    """Only safe categories; never serialize provider messages, URLs or credentials."""
    seen = set()
    while exc is not None and id(exc) not in seen:
        seen.add(id(exc))
        code = getattr(exc, "code", None)
        if isinstance(code, int) and not isinstance(code, bool):
            if code == 429:
                return "provider_rate_limit"
            if code in (401, 403, 404):
                return "provider_access"
            if code >= 500:
                return "provider_availability"
        if type(exc).__name__ in {"TimeoutError", "ReadTimeout", "ConnectTimeout", "ConnectError"}:
            return "provider_network"
        exc = exc.__cause__ or exc.__context__
    return "unverified_response"


def corpus_guard(repo):
    expected = sorted((d.document_id, d.version,
        hashlib.sha256(d.model_dump_json().encode()).hexdigest()) for d in load_sources())
    with repo.connect() as conn:
        actual = conn.execute("SELECT document_id,version,content_hash "
            "FROM quotation_app.knowledge_documents WHERE active "
            "ORDER BY document_id,version").fetchall()
    if expected != [tuple(row) for row in actual]:
        raise RuntimeError("Managed active corpus does not match frozen source manifest")
    return hashlib.sha256(json.dumps(expected).encode()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", choices=DATASETS, required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--pause", type=float, default=15)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    if not 0 <= args.pause <= 60:
        parser.error("Pause must be between zero and sixty seconds")
    application_tree = git("rev-parse", "HEAD:app")
    if application_tree != git("rev-parse", BASELINE + ":app"):
        parser.error("Application changed since frozen baseline; start a new benchmark version")
    dataset_path = Path(DATASETS[args.dataset])
    raw = dataset_path.read_bytes()
    cases = json.loads(raw)
    if not 1 <= len(cases) <= 50 or len({c["id"] for c in cases}) != len(cases):
        parser.error("Dataset must contain unique bounded cases")
    repo = PostgresRepository.from_environment()
    manifest_hash = corpus_guard(repo)
    identity = {"model": CHAT_MODEL, "application_baseline": BASELINE,
        "application_tree": application_tree,
        "dataset": args.dataset, "dataset_sha256": hashlib.sha256(raw).hexdigest(),
        "corpus_manifest_sha256": manifest_hash}
    output = Path(args.output)
    report = {**identity, "runner_commit": git("rev-parse", "HEAD"),
        "started_at": datetime.now(timezone.utc).isoformat(), "cases": [],
        "held_out": args.dataset == "heldout", "independent_review": "pending"}
    if output.exists():
        if not args.resume:
            parser.error("Output exists; use --resume or choose a new filename")
        previous = json.loads(output.read_text())
        if any(previous.get(k) != v for k, v in identity.items()):
            parser.error("Cannot combine different application, dataset, corpus or model versions")
        report = previous
    done = {c["id"] for c in report["cases"]}
    for case in cases:
        if case["id"] in done:
            continue
        codes = case["service_codes"] or ["SCF-001"]
        quantities = case.get("quantities", {})
        quote = QuoteWorkflow(load_demo_catalog()).create(
            Actor("synthetic-evaluation", Role.ENGINEER), case.get("customer_id", "DEMO-001"),
            "Synthetic benchmark " + case["id"], "Synthetic site",
            tuple(Selection(code, Decimal(quantities.get(code, "1"))) for code in codes))
        row = {"id": case["id"], "question": case["question"],
            "expected_status": "answered" if case["answerable"] else "insufficient_information",
            "independent_review": "pending"}
        stop = False
        started = time.monotonic()
        try:
            result = run_assistant(quote, case["question"], repo)
            expected_docs = case.get("expected_documents",
                [case["expected_document"]] if case.get("expected_document") else [])
            row.update({"result": result, "completed": True,
                "status_matches": result["status"] == row["expected_status"],
                "expected_documents": expected_docs,
                "expected_sources_cited": set(expected_docs) <= {
                    e["document_id"] for e in result["evidence"]},
                "pricing_matches": result["pricing"] == calculation(quote)})
        except AssistantError as exc:
            category = failure_category(exc)
            row.update({"completed": False, "failure_category": category,
                        "status_matches": False, "pricing_matches": False})
            stop = category.startswith("provider_")
        row["elapsed_seconds"] = round(time.monotonic() - started, 2)
        report["cases"].append(row)
        report["summary"] = {
            "planned": len(cases), "attempted": len(report["cases"]),
            "completed": sum(c.get("completed", False) for c in report["cases"]),
            "status_matches": sum(c.get("status_matches", False) for c in report["cases"]),
            "pricing_matches": sum(c.get("pricing_matches", False) for c in report["cases"]),
            "semantic_accuracy_established": False}
        report["finished"] = len(report["cases"]) == len(cases)
        report["stopped_for_provider"] = stop
        output.parent.mkdir(parents=True, exist_ok=True)
        temporary = output.with_suffix(output.suffix + ".tmp")
        temporary.write_text(json.dumps(report, ensure_ascii=False, indent=2))
        temporary.replace(output)
        print(json.dumps({"id": row["id"], "completed": row["completed"],
                          "status_matches": row["status_matches"],
                          "failure_category": row.get("failure_category")}), flush=True)
        if stop:
            break  # Preserve failure; no automatic retry/quota loop.
        if len(report["cases"]) < len(cases):
            time.sleep(args.pause)
    print(json.dumps(report.get("summary", {})), flush=True)


if __name__ == "__main__":
    main()
