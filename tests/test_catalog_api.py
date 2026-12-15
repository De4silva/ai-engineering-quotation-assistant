import unittest
from fastapi.testclient import TestClient
from app.main import app


class CatalogApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def preview(self, customer="DEMO-001", code="SCF-001", quantity="1", **extra):
        return self.client.post("/api/quotations/preview", json={
            "customer_id": customer,
            "selections": [{"service_code": code, "quantity": quantity, **extra}]})

    def test_catalog_and_customer_counts(self):
        self.assertEqual(len(self.client.get("/api/catalog").json()["services"]), 15)
        self.assertEqual(len(self.client.get("/api/customers").json()["customers"]), 5)

    def test_authoritative_lookup_and_structured_output(self):
        response = self.preview()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["total"], "1144.60")
        self.assertEqual(response.json()["lines"][0]["discount_percent"], "3")
        self.assertTrue(response.json()["preview_only"])

    def test_missing_discount_is_explicit_not_zero(self):
        data = self.preview("DEMO-005", "SAF-001").json()
        self.assertIsNone(data["total"])
        self.assertEqual(data["missing_information"][0]["service_group"], "safety")

    def test_cannot_supply_price_or_discount(self):
        for extra in [{"base_unit_price": "1"}, {"discount_percent": "100"}]:
            with self.subTest(extra=extra):
                self.assertEqual(self.preview(**extra).status_code, 422)

    def test_unknown_codes_and_fractional_plans(self):
        self.assertEqual(self.preview(code="UNKNOWN").status_code, 422)
        self.assertEqual(self.preview(customer="UNKNOWN").status_code, 422)
        self.assertEqual(self.preview(quantity="1.5").status_code, 422)

    def test_fractional_consultation(self):
        self.assertEqual(self.preview(code="CON-001", quantity="1.5").status_code, 200)

    def test_no_unauthenticated_approval_endpoint(self):
        self.assertEqual(self.client.post("/api/quotations/fake/approve",
            json={"role": "engineer"}).status_code, 404)
