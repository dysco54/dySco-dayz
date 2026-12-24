"""The worktrees skill must exist, have front matter, and carry its key rules."""
import re
import unittest
from pathlib import Path

PATH = Path(__file__).resolve().parent.parent / "skills" / "worktrees" / "SKILL.md"
KEY_WORDS = ["worktree", "origin/main", "stash", "never", "merged", "force", "unmerged",
             "branch", "status", "cd", "parallel", "prune"]


class WorktreesSkill(unittest.TestCase):
    def test_exists_with_front_matter(self):
        self.assertTrue(PATH.exists(), "skills/worktrees/SKILL.md is missing")
        text = PATH.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        self.assertIsNotNone(m)
        self.assertIn("name: worktrees", m.group(1))

    def test_key_rules_present(self):
        text = PATH.read_text(encoding="utf-8").lower()
        for word in KEY_WORDS:
            with self.subTest(word=word):
                self.assertIn(word, text)

    def test_clean_up_looks_at_ignored_files(self):
        """Git deletes them with the folder and says nothing, and a plain status does not show them."""
        clean_up = PATH.read_text(encoding="utf-8").split("## Clean up", 1)[1].split("\n## ", 1)[0]
        self.assertIn("status --porcelain --ignored", clean_up)

    def test_sections(self):
        text = PATH.read_text(encoding="utf-8")
        self.assertIn("## Measured", text)
        self.assertIn("See CREDITS.md", text)
