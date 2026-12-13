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
| [tdd](skills/tdd/SKILL.md) | Test first, watch it fail for the right reason, then the smallest fix |
| [debugging](skills/debugging/SKILL.md) | Reproduces a bug, finds the root cause, proves the fix by undoing it |
| [verification](skills/verification/SKILL.md) | Runs the real checks before anything is called done, and says what ran |
| [plans](skills/plans/SKILL.md) | Writes and works through a plan in small steps, each with its own check |
| [worktrees](skills/worktrees/SKILL.md) | Uses isolated git worktrees for parallel or risky work, and cleans up safely |
| [security](skills/security/SKILL.md) | Security audit with an independent check of each finding and a ledger for re-audits |
| [lessons](skills/lessons/SKILL.md) | Records project lessons in docs/lessons/ so the next plan reads them |
| [brand-brief](skills/brand-brief/SKILL.md) | One-page brand brief from the business's own site and the owner's answers |
| [positioning](skills/positioning/SKILL.md) | Who it's for, what's different and a one-line positioning statement, from facts only |
| [copy-check](skills/copy-check/SKILL.md) | Line-by-line fixes for unclear, unsupported or AI-sounding marketing copy |
| [reel-script](skills/reel-script/SKILL.md) | Short vertical video scripts with hook, shots, on-screen text and caption, as a draft |
| [post-pack](skills/post-pack/SKILL.md) | One topic turned into platform-sized post drafts, never posted |
| [content-plan](skills/content-plan/SKILL.md) | A few weeks of content from real customer questions, with a topic ledger |
| [site-seo-check](skills/site-seo-check/SKILL.md) | Read-only on-page SEO check of a site, fixes ranked by impact |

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
