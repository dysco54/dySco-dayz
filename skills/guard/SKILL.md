---
name: guard
description: "Stops destructive shell commands before they run. Asks first on recursive deletes, force-pushes, hard resets, SQL drops and cloud deletes; blocks wiping a root, home or system folder, force-pushing to main, or formatting a disk. Use to install or explain the guard, or when a command was blocked or asked about."
---

# Guard

A hook that checks every Bash and PowerShell command before it runs. It is on whenever the dySco-dayz plugin is enabled. This file explains it and how to install it on its own.

Credit: the idea and the pattern list come from gstack's `/careful` (MIT, Garry Tan). The code here is written fresh.

## What it does

| Decision | When |
|---|---|
| Block | Recursive delete of `/`, `~`, `$HOME`, a system folder or a drive root; force-push to `main` or `master`; `dd` onto a disk; `mkfs`, `Format-Volume`, `Clear-Disk` |
| Ask first | Any other recursive delete; force-push or `--force-with-lease`; remote branch delete; `reset --hard`; `clean -f`; `checkout --`; `restore`; `stash drop`; history rewrites; `branch -D`; SQL `DROP`, `TRUNCATE`, or `DELETE` with no `WHERE`; `FLUSHALL`; `terraform destroy`; cloud deletes; `kubectl delete`; docker prune; `find -delete`; `rsync --delete`; piping a download into a shell; encoded PowerShell |
| Allow | Everything else |

It checks each part of a chained command (`&&`, `;`, `|`), looks inside `bash -c` (also `-lc`, `-ec`), `cmd /c` and `pwsh -Command`, sees through `sudo`, `env`, `xargs`, `nice`, `timeout` and the like (with their options, such as `sudo -u root`, and at full paths such as `/usr/bin/sudo`), and judges each SQL statement on its own.

A recursive delete is allowed without asking when every target is throwaway: `node_modules` (at any path), `dist`, `build`, `.next`, `.venv` and other build or cache folders, anything under `/tmp`, `$TMPDIR` or `$CLAUDE_JOB_DIR/tmp`, or a relative path after a `cd` into one of those, joined only by `&&`. After `;`, `||`, `|` or `&`, or a `popd`, the `cd` may have failed or no longer apply, so the guard asks before a relative delete. A path with `..` is never throwaway.

Text that is only written to a file (`cat > script.sh <<EOF`) is not checked; text fed to a shell (`bash <<EOF`) is.

## What it never does

No network calls, no files written, no logs. It reads the command, prints a decision, and exits. If Python is missing it allows the command but shows a "guard is OFF" message on every shell call until Python is back on PATH. If the input is unreadable, it allows the command rather than blocking your shell.

## Limits

It matches text. A command built at runtime, or a delete inside a script file you then run, gets past it. Someone who wants to get round it can. Use it with your agent's own permissions and sandbox, which do the real limiting. It works only where hooks run on your own computer, not in Codex cloud tasks. For a hard stop, add deny rules to your Claude Code settings as well, for example `"deny": ["Bash(git push --force *)"]`.

## In Codex

Codex hooks cannot ask, only block. Installed as the plugin, Codex runs `guard.py --codex`, which turns every "ask" into a block whose reason tells the agent to show you the command and let you run it yourself. Blocks stay blocks. Codex runs a plugin hook only after you trust it: run `codex`, type `/hooks`, and trust the dySco-dayz guard. Trust again after each plugin update.

## Install on its own

Copy this folder to `~/.claude/skills/guard/`, then add the hook to `~/.claude/settings.json`:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash|PowerShell",
        "hooks": [{ "type": "command", "command": "sh ~/.claude/skills/guard/guard.sh", "timeout": 10 }]
      }
    ]
  }
}
```

Needs Python 3 (standard library only) and `sh` (Git Bash on Windows).

## Measured

13/12/2026: 15,374 unique Bash commands replayed from one developer's real Claude Code sessions. Guard asked on 109 (0.7%) and blocked none. A sample of 40 of the 47 recursive-delete asks was reviewed by hand: all were real deletes whose folder could not be shown to be throwaway. How many dangerous commands it misses has not been measured beyond the decision tests in `tests/test_guard.py`, which all pass. An outside review on 15/12/2026 found six ordinary forms it let through (`bash -lc`, `sudo -u root`, `/usr/bin/sudo`, a failed `cd` before a delete, `pushd`/`popd`, and a `WHERE` in another SQL statement); all six are now tests.
