---
name: tdd
description: Test-driven development. Write a failing test first, watch it fail for the right reason, write minimal code to pass, then refactor. Every bug gets a regression test, and the whole suite runs before anything is called done. Use when building a feature, fixing a bug or changing behaviour, before writing the code.
---

# tdd

The test comes first. If you never saw it fail, you don't know it can catch anything.

**Rule:** no production code without a failing test first. Wrote code first? Delete it and start from the test. Don't keep it "for reference".

## When it applies

Features, bug fixes, behaviour changes and refactors that touch behaviour.

Ask the user before skipping it for throwaway prototypes and generated code. For a wording or config change, use the smallest check that proves the outcome (the page shows the new text, the setting loads) instead of inventing a unit test. If a test is truly impractical (needs a big harness, live systems, or only mocks), say so, then use the closest real check instead (a script, a command you run, a browser check), and report that. A bad test is worse than none.

## Before the first test

- Find the project's test command and run it once. Note what is already red, so you can tell your failures from old ones.
- Pick where the test goes: the public edge of the code (a function, an endpoint, a page), not its insides. Agree it with the user if it isn't obvious.
- Write down in one line the change that would make the test fail. If you can't, the test isn't ready.

## The loop

One test at a time. One behaviour, one test, one small fix, repeat. Don't write all the tests first.

1. **Red.** Write one test for one behaviour. Name it for the behaviour ("rejects an empty email"). "And" in the name means two tests.
2. **Watch it fail, for the right reason.** Run it. It must fail (not error) with the message you expected, because the feature is missing, not because of a typo, bad import or wrong setup. Passes straight away? It tests something that already works: fix the test. Errors? Fix the error and run again.
3. **Green.** Write the minimal code that passes. No extra options, no future features, no tidying other code.
4. **Watch it pass.** Run the test, plus the tests the change can affect (same module, its callers). Output should be clean. The whole suite runs once at the end (Done means), and earlier only if the change is broad.
5. **Refactor.** Only when green: remove duplication, improve names. Add no behaviour. Re-run after each step.
6. Next failing test.

A test that fails must be fixed in the code, not by editing the test, unless the expected behaviour really changed (say why).

## Bugs

Every bug gets a regression test, written before the fix:

1. Reproduce it twice. No repro, no fix.
2. Write the smallest test that shows it. Run it, confirm it fails the way the bug does.
3. Fix it minimally. Test passes.
4. Proof the test guards the bug: undo the fix, see it fail again, restore the fix.

## Good tests

- Assert behaviour a user or caller can see, not how the code does it. A good test survives a refactor; if renaming a private function breaks it, it was coupled to the insides.
- Expected values come from outside the code: a literal, a worked example, the spec. A test that recomputes the answer the way the code does is tautological and passes by construction. So is one asserting a constant equals itself.
- Mock only at the edge you don't own: the network, payment, email, the clock, randomness. Don't mock your own modules. A test that mostly checks the mock was called proves nothing.
- A mock must behave like the real thing. Copy a real recorded response or the documented shape; never invent a reply the real system would not give.
- Prefer a real test database or file over a fake. Keep test-only code out of production classes.
- No sleeps or reliance on order or the date. Make it deterministic.
- Don't weaken or delete a test to get green.

## Excuses that mean stop

"Too simple to test." "I'll add tests after." "I tested it by hand." "Deleting my code is a waste." "Just this once." Tests written after pass at once and prove nothing; hand testing leaves no record. Delete the code, start with the test.

Can't write the test because the code is hard to reach? That is a design signal: make the seam easier to reach, then test.

## Done means

- Every new behaviour has a test you watched fail first.
- The whole suite has been run, using the project's own command, not only the file you touched. A scope on the task limits what you build, not what you check.
- Any failure it shows goes in your report by name, including ones you didn't cause. Never let a red test go by unmentioned.
- Say what you ran and what you saw: the failing-before output, the passing-after run. Never "should pass".

## Measured

13/12/2026, one bug fix in a small invoice script (discount rounded 94.5 down instead of half up; one unrelated test already red), this skill against superpowers test-driven-development, both run by me by hand.
- Both fixed it correctly and reported the already-red test. Scored on a 5-criterion rubric out of 50: this skill 44, superpowers 38. The gap came from the pre-run note of what was already red, the second tie-case test, and the undo-the-fix proof, which superpowers does not ask for.
- Verdict: a small edge, since both share the whole-suite rule. One run: an early signal.

Credit: draws on obra/superpowers test-driven-development; mattpocock/skills tdd; backnotprop/pstack tdd (MIT). gstack has no TDD skill, so nothing was taken from it. See CREDITS.md.
