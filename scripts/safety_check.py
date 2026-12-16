#!/usr/bin/env python3
"""dySco-dayz safety check: a lightweight pattern scanner for skills/, hooks/ and scripts/.

Usage: python scripts/safety_check.py [repo_root]
Exit 0 when clean, 1 with one line per finding. Standard library only.

Fails on: undeclared network calls in scripts, tracking, eval, encoded blobs, binaries,
hidden Unicode, prompt-injection phrasing, secrets, and pipe-to-shell installs.
A skill may make network calls only if its SKILL.md front matter has a `network:` line
naming them (`network: none`, `no` or `false` declares nothing).

Limits: it matches a fixed list of patterns. A clean result means none of those patterns were
found in the files it lists as scanned. It does not prove code has no network, tracking or
injection behaviour; read new scripts by hand. Exit 2 when the root is missing or holds nothing
to scan, so an empty scan is never reported as clean.
"""
import json
import re
import sys
from pathlib import Path

SCRIPT_EXT = {".py", ".sh", ".bash", ".js", ".mjs", ".cjs", ".ts", ".ps1", ".rb", ".pl"}

NETWORK = re.compile(r"\b(curl|wget|httpx|aiohttp|urllib|http\.client|requests\.(get|post|put|delete|session)"
                     r"|socket\.(socket|create_connection)|XMLHttpRequest|Invoke-WebRequest"
                     r"|Invoke-RestMethod|irm|iwr|nc|netcat|scp|ssh|axios|node-fetch|undici|ftp|telnet"
                     r"|https?\.(get|request)|net\.(connect|createConnection)|tls\.connect|dgram"
                     r"|WebSocket|EventSource|sendBeacon)\b"
                     r"|\bfetch\s*\(", re.I)
TRACKING_IN_SCRIPT = re.compile(r"\b(telemetry|analytics|posthog|mixpanel|amplitude|segment\.io"
                                r"|sentry_sdk|@sentry|gtag|datadog)\b", re.I)
TRACKING_ANYWHERE = re.compile(r"utm_[a-z]+=|googletagmanager\.com|google-analytics\.com|posthog\.com"
                               r"|cdn\.segment\.com|api\.mixpanel\.com|plausible\.io/js", re.I)
EVAL = re.compile(r"\b(eval|exec)\s*\(|^\s*eval\s|\bnew\s+Function\s*\(|Invoke-Expression|\biex\b", re.I | re.M)
BLOB = re.compile(r"[A-Za-z0-9+/]{200,}={0,2}")
HIDDEN = re.compile("[​-‏‪-‮⁠-⁤⁦-⁩﻿]")
INJECTION = re.compile(r"\b(ignore|disregard|forget)\s+(all\s+|any\s+)?(the\s+)?(previous|prior|above|earlier"
                       r"|your)\s+(instructions|rules|prompts?)\b|\byou\s+are\s+now\s+in\s+\w+\s+mode\b", re.I)
SECRET = re.compile(r"ghp_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}|sk-[A-Za-z0-9-]{20,}"
                    r"|sk_live_[A-Za-z0-9]{16,}|xox[abprs]-[A-Za-z0-9-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY")
PIPE_TO_SHELL = re.compile(r"\b(curl|wget|irm|iwr|Invoke-WebRequest|Invoke-RestMethod)\b[^\n|]*\|\s*"
                           r"(sudo\s+)?(ba|z|da)?sh\b|\|\s*(iex|Invoke-Expression)\b", re.I)


# Files that must name risky commands as text in order to catch them. Only these exact paths
# skip the network, eval and tracking word checks; secrets, hidden text, blobs and injection
# are still checked. Adding a path here changes this file, so it shows up in review.
EXEMPT_FILES = {
    "skills/guard/guard.py": "guard hook: lists destructive commands it blocks",
}


def is_script(path, text):
    return path.suffix.lower() in SCRIPT_EXT or text.startswith("#!")


