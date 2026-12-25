"""The finish skill closes out a job: notes current, stale ones archived, finished worktrees gone, every place on its
latest version. It deletes and pushes, so its checks are run here on a real repo, not only looked for in the text.
Run: python -m unittest discover -s tests"""
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PATH = ROOT / "skills" / "finish" / "SKILL.md"


def section(text, start):
    """The part under the first heading that starts with these words."""
    return re.split(r"(?m)^## ", text.split(f"\n## {start}", 1)[1])[0]


class FinishSkill(unittest.TestCase):
    def setUp(self):
        self.assertTrue(PATH.exists(), "skills/finish/SKILL.md is missing")
        self.text = PATH.read_text(encoding="utf-8")
        self.low = self.text.lower()

    def test_front_matter(self):
        m = re.match(r"^---\n(.*?)\n---\n", self.text, re.S)
        self.assertIsNotNone(m)
        self.assertIn("name: finish", m.group(1))
        self.assertNotIn("disable-model-invocation", m.group(1), "it has to run by itself when a job ends")
        self.assertRegex(m.group(1), r"(?m)^network: .*git", "it fetches and pushes, so it says so")

    def test_covers_the_four_jobs(self):
        for must in ("memory", "notes", "lessons", "stale", "worktree", "default branch", "website", "live",
                     "capabilities", "finish list"):
            with self.subTest(job=must):
                self.assertIn(must, self.low)

    def test_the_users_word_is_still_needed(self):
        may = section(self.text, "What you may do").lower()
        for must in ("merge", "release", "deploy", "publish", "delete for good", "once"):
            with self.subTest(gate=must):
                self.assertIn(must, may)

    def test_old_is_not_the_same_as_stale_and_nothing_is_thrown_away(self):
        notes = section(self.text, "5.").lower()
        for must in ("never because it is old", "archive", "index", "open question", "a rule the user set", "not sure"):
            with self.subTest(rule=must):
                self.assertIn(must, notes)

    def test_lessons_come_before_the_merge_and_notes_come_last(self):
        steps = re.findall(r"(?m)^## (\d)\. (.+)$", self.text)
        self.assertEqual([n for n, _ in steps], ["1", "2", "3", "4", "5", "6"])
        titles = [t.lower() for _, t in steps]
        self.assertIn("lessons", titles[1])
        self.assertIn("worktrees", titles[3])
        self.assertIn("notes", titles[4])

    def test_unfinished_work_is_pushed_too(self):
        """Pushing only finished branches left the one commit nobody else had on a single computer."""
        places = section(self.text, "3.").lower()
        for must in ("unfinished", "backup", "a commit on no branch"):
            with self.subTest(rule=must):
                self.assertIn(must, places)

    def test_the_repos_own_documents_are_read_while_a_pull_request_can_carry_them(self):
        """Its first real job found stale lines in 29 of a repo's documents in step 5, and correcting them took one more pull request."""
        places, notes = section(self.text, "3.").lower(), section(self.text, "5.").lower()
        for must in ("other documents", "pull request", "words for waiting", "old name", "history"):
            with self.subTest(rule=must):
                self.assertIn(must, places)
        search = next(l for l in notes.splitlines() if l.startswith("**look for stale ones.**"))
        self.assertIn("step 3", search, "say where the repo's documents were done, or they are read twice or not at all")

    def test_never_forces(self):
        trees = section(self.text, "4.")
        for must in ("--force", "-D", "rm -rf"):
            with self.subTest(command=must):
                self.assertIn(must, trees.split("Never", 1)[1])

    def test_measured_and_credit(self):
        self.assertIn("## Measured", self.text)
        self.assertIn("See CREDITS.md", self.text)

    def test_other_skills_lead_here(self):
        table = [l for l in (ROOT / "skills" / "dayz" / "SKILL.md").read_text(encoding="utf-8").splitlines()
                 if l.startswith("|")]
        rows = [l.split("|")[2].strip() for l in table]
        self.assertIn("`finish`", rows)
        self.assertLess(rows.index("`finish`"), rows.index("`handoff`"))
        before = section((ROOT / "skills" / "handoff" / "SKILL.md").read_text(encoding="utf-8"), "Before writing")
        self.assertIn("`finish`", before)
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("(skills/finish/SKILL.md)", readme)


