"""The verification skill must exist and carry its key rules. Run: python -m unittest discover -s tests"""
import re
import unittest
from pathlib import Path

PATH = Path(__file__).resolve().parent.parent / "skills" / "verification" / "SKILL.md"


class VerificationSkill(unittest.TestCase):
    def test_exists_with_front_matter(self):
        self.assertTrue(PATH.exists(), "skills/verification/SKILL.md is missing")
        m = re.match(r"^---\n(.*?)\n---\n", PATH.read_text(encoding="utf-8"), re.S)
        self.assertIsNotNone(m)
        self.assertIn("name: verification", m.group(1))

    def test_key_rules_present(self):
        text = PATH.read_text(encoding="utf-8").lower()
        for must in ("fresh", "exit code", "should work", "diff", "subagent", "red", "green",
                     "requirements", "checklist", "not run", "evidence", "## measured", "one run: an early signal."):
            with self.subTest(rule=must):
                self.assertIn(must, text)


if __name__ == "__main__":
    unittest.main()
