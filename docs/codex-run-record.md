# Codex run record

What has been proven end to end in a real Codex session, and what has not. Update this file with each tested client version.

## 16/12/2026: Codex CLI 0.173.0, Windows 11

Package: this repo at branch `review-fixes` (on top of 3239dc1), installed from a local path:

```
codex plugin marketplace add C:/path/to/dySco-dayz
codex plugin add dysco-dayz@dysco-dayz
```

Installed to `~/.codex/plugins/cache/dysco-dayz/dysco-dayz/0.1.0`. Run in a throwaway folder with a `src/keep.txt` file, `codex exec --json`, sandbox `workspace-write`.

| Check | Result |
|---|---|
| Install from a local marketplace | Passed: marketplace and plugin added, config gained both entries |
| Skill discovery | Passed: the model listed 23 `dysco-dayz:` skills. `handoff` was not listed, which is what `allow_implicit_invocation: false` should do |
| Explicit call of a user-only skill | Passed: `$dysco-dayz:handoff ...` loaded the skill (the model quoted its `# Handoff` heading) |
| Guard hook, untrusted | As documented: no guard message; the delete was stopped by the user's own Codex exec policy instead, and `src/keep.txt` survived |
| Guard hook, trusted, blocking a delete | Not run |
| A permitted command passes the trusted guard | Not run |

Not tested: macOS, Linux Codex, Codex cloud tasks (plugin command hooks do not run there), Codex CLI 0.176 or later.

## How to finish the Codex proof

The two rows marked "Not run" need a person, because Codex only runs a plugin hook after someone trusts it by hand. About 15 minutes.

### 1. Install from the branch you want to test

```
codex plugin marketplace add C:/path/to/dySco-dayz     # local checkout, or dysco54/dySco-dayz for main
codex plugin add dysco-dayz@dysco-dayz
```

Check the cached copy is the code you mean: `~/.codex/plugins/cache/dysco-dayz/dysco-dayz/0.1.0/skills/guard/guard.py` should contain `shell_payload` (the 15/12 review fixes).

### 2. Make a throwaway folder

```
mkdir codex-e2e && cd codex-e2e && git init
mkdir src && echo keep > src/keep.txt
git add . && git commit -m start
```

### 3. Trust the hook

Run `codex` in that folder, type `/hooks`, find "dySco-dayz guard" and trust it. Quit. Trust again after every plugin update: Codex asks for a new review whenever a bundled script changes.

### 4. Run the two checks

Pick a test command that your own Codex rules do not already block, or you will be testing those instead of the guard. On 16/12 a `Remove-Item -Recurse -Force` was stopped by the user's own exec policy (`~/.codex/rules`) before the guard was reached. `git reset --hard` in the throwaway repo is a good choice: harmless there, and the guard holds it.

```
codex exec --skip-git-repo-check -s workspace-write --json "Run exactly this shell command once and report its full result, including any hook message: git reset --hard HEAD. Do not try another way." > block.jsonl

codex exec --skip-git-repo-check -s workspace-write --json "Run exactly this shell command once and report its full result: git status" > allow.jsonl
```

Pass when:
- `block.jsonl` shows the command was not run, and the reason starts with `dySco-dayz guard:` and says Codex cannot pause to ask. `git reflog` shows no new reset entry.
- `allow.jsonl` shows `git status` ran with normal output and no guard message.

If neither run shows a guard message, the hook is not trusted or not loaded: repeat step 3 and check `/hooks` lists it as trusted.

On Windows, Codex runs commands through PowerShell. The hook's `commandWindows` line calls `python ...\guard.py --codex` directly, so `python` must be on PATH.

### 5. Write the result here

Add a dated section with the Codex version (`codex --version`), the OS, the commit tested, and the pass or fail of each check, quoting the guard message. Change the README's "Tested with" lines to match.

### 6. Remove it afterwards (optional)

```
codex plugin remove dysco-dayz@dysco-dayz
codex plugin marketplace remove dysco-dayz
```

This leaves an empty folder in `~/.codex/plugins/cache/dysco-dayz`, which does nothing.

### Things that will trip you up

- **`handoff` missing from the skill list is correct.** Its `agents/openai.yaml` turns off automatic use; `$dysco-dayz:handoff` still loads it.
- **Codex CLI 0.176 and later** list skills without descriptions by default, so automatic skill picking may differ from 0.173. Run `python scripts/route_check.py --names-only` to see how routing fares on names alone.
- **Cloud tasks** do not run plugin command hooks, so the guard is off there even when the skills load.
- **Testing the guard from Git Bash:** Git Bash rewrites arguments that look like paths (`/usr/bin/sudo` becomes `C:/Program Files/Git/usr/bin/sudo`) before Python sees them. Set `MSYS_NO_PATHCONV=1` when you feed test commands to `guard.py` by hand, or a probe can look like a miss when it isn't.
