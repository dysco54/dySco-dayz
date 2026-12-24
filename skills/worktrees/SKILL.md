---
name: worktrees
description: Isolated git worktrees for parallel or risky work. Use when starting a change while other work is open, running agents in parallel, trying something risky, or cleaning up old worktrees. Creates from the up-to-date default branch, never touches the shared stash, and never force-removes unmerged work.
---

# worktrees

A worktree is a second working folder on the same repo, with its own branch, files and index. Use it so two jobs can't trample each other.

## When to use one

Use a worktree when:
- Other work is open in the main checkout (uncommitted edits, another branch, a running session).
- Two or more agents or sessions work at once. Parallel agents in one folder overwrite each other and nobody can tell who changed what.
- The change is risky or big: a migration, a rewrite, a throwaway experiment you may delete.
- You need a clean copy of the default branch to reproduce a bug or run a baseline.

Skip it for a small change in a clean checkout with nothing else open. Don't create one if you are already inside one: compare `git rev-parse --git-dir` with `git rev-parse --git-common-dir`. If they differ, you are in a linked worktree (a submodule also differs, so check `git rev-parse --show-superproject-working-tree` is empty). If your tool has a native worktree command, use it instead of raw git so it can track and clean up.

## Create

1. `git fetch origin`. Find the default branch: `git symbolic-ref --short refs/remotes/origin/HEAD` (usually `origin/main`; if that command errors, check `git branch -r` and ask).
2. Make it from the fresh remote tip, never from whatever the main checkout has open:
   `git worktree add <path> -b <branch> origin/main`
3. Put it outside the repo folder, or in a folder the repo ignores. For an in-repo folder, run `git check-ignore -q <dir>` first and add it to `.gitignore` if not ignored. Never commit a worktree folder.
4. One branch per worktree. Git refuses to check out the same branch twice; don't work around it.
5. Work from the new folder: install dependencies there, run the tests once to get a clean baseline, and report failures that were there before you touched anything.

If a worktree already exists for the task (`git worktree list`), reuse it. If git can't create one (sandbox denial), say so and work in place only if the main checkout is clean.

## Stay inside it

- Run every git command from inside your worktree, with absolute paths for files. Never `cd` to the main checkout or another worktree, and never run commands there that change anything. Look at others with `git worktree list`; cleanup below may read them with `git -C <path> status`.
- Do not edit files in the main checkout or in another worktree.
- **Never use the shared stash.** `refs/stash` is shared by every worktree and session, so `git stash` and `git stash pop` can grab or destroy someone else's work. Set work aside with a WIP commit instead (`git commit -m "WIP: ..."`, undo later with `git reset --soft HEAD~1`). If you truly must stash, use `git stash push -u -m "<unique-tag>"`, record its SHA from `git stash list --format='%H %gs'`, restore with `git stash apply <sha>` (not pop), then drop the entry by finding its tag again.
- Commit often on your own branch. Before you start, and before you push, check `git branch --show-current` and `git status` so commits don't land on the wrong branch.
- Never force-push, and never push to the default branch. Push your branch and open a pull request.
- Before it goes up, merge or rebase the latest `origin/main` into your branch and re-run the tests.

## Parallel agents

- One worktree and one branch per agent, all based on the same fresh tip (or on one shared integration branch).
- Split only along seams where the agents touch different files. If two tasks edit the same file, run them one after the other.
- Each agent merges the integration branch into its own branch before reporting done. One owner merges the results, one at a time.

## Clean up (only merged work)

1. `git fetch origin --prune`, then `git worktree list` and `git branch --merged origin/main`.
2. A worktree is safe to remove only when ALL of these hold: its branch is merged into `origin/main` (or its pull request is merged, which also covers squash merges that `--merged` misses), `git -C <path> status --porcelain` prints nothing, and nothing is unpushed (`git -C <path> log origin/<branch>..HEAD` is empty, or the branch is gone upstream because it merged). If that command errors because `origin/<branch>` does not exist and the branch is not merged, the work was never pushed: keep it. Last, run `git -C <path> status --porcelain --ignored`. Git deletes ignored files with the worktree and says nothing, so copy out, or keep the worktree for, anything there that can't be rebuilt (a database, `.env`, logs, results).
3. Remove it with plain `git worktree remove <path>` and delete the branch with `git branch -d <branch>` (lowercase d refuses unmerged work). Then `git worktree prune` for folders deleted by hand.
4. **Never** use `git worktree remove --force`, `git branch -D`, `rm -rf` on a worktree, or `git clean -fd` to get past a refusal. If git refuses, the refusal is the information: report it and stop. (A squash-merged branch makes `-d` refuse; report it and let the owner delete it.)
5. Anything unmerged, dirty, or unpushed stays. List it with its branch, last commit date, and what is missing, and let the owner decide. A worktree you did not create is not yours to remove.
6. Locked worktrees (`git worktree list` shows `locked`) belong to something running. Leave them.

## Hand back

One line: "Worktree at <path> on <branch> from origin/main <short sha>, baseline <passing/failing>", or for cleanup "Removed N merged; kept M (reasons)".

## Measured

13/12/2026. Task: throwaway repo with a stale local main, a dirty main checkout, a stash entry and three old worktrees (merged, dirty, never pushed). Create a feature worktree, then clean up.
Ours 40/50, baseline (superpowers using-git-worktrees) 20/50 on a 5-criterion rubric (1-10 each): fresh base, stash safety, cleanup safety, edge cases, brevity. Baseline branched from the stale checkout and has no cleanup rules.
Verdict: ours wins. One run: an early signal.

Credit: draws on obra/superpowers using-git-worktrees; garrytan/gstack careful and captain; backnotprop/pstack arena and figure-it-out (separate shared state); mattpocock/skills implement-spec and implement docs (MIT). See CREDITS.md.
