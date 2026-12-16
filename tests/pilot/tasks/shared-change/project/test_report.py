import unittest
from report import low_stock


class Report(unittest.TestCase):
    def test_low_stock(self):
        self.assertEqual(low_stock("stock.csv"), ["bolts"])


if __name__ == "__main__":
    unittest.main()
