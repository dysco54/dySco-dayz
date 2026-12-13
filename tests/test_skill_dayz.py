"""The dayz skill is the front door: it must route to real skills and keep the user's gates."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PATH = ROOT / "skills" / "dayz" / "SKILL.md"


class DayzSkill(unittest.TestCase):
    def setUp(self):
        self.assertTrue(PATH.exists(), "dayz skill is missing")
        self.text = PATH.read_text(encoding="utf-8")
        self.low = self.text.lower()

    def test_front_matter(self):
        m = re.match(r"^---\n(.*?)\n---\n", self.text, re.S)
        self.assertIsNotNone(m)
        self.assertIn("name: dayz", m.group(1))

    def test_names_every_routed_skill(self):
        for skill in ("grill", "spec", "tickets", "plans", "tdd", "debugging", "verification",
                      "blast-radius", "qa", "security", "lessons", "handoff", "brand-brief",
                      "worktrees"):
            with self.subTest(skill=skill):
                self.assertIn(skill, self.low)

    def test_has_the_agreed_rules(self):
        for must in ("one-line", "bigger than one pr", "merge", "release", "publish",
                     "approval", "draft", "/dayz stats", "dayz_usage_log=1", "off by default",
                     "never leaves", "credit"):
            with self.subTest(rule=must):
                self.assertIn(must, self.low)

    def test_every_skill_named_in_routing_table_exists(self):
        real = {p.name for p in (ROOT / "skills").iterdir() if p.is_dir()}
        table = [l for l in self.text.splitlines() if l.startswith("|")]
        self.assertTrue(table, "routing table missing")
        for line in table[2:]:
            cell = line.split("|")[2]
            for name in re.findall(r"`([a-z][a-z-]+)`", cell):
                with self.subTest(skill=name):
                    self.assertIn(name, real | {"grilling"})  # grilling is the user's own skill, if any


if __name__ == "__main__":
    unittest.main()
