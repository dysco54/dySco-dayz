import unittest
from greet import hello


class Greet(unittest.TestCase):
    def test_hello(self):
        self.assertEqual(hello("Sam"), "Hello, Sam!")


if __name__ == "__main__":
    unittest.main()
