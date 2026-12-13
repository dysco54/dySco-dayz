"""Checks the positioning skill exists and keeps its key rules."""
import re
import unittest
from pathlib import Path

PATH = Path(__file__).resolve().parent.parent / "skills" / "positioning" / "SKILL.md"
KEY_WORDS = ["alternative", "different", "best for", "category", "statement", "fact sheet",
             "draft", "approve", "never publish", "never scrape", "own site", "live",
             "One run: an early signal."]


class PositioningSkill(unittest.TestCase):
    def test_exists_with_front_matter(self):
        self.assertTrue(PATH.exists(), "skills/positioning/SKILL.md is missing")
        text = PATH.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        self.assertIsNotNone(m)
        self.assertIn("name: positioning", m.group(1))
        self.assertIn("description:", m.group(1))

    def test_key_rules_present(self):
        text = PATH.read_text(encoding="utf-8").lower()
        for word in KEY_WORDS:
            with self.subTest(word=word):
                self.assertIn(word.lower(), text)

    def test_credit_and_measured(self):
        text = PATH.read_text(encoding="utf-8")
        self.assertIn("Credit:", text)
        self.assertIn("See CREDITS.md", text)
        self.assertIn("## Measured", text)


if __name__ == "__main__":
    unittest.main()
