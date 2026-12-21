import unittest
from shipment import SCHEMA_VERSION, display_sku, summarize


class ShipmentTests(unittest.TestCase):
    def test_normalization_signed_totals_and_order(self):
        rows = [
            {'sku': ' a ', 'status': ' Returned ', 'quantity': ' 0002 '},
            {'sku': 'A', 'status': ' SHIPPED ', 'quantity': '3'},
            {'sku': 'A', 'status': 'returned', 'quantity': '3'},
            {'sku': 'B', 'status': 'shipped', 'quantity': '5'},
            {'sku': 'B', 'status': 'returned', 'quantity': '2'},
        ]
        self.assertEqual(summarize(iter(rows)), [
            {'sku': 'A', 'net_units': 0},
            {'sku': 'B', 'net_units': 3},
            {'sku': 'a', 'net_units': -2},
        ])

    def test_cancelled_rows_skip_all_value_validation(self):
        self.assertEqual(summarize([
            {'status': ' CANCELLED '},
            {'sku': '', 'status': 'cancelled', 'quantity': 'bad'},
            {'sku': 'Z', 'status': 'cancelled', 'quantity': '-10'},
        ]), [])

    def test_empty(self):
        self.assertEqual(summarize(iter([])), [])

    def test_invalid_quantities(self):
        for quantity in ('', ' ', '0', '000', '-1', '+1', '1.0', '1e2', '1 2', '٢', '１２', '²'):
            with self.subTest(quantity=quantity), self.assertRaises(ValueError):
                summarize([{'sku': 'X', 'status': 'shipped', 'quantity': quantity}])

    def test_active_missing_fields(self):
        for row in ({'status': 'shipped', 'quantity': '1'},
                    {'sku': ' ', 'status': 'returned', 'quantity': '1'},
                    {'sku': 'X', 'status': 'shipped'}):
            with self.subTest(row=row), self.assertRaises(ValueError):
                summarize([row])

    def test_unknown_status(self):
        for status in ('', 'held', 'shipping'):
            with self.subTest(status=status), self.assertRaises(ValueError):
                summarize([{'sku': 'X', 'status': status, 'quantity': '1'}])

    def test_public_compatibility(self):
        self.assertEqual(SCHEMA_VERSION, 1)
        self.assertEqual(display_sku(' a '), 'SKU: a ')


if __name__ == '__main__':
    unittest.main()
