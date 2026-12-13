#!/usr/bin/env python3
"""Local routing check. NEVER run in CI.

For each prompt in tests/routing/*.json it asks your own `claude` CLI (non-interactive,
`claude -p`) which ONE skill fits, or "none", then prints precision and recall per skill.

IMPORTANT: this SENDS every prompt in the routing files, plus the name and description of
every skill, to the model your own claude CLI is set up to use. It costs tokens on your
account. Use --sample (at most 2 "should" and 1 "should_not" prompt per skill) to keep it small.

Usage: python scripts/route_check.py [--sample] [--skill NAME] [--jobs N] [--yes]
Standard library only; the only outside call is to the claude CLI on your machine.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOTICE = ("route_check.py SENDS the routing prompts and the names and descriptions of every skill to the "
          "model your own `claude` CLI uses (one `claude -p` call per prompt). Nothing else is sent. "
          "It is for local use and is never run in CI.")


def descriptions(root=ROOT):
    out = {}
    for md in sorted((root / "skills").glob("*/SKILL.md")):
        m = re.search(r'^description:\s*"?(.*?)"?\s*$', md.read_text(encoding="utf-8"), re.M)
        out[md.parent.name] = m.group(1) if m else ""
    return out


def load_routing(root=ROOT):
    return {p.stem: json.loads(p.read_text(encoding="utf-8"))
            for p in sorted((root / "tests" / "routing").glob("*.json"))}


def build_prompt(skills, task):
    lines = [f"- {name}: {desc}" for name, desc in skills.items()]
    return ("You route a user's message to ONE skill. Skills:\n" + "\n".join(lines) +
            f"\n\nUser message: {task}\n\nWhich ONE skill best fits this message? "
            'Answer with only the skill name, or "none" if no skill fits.')


def parse_answer(text, names):
    t = text.strip().lower().strip("`*'\". \n")
    t = t.replace("dysco-dayz:", "")
    if t in names or t == "none":
        return t
    found = {n for n in names if re.search(rf"(?<![\w-]){re.escape(n)}(?![\w-])", t)}
    return found.pop() if len(found) == 1 else "none"


def make_cases(data, sample):
    """Returns (prompt, expected skill or None, source skill, kind) tuples as (prompt, expected, source)."""
    cases = []
    for name, d in data.items():
        should = d["should"][:2] if sample else d["should"]
        not_ = d["should_not"][:1] if sample else d["should_not"]
        cases += [(p, name, name) for p in should]
        cases += [(i["prompt"], i["belongs_to"], name) for i in not_]
    return cases


def require_claude():
    if not shutil.which("claude"):
        sys.exit("route_check.py needs the `claude` CLI on your PATH.")


def ask_model(prompt):
    r = subprocess.run(["claude", "-p", "--tools", "", "--disable-slash-commands",
                        "--no-session-persistence", "--output-format", "text"],
                       input=prompt, capture_output=True, text=True, timeout=180)
    return r.stdout if r.returncode == 0 else ""


def score(results, names):
    """results: (expected skill or None, answer). Scores per skill."""
    out = {}
    for n in names:
        should = sum(1 for e, _ in results if e == n)
        answered = sum(1 for _, a in results if a == n)
        hits = sum(1 for e, a in results if e == n and a == n)
        out[n] = {"hits": hits, "should": should, "answered": answered,
                  "recall": hits / should if should else None,
                  "precision": hits / answered if answered else None}
    return out


def fmt(x):
    return "  - " if x is None else f"{x:4.0%}"


def run(skills, data, sample, jobs=1):
    names = set(skills)
    cases = make_cases(data, sample)
    prompts = [build_prompt(skills, p) for p, _, _ in cases]
    if jobs > 1:
        with ThreadPoolExecutor(max_workers=jobs) as ex:
            raw = list(ex.map(ask_model, prompts))
    else:
        raw = [ask_model(p) for p in prompts]
    answers = [parse_answer(r, names) for r in raw]
    results = [(e, a) for (_, e, _), a in zip(cases, answers)]
    s = score(results, sorted(data))
    print(f"{'skill':16} {'recall':>7} {'precision':>10}  hits/should")
    for n, v in s.items():
        print(f"{n:16} {fmt(v['recall']):>7} {fmt(v['precision']):>10}  {v['hits']}/{v['should']}")
    misses = [(p, e, a) for (p, e, _), a in zip(cases, answers) if e != a]
    print(f"\n{len(cases) - len(misses)}/{len(cases)} routed as expected")
    for p, e, a in misses:
        print(f'MISS expected={e} got={a}: "{p}"')
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Local routing check (never in CI).")
    ap.add_argument("--sample", action="store_true", help="2 should + 1 should_not per skill")
    ap.add_argument("--skill", help="only the prompts of this skill")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--yes", action="store_true", help="skip the confirmation question")
    a = ap.parse_args(argv)
    require_claude()
    print(NOTICE)
    if not a.yes and input("Go ahead? [y/N] ").strip().lower() not in ("y", "yes"):
        return 1
    skills, data = descriptions(), load_routing()
    if a.skill:
        data = {a.skill: data[a.skill]}
    return run(skills, data, a.sample, a.jobs)


if __name__ == "__main__":
    sys.exit(main())
