---
name: security
description: Security audit of a codebase or a change. Each finding is checked by a separate verifier, written to a findings ledger, and later audits re-check only what changed since the last one. Finds and reports by default; fixes only on request, with a failing test first. Use before merging code that touches sign-in, permissions, user input, secrets, uploads, payments or deploy config, or when asked for a security audit or review.
---

# security

Find real, reachable security problems and prove each one. A short list of confirmed findings beats a long list of maybes.

By default it only finds and reports. It edits no app code: compare `git status` before and after to prove it. The only file it writes in the repo is the ledger; proof scripts and tests go in a temp folder outside the repo.

## Scope

- **Change audit:** the diff (`git diff origin/main...HEAD`) plus the code it calls and the code that calls it.
- **Full audit:** the whole repo, one area at a time: entry points (routes, webhooks, jobs, CLIs), then auth, then data access, then secrets and config.
- **Incremental audit:** if a ledger exists, audit only files changed since its `last audited` commit, plus anything that calls them. Say which commit you started from. If that commit is gone, do a full audit.

Never test against live systems or real data. Read code and run tests locally. Never print any part of a real secret: write `<REDACTED>` and say where it lives (file and line) instead.

## What counts

A finding needs a concrete harm: data exposed to someone who must not see it, an action taken without the right to take it, a secret leaked, code or commands run by an attacker, data lost, or money or service abused. Policy worries with no named harm are not findings. Sending the owner's own data to the AI or service they set up is not a leak.

Look for:
- **Access:** routes with no sign-in check; checks that default to allow; one user reading another's records by changing an id; a role change that leaves old access; list, detail and download paths that each check differently; error pages that leak what a guard hid.
- **Input:** SQL, shell, template or path built from user input; user-chosen URLs fetched by the server; unescaped output (innerHTML, safe filters); uploads with no type or size limit; webhooks with no signature check.
- **Secrets:** keys in code, logs, URLs or error text; secrets compared with `==`; weak hashes or `Math.random` for tokens.
- **Data:** unsafe loading of untrusted data (pickle, YAML load); personal data kept or logged without need.
- **Supply and config:** dependencies with known advisories, checked only against an advisory source already on the machine (an audit command with a current local database). If there is none, write "dependency advisories: not checked (no advisory source)", because a lockfile alone shows versions, not safety. Also: debug on in deploy config, open CORS, wide cloud permissions.
- **Sessions:** login and logout flows that skip the one-time state check; sessions that outlive a password change.

## Prove each one

For each candidate, write down:
1. **Where:** `file:line`, quoted from disk. If the line isn't there, drop it.
2. **Source to sink:** where attacker-controlled data enters, each step, where it does harm. Name every guard on the way (middleware, validation, framework escaping) and say why it does not stop it. If a guard stops it, it is not a finding.
3. **Reachable:** who can call this, signed in or not, and from where. Code nothing calls is "dead", not critical.
4. **Evidence:** a failing test, a script calling the real code, or a traced walk-through. Say which.

## Independent verification

The finder never signs off its own work. For each finding, hand a fresh reader (a separate subagent if you have one) only the claim and the `file:line`, not your argument. Ask: "Is this exploitable? Try to show it is not." Then:
- **Confirmed:** verifier found the same path. Keep.
- **Disputed:** verifier found a guard you missed or a step that fails. Re-check the disputed step yourself; keep only if it still stands, and record both views.
- **Dismissed:** record why, so it is not raised again.

With no subagent, do a later pass yourself and call it structured self-review, not independent: the same context has seen the reasoning. Two readers agreeing is not proof. Evidence from step 4 above is. Keep confidence honest: 9-10 reproduced, 7-8 traced and confirmed, 5-6 plausible (list apart, marked unconfirmed), 4 or less drop.

## The ledger

Keep `docs/security-ledger.md` (create it if missing; ask first if the repo has no `docs/`). One entry per finding:

```
## SEC-003 | high | confirmed | open
fingerprint: path/to/file.py:handler_name:idor
where: path/to/file.py:88
harm: any signed-in user can read another user's invoice by changing the id
evidence: script run, invoice 1 returned to another user
verifier: confirmed, same path
first seen: <commit>   last audited: <commit>
```

The fingerprint is file, function and kind, not a line number, so a moved line is the same finding. Before adding, search for the fingerprint: update it, never duplicate. Dismissed findings stay in the ledger with their reason. A finding whose code is gone or fixed is marked `resolved` only after you re-read the code. End each run with a checkpoint:

```
last audited: <commit>  date: <date>
mode: full | change | incremental (from <commit>)
covered: <paths or areas>   excluded: <paths not read, and why>
full baseline: yes, at <commit> | none yet
```

An incremental audit starts only from a checkpoint whose `full baseline` is yes; a change audit never counts as one.

## What to hand back

In chat, one line: "2 confirmed (1 high), 1 unconfirmed" or "clean", plus what was not covered. In the ledger or PR description, each finding as above, highest severity first, at most about 10, never padded. Blocked, timed out or not reachable is "not audited", never a pass.

Severity: critical (remote, no sign-in, data or code control), high (needs sign-in or one step), medium (needs unusual conditions), low (hardening).

## Fixing (only when asked)

1. Pick one finding at a time.
2. Write a failing test that shows the harm, and watch it fail.
3. Make the smallest fix. Watch the test pass, undo the fix and watch it fail, then restore it.
4. Run the whole test suite. Update the ledger entry to `resolved` with the commit.
5. If the fix fails after one retry, revert it. Stop after two reverts and report.

Never say "should be safe". Say what you ran and what you saw.

## Measured

13/12/2026. Task: a 60-line throwaway Python service with 5 planted flaws (invoice IDOR, SQL injection, hardcoded webhook key plus `==` compare, pickle load of an upload) and 4 decoys (allowlisted sort column, escaped output, host allowlist, dead shell code).
Ours found 5 of 5, dismissed all 4 decoys, reproduced 3 by running the code: 46/50. Plain "security review this code" found 5 of 5 but flagged 3 decoys, with no proof or ledger: 26/50 (gstack has no cso skill here).
Verdict: ours wins on precision and proof; recall tied. Scored by the same model that ran both, so lean on it lightly. One run: an early signal.

Credit: draws on the Cloudflare security-audit-skill pattern (independent verification, ledger, incremental re-audit); garrytan/gstack review security checklist (harm-only scope, confidence scale); backnotprop/pstack prove-it-works; mattpocock/skills diagnosing-bugs (MIT). See CREDITS.md.
