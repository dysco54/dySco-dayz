"""Checks for the lessons skill. Run: python -m unittest discover -s tests"""
import re
import unittest
from pathlib import Path

PATH = Path(__file__).resolve().parent.parent / "skills" / "lessons" / "SKILL.md"
KEY_WORDS = ["docs/lessons/", "trigger", "rule", "dated", "one file per topic", "prune", "stale",
             "memory", "plan", "spec", "## Measured", "## Measured"]


class LessonsSkill(unittest.TestCase):
    def test_exists_with_front_matter(self):
        self.assertTrue(PATH.exists(), "skills/lessons/SKILL.md is missing")
        text = PATH.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        self.assertIsNotNone(m)
        self.assertIn("name: lessons", m.group(1))
        self.assertIn("description:", m.group(1))

    def test_has_key_rule_words(self):
        text = PATH.read_text(encoding="utf-8")
        for word in KEY_WORDS:
            with self.subTest(word=word):
                self.assertIn(word.lower(), text.lower())

    def test_has_credit_line(self):
        self.assertIn("See CREDITS.md", PATH.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
