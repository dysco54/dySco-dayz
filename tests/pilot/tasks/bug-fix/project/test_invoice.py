import unittest
from invoice import discounted, total


class Invoice(unittest.TestCase):
    def test_no_discount(self):
        self.assertEqual(discounted(10.0, 0), 10.0)

    def test_total(self):
        self.assertEqual(total([(2.0, 3)]), 6.0)


if __name__ == "__main__":
    unittest.main()
