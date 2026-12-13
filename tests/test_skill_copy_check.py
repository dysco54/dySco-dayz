"""copy-check skill: must exist, have front matter, and carry its key rules."""
import re
import unittest
from pathlib import Path

PATH = Path(__file__).resolve().parent.parent / "skills" / "copy-check" / "SKILL.md"
KEY_WORDS = ["line-level", "unsupported", "jargon", "call to action", "brand brief",
             "AI-sounding", "never publish", "never scrape", "engagement", "sign",
             "approve", "## Measured"]


class CopyCheck(unittest.TestCase):
    def test_exists_with_front_matter(self):
        self.assertTrue(PATH.exists(), "skills/copy-check/SKILL.md is missing")
        text = PATH.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        self.assertIsNotNone(m)
        self.assertIn("name: copy-check", m.group(1))
        self.assertIn("description:", m.group(1))

    def test_key_rules_present(self):
        text = PATH.read_text(encoding="utf-8").lower()
        for word in KEY_WORDS:
            with self.subTest(word=word):
                self.assertIn(word.lower(), text)

    def test_has_measured_and_credit(self):
        text = PATH.read_text(encoding="utf-8")
        self.assertIn("## Measured", text)
        self.assertIn("See CREDITS.md", text)
