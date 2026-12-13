#!/usr/bin/env python3
"""dySco-dayz optional usage log. Hook for PostToolUse (matcher: Skill).

OFF by default: unless the environment variable DAYZ_USAGE_LOG is exactly "1", this exits
at once and writes nothing. When on, it logs only this plugin's own skills: it appends one line {"date", "skill"} to
~/.claude/dayz-usage.jsonl. No prompts, paths or content are read into the line, and
nothing leaves the machine. Any error: exit 0 silently. Standard library only.
"""
import json
import os
import re
import sys
from datetime import date
from pathlib import Path

NAME = re.compile(r"^[A-Za-z0-9_.:-]{1,64}$")


def main():
    if os.environ.get("DAYZ_USAGE_LOG") != "1":
        return
    data = json.loads(sys.stdin.read())
    skill = data["tool_input"]["skill"]
    if not isinstance(skill, str) or not NAME.match(skill):
        return
    # Only this plugin's own skills: "dysco-dayz:<name>" or a bare name, where <name> is a
    # folder under this repo's skills/. Anything else (other plugins, personal skills) is ignored.
    ours = {p.name for p in (Path(__file__).resolve().parent.parent / "skills").iterdir() if p.is_dir()}
    name = skill.split(":", 1)[1] if skill.startswith("dysco-dayz:") else skill
    if ":" in name or name not in ours:
        return
    path = Path.home() / ".claude" / "dayz-usage.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"date": date.today().isoformat(), "skill": skill}) + "\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
