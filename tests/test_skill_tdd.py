"""The tdd skill must exist, have front matter and carry its key rules."""
import re
import unittest
from pathlib import Path

PATH = Path(__file__).resolve().parent.parent / "skills" / "tdd" / "SKILL.md"


class TddSkill(unittest.TestCase):
    def test_exists_with_front_matter(self):
        self.assertTrue(PATH.exists(), "tdd skill is missing")
        text = PATH.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        self.assertIsNotNone(m)
        self.assertIn("name: tdd", m.group(1))
        self.assertIn("description:", m.group(1))

    def test_has_key_rules(self):
        text = PATH.read_text(encoding="utf-8").lower()
        for must in ("failing test", "right reason", "minimal", "refactor", "regression test",
                     "mock", "whole suite", "delete", "tautolog", "one test at a time",
                     "## measured", "credit"):
            with self.subTest(rule=must):
                self.assertIn(must, text)


if __name__ == "__main__":
    unittest.main()
