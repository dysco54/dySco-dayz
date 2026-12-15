"""page-citability-check must exist, have front matter and carry its key rules."""
import re
import unittest
from pathlib import Path

PATH = Path(__file__).resolve().parent.parent / "skills" / "page-citability-check" / "SKILL.md"


class Skill(unittest.TestCase):
    def test_exists_with_front_matter(self):
        self.assertTrue(PATH.exists(), "page-citability-check skill is missing")
        text = PATH.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        self.assertIsNotNone(m)
        self.assertIn("name: page-citability-check", m.group(1))
        self.assertIn("description:", m.group(1))

    def test_key_rules(self):
        text = PATH.read_text(encoding="utf-8").lower()
        for must in ('read-only', 'direct answer', 'question', 'specific facts', 'author', 'date', 'no scores', 'still seo', 'never invent', 'draft', 'approve', 'not checked', '## measured', 'credit'):
            with self.subTest(rule=must):
                self.assertIn(must, text)


if __name__ == "__main__":
    unittest.main()
