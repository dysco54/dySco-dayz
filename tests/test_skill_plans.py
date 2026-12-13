"""The plans skill must exist, have front matter, and carry its key rules."""
import re
import unittest
from pathlib import Path

PATH = Path(__file__).resolve().parent.parent / "skills" / "plans" / "SKILL.md"
KEY_WORDS = ["docs/specs", "docs/lessons", "check", "Expected", "interface", "order",
             "re-plan", "ledger", "surprise", "one step", "Measured", "CREDITS.md"]


class PlansSkill(unittest.TestCase):
    def test_exists_with_front_matter(self):
        self.assertTrue(PATH.exists(), "skills/plans/SKILL.md is missing")
        text = PATH.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        self.assertIsNotNone(m)
        self.assertIn("name: plans", m.group(1))
        self.assertIn("description:", m.group(1))

    def test_has_key_rules(self):
        text = PATH.read_text(encoding="utf-8")
        for word in KEY_WORDS:
            with self.subTest(word=word):
                self.assertIn(word.lower(), text.lower())

    def test_measured_section(self):
        text = PATH.read_text(encoding="utf-8")
        self.assertIn("One run: an early signal.", text)
        self.assertNotIn("Not measured yet.", text)


if __name__ == "__main__":
    unittest.main()
