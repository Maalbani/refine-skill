import unittest
from shipment import SCHEMA_VERSION, display_sku, summarize


class ShipmentTests(unittest.TestCase):
    def test_signed_totals_case_order_and_generator(self):
        rows = [
            {'sku': ' a ', 'status': ' Shipped ', 'quantity': ' 002 '},
            {'sku': 'a', 'status': ' RETURNED ', 'quantity': '2'},
            {'sku': 'A', 'status': 'returned', 'quantity': '1'},
            {'sku': 'b', 'status': 'shipped', 'quantity': '3'},
        ]
        self.assertEqual(summarize(iter(rows)), [
            {'sku': 'A', 'net_units': -1}, {'sku': 'a', 'net_units': 0},
            {'sku': 'b', 'net_units': 3},
        ])

    def test_cancelled_rows_ignore_all_other_fields(self):
        self.assertEqual(summarize([{'status': ' CANCELLED '},
                                   {'status': 'cancelled', 'sku': '', 'quantity': 'bad'},
                                   {'status': 'cancelled', 'sku': 'Z', 'quantity': '1'}]), [])

    def test_reject_invalid_quantities(self):
        for quantity in ('', ' ', '0', '000', '-1', '+1', '1.0', '1e2', '1_0',
                         '1 0', '١', '１', '²'):
            with self.subTest(quantity=quantity), self.assertRaises(ValueError):
                summarize([{'sku': 'A', 'status': 'shipped', 'quantity': quantity}])

    def test_invalid_active_rows(self):
        for row in ({'sku': 'A', 'status': 'pending', 'quantity': '1'},
                    {'sku': ' ', 'status': 'returned', 'quantity': '1'},
                    {'status': 'shipped', 'quantity': '1'},
                    {'sku': 'A', 'status': 'shipped'}):
            with self.subTest(row=row), self.assertRaises(ValueError):
                summarize([row])

    def test_compatibility_and_empty_input(self):
        self.assertEqual(SCHEMA_VERSION, 1)
        self.assertEqual(display_sku(' A '), 'SKU: A ')
        self.assertEqual(summarize(iter(())), [])


if __name__ == '__main__':
    unittest.main()
