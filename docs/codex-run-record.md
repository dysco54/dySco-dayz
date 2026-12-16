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
| Guard hook, trusted, blocking a delete | NOT YET RUN: needs the hook trusted by hand in `/hooks` |
| A permitted command passes the trusted guard | NOT YET RUN |

Not tested: macOS, Linux Codex, Codex cloud tasks (plugin command hooks do not run there), Codex CLI 0.176 or later.