class WorktreeChecks(unittest.TestCase):
    """Git removes a worktree that holds an ignored file, or a commit on no branch, without a word. The commands the
    skill gives have to show both. Each is taken from the skill's own text and run on a real repo."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.base = Path(cls.tmp.name)
        cls.repo = cls.base / "app"
        cls.git(cls.base, "init", "-q", "--bare", "-b", "main", "remote.git")
        cls.git(cls.base, "clone", "-q", "remote.git", "app")
        for key, value in (("user.name", "t"), ("user.email", "t@example.invalid"), ("commit.gpgsign", "false"),
                           ("core.autocrlf", "false")):
            cls.git(cls.repo, "config", key, value)
        cls.git(cls.repo, "checkout", "-q", "-B", "main")
        cls.commit(cls.repo, ".gitignore", "data/\n__pycache__/\n")
        cls.git(cls.repo, "push", "-q", "-u", "origin", "main")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    @staticmethod
    def git(cwd, *args, ok=(0,)):
        p = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, timeout=30)
        if ok and p.returncode not in ok:
            raise AssertionError(f"git {' '.join(args)}: {p.stderr}")
        return p

    @classmethod
    def commit(cls, where, name, text):
        (where / name).write_text(text, encoding="utf-8", newline="\n")
        cls.git(where, "add", "-A")
        cls.git(where, "commit", "-q", "-m", f"add {name}")

    def tree(self, name, *how):
        path = self.base / name
        self.git(self.repo, "worktree", "add", "-q", str(path), *(how or ("-b", name)), "origin/main")
        return path

    def from_skill(self, command, path, step="4.", **names):
        """Run a command exactly as the skill gives it, for this worktree."""
        self.assertIn(f"`{command}`", section(PATH.read_text(encoding="utf-8"), step), f"step {step} lost this check")
        names = {"<path>": str(path), "<its commit>": self.git(path, "rev-parse", "HEAD").stdout.strip(),
                 **{f"<{k}>": v for k, v in names.items()}}
        words = re.findall(r"(?:<[^>]+>|[^\s<])+", command)[1:]
        for name, value in names.items():
            words = [w.replace(name, value) for w in words]
        return self.git(self.repo, *words, ok=None)

    def test_an_ignored_file_is_shown(self):
        path = self.tree("ignored")
        (path / "data").mkdir()
        (path / "data" / "customers.db").write_text("the only copy", encoding="utf-8")
        self.assertEqual(self.from_skill("git -C <path> status --porcelain", path).stdout, "")
        self.assertIn("data/", self.from_skill("git -C <path> status --porcelain --ignored", path).stdout)

    def test_a_commit_on_no_branch_is_shown(self):
        path = self.tree("loose", "--detach")
        self.commit(path, "spike.txt", "only here")
        self.assertIn("add spike.txt", self.from_skill("git -C <path> log --oneline HEAD --not --remotes", path).stdout)

    def test_work_that_is_only_here_is_listed(self):
        path = self.tree("unpushed")
        self.commit(path, "half-done.txt", "only on this computer")
        command = "git log --oneline --branches --not --remotes"
        self.assertIn("add half-done.txt", self.from_skill(command, path, "3.").stdout)
        self.git(path, "push", "-q", "origin", "unpushed")
        self.assertNotIn("add half-done.txt", self.from_skill(command, path, "3.").stdout)

    def test_a_doc_that_fell_behind_shows_what_it_is_missing(self):
        self.commit(self.repo, "CAPABILITIES.md", "- bookings")
        self.commit(self.repo, "export.txt", "shipped after the list was last edited")
        self.git(self.repo, "push", "-q", "origin", "main")
        last = self.from_skill("git log -1 --format=%h origin/main -- <doc>", self.repo, "3.", doc="CAPABILITIES.md").stdout.strip()
        missing = self.from_skill("git log --oneline --first-parent <that>..origin/main", self.repo, "3.", that=last).stdout
        self.assertIn("add export.txt", missing)
        self.assertNotIn("CAPABILITIES", missing)

    def test_a_copied_in_file_is_told_from_a_new_one(self):
        """A test copy with hundreds of changed files may hold nothing that git does not have already."""
        path = self.tree("copied")
        self.assertIn("`git cat-file -e $(git hash-object <file>)`", section(PATH.read_text(encoding="utf-8"), "4."))
        (path / "copied-in.txt").write_bytes((self.repo / ".gitignore").read_bytes())
        (path / "new.txt").write_text("nowhere else", encoding="utf-8")
        for name, known in (("copied-in.txt", True), ("new.txt", False)):
            with self.subTest(file=name):
                blob = self.git(path, "hash-object", name).stdout.strip()
                self.assertEqual(self.git(path, "cat-file", "-e", blob, ok=None).returncode == 0, known)

    def test_merged_and_unmerged_are_told_apart(self):
        merged, waiting = self.tree("merged"), self.tree("waiting")
        self.commit(merged, "done.txt", "done")
        self.commit(waiting, "half.txt", "half")
        self.git(self.repo, "merge", "-q", "--no-ff", "-m", "merge", "merged")
        self.git(self.repo, "push", "-q", "origin", "main")
        command = "git merge-base --is-ancestor <its commit> origin/main"
        self.assertEqual(self.from_skill(command, merged).returncode, 0)
        self.assertEqual(self.from_skill(command, waiting).returncode, 1)

    def test_a_rebase_merge_counts_as_merged(self):
        path = self.tree("rebased")
        self.commit(path, "feature.txt", "feature")
        self.commit(self.repo, "other.txt", "something else first")
        self.git(self.repo, "cherry-pick", "rebased")
        self.git(self.repo, "push", "-q", "origin", "main")
        self.assertEqual(self.from_skill("git merge-base --is-ancestor <its commit> origin/main", path).returncode, 1)
        out = self.from_skill("git cherry origin/main <its commit>", path).stdout
        self.assertTrue(out.startswith("- "), out)
        self.assertNotIn("+ ", out)


if __name__ == "__main__":
    unittest.main()
