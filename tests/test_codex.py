"""Codex support: manifest, hooks file, and the guard's --codex mode.
Run: python -m unittest discover -s tests"""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GUARD = ROOT / "skills" / "guard" / "guard.py"


def run_guard(command, *args, launcher=False):
    payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": command},
                          "turn_id": "t1", "hook_event_name": "PreToolUse"})
    cmd = ["sh", str(GUARD.parent / "guard.sh"), *args] if launcher else [sys.executable, str(GUARD), *args]
    proc = subprocess.run(cmd, input=payload, capture_output=True, text=True, timeout=20)
    if proc.returncode != 0:
        raise AssertionError(f"guard exited {proc.returncode}: {proc.stderr}")
    if not proc.stdout.strip():
        return None
    return json.loads(proc.stdout)["hookSpecificOutput"]


class CodexGuard(unittest.TestCase):
    """Codex rejects permissionDecision "ask", so --codex turns ask into deny with a reason."""

    def test_ask_becomes_deny_with_a_way_forward(self):
        out = run_guard("rm -rf /srv/app", "--codex")
        self.assertEqual(out["permissionDecision"], "deny")
        reason = out["permissionDecisionReason"]
        self.assertIn("dySco-dayz guard", reason)
        self.assertIn("user", reason.lower())

    def test_deny_stays_deny(self):
        out = run_guard("rm -rf /", "--codex")
        self.assertEqual(out["permissionDecision"], "deny")
        self.assertTrue(out["permissionDecisionReason"].strip())

    def test_safe_command_prints_nothing(self):
        self.assertIsNone(run_guard("ls -la", "--codex"))

    def test_never_outputs_ask(self):
        for command in ("rm -rf /srv/app", "git push --force origin main", "git reset --hard HEAD~3"):
            with self.subTest(command=command):
                out = run_guard(command, "--codex")
                if out:
                    self.assertNotEqual(out["permissionDecision"], "ask")

    def test_claude_mode_still_asks(self):
        self.assertEqual(run_guard("rm -rf /srv/app")["permissionDecision"], "ask")

    def test_launcher_passes_the_flag(self):
        out = run_guard("rm -rf /srv/app", "--codex", launcher=True)
        self.assertEqual(out["permissionDecision"], "deny")


class CodexPackaging(unittest.TestCase):
    def test_manifest(self):
        m = json.loads((ROOT / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8"))
        claude = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(m["name"], claude["name"])
        self.assertEqual(m["version"], claude["version"])
        self.assertEqual(m["skills"], "./skills/")
        self.assertEqual(m["hooks"], "./hooks/codex-hooks.json")

    def test_codex_hooks_file(self):
        h = json.loads((ROOT / "hooks" / "codex-hooks.json").read_text(encoding="utf-8"))["hooks"]
        self.assertEqual(set(h), {"PreToolUse"}, "Codex has no Skill tool, so no usage-log hook")
        group = h["PreToolUse"][0]
        self.assertEqual(group["matcher"], "^Bash$")
        hook = group["hooks"][0]
        for key in ("command", "commandWindows"):
            with self.subTest(key=key):
                self.assertIn("${PLUGIN_ROOT}", hook[key])
                self.assertIn("--codex", hook[key])

    def test_every_skill_is_in_the_bundle(self):
        skills = [p for p in (ROOT / "skills").iterdir() if (p / "SKILL.md").is_file()]
        self.assertEqual(len(skills), 24)


if __name__ == "__main__":
    unittest.main()
