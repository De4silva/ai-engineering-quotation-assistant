from decimal import Decimal as D
import unittest
from app.pricing import PricingError, PricingLine, calculate_quote


class PricingTests(unittest.TestCase):
    def line(self, price="1000", quantity="1", discount="10"):
        return PricingLine("SYN-001", D(price), D(quantity), None if discount is None else D(discount))

    def test_discount_and_vat(self):
        result = calculate_quote([self.line(quantity="2")], D("18"))
        self.assertEqual((result.subtotal, result.vat_amount, result.total),
                         (D("1800.00"), D("324.00"), D("2124.00")))

    def test_half_up_per_line_then_tax(self):
        result = calculate_quote([self.line("0.05", discount="10"),
                                  self.line("0.05", discount="10")], D("18"))
        self.assertEqual((result.subtotal, result.vat_amount, result.total),
                         (D("0.10"), D("0.02"), D("0.12")))

    def test_missing_discount_differs_from_zero(self):
        with self.assertRaises(PricingError):
            calculate_quote([self.line(discount=None)], D("18"))
        self.assertEqual(calculate_quote([self.line(discount="0")], D("18")).total, D("1180.00"))

    def test_full_discount(self):
        self.assertEqual(calculate_quote([self.line(discount="100")], D("18")).total, D("0.00"))

    def test_different_group_discounts(self):
        result = calculate_quote([self.line(discount="10"), self.line(discount="5")], D("18"))
        self.assertEqual(result.total, D("2183.00"))

    def test_fractional_hours(self):
        self.assertEqual(calculate_quote([self.line("400", "1.5", "0")], D("0")).total, D("600.00"))

    def test_invalid_values(self):
        for field, value in [("base_unit_price", D("-1")), ("quantity", D("0")),
                             ("discount_percent", D("101")), ("quantity", D("NaN")),
                             ("base_unit_price", D("Infinity")), ("quantity", 1.2)]:
            with self.subTest(field=field, value=value):
                values = dict(service_code="SYN-001", base_unit_price=D("1000"),
                              quantity=D("1"), discount_percent=D("10"))
                values[field] = value
                with self.assertRaises(PricingError):
                    calculate_quote([PricingLine(**values)], D("18"))

    def test_empty_and_invalid_vat(self):
        with self.assertRaises(PricingError):
            calculate_quote([], D("18"))
        for vat in [D("-1"), D("101"), D("NaN")]:
            with self.subTest(vat=vat), self.assertRaises(PricingError):
                calculate_quote([self.line()], vat)


if __name__ == "__main__":
    unittest.main()
