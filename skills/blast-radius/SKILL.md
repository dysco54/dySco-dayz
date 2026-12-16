---
name: blast-radius
description: Finds what a change breaks beyond its own diff and proves the one fact it is safe because of by running real code. Use before merging a change to shared code, data or schema, sign-in or permissions, deletions, or config and deploy; and when asked "what could this break" or "blast radius of X".
---

# blast-radius

Find what a change breaks somewhere else, before it merges. Grep lists the callers in seconds; this skill looks for the breakage grep won't show.

Skip it for small changes that stay inside one file and touch nothing shared.

This skill never changes the app's code. The only thing it may add is a proof test on the change's own branch.

## How sure are you

For each fact the change's safety rests on, get it as far down this ladder as is cheap, and say where it stopped:

1. **Said so.** Worth nothing alone.
2. **Pointed at it.** A real `file:line`, with the line quoted from disk. If the line isn't there, drop the claim.
3. **Showed the bad case can't happen.** Walked the failure step by step and it doesn't reach.
4. **Ran it.** A script or test that calls the real code and fails loudly if you are wrong.
5. **Reproduced it** in the running app.

A mock, fixture or saved output is not step 4. Two agents agreeing is one data point. A search that finds nothing is a real answer when you say what you searched.

## Steps

1. **Read the change.** The diff, plus what it now does differently that the diff doesn't spell out.
2. **Find the one fact it is safe because of.** Most risky-looking changes are safe because of one fact, like "this only drops cache entries that are already dead". If it holds, most risks clear at once. Spend your time here. List the guards that might already stop the bug: middleware, permission checks, database constraints, migrations.
3. **Look where grep stops:**
   - The library's own source at the pinned version, plus any local patch.
   - Timing: async order, teardown, retries. A raised timeout or retry can hide a race.
   - Other readers of the same data: API JSON, database columns, file formats, another language or a twin helper doing the same job.
   - Every other way in to the same code: other routes, CLI commands, workers, webhooks, cron jobs.
   - A widened input or a new enum value: read each consumer that switches on it.
   - A new cache in front of a guarded call: name each check a cache hit skips.
   - Schema and data changes: does the old code (the rollback) still work on the new data? Backfills, locks, run-twice safety.
   - Code three hops downstream. If the path is long, log in and out at each hop once and find where it goes wrong.
4. **Check the diff doesn't weaken its own proof.** Skipped or deleted tests, loosened thresholds, new suppressions, swallowed errors.
5. **Rate each risk honestly:** how it breaks, `file:line`, how likely, how bad. Data loss, a skipped permission check and uncapped spend are always top. Say whether it is a one-way door (hard to undo) or a two-way door.
6. **Prove the one fact.** Write a script or test that runs the real code, run it, paste what happened. Then break the fact on purpose (revert the guard, change the value) in a throwaway copy, never in the real checkout: a disposable `git worktree` or a copy in the temp folder. Run it there and confirm it fails. Before reporting, check `git status` and `git diff` in the real checkout show only the change under review plus any proof test. A check that cannot fail proves nothing. If a check fails unexpectedly, suspect the check before the code.
7. **Big or wide change:** get a second opinion with `/codex:adversarial-review --base origin/main` (inside Codex itself: `codex review --base origin/main` in a fresh session). Rule on each of its findings.

## The proof script

- It guards a real risk: keep it in the repo as a test on the change's branch, so the bug can't come back.
- Otherwise: write it in the temp folder and leave it there.

## What to hand back

In chat, one line:
- "Safe because <fact>, proven by running <what> (step 4)", or
- "Unproven: <fact>. Risk: <the worst one>."

In the PR description, the full write-up:
- **What it does,** including the non-obvious part.
- **The one fact,** its ladder step and the proof output (or "unproven").
- **Risks:** each with how it breaks, `file:line`, likelihood, cost, one-way or two-way door, and how to check it.
- **Cleared:** what you checked and why it is fine, including searches that found nothing.
- **Not judged:** areas you did not examine, so nobody assumes you did.
- **Before you merge:** the cheapest test that would catch the real bug, and the rollback path.

If the user has a humanizer skill, run the write-up through it; if not, write plainly: short sentences, no filler. Cite real code only. Strip anything private before it goes somewhere public.

## Measured

13/12/2026, two past changes from a real app, one Sonnet reviewer each, this skill against pstack's blast-radius:
- A change that broke a caller in a file it never touched: both caught it by running the existing tests (2 failed with the change, passed without). This skill also proved the failure goes away when the change is reverted, and found three more places still expecting the old behaviour (a form hint, a test, an API).
- A clean query rewrite: both cleared it by running old and new SQL side by side. This skill also ran the 77 existing tests, checked the query plan, added a negative control, and flagged an unmeasured speed claim in the change's comment. It took longer (about 4 minutes against 1).

Same verdicts on both; this skill's checks went deeper. Two changes is a small sample.

Credit: draws on backnotprop/pstack blast-radius, interrogate and prove-it-works; garrytan/gstack review; obra/superpowers verification-before-completion and systematic-debugging; mattpocock/skills diagnosing-bugs (MIT). See CREDITS.md.
