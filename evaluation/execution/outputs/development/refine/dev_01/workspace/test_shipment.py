import unittest

from shipment import SCHEMA_VERSION, display_sku, summarize


class ShipmentTests(unittest.TestCase):
    def test_normalization_sorting_and_net_totals(self):
        rows = [
            {"sku": " a ", "status": " SHIPPED ", "quantity": " 005 "},
            {"sku": "a", "status": "returned", "quantity": "5"},
            {"sku": "Z", "status": "Returned", "quantity": "2"},
            {"sku": "A", "status": "shipped", "quantity": "3"},
        ]
        self.assertEqual(summarize(iter(rows)), [
            {"sku": "A", "net_units": 3},
            {"sku": "Z", "net_units": -2},
            {"sku": "a", "net_units": 0},
        ])

    def test_cancelled_ignores_missing_or_invalid_fields(self):
        self.assertEqual(summarize([
            {"status": " CANCELLED "},
            {"status": "cancelled", "sku": "ignored", "quantity": "bad"},
        ]), [])

    def test_invalid_quantities(self):
        for quantity in ("", " ", "0", "000", "-1", "+2", "1.0", "1e2",
                         "1_000", "1 2", "١", "２", "²"):
            with self.subTest(quantity=quantity), self.assertRaises(ValueError):
                summarize([{"sku": "A", "status": "shipped", "quantity": quantity}])

    def test_unknown_status_and_empty_sku(self):
        for row in (
            {"sku": "A", "status": "pending", "quantity": "1"},
            {"sku": "A", "status": "", "quantity": "1"},
            {"sku": "  ", "status": "returned", "quantity": "1"},
        ):
            with self.subTest(row=row), self.assertRaises(ValueError):
                summarize([row])

    def test_empty_and_public_compatibility(self):
        self.assertEqual(summarize([]), [])
        self.assertEqual(SCHEMA_VERSION, 1)
        self.assertEqual(display_sku(" a "), "SKU: a ")


if __name__ == "__main__":
    unittest.main()
