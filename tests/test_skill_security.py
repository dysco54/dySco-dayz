"""Checks that skills/security/SKILL.md exists and carries its key rules."""
import re
import unittest
from pathlib import Path

PATH = Path(__file__).resolve().parent.parent / "skills" / "security" / "SKILL.md"
KEY_WORDS = ["ledger", "independent", "incremental", "concrete harm", "reachable", "fingerprint",
             "failing test", "redact", "confidence", "dismissed", "last audited"]


class SecuritySkill(unittest.TestCase):
    def test_exists_with_front_matter(self):
        self.assertTrue(PATH.exists(), "skills/security/SKILL.md is missing")
        text = PATH.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        self.assertIsNotNone(m)
        self.assertIn("name: security", m.group(1))
        self.assertIn("description:", m.group(1))

    def test_has_key_rules(self):
        text = PATH.read_text(encoding="utf-8").lower()
        for word in KEY_WORDS:
            with self.subTest(word=word):
                self.assertIn(word.lower(), text)

    def test_has_measured_and_credit(self):
        text = PATH.read_text(encoding="utf-8")
        self.assertIn("## Measured", text)
        self.assertIn("See CREDITS.md", text)
