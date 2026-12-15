import unittest
from fastapi.testclient import TestClient
from app.main import app


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_health(self):
        self.assertEqual(self.client.get("/health").json()["status"], "ok")

    def test_preview(self):
        response = self.client.post("/api/pricing/preview", json={
            "lines": [{"service_code": "SYN-001", "base_unit_price": "1000",
                       "quantity": "2", "discount_percent": "10"}], "vat_percent": "18"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["total"], "2124.00")
        self.assertTrue(response.json()["preview_only"])

    def test_missing_discount_and_bad_quantity_rejected(self):
        for line in [
            {"service_code": "SYN-001", "base_unit_price": "1000", "quantity": "1"},
            {"service_code": "SYN-001", "base_unit_price": "1000", "quantity": "0",
             "discount_percent": "0"},
        ]:
            with self.subTest(line=line):
                self.assertEqual(self.client.post("/api/pricing/preview",
                    json={"lines": [line]}).status_code, 422)
