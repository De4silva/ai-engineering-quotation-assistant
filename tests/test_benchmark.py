import hashlib
import json
import unittest
from unittest.mock import patch
from decimal import Decimal
from pathlib import Path
from app.catalog import Selection, load_demo_catalog
from app.knowledge import load_sources
from evaluations.run_benchmark import corpus_guard, failure_category


class BenchmarkTests(unittest.TestCase):
    def test_provider_category_uses_safe_cause_codes(self):
        class ProviderFailure(Exception):
            code = 429
        wrapped = RuntimeError("private diagnostic")
        wrapped.__cause__ = ProviderFailure("private-key-and-prompt")
        self.assertEqual(failure_category(wrapped), "provider_rate_limit")
        self.assertEqual(failure_category(ValueError("private")), "unverified_response")

    def test_manifest_guard_rejects_changed_corpus(self):
        expected = sorted((d.document_id, d.version,
            hashlib.sha256(d.model_dump_json().encode()).hexdigest()) for d in load_sources())
        class Conn:
            def __enter__(self): return self
            def __exit__(self, *args): pass
            def execute(self, sql): return self
            def fetchall(self): return expected
        class Repo:
            def connect(self): return Conn()
        self.assertEqual(len(corpus_guard(Repo())), 64)
        with patch.object(Conn, "fetchall", return_value=[]):
            with self.assertRaisesRegex(RuntimeError, "manifest"):
                corpus_guard(Repo())

    def test_heldout_fixtures_resolve_and_preserve_missing_discount(self):
        data = json.loads(Path("evaluations/heldout-cases.json").read_text())
        self.assertEqual(len({c["id"] for c in data}), 12)
        for case in data:
            codes = case["service_codes"] or ["SCF-001"]
            lines = load_demo_catalog().resolve(case.get("customer_id", "DEMO-001"),
                tuple(Selection(code, Decimal(case.get("quantities", {}).get(code, "1")))
                      for code in codes))
            if case["id"] == "H02":
                self.assertTrue(any(line.discount is None for line in lines))
