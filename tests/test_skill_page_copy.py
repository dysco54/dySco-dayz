"""page-copy skill must exist, have front matter and carry its key rules."""
import re
import unittest
from pathlib import Path

PATH = Path(__file__).resolve().parent.parent / "skills" / "page-copy" / "SKILL.md"


class PageCopySkill(unittest.TestCase):
    def test_exists_with_front_matter(self):
        self.assertTrue(PATH.exists(), "page-copy skill is missing")
        text = PATH.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        self.assertIsNotNone(m)
        self.assertIn("name: page-copy", m.group(1))
        self.assertIn("description:", m.group(1))

    def test_key_rules_present(self):
        text = PATH.read_text(encoding="utf-8").lower()
        for word in ("headline", "plain words", "proof", "call to action", "invented",
                     "fact sheet", "draft", "approve", "never publish", "live",
                     "## measured", "credits.md"):
            with self.subTest(word=word):
                self.assertIn(word, text)


if __name__ == "__main__":
    unittest.main()