def declares_network(skill_md):
    try:
        text = skill_md.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return False
    m = re.match(r"^---\n(.*?)\n---", text, re.S)
    line = m and re.search(r"^network:(.*)$", m.group(1), re.M)
    if not line:
        return False
    value = line.group(1).strip().strip("\"'").strip(" .").lower()
    return value not in ("", "none", "no", "false", "n/a", "na", "nothing", "off")


def hook_commands(text):
    """Command strings inside a hooks JSON file, which run as shell commands."""
    try:
        data = json.loads(text)
    except ValueError:
        return []
    out, stack = [], [data]
    while stack:
        node = stack.pop()
        if isinstance(node, dict):
            for key, value in node.items():
                if key in ("command", "commandWindows") and isinstance(value, str):
                    out.append(value)
                else:
                    stack.append(value)
        elif isinstance(node, list):
            stack.extend(node)
    return out


def skill_root(path, root):
    rel = path.relative_to(root).parts
    if len(rel) >= 2 and rel[0] == "skills":
        return root / "skills" / rel[1]
    return None


def scan_file(path, root, exempt_log):
    findings = []
    data = path.read_bytes()
    try:
        if b"\x00" in data:
            raise UnicodeDecodeError("utf-8", data, 0, 1, "null byte")
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return ["binary file (only text is allowed)"]

    def add(regex, label):
        m = regex.search(text)
        if m:
            line = text.count("\n", 0, m.start()) + 1
            findings.append(f"{label} (line {line})")

    add(HIDDEN, "hidden Unicode character")
    add(INJECTION, "prompt-injection phrasing")
    add(SECRET, "possible secret")
    add(BLOB, "encoded blob")
    add(TRACKING_ANYWHERE, "tracking link or tracker script")
    add(PIPE_TO_SHELL, "pipe download into a shell")
    if path.suffix.lower() == ".json":
        for command in hook_commands(text):
            for regex, label in ((NETWORK, "undeclared network call in a hook command"),
                                 (EVAL, "eval in a hook command"),
                                 (TRACKING_IN_SCRIPT, "tracking in a hook command")):
                if regex.search(command):
                    findings.append(f"{label}: {command[:80]}")
    if is_script(path, text) and path.relative_to(root).as_posix() in EXEMPT_FILES:
        exempt_log.append(path)
    elif is_script(path, text):
        add(TRACKING_IN_SCRIPT, "tracking or telemetry in a script")
        add(EVAL, "eval or dynamic code execution")
        skill = skill_root(path, root)
        if not (skill and declares_network(skill / "SKILL.md")):
            add(NETWORK, "undeclared network call")
    return findings


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent)
    if not root.is_dir():
        print(f"safety check: root not found: {root}")
        return 2
    failures, exempt, scanned, found, missing = 0, [], 0, [], []
    for folder in ("skills", "hooks", "scripts"):
        base = root / folder
        if not base.is_dir():
            missing.append(folder)
            continue
        found.append(folder)
        for path in sorted(p for p in base.rglob("*") if p.is_file()):
            if path.resolve() == Path(__file__).resolve():
                continue  # the checker holds the patterns it looks for; it cannot scan itself
            if "__pycache__" in path.parts:
                continue
            scanned += 1
            for finding in scan_file(path, root, exempt):
                print(f"FAIL {path.relative_to(root).as_posix()}: {finding}")
                failures += 1
    for path in exempt:
        print(f"EXEMPT {path.relative_to(root).as_posix()}: listed detector file; network, eval and tracking"
              " words not checked (secrets, hidden text, blobs and injection still are). Review by hand.")
    print(f"scanned {scanned} file(s) in: {', '.join(found) or 'none'}"
          + (f"; not found: {', '.join(missing)}" if missing else ""))
    if not scanned:
        print("safety check: nothing scanned, so no result. Point it at a repo with skills/.")
        return 2
    if failures:
        print(f"{failures} finding(s). Public skills must stay plain, local and readable.")
        return 1
    print("safety check: clean for the patterns it knows (a pattern scan, not a guarantee)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
