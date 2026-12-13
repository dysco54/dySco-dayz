"""Shape rules every dySco-dayz skill must follow. Run: python -m unittest discover -s tests"""
import re
import unittest
from pathlib import Path

SKILLS = Path(__file__).resolve().parent.parent / "skills"
MAX_LINES = 150

# Skills that must only run when the user asks for them
USER_ONLY = {"handoff"}


def front_matter(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None, text
    fields = {}
    for line in m.group(1).splitlines():
        key, sep, value = line.partition(":")
        if sep and not line.startswith(" "):
            fields[key.strip()] = value.strip().strip('"')
    return fields, text


class SkillShape(unittest.TestCase):
    def test_every_skill_has_valid_front_matter(self):
        for folder in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
            with self.subTest(skill=folder.name):
                fields, _ = front_matter(folder / "SKILL.md")
                self.assertIsNotNone(fields, "SKILL.md must start with --- front matter")
                self.assertEqual(fields.get("name"), folder.name)
                self.assertGreater(len(fields.get("description", "")), 40)
                self.assertLessEqual(len(fields.get("description", "")), 1024)

    def test_every_skill_is_short(self):
        for folder in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
            with self.subTest(skill=folder.name):
                lines = (folder / "SKILL.md").read_text(encoding="utf-8").count("\n")
                self.assertLessEqual(lines, MAX_LINES)

    def test_user_only_skills_never_fire_on_their_own(self):
        for name in USER_ONLY:
            with self.subTest(skill=name):
                path = SKILLS / name / "SKILL.md"
                self.assertTrue(path.exists(), f"{name} skill is missing")
                fields, _ = front_matter(path)
                self.assertEqual(fields.get("disable-model-invocation"), "true")

    def test_handoff_covers_the_agreed_sections(self):
        path = SKILLS / "handoff" / "SKILL.md"
        self.assertTrue(path.exists(), "handoff skill is missing")
        text = path.read_text(encoding="utf-8").lower()
        for must in ("goal", "done", "state", "decisions", "next step", "open questions",
                     "suggested skills", ".claude/handoffs", "~/.claude/handoffs",
                     "re-check", "redact"):
            with self.subTest(section=must):
                self.assertIn(must, text)


if __name__ == "__main__":
    unittest.main()
