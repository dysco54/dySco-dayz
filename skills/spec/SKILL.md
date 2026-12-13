---
name: spec
description: Turns a settled design conversation (usually after grilling) into a short spec saved in docs/specs/. Use for a build bigger than one PR once the decisions are made, or when the user asks for a spec, PRD or design doc. Skip for one-PR changes.
---

# spec

Write up what the conversation already settled. No new interview: if something is missing, it goes under Open questions. The one exception is an unconfirmed premise (step 3).

Skip this skill when the work fits in one PR. Go straight to building.

## Before writing

1. **Read the code first.** Check how things work today and cite what you checked, with the date. If nothing exists yet, say "greenfield". Never describe current behaviour from memory.
2. **Answer five things in one line each:** who is affected, what happens now, what should happen, why now, how we'll know it's done.
3. **List the premises** the design rests on, numbered. If any was never confirmed in the conversation, ask about it before writing; it is the only question allowed.
4. **Split if needed.** Two or more independent parts (they could ship in either order) get one spec each.
5. **Find what already exists** that the build can reuse. Rebuilding something that exists needs a reason.

## Where it goes

Save to `docs/specs/<topic>.md` in the repo. Use the project's own words for things (its glossary, its ADRs if it has them).

Only on "publish": post it as a GitHub issue on the repo's remote (`gh issue create`). Never publish unasked.

## Template

```markdown
# <Topic>

Written <date>. Current state checked <date>.

## Problem
What goes wrong today, from the user's side. Numbers, not "slow" or "several".

## Solution
What changes, from the user's side. The smallest version that delivers the value.

## Stories
Only the stories that change what gets built (usually 5-15).
1. As a <who>, I want <what>, so that <why>.

## Decisions
- Modules built or changed and the interfaces between them.
- Data or schema changes, and the rollback if it touches data or shared state.
- For a new module: the other shape considered and why this one won.
No file paths or code, except a short prototype snippet that pins a decision better than words.

## Do not touch
What works and must stay as it is (refactors and audits only).

## Failure modes
For each new path: empty, missing, huge, duplicated, wrong user, run twice.
What happens, and which test proves it. Unhandled and untested is a gap: fix it in the spec.

## Testing
- Test at the highest seam that works; fewest seams is best. Prefer seams that already exist.
- Each test names what it protects and the regression that would fail it.
- Quick check: tests the change can affect. Release check and full check where the project has them.

## Done when
1. Numbered checks, each pass or fail. Never "works correctly" or "edge cases handled".

## Out of scope
What this build will not do, so nobody adds it.

## Open questions
Only things genuinely unresolved. Leave the section out if there are none.
```

## Check before saving

- No placeholders (TBD, "etc.", "as needed").
- No two sections contradict each other.
- Every story maps to at least one Done-when check.
- Every Done-when check can be run by someone who never saw the conversation.
- No labels only the conversation knows (Q3, "list A-F", "the 13/12 note"): say what they mean.

Then tell the user the path and the open questions, in a few lines. The `tickets` skill can cut the spec into work.

## Measured

13/12/2026: the same settled plan went to this skill and to Pocock's to-spec plus to-tickets (one Sonnet writer each). A blind judge who saw only the outputs scored ours higher on all five measures (39 to 25 out of 50): buildable without asking 8 vs 6, pass/fail checks 8 vs 5, ticket sizing 7 vs 6, failure cases 9 vs 3, signal-to-noise 7 vs 5. Spec length 2,385 vs 2,593 words. This was one run on one plan, so treat it as an early signal.

Credit: draws on mattpocock/skills to-spec, garrytan/gstack spec and plan-eng-review, obra/superpowers brainstorming (MIT). See CREDITS.md.
