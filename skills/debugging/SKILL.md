---
name: debugging
description: Systematic debugging for any bug, failing test, crash, wrong output or slowdown. Reproduce it twice, build a tight pass/fail loop, find the root cause before any fix, test one hypothesis at a time, write the failing test first, then prove the fix by reverting it. Use before proposing a fix, and when a fix already failed.
---

# debugging

Find why it breaks before changing anything. A fix without a known cause is a guess, and guesses move the bug somewhere else.

Use it for every bug, including the ones that look obvious and the ones under time pressure. Guessing is slower.

## 1. Build a loop first

Before any theory, get one command that goes red on this exact bug and green when fixed. Run it and show the output. Without it, stop and say so.

Ways to build it, best first: a failing test at the seam that reaches the bug; a script against a local copy; a command with a fixture input; a headless browser script; a replay of a saved request or log; a small throwaway harness; a random-input loop; a `git bisect run` between a good and a bad state; the same input through the old and new version.

Make it tight:
- It asserts the user's exact symptom, not "ran without error".
- It gives the same answer every run. Pin time, seed randomness, isolate files.
- It takes seconds.
- It runs without you watching.

A bug that only happens sometimes: raise the rate (loop it 100 times, add load, narrow the timing) until it fails often enough to work with.

If you can't build a loop, list what you tried and ask for what you need: access to where it happens, a captured log or file, or permission to add temporary logging. Don't hypothesise without one.

## 2. Reproduce it twice

Run the loop twice and see the same failure both times. Check it is the failure the user described, not a neighbouring one: wrong bug, wrong fix. Write down the exact error or wrong value.

Then shrink it. Cut inputs, steps and config one at a time, re-running after each cut, until every remaining piece is needed for the failure. That small case becomes the test in step 5.

Read the whole error and stack trace, with line numbers. Check what changed lately: commits, dependencies, config, the environment.

## 3. Find the root cause

The root cause is the first place the system did something wrong, not where the error showed up. Trace the bad value backwards, caller by caller, until you reach where it came from.

- Compare with similar code that works. List every difference, however small.
- Ask whether the state that caused the symptom is legitimate. If it is, handle it where the code broke. If it should never exist, a check there only hides the bug; find what produced it.
- Guards, retries, swallowed errors and clamped values are the usual ways to hide a bug. Don't add one as the fix.
- More than one component (app, queue, database, a deploy step)? Instrument each boundary once: log what goes in and what comes out at every hop, run once, and read where the data first goes wrong. Then dig into that hop only. Log only the fields you need, with secrets, tokens and personal data removed before they are written, and delete the temporary logging when done.

## 4. One hypothesis at a time

List 3 to 5 guesses, ranked. Each one must predict something: "If X is the cause, changing Y makes the bug go away." A guess with no prediction is a hunch; sharpen it or drop it.

Test them one at a time. Change one thing per run. Prefer a debugger or one targeted log at a boundary over logging everything. Tag every temporary log with a unique marker like `[DEBUG-a4f2]` so cleanup is one search.

Slow rather than wrong? Measure first (timer, profiler, query plan), then narrow down. Logs rarely help.

If a guess fails, drop it and form a new one from what you learned. Don't stack changes. Say "I don't understand X" when you don't.

## 5. Failing test, then the fix

1. Turn the small repro into a test at a seam that matches how the bug really happens. A test too shallow to hit the real path gives false comfort; if no good seam exists, note that as a finding.
2. Run it and watch it fail for the right reason.
3. Make the one smallest change that fixes the root cause. No extra cleanup beside it.
4. Run it and watch it pass, then run the wider tests.
5. Look for the same fault elsewhere. Fix the pattern, not just the one place.

## 6. Prove the fix by reverting it

Undo only the fix (in a throwaway copy or a temporary revert you restore) and run the loop. It must go red again. Put the fix back and it must go green. If it stays green without the fix, the test or the diagnosis is wrong. Finish by re-running the original loop on the original scenario, not just the small one.

## When fixes keep failing

Stop after 5 loop runs with no progress, when the same failure returns after a fix, or after 3 failed fixes. Each fix exposing a new problem somewhere else means the design is wrong, not the hypothesis. Go back to step 1 with what you know, and talk to the user before a fourth try.

Red flags to stop on: "just try this and see", "quick fix now, look later", several changes in one run, "it's probably X", skipping the test.

## Before you say done

- The original loop is green; the fix reverted makes it red.
- All tagged debug logs and throwaway scripts are gone (search the marker).
- The commit or PR says what the root cause was, so the next person learns from it.
- Redact secrets in any output you show: write `<REDACTED>`.

Hand back in chat, one line: "Cause: <root cause>. Fixed by <change>. Proven: <loop red without it, green with it>."

## Measured

13/12/2026. Task: a small invoice script where "$1,299.50" crashed and "1,000" silently priced at $1.00, with a decoy clamp in the total. Both versions found the root cause (comma treated as a decimal point in the price parser) and fixed it in one line.
Scores out of 10, five criteria: ours 8.6, superpowers systematic-debugging 7.8. Ours won on proof (revert check, same-fault search); the baseline was lighter.
One run: an early signal.

Credit: draws on obra/superpowers systematic-debugging, mattpocock/skills diagnosing-bugs, backnotprop/pstack fix-root-causes, and garrytan/gstack build-check (MIT). See CREDITS.md.
