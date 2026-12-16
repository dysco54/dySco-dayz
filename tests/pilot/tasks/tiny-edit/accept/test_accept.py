import unittest
from greet import farewell, hello


class Accept(unittest.TestCase):
    def test_new_farewell(self):
        self.assertEqual(farewell("Sam"), "See you soon, Sam.")

    def test_hello_unchanged(self):
        self.assertEqual(hello("Sam"), "Hello, Sam!")


if __name__ == "__main__":
    unittest.main()
