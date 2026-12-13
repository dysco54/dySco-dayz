---
name: lessons
description: Records a short lesson in the project's docs/lessons/ after a bug, review finding or surprise, and reads those lessons before planning. Use when something went wrong or surprised you, when a review finds a real problem, when the plan or spec stage starts, or when asked to record, review or prune lessons.
---

# lessons

A lesson is a short note that stops the same mistake happening twice in this project. Write it while the cause is fresh. Read the folder before you plan.

Skip it for typos, one-off slips that cannot recur, and anything the code or a test already makes impossible.

## Where lessons live

- **Project lessons** go in `docs/lessons/` in the repo, one file per topic, named `YYYY-MM-DD-<topic>.md`. The date is when it was learned.
- **Global rules** that apply across every project (how you like to work, tool habits) go in the agent's memory, never here. If a lesson would read the same in any repo, put it in memory instead.
- Never put secrets, personal names, customer names or prices in a lesson. The repo may be public.

## When to write one

Write one after any of these:
- A bug that took real effort to find.
- A review finding that was a real problem, not a style note.
- A surprise: the code, tool or data did not behave how you assumed.
- A user correction that applies to this project.

Do not write one for every small fix. Most sessions produce none.

## Steps to record

1. **Check first.** List `docs/lessons/` and search it for the topic. If a file covers it, update that file (tighter rule, new "Last confirmed" date, same file name) instead of adding a second.
2. **Find the cause, not the symptom.** Say what actually went wrong and why, checked against the real code or output. If you have not confirmed the cause, say "suspected" and do not write a rule from a guess.
3. **Write the file** using the template below. Keep it under 15 lines.
4. **Prefer a check over prose.** If a test, lint or small script can catch it, propose it in the change the lesson rides on (this skill does not write code) and make the lesson one line pointing to it. A rule that only lives in text gets forgotten.
5. **Tell the user** in one line: the file name and the rule.

## Template

```markdown
# <Topic>

Learned: <date>. Last confirmed: <date>.

## Trigger
What happened, in two or three sentences. Where: `file:line` or the command.

## Rule
One sentence, in the form "When X, do Y" or "Never X because Y".

## Check
How to see it is followed: the test, command or file. Or "none yet".
```

## Reading lessons

The plan and spec stages read `docs/lessons/` before planning. List the folder, open any file whose topic touches the work, and:
- Quote each relevant rule in the plan, or in the spec's open questions.
- If the plan breaks a rule, say so and why.
- If a lesson looks wrong or out of date, flag it for pruning. Do not quietly ignore it.

No `docs/lessons/` folder means no lessons yet. Say so and carry on.

## Pruning stale lessons

Run when the folder passes about 20 files, when a lesson was wrong, or when asked.

1. For each file, check the trigger still exists: the file, function or tool it names.
2. A lesson is stale when the code it describes is gone, a test now enforces it, or it was never confirmed.
3. **Delete** stale ones with a check or a test that now covers them. **Merge** files on the same topic. **Update the date** on ones you re-checked and still hold.
4. List what you removed and why in one short message before deleting. Ask first if any removal is not obvious.

## Rules

- One file per topic. Dated. A trigger and a rule, nothing more.
- Only lessons that will still hold in six months. Drop one-offs and details that drift, like versions and counts.
- This skill only writes under `docs/lessons/`. It never edits code or other skills.
- Never open a PR or push for a lesson on its own. It rides on the change that taught it.

## Measured

13/12/2026. Task: a small billing script with a cent-dropping split, half-even rounding and a vague, customer-named old lesson, plus a stale one. Score on 5 criteria (/50): this skill 43, baseline (compound idea: new solution doc, no dedupe, privacy or pruning) 17. Verdict: skill wins on dedupe, privacy and stale-flagging; baseline's own write-up was fine on root cause for the one bug. One run: an early signal.

Credit: draws on backnotprop/pstack reflect and principle-encode-lessons-in-structure; garrytan/gstack learn; obra/superpowers systematic-debugging (root cause first) (MIT). See CREDITS.md.
