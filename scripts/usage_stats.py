#!/usr/bin/env python3
"""Prints how many times each skill ran in the last 30 days, from ~/.claude/dayz-usage.jsonl.

The log only exists if you turned it on with DAYZ_USAGE_LOG=1. Reads one local file, prints
counts, writes nothing. Any error: exit 0 silently. Standard library only.
"""
import json
import sys
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

DAYS = 30
PREFIX = "dysco-dayz:"


def count(lines, today):
    cutoff = today - timedelta(days=DAYS - 1)
    counts = Counter()
    for line in lines:
        try:
            row = json.loads(line)
            day = date.fromisoformat(row["date"])
            skill = row["skill"]
            if not isinstance(skill, str) or not skill:
                continue
        except Exception:
            continue
        if cutoff <= day <= today:
            counts[skill[len(PREFIX):] if skill.startswith(PREFIX) else skill] += 1
    return counts


def main():
    path = Path.home() / ".claude" / "dayz-usage.jsonl"
    if not path.is_file():
        print("No usage log yet. It is off by default; set DAYZ_USAGE_LOG=1 to start one.")
        return
    counts = count(path.read_text(encoding="utf-8").splitlines(), date.today())
    if not counts:
        print(f"No skill runs logged in the last {DAYS} days.")
        return
    print(f"Skill runs, last {DAYS} days")
    width = max(len(s) for s in counts)
    for skill, n in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])):
        print(f"{skill.ljust(width)}  {n}")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
