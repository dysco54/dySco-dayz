"""post-pack skill must exist and carry its rule words. Run: python -m unittest discover -s tests"""
import re
import unittest
from pathlib import Path

PATH = Path(__file__).resolve().parent.parent / "skills" / "post-pack" / "SKILL.md"


class PostPackSkill(unittest.TestCase):
    def test_exists_with_front_matter(self):
        self.assertTrue(PATH.exists(), "skills/post-pack/SKILL.md is missing")
        text = PATH.read_text(encoding="utf-8")
        self.assertTrue(re.match(r"^---\nname: post-pack\ndescription: ", text))

    def test_carries_the_rule_words(self):
        text = PATH.read_text(encoding="utf-8").lower()
        for must in ("instagram", "facebook", "linkedin", "alt text", "draft",
                     "never post", "scrape", "engagement", "sign", "approve",
                     "live", "cold outreach", "tracking", "## measured",
                     "one run: an early signal."):
            with self.subTest(word=must):
                self.assertIn(must, text)


if __name__ == "__main__":
    unittest.main()
