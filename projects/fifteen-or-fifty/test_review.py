import unittest
from io import StringIO
from review import audit, read_orders

class OrderTests(unittest.TestCase):
    def test_boundary(self):
        with open('orders.csv') as data:
            rows = read_orders(data)
        self.assertEqual(audit(rows,3201)[1]['gap_inr'],3200)
        self.assertTrue(audit(rows,3200)[1]['confirm'])

    def test_duplicate(self):
        with open('orders.csv') as data:
            text = data.read()
        with self.assertRaises(ValueError):
            read_orders(StringIO(text+text.splitlines()[1]))
