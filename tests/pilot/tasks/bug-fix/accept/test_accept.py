import unittest
from invoice import discounted, total


class Accept(unittest.TestCase):
    def test_half_up(self):
        self.assertEqual(discounted(9.45, 10), 8.51)

    def test_other_half_up(self):
        self.assertEqual(discounted(0.15, 50), 0.08)

    def test_plain(self):
        self.assertEqual(discounted(10.0, 25), 7.5)

    def test_total_still_works(self):
        self.assertEqual(total([(9.45, 2)], 10), 17.02)


if __name__ == "__main__":
    unittest.main()
