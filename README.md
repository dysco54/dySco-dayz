# dySco-dayz

A skill stack for Claude Code and other coding agents, built by taking apart well-used public skill packs, keeping the parts that work, and rewriting them.

Every skill works alone: take one folder, or install the whole plugin.

Nothing tracks you. There is no telemetry, analytics, update check or phone-home, and a skill makes a network call only if its SKILL.md names it.

Skills are Markdown. Scripts are short, use only the standard library, and exist only where text alone wasn't enough.

`scripts/safety_check.py` checks every skill and fails on undeclared network calls, tracking, `eval`, encoded blobs, binaries, hidden Unicode, prompt-injection phrasing, secrets and pipe-to-shell installs.

## Skills

| Skill | What it does |
|---|---|
| [dayz](skills/dayz/SKILL.md) | The front door: `/dayz <task>` picks the skills a task needs, in order, and says why; `/dayz stats` shows local usage counts |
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
| [page-copy](skills/page-copy/SKILL.md) | Writes website page copy from the brand brief, with no invented claims |
| [positioning](skills/positioning/SKILL.md) | Who it's for, what's different and a one-line positioning statement, from facts only |
| [copy-check](skills/copy-check/SKILL.md) | Line-by-line fixes for unclear, unsupported or AI-sounding marketing copy |
| [reel-script](skills/reel-script/SKILL.md) | Short vertical video scripts with hook, shots, on-screen text and caption, as a draft |
| [post-pack](skills/post-pack/SKILL.md) | One topic turned into platform-sized post drafts, never posted |
| [content-plan](skills/content-plan/SKILL.md) | A few weeks of content from real customer questions, with a topic ledger |
| [site-seo-check](skills/site-seo-check/SKILL.md) | Read-only on-page SEO check of a site, including AI crawler access, fixes ranked by impact |
| [page-citability-check](skills/page-citability-check/SKILL.md) | Whether one page is written so AI answers can quote it, with rewrites to approve |
| [council](skills/council/SKILL.md) | Five advisors, blind peer review and a chairman's verdict on one costly decision |

More are on the way. Results are only stated here once measured.

## Install

Whole plugin, from inside Claude Code:

```
/plugin marketplace add dysco54/dySco-dayz
/plugin install dysco-dayz@dysco-dayz
```

One skill: copy its folder from `skills/` into `~/.claude/skills/` and follow its SKILL.md.

### Codex

```
codex plugin marketplace add dysco54/dySco-dayz
codex plugin add dysco-dayz@dysco-dayz
```

All 24 skills load as `dysco-dayz:<name>`; type `$` in Codex to pick one, for example `$dysco-dayz:dayz fix the login bug`. Then run `codex`, type `/hooks` and trust the dySco-dayz guard; Codex runs no plugin hook until you do. Differences from Claude Code:

- The guard blocks instead of asking, because Codex hooks cannot ask. The block tells the agent to show you the command so you can run it yourself.
- The usage log never fires (Codex has no Skill tool to watch), so `/dayz stats` counts Claude Code use only.

## Check it yourself

```
python scripts/safety_check.py
python -m unittest discover -s tests
```

Both need only Python 3.

## Routing checks

Every skill has `tests/routing/<skill>.json`: prompts that should trigger it and near-miss prompts that belong to another skill.

- **CI shape test** (`tests/test_routing_shape.py`): every skill has a routing file, enough prompts, real `belongs_to` names, no prompt claimed by two skills, and each description shares a keyword with its prompts. No model is called.
- **Local model check** (`python scripts/route_check.py`, never in CI): asks your own `claude` CLI which one skill fits each prompt and prints precision and recall per skill. It sends the prompts and the skill descriptions to the model your CLI uses, and costs tokens, so it asks first. `--sample` runs at most 2 "should" and 1 "should_not" prompt per skill; `--skill NAME` runs one skill.

## Usage log (off by default)

Nothing is logged unless you set the environment variable `DAYZ_USAGE_LOG=1`. When it is on, a hook (`scripts/usage_log.py`, after each Skill call) appends one line to `~/.claude/dayz-usage.jsonl` with the date and the skill name. No prompts, paths or content, and it never leaves your machine. When the variable is unset the script exits at once and writes nothing. `/dayz stats` (or `python scripts/usage_stats.py`) prints counts per skill for the last 30 days. To stop, unset the variable; to erase, delete the file.

## Credits

See [CREDITS.md](CREDITS.md). MIT licence.
