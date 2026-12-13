"""route_check.py logic, tested with the model call replaced. The real call is local only."""
import importlib.util
import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("route_check", ROOT / "scripts" / "route_check.py")
rc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rc)

SKILLS = {"tdd": "writes tests first", "qa": "browser testing", "spec": "writes specs"}


class RouteCheck(unittest.TestCase):
    def test_prompt_lists_every_skill_and_the_task(self):
        p = rc.build_prompt(SKILLS, "add a test first")
        for name, desc in SKILLS.items():
            self.assertIn(name, p)
            self.assertIn(desc, p)
        self.assertIn("add a test first", p)
        self.assertIn("none", p)

    def test_parse_answer(self):
        for text, want in [("tdd", "tdd"), ("  QA.\n", "qa"), ("`spec`", "spec"),
                           ("none", "none"), ("I think tdd fits", "tdd"),
                           ("tdd or qa", "none"), ("", "none"), ("banana", "none")]:
            with self.subTest(text=text):
                self.assertEqual(rc.parse_answer(text, set(SKILLS)), want)

    def test_prefers_longest_name_not_a_substring(self):
        names = {"plans", "plan-x"}
        self.assertEqual(rc.parse_answer("plan-x", names), "plan-x")

    def test_scoring_precision_and_recall(self):
        # (expected skill or None, answer)
        results = [("tdd", "tdd"), ("tdd", "qa"), ("qa", "qa"), (None, "tdd")]
        s = rc.score(results, ["tdd", "qa"])
        self.assertEqual(s["tdd"], {"hits": 1, "should": 2, "answered": 2, "recall": 0.5, "precision": 0.5})
        self.assertEqual(s["qa"]["recall"], 1.0)
        self.assertEqual(s["qa"]["precision"], 0.5)

    def test_sample_takes_at_most_two_should_and_one_should_not(self):
        data = {"tdd": {"should": ["a b c d", "e f g h", "i j k l", "m n o p"],
                        "should_not": [{"prompt": "x y z w", "belongs_to": "qa"}] * 3}}
        cases = rc.make_cases(data, sample=True)
        self.assertEqual(len([c for c in cases if c[1] == "tdd"]), 2)
        self.assertEqual(len([c for c in cases if c[1] != "tdd"]), 1)
        self.assertEqual(len(rc.make_cases(data, sample=False)), 7)

    def test_run_uses_the_model_call_only_and_reports(self):
        data = {"tdd": {"should": ["write tests first please", "test first for this"],
                        "should_not": [{"prompt": "click through the page now", "belongs_to": "qa"}]},
                "qa": {"should": ["click through the pages", "qa the site"],
                       "should_not": [{"prompt": "write tests first here", "belongs_to": "tdd"}]}}
        with mock.patch.object(rc, "ask_model", side_effect=["tdd", "tdd", "qa", "qa", "qa", "tdd"]) as m:
            out = io.StringIO()
            with redirect_stdout(out):
                code = rc.run(SKILLS, data, sample=False)
        self.assertEqual(m.call_count, 6)
        self.assertEqual(code, 0)
        self.assertIn("tdd", out.getvalue())
        self.assertIn("precision", out.getvalue())

    def test_says_where_prompts_go_and_needs_a_yes(self):
        self.assertIn("claude", rc.NOTICE)
        self.assertIn("sends", rc.NOTICE.lower())
        self.assertIn("descriptions", rc.NOTICE.lower())

    def test_missing_claude_cli_is_a_clear_error(self):
        with mock.patch("shutil.which", return_value=None):
            with self.assertRaises(SystemExit):
                rc.require_claude()

    def test_never_in_ci(self):
        ci = (ROOT / ".github" / "workflows" / "check.yml").read_text(encoding="utf-8")
        self.assertNotIn("route_check", ci)


if __name__ == "__main__":
    unittest.main()
