"""The optional usage log: off by default, writes only date and skill, stats count correctly."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
LOG = SCRIPTS / "usage_log.py"
STATS = SCRIPTS / "usage_stats.py"
HOOKS = Path(__file__).resolve().parent.parent / "hooks" / "hooks.json"


def run(script, home, stdin="", on=None):
    env = {k: v for k, v in os.environ.items() if k != "DAYZ_USAGE_LOG"}
    env["HOME"] = env["USERPROFILE"] = str(home)
    if on is not None:
        env["DAYZ_USAGE_LOG"] = on
    return subprocess.run([sys.executable, str(script)], input=stdin, capture_output=True,
                          text=True, env=env, timeout=30)


def event(skill, **extra):
    data = {"tool_name": "Skill", "tool_input": {"skill": skill}, "prompt": "secret words",
            "cwd": "/private/path"}
    data.update(extra)
    return json.dumps(data)


class UsageLog(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        self.log = self.home / ".claude" / "dayz-usage.jsonl"

    def tearDown(self):
        self.tmp.cleanup()

    def test_off_by_default_writes_nothing(self):
        r = run(LOG, self.home, event("spec"))
        self.assertEqual(r.returncode, 0)
        self.assertFalse(self.log.exists())
        self.assertFalse((self.home / ".claude").exists())

    def test_only_exact_value_1_turns_it_on(self):
        for value in ("0", "", "true", "yes"):
            run(LOG, self.home, event("spec"), on=value)
        self.assertFalse(self.log.exists())

    def test_on_writes_only_date_and_skill(self):
        r = run(LOG, self.home, event("dysco-dayz:spec"), on="1")
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stdout + r.stderr, "")
        lines = self.log.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 1)
        row = json.loads(lines[0])
        self.assertEqual(set(row), {"date", "skill"})
        self.assertEqual(row["date"], date.today().isoformat())
        self.assertEqual(row["skill"], "dysco-dayz:spec")
        self.assertNotIn("secret", lines[0])
        self.assertNotIn("private", lines[0])

    def test_ignores_skills_from_outside_this_plugin(self):
        for other in ("humanizer:humanizer", "my-private-skill", "superpowers:brainstorming",
                      "dysco-dayz:not-a-real-skill"):
            run(LOG, self.home, event(other), on="1")
        self.assertFalse(self.log.exists(), "only dySco-dayz skills may be logged")

    def test_appends_one_line_per_call(self):
        run(LOG, self.home, event("tdd"), on="1")
        run(LOG, self.home, event("tdd"), on="1")
        self.assertEqual(len(self.log.read_text(encoding="utf-8").splitlines()), 2)

    def test_bad_input_is_silent_and_writes_nothing(self):
        bad = ["", "not json", "[]", "{}", json.dumps({"tool_input": {}}),
               json.dumps({"tool_input": {"skill": 5}}),
               json.dumps({"tool_input": {"skill": "has space and /slash"}}),
               json.dumps({"tool_input": {"skill": "x" * 200}})]
        for stdin in bad:
            with self.subTest(stdin=stdin[:30]):
                r = run(LOG, self.home, stdin, on="1")
                self.assertEqual(r.returncode, 0)
                self.assertEqual(r.stdout + r.stderr, "")
        self.assertFalse(self.log.exists())

    def test_unwritable_location_is_silent(self):
        (self.home / ".claude").write_text("a file, not a folder", encoding="utf-8")
        r = run(LOG, self.home, event("spec"), on="1")
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stdout + r.stderr, "")

    def test_hook_is_registered_for_skill_tool_only(self):
        hooks = json.loads(HOOKS.read_text(encoding="utf-8"))["hooks"]
        post = hooks["PostToolUse"]
        self.assertEqual([h["matcher"] for h in post], ["Skill"])
        self.assertIn("usage_log.py", post[0]["hooks"][0]["command"])
        self.assertIn("PreToolUse", hooks)


class UsageStats(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        (self.home / ".claude").mkdir()
        self.log = self.home / ".claude" / "dayz-usage.jsonl"

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, rows):
        self.log.write_text("\n".join(rows) + "\n", encoding="utf-8")

    def row(self, skill, days_ago):
        return json.dumps({"date": (date.today() - timedelta(days=days_ago)).isoformat(), "skill": skill})

    def test_counts_per_skill_last_30_days(self):
        self.write([self.row("tdd", 0), self.row("tdd", 5), self.row("dysco-dayz:tdd", 6),
                    self.row("spec", 29), self.row("spec", 45), self.row("qa", 100)])
        r = run(STATS, self.home)
        self.assertEqual(r.returncode, 0)
        out = r.stdout
        self.assertRegex(out, r"tdd\s+3")
        self.assertRegex(out, r"spec\s+1")
        self.assertNotIn("qa", out)

    def test_most_used_first(self):
        self.write([self.row("qa", 1), self.row("tdd", 1), self.row("tdd", 2)])
        lines = [x for x in run(STATS, self.home).stdout.splitlines() if x.strip()]
        tdd = next(i for i, x in enumerate(lines) if x.startswith("tdd"))
        qa = next(i for i, x in enumerate(lines) if x.startswith("qa"))
        self.assertLess(tdd, qa)

    def test_no_log_says_how_to_turn_on(self):
        r = run(STATS, self.home)
        self.assertEqual(r.returncode, 0)
        self.assertIn("DAYZ_USAGE_LOG=1", r.stdout)

    def test_bad_lines_skipped_silently(self):
        self.write(["garbage", "{}", json.dumps({"date": "nope", "skill": "tdd"}),
                    json.dumps({"date": date.today().isoformat(), "skill": 7}), self.row("tdd", 1)])
        r = run(STATS, self.home)
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stderr, "")
        self.assertRegex(r.stdout, r"tdd\s+1")

    def test_unreadable_log_is_silent(self):
        self.log.mkdir()
        r = run(STATS, self.home)
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stderr, "")


if __name__ == "__main__":
    unittest.main()
