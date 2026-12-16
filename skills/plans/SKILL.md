---
name: plans
description: Writes and then carries out an implementation plan for multi-step work in small steps, each with its own check, using the same names throughout, in order, stopping to re-plan when something surprising turns up. Use for a build of three or more steps, when handed a spec or tickets to do, or when asked to plan or execute a plan.
---

# plans

Write the plan, then do it one step at a time. Skip it for a one-file change: just do it and check it.

## Read first

- `docs/specs/` and `docs/tickets/` if present: the spec is the authority and the plan only argues from it. Where they clash, the spec wins.
- `docs/lessons/` if present: past mistakes in this repo. Name in the plan any that apply.
- The code the work touches. A plan written without reading it is a guess.
- No spec and the work is bigger than one PR: run the `spec` skill first.

## Write the plan

Save it to `docs/plans/<topic>.md` (or where the user says). Start with:

- **Goal:** one sentence, in the user's terms.
- **Spec:** the path it comes from.
- **Rules that hold everywhere:** limits copied word for word from the spec (versions, naming, what must not change).
- **Not doing:** the nearby work it leaves alone.

Then the steps. Each step has:

1. **Files:** exact paths to create or change.
2. **Interfaces:** the names, inputs and outputs it makes or uses from other steps. Write each name once and reuse it exactly; a step must never call something an earlier step named differently.
3. **Do:** the actual content or command, not "add handling" or "similar to step 3".
4. **Check:** a command to run and the exact result expected (`Expected: 4 passed`). A step with no check is not a step. Where the step adds behaviour, the check is a test written first and seen to fail.
5. **Undo:** how to put it back if the check fails, for anything that touches data, config or a live system.

## Shape of the steps

- **Small.** One action, a few minutes. If a step needs "and", split it.
- **Each ends in a state you can check**, and the next step starts from that state.
- **Order proves itself.** Clean-up and removals first, then the failing test, then the change. Baseline before treatment.
- **Risky first.** Put the step most likely to show the plan is wrong early, not last.
- **Big renames:** add the new form beside the old, move callers in batches, delete the old form last.
- **No placeholders.** "TBD", "add validation", "write tests for the above" and "handle edge cases" are plan failures. Say which cases, with the test code.
- Follow the repo's existing patterns. Don't restructure files the work doesn't need.

## Check the plan before running it

- Every Done-when check in the spec is covered by a step's check.
- Every name used in a step is made in an earlier step (or already exists: show where).
- Nothing in the plan is outside the spec. Anything extra is cut or put to the user.
- One line per risk the spec leaves open (odd input, empty, huge, repeated, half-finished). Where the spec is silent on what should happen, ask the user; do not pick a behaviour yourself.

Show the plan and get a yes before running it. A plan the user has not seen is a draft. If the user already approved this exact scope ("do all of it"), say that and go; ask again only if the plan adds something they did not approve.

## Run the plan

Keep a ledger, a plain file `docs/plans/<topic>.progress.md`, first line naming the plan. After each step add one line: step, command run, result. After a break or lost context, trust the ledger and `git log` over memory: do not redo finished steps.

For each step, in order:

1. Read the step again. Do exactly that.
2. Run its check. Read the real output and compare with Expected.
3. Matches: write the ledger line, commit if the step says so, move on.
4. Does not match: the code is wrong or the plan is wrong. Find which before touching anything (use the debugging skill if you have one). Never change the check to fit the result.

Never mark a step done from reading the diff. Say what ran and what you saw.

## Stop and re-plan on surprise

Stop the run, do not push on, when:

- a check fails twice after a real fix attempt
- a file, name or behaviour is not what the plan assumed
- the step needs something outside the plan (a new dependency, a change to shared code, schema or config)
- the spec and the plan disagree and you can't tell which is right

Then: say what you found, change only the steps that are now wrong (mark them "changed because ..." in the plan), re-run the plan check above, and say what moved. If the spec itself is wrong or silent, ask the user. Small fixes inside a step's own scope don't need a stop: note them in the ledger.

Always ask before: anything destructive or irreversible, a merge or push to a shared branch, a publish, and anything that touches live data.

## Finish

- Re-run a step's check only if a later step changed what it covers. Then run the repo's whole test suite once, from a clean state.
- Compare the ledger with the plan: every step done, every change noted.
- If the repo has `docs/lessons/` and something went wrong or surprised you, add one short lesson.
- Report: steps done, what changed from the plan and why, what you did not check.

## Measured

13/12/2026. Task: add a low-stock report and rename `load` to `load_items` in a small Python tool with a hidden `getattr` caller and a blank-quantity data row the spec ignores.
Scores out of 50 on five criteria: ours 43, superpowers writing-plans + executing-plans 36. Ours won on the alias-first rename (baseline broke the legacy caller until the last check) and on asking about the silent blank-quantity case (baseline picked a behaviour). Baseline's Review Focus list was a good idea.
One run: an early signal.

Credit: draws on obra/superpowers writing-plans and executing-plans; garrytan/gstack plan-eng-review and autoplan; backnotprop/pstack principle-sequence-verifiable-units; mattpocock/skills to-tickets (MIT). See CREDITS.md.
