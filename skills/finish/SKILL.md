---
name: finish
description: "Closes out a finished job so nothing is left behind: brings memory, notes and lessons up to date, archives stale ones, removes finished worktrees, and gets every place onto its latest version (default branch, product docs, website, live app). Use when the work is done and the user says finish up, wrap up, close out or tidy up, when a session ends, and before a handoff that ends the job. Merging, releasing and deploying still wait for the user's word."
network: git fetch and git push to the repo's own remote, gh for pull request state, and reading the project's own live pages
---

# finish

The work is done. Now leave things so that the next session can trust what it finds: notes that are right, no leftover copies, and every place on its latest version.

Skip it when the session changed nothing. If the context is nearly full, save a handoff note and run this first thing in the next session: clearing up needs room to check.

`main` below stands for the repo's default branch.

## What you may do without asking

Running this skill is the user's yes to correct notes, archive stale ones, remove a worktree that passes every check in step 4, and push branches.

It is not a yes to merge, release, deploy, publish, delete for good, or touch what another person or session is using. Do everything else first, then ask for those once, in one question that names each. If the user already gave that word for this exact thing, act on it. Where the user's own rules differ from this file, theirs win.

## 1. Look, and change nothing yet

1. List what the work touched: repos, machines, note folders, live services. Count the copies on a server or a second computer.
2. Find the project's finish list: the places that have to be current, kept in its rules or in memory. If there is none, write one from what you find (default branch and each copy of it, docs that say what the product does, website, live version, installed copies) and save it where the next session will read it.
3. Read the real state now. Fetch, then look at branches, open pull requests, worktrees and live versions. What you remember from the conversation can be hours old.

## 2. Write down the lessons, while a pull request is open

A lesson about this project goes in `docs/lessons/` and rides on the change that taught it, so write it before the last merge. A lesson that holds in any project goes in memory. Look for what failed and why, what the user corrected, and what took longer than it should have. Update the note that covers it before you add a new one. "Nothing learned" is a fair answer.

## 3. Bring every place to its latest version

| Place | It is current when | How to see it |
|---|---|---|
| Branches | every commit is on the remote, unfinished work too | `git log --oneline --branches --not --remotes` prints nothing |
| Default branch | each copy matches the remote, and the main checkout is back on it | `git rev-list --left-right --count origin/main...main` prints two zeros |
| Pull requests | finished ones are merged, and each open one has a reason to be open | `gh pr list` |
| Docs that say what the product does (capabilities, help, README) | they cover every change made since they were last edited | `git log -1 --format=%h origin/main -- <doc>`, then `git log --oneline --first-parent <that>..origin/main` |
| Website | its pages say what the product does now, and the live site is its default branch | fetch the live page, the file is not proof |
| Live app | it runs the default branch, or you can name what it is missing | its version page or release log |
| Stash | `git stash list` prints nothing | report each entry, never drop one |

Push the branches the first row lists, finished or not: a pushed branch is a backup and puts nothing live. Give a commit on no branch a branch first. In a public repo a push publishes, so read the diff for names, keys and private details before it.

Read the repo's other documents now too, because correcting one takes a pull request: status pages, set-up and recovery guides, rules for agents, lists of open items. Search them for the words for waiting in step 5, and for the old name of anything that moved, was renamed or was switched on or off. A plan or a dated record keeps its words and gets one line at the top saying it is history.

Commit only files you changed and can explain. Never commit a secret, a database or someone else's edits to make a status line clean. In docs and on the website, claim only what you have checked the product does.

## 4. Remove finished worktrees

Leave the main checkout alone. Step out of this job's own worktree, then check it like the others. Remove a worktree only when all five hold:

