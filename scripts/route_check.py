#!/usr/bin/env python3
"""Local routing check. NEVER run in CI.

For each prompt in tests/routing/*.json it asks your own `claude` CLI (non-interactive,
`claude -p`) which ONE skill fits, or "none", then prints precision and recall per skill.

IMPORTANT: this SENDS every prompt in the routing files, plus the name and description of
every skill, to the model your own claude CLI is set up to use. It costs tokens on your
account. Use --sample (at most 2 "should" and 1 "should_not" prompt per skill) to keep it small.

It also runs tests/routing_extra: requests whose right answer is none, explicit
"/skill" and "$dysco-dayz:skill" calls, and multi-step requests for the dayz front door.
--names-only leaves descriptions out of the list, like Codex CLI 0.176+ by default.

A failed, timed-out or unreadable call is counted apart, never as a "none" answer, and makes
the run exit 2 (incomplete). Exit 0 means every call came back; it is a score, not a gate.

Usage: python scripts/route_check.py [--sample] [--skill NAME] [--jobs N] [--names-only] [--yes]
Standard library only; the only outside call is to the claude CLI on your machine.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from collections import namedtuple
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

Reply = namedtuple("Reply", "status text detail", defaults=("",))
UNPARSED = "<unparsed>"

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


def load_extra(root=ROOT):
    """Extra cases as (prompt, expected skill or None). None means no skill should run."""
    base = root / "tests" / "routing_extra"
    none = json.loads((base / "none.json").read_text(encoding="utf-8"))
    explicit = json.loads((base / "explicit.json").read_text(encoding="utf-8"))
    multi = json.loads((base / "multi_step.json").read_text(encoding="utf-8"))
    return {"none": [(p, None) for p in none["prompts"]],
            "explicit": [(c["prompt"], c["expected"]) for c in explicit["cases"]],
            "multi_step": [(p, multi["expected"]) for p in multi["prompts"]]}


def build_prompt(skills, task, names_only=False):
    lines = [f"- {name}" if names_only else f"- {name}: {desc}" for name, desc in skills.items()]
    return ("You route a user's message to ONE skill. Skills:\n" + "\n".join(lines) +
            f"\n\nUser message: {task}\n\nWhich ONE skill best fits this message? "
            'Answer with only the skill name, or "none" if no skill fits.')


def parse_answer(text, names):
    t = text.strip().lower().strip("`*'\". \n")
    t = t.replace("dysco-dayz:", "")
    if t in names or t == "none":
        return t
    found = {n for n in names if re.search(rf"(?<![\w-]){re.escape(n)}(?![\w-])", t)}
    return found.pop() if len(found) == 1 else UNPARSED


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
    try:
        r = subprocess.run(["claude", "-p", "--tools", "", "--disable-slash-commands",
                            "--no-session-persistence", "--output-format", "text"],
                           input=prompt, capture_output=True, text=True, timeout=180)
    except subprocess.TimeoutExpired:
        return Reply("timeout", "", "no answer in 180s")
    except OSError as e:
        return Reply("error", "", str(e))
    if r.returncode != 0:
        return Reply("error", "", f"exit {r.returncode}: {(r.stderr or r.stdout).strip()[:200]}")
    return Reply("ok", r.stdout)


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


def run(skills, data, sample, jobs=1, extra=None, names_only=False):
    names = set(skills)
    cases = make_cases(data, sample)
    for prompt, expected in [c for group in (extra or {}).values() for c in group]:
        cases.append((prompt, expected or "none", "extra"))
    prompts = [build_prompt(skills, p, names_only) for p, _, _ in cases]
    if jobs > 1:
        with ThreadPoolExecutor(max_workers=jobs) as ex:
            raw = list(ex.map(ask_model, prompts))
    else:
        raw = [ask_model(p) for p in prompts]
    failed = [(p, r) for (p, _, _), r in zip(cases, raw) if r.status != "ok"]
    answers = [parse_answer(r.text, names) if r.status == "ok" else None for r in raw]
    unparsed = [(p, r.text) for (p, _, _), r, a in zip(cases, raw, answers) if a == UNPARSED]
    if failed or unparsed:
        print(f"INCOMPLETE: {len(failed)} call(s) failed, {len(unparsed)} unparsed answer(s)"
              f" of {len(cases)}. No score is given for an incomplete run.")
        for p, r in failed:
            print(f'{r.status.upper()} {r.detail}: "{p}"')
        for p, text in unparsed:
            print(f'UNPARSED {text.strip()[:80]!r}: "{p}"')
        return 2
    results = [(e, a) for (_, e, _), a in zip(cases, answers)]
    rows = sorted(data) + (["none"] if any(e == "none" for e, _ in results) else [])
    s = score(results, rows)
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
    ap.add_argument("--names-only", action="store_true",
                    help="list skill names without descriptions, like Codex CLI 0.176+")
    ap.add_argument("--no-extra", action="store_true", help="skip tests/routing_extra")
    a = ap.parse_args(argv)
    require_claude()
    print(NOTICE)
    if not a.yes and input("Go ahead? [y/N] ").strip().lower() not in ("y", "yes"):
        return 1
    skills, data = descriptions(), load_routing()
    extra = None if (a.no_extra or a.skill) else load_extra()
    if a.skill:
        data = {a.skill: data[a.skill]}
    return run(skills, data, a.sample, a.jobs, extra, a.names_only)


if __name__ == "__main__":
    sys.exit(main())
