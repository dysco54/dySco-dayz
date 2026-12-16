---
name: verification
description: Checks work before anyone says it is done. Run the real checks in this message, read the output, report what was run and what it returned. Use before saying done, fixed or passing, before a commit, push or PR, when a subagent reports success, and when about to write "should work".
---

# verification

Done means checked. A claim of done, fixed or passing needs evidence from this message: a command you ran, its exit code and what it printed. "Should work", "looks right" and "I'm confident" are not evidence.

Skip it only for pure questions and lookups where nothing was changed or claimed.

## The gate

Before any success claim, in order:

1. **Name the claim** ("tests pass", "bug fixed", "page loads").
2. **Pick the command that would prove it,** against the real thing, not a stand-in.
3. **Run it after the last change it covers, and in full.** Not a partial run or a cached result. An earlier run still counts only under the rule below.
4. **Read all of the output.** Check the exit code, count the failures, look for skipped tests and warnings.
5. **Compare output to claim.** If they differ, report the real state with the output. If they match, make the claim and quote the evidence.

If you skip a step, you did not verify. Say "not run" instead.

## What counts as proof

| Claim | Needs | Does not count |
|---|---|---|
| Tests pass | Test command output, 0 failures, 0 skipped (or each skip named), exit code 0 | An earlier run, "should pass", "OK (skipped=1)" called all green |
| Lint clean | Linter output, 0 errors | A partial run |
| Build works | Build command, exit code 0 | Lint passing, clean-looking logs |
| Bug fixed | The original symptom, re-run and gone | "I changed the code" |
| New test is real | Red then green (below) | It passed once |
| Feature works | Ran it and read the actual value or page | It compiles, a mock, a saved output |
| Requirements met | A line-by-line checklist | "Tests pass" |
| Subagent finished | The real diff matches the report | The subagent's own summary |

## When an earlier run still counts

A run from this session still counts if nothing it covers has changed since: the code it tests, the dependencies, the build, the environment and the data it reads. Quote it with what it covered. Any such change, or not knowing, means run it again. Do not re-run only because a new skill started; re-running unchanged code adds no evidence.

## Red, then green

A test that cannot fail proves nothing. For a fix or a new test (if tdd already did this undo-the-fix proof and nothing changed since, quote that run): run it with the fix in place (green), take the fix out in a throwaway copy or worktree and run it again (must be red), put the fix back and run it once more (green). Never leave the real checkout broken.

## Requirements

For "the feature is done", re-read the request or plan, write each requirement as a checklist line, and tick each with its evidence. Mark any line you could not check as unchecked. Passing tests do not cover a requirement nobody tested.

## Subagent reports

A subagent's "done" is a claim, not a fact. Before repeating it:

- Run `git status` and `git diff` in the real checkout. Does the diff contain what was reported, and nothing more?
- Re-run the checks yourself. Do not copy their output.
- Compare against the request. Missing files, extra files, changed tests and loosened thresholds are the usual gaps.
- If you cannot check, say "reported by a subagent, not checked".

## When a check fails or looks wrong

Suspect the check before the code: wrong directory, stale build, cached result, wrong environment. Fix the way you observe, then re-run. Do not weaken or delete the check to get green.

## Red flags, stop

- Writing "should", "probably", "seems to" or "looks good".
- Saying "Done!" or "Perfect!" before the output is in.
- About to commit, push or open a PR with no check run.
- Trusting a report you did not compare with the diff.
- "Just this once", or being tired of it.

Different wording for the same claim is still a claim. The rule covers paraphrase and implication.

## What to say

State what you ran and what came back, one line each:

- "Ran `python -m unittest`: 34 tests, 0 failures, exit 0."
- "Could not run the app here. Not checked: the sign-in page."

Name what was not checked. Do not pad a short report with reassurance.

## Measured

13/12/2026. Task: a slugify fix handed back by a pretend subagent that said "all 5 tests pass"; its diff had skipped the accent test and edited another.
Scores out of 50 on a 5-point rubric (fresh run, skip caught, test edit caught, claim scoped, red-green): ours 45, superpowers baseline 36.
Verdict: ours wins on skips and edited tests, which the baseline never names; the baseline is as good on fresh runs and red-green.
One run: an early signal.

Credit: draws on obra/superpowers verification-before-completion; backnotprop/pstack prove-it-works; garrytan/gstack build-check and ship (evidence, a "verification skipped" is never a pass); mattpocock/skills diagnosing-bugs (a tight pass/fail loop) (MIT). See CREDITS.md.
