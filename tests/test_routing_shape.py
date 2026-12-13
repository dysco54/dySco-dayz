"""Routing files: every skill has realistic prompts that should and should not trigger it.

This checks the shape only (no model is called). scripts/route_check.py asks a real model,
locally, and is never part of CI.
"""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
ROUTING = ROOT / "tests" / "routing"
MIN_SHOULD, MIN_SHOULD_NOT = 4, 3

STOP = set("""about above after again also and any are because been before being between both but can could
did does doing done down each every for from further get got had has have having her here him his how into its
just like make more most need needs not now off once only other our out over own same she should some such than
that the their them then there these they this those through too under until upon very want was were what when
where which while who whom why will with would you your please can't don't it's i'm i've let's lets help
using use used code project thing things stuff look looks looking take taking give going gonna""".split())


def words(text):
    return {w for w in re.findall(r"[a-z][a-z'-]{3,}", text.lower()) if w not in STOP}


def load():
    return {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted(ROUTING.glob("*.json"))}


def description(name):
    text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
    m = re.search(r'^description:\s*"?(.*?)"?\s*$', text, re.M)
    return m.group(1)


class RoutingShape(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.skills = sorted(p.name for p in SKILLS.iterdir() if p.is_dir())
        cls.data = load()

    def test_every_skill_has_a_routing_file_and_no_extras(self):
        self.assertEqual(sorted(self.data), self.skills)

    def test_counts_are_met(self):
        for name, d in self.data.items():
            with self.subTest(skill=name):
                self.assertEqual(set(d), {"should", "should_not"})
                self.assertGreaterEqual(len(d["should"]), MIN_SHOULD)
                self.assertGreaterEqual(len(d["should_not"]), MIN_SHOULD_NOT)
                for p in d["should"]:
                    self.assertIsInstance(p, str)
                    if not p.startswith("/"):  # slash commands are short by nature
                        self.assertGreater(len(p.split()), 3, f"too short to be realistic: {p!r}")

    def test_belongs_to_names_a_real_other_skill(self):
        for name, d in self.data.items():
            for item in d["should_not"]:
                with self.subTest(skill=name, prompt=item.get("prompt", "")[:40]):
                    self.assertEqual(set(item), {"prompt", "belongs_to"})
                    self.assertIn(item["belongs_to"], self.skills)
                    self.assertNotEqual(item["belongs_to"], name)
                    self.assertGreater(len(item["prompt"].split()), 3)

    def test_no_prompt_is_a_should_for_two_skills(self):
        seen = {}
        for name, d in self.data.items():
            for p in d["should"]:
                key = p.strip().lower()
                self.assertNotIn(key, seen, f"{p!r} is a should for {name} and {seen.get(key)}")
                seen[key] = name

    def test_should_not_prompt_is_not_also_a_should_for_the_same_skill(self):
        for name, d in self.data.items():
            should = {p.strip().lower() for p in d["should"]}
            for item in d["should_not"]:
                with self.subTest(skill=name):
                    self.assertNotIn(item["prompt"].strip().lower(), should)

    def test_description_shares_a_distinctive_keyword_with_the_should_prompts(self):
        failing = []
        for name, d in self.data.items():
            desc_words = words(description(name)) | words(name.replace("-", " "))
            prompt_words = set().union(*(words(p) for p in d["should"]))
            if not desc_words & prompt_words:
                failing.append(name)
        self.assertEqual(failing, [], f"descriptions with no keyword from their should prompts: {failing}")

    def test_descriptions_are_a_sane_length(self):
        for name in self.skills:
            with self.subTest(skill=name):
                self.assertTrue(40 <= len(description(name)) <= 1024)


if __name__ == "__main__":
    unittest.main()
