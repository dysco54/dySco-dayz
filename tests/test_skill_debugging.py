"""The debugging skill must exist and carry its key rules. Run: python -m unittest discover -s tests"""
import re
import unittest
from pathlib import Path

PATH = Path(__file__).resolve().parent.parent / "skills" / "debugging" / "SKILL.md"
KEY_WORDS = ["reproduce", "twice", "loop", "root cause", "hypothesis", "one at a time",
             "boundary", "failing test", "revert", "Measured", "CREDITS.md"]


class DebuggingSkill(unittest.TestCase):
    def test_exists_with_front_matter(self):
        self.assertTrue(PATH.exists(), "skills/debugging/SKILL.md is missing")
        text = PATH.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        self.assertIsNotNone(m)
        self.assertIn("name: debugging", m.group(1))
        self.assertIn("description:", m.group(1))

    def test_has_key_rules(self):
        text = PATH.read_text(encoding="utf-8").lower()
        for word in KEY_WORDS:
            with self.subTest(word=word):
                self.assertIn(word.lower(), text)
