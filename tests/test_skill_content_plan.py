"""content-plan skill must exist and carry its key rules. Run: python -m unittest discover -s tests"""
import re
import unittest
from pathlib import Path

PATH = Path(__file__).resolve().parent.parent / "skills" / "content-plan" / "SKILL.md"
KEY_WORDS = ["ledger", "slots", "never publish", "scrape", "invent", "engagement",
             "cold outreach", "approve", "draft", "live", "## Measured", "CREDITS.md"]


class ContentPlanSkill(unittest.TestCase):
    def test_exists_with_front_matter(self):
        self.assertTrue(PATH.exists(), "skills/content-plan/SKILL.md is missing")
        text = PATH.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        self.assertIsNotNone(m)
        self.assertIn("name: content-plan", m.group(1))

    def test_has_key_rules(self):
        text = PATH.read_text(encoding="utf-8").lower()
        for word in KEY_WORDS:
            with self.subTest(word=word):
                self.assertIn(word.lower(), text)

    def test_has_measured_heading(self):
        self.assertIn("## Measured", PATH.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
