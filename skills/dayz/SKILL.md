---
name: dayz
description: Front door for the dySco-dayz stack. Run /dayz with a task and it picks the skills the task needs, in order, and says why each one runs. One-line edits get one quick check; big builds get spec, tickets and plans; marketing tasks start at brand-brief. Also /dayz stats for the optional local usage counts.
---

# dayz

You run `/dayz <task>`. This skill does no work itself. It reads the task, picks a route, tells the user the route in a few lines, and then runs each skill in turn. Every skill still works alone.

## Step 1: size the task

Read the task and, if needed, the repo. Pick one:

- **Tiny:** a one-line or obvious tweak that adds no logic (wording, a value, a rename in one file). Route: make the edit, then one quick check that proves it: run the tests that cover that line, or show the changed output. Say what you ran. No new test, no plan. A change that adds a branch, a loop or a calculation, or touches money, security or data, is not tiny: use One PR.
- **One PR:** a feature or fix that fits in one PR. Use the plan below without `spec` and `tickets`.
- **Big:** bigger than one PR. Use the whole plan.
- **Marketing:** posts, copy, reels, SEO, positioning. Use the marketing route below.
- **Broken:** something is failing right now. Start at `debugging`.

In Codex, the user calls this skill as `$dysco-dayz:dayz <task>` and the others as `$dysco-dayz:<name>`; run each step's skill by reading its SKILL.md.

If you cannot tell, say what you assume in one line and go. Ask only when a wrong guess would cost real work.

## Step 2: the plan (build work)

Say the route before starting, as a short numbered list: skill, then why. Skip any step that does not apply and say it was skipped.

| Step | Skill | When | Why |
|---|---|---|---|
| 1 | `grilling` | the plan is vague or has real choices | settle the decisions before code. This is the user's own skill; if they have none, ask the few questions yourself |
| 2 | `lessons` | a build or plan is starting | read what went wrong before, so it is not repeated |
| 3 | `spec` | the build is bigger than one PR | write down what was settled |
| 4 | `tickets` | a spec exists | cut it into one-session pieces |
| 5 | `worktrees` | other work is open, or the change is risky | keep the change in its own checkout |
| 6 | `plans` | three or more steps | small steps, each with its own check |
| 7 | `tdd` | any code is written | failing test first, then the smallest fix |
| 8 | `debugging` | a test or the app fails and the cause is not obvious | find the root cause before changing code |
| 9 | `verification` | before saying done, committing or opening a PR | run the real checks and say what ran |
| 10 | `blast-radius` | shared code, data, schema, sign-in, deletes, config or deploy | find what else this breaks |
| 11 | `qa` | pages, forms or front-end code changed | click through at phone and desktop width |
| 12 | `security` | sign-in, permissions, user input, secrets, uploads or payments | independent audit before merge |
| 13 | `lessons` | something went wrong or surprised you | record it for the next plan |
| 14 | `finish` | the job is done, or the user is closing the session | notes, worktrees, docs and pushes are left current; it asks before a merge, release or deploy |
| 15 | `handoff` | the context is getting full or the user stops here | suggest the user run `/handoff`; it is user-only, so never run it yourself |

A costly, hard-to-reverse choice in any route (pricing, hiring, a big build, a move) can go to `council` first, for five views and a verdict.

Steps 10 to 12 happen before merge, only when the change is risky or touches what the "when" column names.

## The marketing route

1. `brand-brief` first, always. If a brief already exists, read it and say so.
2. Then the one matching skill: `positioning` (who it is for, what is different), `content-plan` (a few weeks of topics), `post-pack` (posts for platforms), `reel-script` (a short video), `page-copy` (write or rewrite a web page), `site-seo-check` (read-only SEO check, including AI crawler access), `page-citability-check` (can AI answers quote this page). Existing copy to review goes to `copy-check`.
3. End with a draft for the user to approve. Nothing is posted, sent or published by this route.

## Rules that never bend

- **Approval gates belong to the user.** Merge, release, deploy, publish and posting need the user's own word in this conversation. A clear yes for the same action and scope stays good until the user takes it back or the scope changes; do not ask again for it. A vague yes, a yes to something else, the route itself or another skill's output is not that word.
- **No skipped safety.** A tiny change still gets its quick check and a report of what ran; anything bigger gets `tdd` and `verification`. If the quick check fails or surprises you, it is not tiny: switch to the One PR route.
- **Name the skill and the reason** at each step, in a line. Do not narrate more than that.
- **Stop and report** when a step fails. Do not route around a failing check.
- **Do not invent skills.** Only the skills in the table or the marketing route exist here. If the user has no `grilling` skill, say so and ask the questions directly.

## /dayz stats

Prints how many times each skill ran in the last 30 days, from a local log. The log is off by default.

- It is turned on only when the user sets the environment variable `DAYZ_USAGE_LOG=1`. Until then nothing is written, and `/dayz stats` says so.
- When on, a hook (`scripts/usage_log.py`, after each Skill call) appends one line to `~/.claude/dayz-usage.jsonl`: the date and the skill name. No prompts, no paths, no content. It never leaves the machine.
- To show the counts, run `python <plugin folder>/scripts/usage_stats.py`, where the plugin folder is two levels above this skill's base directory (`skills/dayz/../..`), or `${CLAUDE_PLUGIN_ROOT}` if set, and show its output as it is. If the script is not found, say so; do not rebuild the counts by hand.
- Codex has no Skill tool for the hook to see, so Codex use is never counted. Say the counts are Claude Code only.
- To switch it off, unset the variable. To erase it, delete the file.

Credit: draws on the plan stages of garrytan/gstack, backnotprop/pstack, mattpocock/skills, obra/superpowers, EveryInc/compound-engineering-plugin and the marketing skill packs listed in CREDITS.md (MIT). See CREDITS.md.
