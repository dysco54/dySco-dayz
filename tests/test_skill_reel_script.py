"""reel-script skill: must exist, have front matter and carry its key rules."""
import re
import unittest
from pathlib import Path

PATH = Path(__file__).resolve().parent.parent / "skills" / "reel-script" / "SKILL.md"


class ReelScript(unittest.TestCase):
    def test_exists_with_front_matter(self):
        self.assertTrue(PATH.exists(), "reel-script skill is missing")
        text = PATH.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        self.assertIsNotNone(m, "needs --- front matter")
        self.assertIn("name: reel-script", m.group(1))
        self.assertIn("description:", m.group(1))

    def test_key_rules_present(self):
        text = PATH.read_text(encoding="utf-8").lower()
        for must in ("hook", "first 2 seconds", "on-screen text", "shot list", "caption",
                     "hashtags", "draft", "approve", "never publish", "scrape",
                     "engagement", "sign", "cold outreach", "live", "## measured",
                     "## measured", "credits.md"):
            with self.subTest(rule=must):
                self.assertIn(must, text)


if __name__ == "__main__":
    unittest.main()
