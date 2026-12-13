"""Rules the brand-brief skill must carry. Run: python -m unittest discover -s tests"""
import re
import unittest
from pathlib import Path

PATH = Path(__file__).resolve().parent.parent / "skills" / "brand-brief" / "SKILL.md"


class BrandBrief(unittest.TestCase):
    def test_exists_with_front_matter(self):
        self.assertTrue(PATH.exists(), "brand-brief skill is missing")
        text = PATH.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        self.assertIsNotNone(m, "needs --- front matter")
        self.assertIn("name: brand-brief", m.group(1))
        self.assertIn("description:", m.group(1))

    def test_covers_the_agreed_rules(self):
        text = PATH.read_text(encoding="utf-8").lower()
        for must in ("who it serves", "words to use", "words to avoid", "proof points",
                     "never publish", "never scrape", "own site", "live", "draft",
                     "approve", "engagement", "sign", "cold outreach", "docs/brand/brief.md",
                     "early signal", "credits.md"):
            with self.subTest(rule=must):
                self.assertIn(must, text)


if __name__ == "__main__":
    unittest.main()
