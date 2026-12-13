---
name: tickets
description: Cuts a spec into small tickets that each work end to end and fit in one session, with blocked-by links and pass/fail checks, saved in docs/tickets/. Use after a spec exists for a build bigger than one PR, or when the user asks to break work into tickets, tasks or issues.
---

# tickets

Cut a spec into tickets. Read the spec in full first (a `docs/specs/` path, an issue, or the conversation). No spec and the build is bigger than one PR: run the `spec` skill first.

## How to cut

- **End to end.** Each ticket makes one narrow thing work through every layer it needs (data, logic, screen, tests), so it can be shown or checked on its own. Never one layer at a time.
- **One session.** Each ticket fits in one fresh session. Too big: split it. Split only where a reviewer could reject one half and approve the other.
- **Clean-up first.** Removals and refactors that make the change easy come before the change.
- **Big renames: expand, migrate, contract.** When one mechanical change breaks callers everywhere: first add the new form beside the old (expand), then move callers over in batches, one ticket per batch, then delete the old form (contract) once nothing uses it.
- **Sharp only.** Write a ticket only when its work is clear. Anything still foggy stays in the spec as "not yet specified", not as a vague ticket.
- **Names match.** If ticket 2 makes something that ticket 4 uses, both use the same name for it.

## Each ticket

```markdown
# NN: <title>

**Now:** what happens today.
**After:** what happens when this ticket is done, from the user's side.
**Blocked by:** titles of the tickets that must finish first, or "none".
**Who:** AFK (an agent can finish it alone) or HITL (needs the user's judgment).
**Touches:** the areas it changes, so tickets that clash are not run at once.
**Not in this ticket:** the nearby work it leaves alone.

## Checks
1. Numbered, pass or fail, runnable by someone new to the work.
2. The quick check tests this ticket must pass.
```

No file paths or code, except a short prototype snippet that pins a decision.

## Approve, then write

1. Show the list first: number, title, blocked by, AFK or HITL, one line on what it delivers.
2. Ask once: right size? right blocked-by links? anything to merge or split?
3. Change it until the user approves. Write nothing before that.
4. Check coverage: every Done-when check in the spec is covered by at least one ticket's checks. Fix gaps before writing.

## Where they go

Save one file per ticket to `docs/tickets/<topic>/NN-<slug>.md`, numbered with blockers first.

Only on "publish": create one GitHub issue per ticket on the repo's remote, blockers first so each can name the real issue it waits on. Never publish unasked, and never close or edit a parent issue.

## Working the list

The next tickets to do are the ones whose blockers are all done. Refer to tickets by title, not just a number.

Credit: draws on mattpocock/skills to-tickets and wayfinder, obra/superpowers writing-plans, garrytan/gstack plan-eng-review, backnotprop/pstack (MIT). See CREDITS.md.
