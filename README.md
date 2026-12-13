# dySco-dayz

A skill stack for Claude Code and other coding agents, built by taking apart well-used public skill packs, keeping the parts that work, and rewriting them.

Every skill works alone: take one folder, or install the whole plugin.

Nothing tracks you. There is no telemetry, analytics, update check or phone-home, and a skill makes a network call only if its SKILL.md names it.

Skills are Markdown. Scripts are short, use only the standard library, and exist only where text alone wasn't enough.

`scripts/safety_check.py` checks every skill and fails on undeclared network calls, tracking, `eval`, encoded blobs, binaries, hidden Unicode, prompt-injection phrasing, secrets and pipe-to-shell installs.

## Skills

| Skill | What it does |
|---|---|
| [guard](skills/guard/SKILL.md) | Asks before destructive shell commands, blocks catastrophic ones |
| [handoff](skills/handoff/SKILL.md) | Saves a handoff note so a fresh session can carry on the work (you run it with `/handoff`) |
| [spec](skills/spec/SKILL.md) | Turns a settled design into a short spec with pass/fail checks |
| [tickets](skills/tickets/SKILL.md) | Cuts a spec into one-session tickets with blocked-by links |
| [blast-radius](skills/blast-radius/SKILL.md) | Finds what a change breaks beyond its diff and proves it by running the code |
| [qa](skills/qa/SKILL.md) | Clicks through what a change touches at phone and desktop width and reports bugs with proof |

More are on the way. Results are only stated here once measured.

## Install

Whole plugin, from inside Claude Code:

```
/plugin marketplace add dysco54/dySco-dayz
/plugin install dysco-dayz@dysco-dayz
```

One skill: copy its folder from `skills/` into `~/.claude/skills/` and follow its SKILL.md.

## Check it yourself

```
python scripts/safety_check.py
python -m unittest discover -s tests
```

Both need only Python 3.

## Credits

See [CREDITS.md](CREDITS.md). MIT licence.
