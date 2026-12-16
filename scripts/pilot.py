#!/usr/bin/env python3
"""Pilot: does the pack improve finished work enough to pay for itself? Local only, NEVER in CI.

Runs each task in tests/pilot/tasks twice per round, in fresh temp copies and separate sessions:
  baseline  plain `claude -p`, no skills or slash commands, no user plugins or hooks
  pack      the same, plus this repo as a plugin, with the task sent through /dysco-dayz:dayz
Same model for both. After each run it copies in the task's hidden acceptance tests and runs
them with the project's own tests, then records cost, tokens, time, turns, tests passed and the
agent's final message. Every run is kept, failures included.

It SENDS each task and the fixture project to the model your own `claude` CLI uses, and costs
money or plan usage. --budget (in USD, required) caps the whole pilot: each run gets an equal
share through --max-budget-usd, and the pilot stops once the spend reaches the budget.

Known confounds, written into every result file: your ~/.claude/CLAUDE.md and personal skills
folder may still load in both arms; three tasks are a pilot, not proof.

Usage: python scripts/pilot.py --budget 5 [--model sonnet] [--rounds 1] [--task NAME] [--yes]
Standard library only; the only outside call is to the claude CLI on your machine.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TASKS = ROOT / "tests" / "pilot" / "tasks"
RESULTS = ROOT / "tests" / "pilot" / "results"
ARMS = ("baseline", "pack")
ALLOWED = ["Read", "Edit", "Write", "Glob", "Grep", "Bash(python *)", "Bash(python3 *)",
           "Bash(py *)", "Bash(ls *)", "Bash(cat *)", "Bash(grep *)"]
CONFOUNDS = ("~/.claude/CLAUDE.md and the personal skills folder may load in both arms; "
             "one round of three tasks is a pilot, not proof")
NOTICE = ("pilot.py SENDS each pilot task and its small fixture project to the model your own `claude` "
          "CLI uses, twice per task per round (baseline and pack). It costs money or plan usage, "
          "capped by --budget. It signs in the way your claude CLI does (your plan); any API key in the "
          "environment is removed for these runs. It is for local use and is never run in CI.")
KEY_VARS = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN")


def load_tasks(root=TASKS):
    return {d.name: (d / "task.txt").read_text(encoding="utf-8").strip()
            for d in sorted(root.iterdir()) if (d / "task.txt").exists()}


def claude_args(arm, task, model, cap):
    args = ["claude", "-p", "--output-format", "json", "--model", model,
            "--setting-sources", "project", "--no-session-persistence",
            "--permission-mode", "acceptEdits", "--allowedTools", *ALLOWED,
            "--max-budget-usd", f"{cap:.2f}"]
    if arm == "baseline":
        return args + ["--disable-slash-commands"], task
    return args + ["--plugin-dir", str(ROOT)], "/dysco-dayz:dayz " + task


def call_claude(args, prompt, cwd, timeout=1800):
    """Runs one session. Returns (status, parsed json or {}, detail)."""
    env = {k: v for k, v in os.environ.items() if k not in KEY_VARS}
    try:
        r = subprocess.run(args, input=prompt, cwd=cwd, capture_output=True, text=True,
                           timeout=timeout, encoding="utf-8", errors="replace", env=env)
    except subprocess.TimeoutExpired:
        return "timeout", {}, f"no result in {timeout}s"
    except OSError as e:
        return "error", {}, str(e)
    try:
        data = json.loads(r.stdout)
    except ValueError:
        return "error", {}, f"exit {r.returncode}: {(r.stderr or r.stdout).strip()[:300]}"
    if r.returncode != 0 or data.get("is_error"):
        return "error", data, f"exit {r.returncode}: {str(data.get('result', ''))[:300]}"
    return "ok", data, ""


def run_tests(project, accept_dir):
    """Copies in the hidden acceptance tests and runs every test. Returns (passed, total, output)."""
    for f in accept_dir.glob("*.py"):
        shutil.copy(f, project / f.name)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    r = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", ".", "-p", "test_*.py", "-v"],
                       cwd=project, capture_output=True, text=True, timeout=120, env=env)
    out = r.stderr + r.stdout
    total = sum(1 for line in out.splitlines() if line.rstrip().endswith((" ok", " FAIL", " ERROR")))
    passed = sum(1 for line in out.splitlines() if line.rstrip().endswith(" ok"))
    return passed, total, out[-2000:]


def one_run(name, task, arm, model, cap):
    src = TASKS / name
    with tempfile.TemporaryDirectory(prefix=f"pilot-{name}-{arm}-") as tmp:
        project = Path(tmp) / "project"
        shutil.copytree(src / "project", project)
        args, prompt = claude_args(arm, task, model, cap)
        start = time.monotonic()
        status, data, detail = call_claude(args, prompt, project)
        elapsed = round(time.monotonic() - start, 1)
        passed, total, test_out = run_tests(project, src / "accept")
    usage = data.get("usage", {})
    final = str(data.get("result", ""))
    return {
        "task": name, "arm": arm, "model": model, "status": status, "detail": detail,
        "cost_usd": data.get("total_cost_usd"), "duration_s": elapsed, "turns": data.get("num_turns"),
        "input_tokens": usage.get("input_tokens"), "output_tokens": usage.get("output_tokens"),
        "cache_read_tokens": usage.get("cache_read_input_tokens"),
        "tests_passed": passed, "tests_total": total,
        "stopped_to_ask": final.rstrip().endswith("?"),
        "final_message": final, "test_output": test_out,
    }


def summary(runs):
    lines = [f"{'task':14} {'arm':9} {'status':8} {'tests':>7} {'cost':>7} {'time':>7} {'turns':>5}"]
    for r in runs:
        cost = "-" if r["cost_usd"] is None else f"${r['cost_usd']:.2f}"
        lines.append(f"{r['task']:14} {r['arm']:9} {r['status']:8} {r['tests_passed']:>3}/{r['tests_total']:<3}"
                     f" {cost:>7} {r['duration_s']:>6}s {str(r['turns'] or '-'):>5}")
    return "\n".join(lines)


def pilot(tasks, model, budget, rounds, runner=one_run):
    plan = [(n, t, a) for _ in range(rounds) for n, t in tasks.items() for a in ARMS]
    cap = budget / len(plan)
    runs, spent = [], 0.0
    for name, task, arm in plan:
        if spent >= budget:
            runs.append({"task": name, "arm": arm, "model": model, "status": "skipped",
                         "detail": "budget reached", "cost_usd": None, "duration_s": 0, "turns": None,
                         "tests_passed": 0, "tests_total": 0})
            continue
        r = runner(name, task, arm, model, cap)
        spent += r.get("cost_usd") or 0.0
        runs.append(r)
    return runs, spent


def main(argv=None):
    ap = argparse.ArgumentParser(description="Pack vs baseline pilot (local only, costs money).")
    ap.add_argument("--budget", type=float, required=True, help="most USD the whole pilot may spend")
    ap.add_argument("--model", default="sonnet")
    ap.add_argument("--rounds", type=int, default=1)
    ap.add_argument("--task", help="only this task")
    ap.add_argument("--yes", action="store_true", help="skip the confirmation question")
    a = ap.parse_args(argv)
    if not shutil.which("claude"):
        sys.exit("pilot.py needs the `claude` CLI on your PATH.")
    tasks = load_tasks()
    if a.task:
        tasks = {a.task: tasks[a.task]}
    print(NOTICE)
    print(f"{len(tasks) * len(ARMS) * a.rounds} runs, model {a.model}, budget ${a.budget:.2f}.")
    if not a.yes and input("Go ahead? [y/N] ").strip().lower() not in ("y", "yes"):
        return 1
    runs, spent = pilot(tasks, a.model, a.budget, a.rounds)
    RESULTS.mkdir(parents=True, exist_ok=True)
    out = RESULTS / time.strftime("%Y%m%d-%H%M%S.json")
    out.write_text(json.dumps({"model": a.model, "budget_usd": a.budget, "spent_usd": round(spent, 4),
                               "confounds": CONFOUNDS, "runs": runs}, indent=2), encoding="utf-8")
    print(summary(runs))
    print(f"\nspent ${spent:.2f} of ${a.budget:.2f}; every run, failures included: {out}")
    return 0 if all(r["status"] == "ok" for r in runs) else 2


if __name__ == "__main__":
    sys.exit(main())
