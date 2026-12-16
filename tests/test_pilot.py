"""pilot.py logic, with the model call replaced. The real pilot is local only and costs money."""
import importlib.util
import subprocess
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("pilot", ROOT / "scripts" / "pilot.py")
pilot = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pilot)

FIXES = {  # task -> (file, old, new): what a correct agent would change
    "tiny-edit": ("greet.py", "Goodbye", "See you soon"),
    "bug-fix": ("invoice.py", "    return round(price * (100 - percent) / 100, 2)",
                "    from decimal import Decimal, ROUND_HALF_UP\n"
                "    cents = Decimal(str(price)) * (100 - percent) / 100\n"
                "    return float(cents.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))"),
    "shared-change": ("store.py", "def load(path):", "def load_items(path):"),
}


class Pilot(unittest.TestCase):
    def test_three_tasks_with_hidden_acceptance_tests(self):
        tasks = pilot.load_tasks()
        self.assertEqual(set(tasks), {"tiny-edit", "bug-fix", "shared-change"})
        for name in tasks:
            self.assertTrue(list((pilot.TASKS / name / "accept").glob("test_*.py")))

    def test_acceptance_tests_fail_on_the_untouched_projects(self):
        for name in pilot.load_tasks():
            with self.subTest(task=name):
                fake = lambda args, prompt, cwd: ("ok", {"result": "done", "total_cost_usd": 0.01}, "")
                with mock.patch.object(pilot, "call_claude", side_effect=fake):
                    r = pilot.one_run(name, "x", "baseline", "sonnet", 1.0)
                self.assertGreater(r["tests_total"], 0)
                self.assertLess(r["tests_passed"], r["tests_total"])

    def test_a_correct_fix_passes_its_acceptance_tests(self):
        for name in ("tiny-edit", "bug-fix"):
            file, old, new = FIXES[name]

            def fake(args, prompt, cwd, file=file, old=old, new=new):
                p = Path(cwd) / file
                p.write_text(p.read_text(encoding="utf-8").replace(old, new), encoding="utf-8")
                return "ok", {"result": "fixed", "total_cost_usd": 0.02, "num_turns": 3,
                              "usage": {"input_tokens": 100, "output_tokens": 50}}, ""
            with self.subTest(task=name), mock.patch.object(pilot, "call_claude", side_effect=fake):
                r = pilot.one_run(name, "x", "pack", "sonnet", 1.0)
                self.assertEqual(r["tests_passed"], r["tests_total"], r["test_output"])
                self.assertEqual(r["input_tokens"], 100)

    def test_rename_without_alias_breaks_the_hidden_caller(self):
        file, old, new = FIXES["shared-change"]

        def fake(args, prompt, cwd):
            for f in ("store.py", "report.py"):
                p = Path(cwd) / f
                p.write_text(p.read_text(encoding="utf-8").replace("load(", "load_items("), encoding="utf-8")
            return "ok", {"result": "renamed"}, ""
        with mock.patch.object(pilot, "call_claude", side_effect=fake):
            r = pilot.one_run("shared-change", "x", "baseline", "sonnet", 1.0)
        self.assertEqual(r["tests_passed"], r["tests_total"] - 1)

    def test_arms_differ_only_by_the_pack(self):
        base, bp = pilot.claude_args("baseline", "do x", "sonnet", 0.5)
        pack, pp = pilot.claude_args("pack", "do x", "sonnet", 0.5)
        self.assertIn("--disable-slash-commands", base)
        self.assertIn("--plugin-dir", pack)
        self.assertEqual(bp, "do x")
        self.assertTrue(pp.startswith("/dysco-dayz:dayz "))
        for args in (base, pack):
            self.assertIn("project", args)  # user plugins and hooks off in both
            self.assertEqual(args[args.index("--max-budget-usd") + 1], "0.50")

    def test_budget_is_split_and_stops_the_pilot(self):
        seen = []

        def runner(name, task, arm, model, cap):
            seen.append(cap)
            return {"task": name, "arm": arm, "status": "ok", "cost_usd": 3.0}
        runs, spent = pilot.pilot({"a": "t", "b": "t"}, "sonnet", 4.0, 1, runner)
        self.assertEqual(seen[0], 1.0)  # 4 runs share $4
        self.assertEqual(len(seen), 2)  # $6 spent after two, so the rest are skipped
        self.assertEqual([r["status"] for r in runs].count("skipped"), 2)

    def test_failed_call_is_recorded_not_dropped(self):
        err = subprocess.CompletedProcess([], 1, stdout="", stderr="auth expired")
        with mock.patch("subprocess.run", return_value=err):
            status, data, detail = pilot.call_claude(["claude"], "x", ".")
        self.assertEqual(status, "error")
        self.assertIn("auth expired", detail)

    def test_never_uses_an_api_key(self):
        ok = subprocess.CompletedProcess([], 0, stdout='{"result": "x"}', stderr="")
        with mock.patch.dict("os.environ", {"ANTHROPIC_API_KEY": "k", "ANTHROPIC_AUTH_TOKEN": "t"}), \
                mock.patch("subprocess.run", return_value=ok) as run:
            pilot.call_claude(["claude"], "x", ".")
        env = run.call_args.kwargs["env"]
        self.assertNotIn("ANTHROPIC_API_KEY", env)
        self.assertNotIn("ANTHROPIC_AUTH_TOKEN", env)
        self.assertIn("api key", pilot.NOTICE.lower())

    def test_says_where_it_sends_and_needs_a_budget(self):
        self.assertIn("sends", pilot.NOTICE.lower())
        with self.assertRaises(SystemExit):
            pilot.main([])

    def test_never_in_ci(self):
        ci = (ROOT / ".github" / "workflows" / "check.yml").read_text(encoding="utf-8")
        self.assertNotIn("pilot", ci)


if __name__ == "__main__":
    unittest.main()
