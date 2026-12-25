---
name: handoff
description: "Write a handoff note so a fresh session can pick up this work without the conversation: goal, what is done and how it was checked, live state with the command that re-checks each item, decisions already made, next step and open questions. Run with /handoff, optionally followed by what the next session is for."
argument-hint: "What will the next session work on?"
disable-model-invocation: true
---

# Handoff

Write a note that lets a new session, with none of this conversation, carry on the work. The reader is another agent or the user tomorrow. It must be able to act on the note alone, and check it before acting.

Credit: the idea comes from Matt Pocock's `handoff` skill (MIT). The section layout and the re-check commands are ours.

## Where to save it

- Inside a git repo: `.claude/handoffs/<YYYY-MM-DD>-<HHMM>-<topic>.md` at the repo root. Make sure `.claude/` is in `.gitignore`, or add `.claude/handoffs/` to `.git/info/exclude`, so the note is never committed.
- Outside a repo: `~/.claude/handoffs/<YYYY-MM-DD>-<HHMM>-<topic>.md`.
- `<topic>` is two to four words in kebab case. Use local time.

Never save it to the system temp folder, which gets cleared.

## Before writing

1. If the user gave an argument, it says what the next session is for. Shape the note around that.
2. Re-check live state now, do not copy it from memory of the conversation: current branch, uncommitted changes, open PRs, what was pushed. A note that is wrong on the first command wastes the next session.
3. Find what already holds the detail: specs, plans, PRs, issues, commits, ADRs. Link to them by path or URL instead of repeating them.
4. Is the job finished? Run the `finish` skill first, if you have it, so the note says how things ended. If the context is nearly full, write the note first and make `finish` its next step.

## The note

Keep it to about one screen. Use these sections, in this order, and leave out a section only when it would be empty.

```markdown
# Handoff: <topic>

Written <YYYY-MM-DD HH:MM> (<time zone>). Every line was true then. Re-check state before acting on it.

## Goal
One or two sentences: what the work is for, and what "done" means.

## Done
- <thing finished> - checked by <command, test run, or fresh fetch, with its result>

## State
- <branch / PR / repo / deploy / file> is <state>. Re-check: `<command>`

## Decisions
- <decision already made, and who made it>. Don't reopen it without the user.

## Next step
The single next action, specific enough to start on.

## Open questions
- <question only the user can answer, or a fact still unknown>

## Blocked
- <what is blocked, why, and what unblocks it>

## Suggested skills
- <skill name>: <when the next session should use it>

## Links
- <spec, plan, PR, issue, doc>: <path or URL>
```

## Rules

- Write facts with their evidence. If something was not checked, say "not checked".
- Every item under State has a command that re-checks it. No command, no item.
- Decisions list what was settled so the next session does not argue it again. Include rules the user set during the session.
- Redact secrets: API keys, tokens, passwords, connection strings, personal details beyond what the work needs. Write where a secret is kept, never the secret.
- Don't paste diffs, logs or long output. Link or name the file.
- Leave out the history of the conversation. Write only what the next session needs to do the work.

## Finish

Tell the user the path of the note in one line, and the next step it names.

## Measured

13/12/2026, one session, one run each: a note written with this skill and one written with Matt Pocock's `handoff` were each given to a fresh agent with no other context, which answered six questions about the work (what's merged, what's next, what's blocked, repo visibility, push rule, where the plan lives). Both scored 6/6. This skill's note was shorter (385 words against 444) and carried 8 re-check commands against 2. Both writers had seen the question topics beforehand.