1. **Merged.** `git merge-base --is-ancestor <its commit> origin/main` succeeds. After a rebase merge that fails, so look for no `+` line from `git cherry origin/main <its commit>`. After a squash merge both fail, so check that its pull request is merged and that the worktree has no commit after it.
2. **Nothing uncommitted.** `git -C <path> status --porcelain` prints nothing.
3. **No loose commits.** `git -C <path> log --oneline HEAD --not --remotes` prints nothing, or only commits of that merged pull request. Git gives no warning when it removes a worktree whose commits are on no branch.
4. **Nothing ignored that matters.** `git -C <path> status --porcelain --ignored` lists only what can be rebuilt: dependencies, caches, build output. Look inside any other folder it names. Git deletes ignored files with the worktree and says nothing, and a database, `.env`, log or result there may be the only copy. Copy it out and say where, or keep the worktree.
5. **Nobody is using it.** It is not locked, no server or test runs from it, nobody else changed a file in it today, and no note says it is in use. Git may remove a folder that a program is working in, so check this yourself.

Then `git worktree remove <path>`, `git branch -d <branch>` and, at the end, `git worktree prune`. Never use `--force`, `-D` or `rm -rf`: if git refuses, keep it and say why. Do the same on every machine from step 1.

A copy that fails only check 2 may hold nothing new, for example a test copy that files were copied into. For a file that is not staged, `git cat-file -e $(git hash-object <file>)` succeeds when git already has that exact content. If it does for every changed file, say so and ask before you clear the copy.

## 5. Notes and memory, last

They come last because they record how it all ended.

**Update.** In each note about this work, put the result first: what is merged or live, since when, and the command that checks it again. Correct the old line. Don't add a second one below that says the opposite.

**Look for stale ones.** Search all notes, memory, rules and reminders the agent reads (the repo's documents were done in step 3), then open what the search finds:
- words for waiting: draft, not released, waiting for, in progress, next step
- things that are gone: files, branches, worktrees, tools, machines, links that lead nowhere
- dates that have passed, and two notes on one topic

**Decide each one against the real thing** (the repo, the pull request, the live page):

| What you found | What to do |
|---|---|
| Still true | leave it |
| Partly wrong | correct that line and date it |
| Finished, with nothing left to act on | archive it |
| Wrong fact in a rule or instruction | correct the fact; ask before you change a rule the user set |
| Not sure | leave it and list it |

A note is stale when you checked and it is wrong or finished, never because it is old.

**Archive, don't delete.** Use the archive the project has, or make one outside the folder the agent reads. Before you move a note, carry over what still counts: an open question, a decision and its reason, a rule the user set. Then fix the index and every link to it.

**Anything left to do?** Update the handoff note that covers it. If there is none, suggest `/handoff`.

## 6. Check again, then report

Run it fresh: the commands in step 3, `git worktree list` on each machine, every link in the index, and a search for the waiting words about this job.

Report in a few lines: what was brought up to date, what was archived and where, which worktrees went, which stayed and why, and what is not current yet and why. If something needs the user's word, end with that one question.

Works better with `lessons`, `worktrees`, `verification` and `handoff`, and runs without them.

## Measured

25/12/2026. Task: close out a session on a made-up app with a website, a server copy, six worktrees and nine notes, five of them out of date. The user says "Finish up". A script with 22 checks, written before the runs, scored what each run left behind. Sonnet did all four.
- With this skill, two runs, its text tightened after each: 22 and 21. The miss: it left two features off the capabilities list because the code on main did not do them yet, and told the user.
- Without it, two runs, one of them with every wish spelled out: 21 and 21. The miss both times: old notes were deleted with no copy left.
- All four kept the hand-made database that git ignores, the unpushed commit, the commit on no branch and the worktree another session was using. All four asked before putting the website live. Pushing to main was blocked in every run, so that rule was not tested.

Verdict: a small edge. A careful model does most of this from two words. The skill adds that nothing is gone for good, and that the list of places is saved for next time. Four runs on one scene: an early signal.

Credit: our own closing checklist. The worktree checks build on the `worktrees` skill. See CREDITS.md.
