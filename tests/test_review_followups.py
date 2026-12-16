"""Skill-text fixes from the outside review of 15/12/2026. Each test names the finding it guards."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"


def read(name):
    return (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")


class ReviewFollowups(unittest.TestCase):
    # Finding 4: page-copy was bundled but had no route through the front door
    def test_dayz_marketing_route_names_every_marketing_skill(self):
        route = read("dayz").split("## The marketing route", 1)[1].split("##", 1)[0]
        for skill in ("brand-brief", "positioning", "content-plan", "post-pack", "reel-script",
                      "site-seo-check", "page-citability-check", "copy-check", "page-copy"):
            with self.subTest(skill=skill):
                self.assertIn(f"`{skill}`", route)

    # Finding 3: handoff is user-only; Codex reads that from agents/openai.yaml, not the Claude field
    def test_handoff_has_codex_invocation_policy(self):
        policy = (SKILLS / "handoff" / "agents" / "openai.yaml").read_text(encoding="utf-8")
        self.assertRegex(policy, r"(?m)^policy:\s*\n\s+allow_implicit_invocation:\s*false\s*$")

    def test_dayz_does_not_run_handoff_on_its_own(self):
        row = [l for l in read("dayz").splitlines() if l.startswith("|") and "`handoff`" in l][0]
        self.assertIn("suggest", row.lower())
        self.assertIn("/handoff", row)

    # Finding 5: an explicit yes for the same action and scope stays good; a vague or other one does not
    def test_dayz_approval_rule_keeps_a_specific_yes(self):
        low = read("dayz").lower()
        self.assertIn("same action and scope", low)
        self.assertNotIn("an earlier \"yes\"", low)

    # Finding 5: evidence expires on change, not on the next skill starting
    def test_verification_says_when_a_run_still_counts(self):
        low = read("verification").lower()
        self.assertIn("still counts", low)
        for word in ("code", "dependencies", "build", "environment"):
            self.assertIn(word, low)

    def test_tdd_runs_focused_tests_in_the_loop_and_the_suite_at_the_end(self):
        low = read("tdd").lower()
        self.assertNotIn("run the test, then the whole suite", low)
        self.assertIn("tests the change can affect", low)
        self.assertIn("smallest check", low)

    def test_plans_finish_does_not_rerun_unchanged_checks(self):
        finish = read("plans").split("## Finish", 1)[1].split("##", 1)[0].lower()
        self.assertNotIn("run every check once more", finish)
        self.assertIn("whole test suite", finish)

    # Pilot 16/12/2026: tdd + verification cost 2.2x on a one-line edit and caught nothing extra
    def test_dayz_tiny_route_is_one_quick_check(self):
        text = read("dayz")
        tiny = [l for l in text.splitlines() if l.startswith("- **Tiny:**")][0].lower()
        self.assertIn("quick check", tiny)
        self.assertNotIn("`tdd`", tiny)
        self.assertIn("logic", tiny)  # a change that adds logic is not tiny
        self.assertNotIn("never `tdd` and `verification`", text)
        self.assertNotIn("go straight to tdd and verification", text.lower())

    # Further refinements: standalone skills, honest self-review, audit coverage
    def test_blast_radius_works_without_humanizer(self):
        low = read("blast-radius").lower()
        self.assertIn("if the user has a humanizer", low)

    def test_self_review_is_labelled_honestly(self):
        for name in ("security", "council"):
            with self.subTest(skill=name):
                self.assertIn("structured self-review", read(name).lower())

    def test_security_checkpoint_records_mode_and_coverage(self):
        low = read("security").lower()
        for field in ("mode:", "covered:", "excluded:", "full baseline:"):
            with self.subTest(field=field):
                self.assertIn(field, low)
        self.assertIn("not checked (no advisory source)", low)

    # Finding 1 and 2: the docs say what the guard and scanner do not do, and where the guard runs
    def test_readme_states_limits_and_surface(self):
        low = (ROOT / "README.md").read_text(encoding="utf-8").lower()
        for must in ("pattern scanner", "none of its patterns matched", "cloud", "tested with", "not tested"):
            with self.subTest(must=must):
                self.assertIn(must, low)


if __name__ == "__main__":
    unittest.main()
