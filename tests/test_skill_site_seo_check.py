"""site-seo-check must exist, have front matter and carry its key rules."""
import re
import unittest
from pathlib import Path

PATH = Path(__file__).resolve().parent.parent / "skills" / "site-seo-check" / "SKILL.md"


class SiteSeoCheck(unittest.TestCase):
    def test_exists_with_front_matter(self):
        self.assertTrue(PATH.exists(), "site-seo-check skill is missing")
        text = PATH.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        self.assertIsNotNone(m)
        self.assertIn("name: site-seo-check", m.group(1))
        self.assertIn("description:", m.group(1))

    def test_key_rules(self):
        text = PATH.read_text(encoding="utf-8").lower()
        for must in ("read-only", "meta description", "alt text", "sitemap", "robots.txt",
                     "schema", "canonical", "ranked by impact", "local", "not checked",
                     "draft", "approve", "no paid tools", "## measured", "an early signal.",
                     "gptbot", "oai-searchbot", "claude-searchbot", "perplexitybot", "google-extended",
                     "training", "raw html", "llms.txt", "no proven effect", "sameas",
                     "never bypass", "duplicate meta"):
            with self.subTest(rule=must):
                self.assertIn(must, text)


if __name__ == "__main__":
    unittest.main()
