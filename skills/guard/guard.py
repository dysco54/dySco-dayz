#!/usr/bin/env python3
"""dySco-dayz guard: a Claude Code PreToolUse hook that stops destructive shell commands.

Reads the hook payload on stdin. Prints nothing to allow, or a JSON decision:
"ask" (you confirm first) or "deny" (catastrophic, blocked). Standard library only.
With --codex (Codex has no "ask"), an ask is sent as a deny that tells the agent to
get the user's OK and let them run the command themselves.
No network, no files written, no logging. Bad input never blocks.

Idea from gstack's /careful (MIT, Garry Tan); written fresh.
"""
import json
import re
import sys

SHELLS = {"bash", "sh", "zsh", "dash", "ksh"}
WRAPPERS = {"sudo", "doas", "env", "nohup", "time", "nice", "xargs", "command", "exec", "timeout",
            "stdbuf", "ionice", "chrt", "taskset", "setsid"}
# Wrapper options that take a value in the next token (so the value is not read as the command)
WRAPPER_VALUE_OPTS = {
    "sudo": {"-u", "-g", "-h", "-p", "-C", "-D", "-r", "-t", "-T", "-U", "-R"},
    "doas": {"-u", "-C"},
    "env": {"-u", "-C", "-S", "--unset", "--chdir", "--split-string"},
    "nice": {"-n", "--adjustment"},
    "time": {"-f", "-o", "--format", "--output"},
    "xargs": {"-I", "-n", "-P", "-L", "-s", "-d", "-E", "-a", "--max-args", "--max-procs",
              "--delimiter", "--arg-file", "--replace"},
    "exec": {"-a"},
    "timeout": {"-s", "-k", "--signal", "--kill-after"},
    "stdbuf": {"-i", "-o", "-e"},
    "ionice": {"-c", "-n", "-p"},
    "taskset": set(),
    "chrt": set(),
}
# Wrappers whose first plain argument is a value, not the command (timeout 30 rm ...)
WRAPPER_LEADING_VALUE = {"timeout": 1, "chrt": 1, "taskset": 1}
DIR_CHANGES = {"cd", "pushd", "popd", "chdir", "set-location", "sl", "push-location", "pop-location"}
SQL_CLIENTS = {"psql", "mysql", "mariadb", "sqlite3", "mongosh", "mongo", "redis-cli",
               "cockroach", "clickhouse-client", "sqlcmd", "duckdb"}
PS_DELETE = {"remove-item", "ri", "del", "erase", "rd", "rmdir"}
SCRATCH_NAMES = {"node_modules", "dist", "build", ".next", ".nuxt", ".venv", "venv",
                 "__pycache__", ".pytest_cache", ".mypy_cache", ".cache", "coverage",
                 ".turbo", ".parcel-cache", "out", ".svelte-kit"}
HOME_ROOTS = {"~", "$home", "${home}", "%userprofile%"}
SYSTEM_DIRS = {"/", "/etc", "/usr", "/bin", "/sbin", "/boot", "/lib", "/lib64", "/var",
               "/opt", "/home", "/root", "/system", "/library", "/applications", "~/.ssh",
               "c:", "c:\\windows", "c:/windows", "c:\\users", "c:/users"}
PROTECTED_BRANCHES = {"main", "master"}


def tokenize(text):
    """Split into segments on ; && || | & and newlines, outside quotes.
    Returns a list of (separator_before, raw_text, tokens). Backslashes are kept as-is."""
    segments, buf, tokens, tok = [], [], [], []
    quote, sep, in_tok, i = None, "", False, 0

    def end_token():
        nonlocal tok, in_tok
        if in_tok:
            tokens.append("".join(tok))
        tok, in_tok = [], False

    def end_segment(next_sep):
        nonlocal buf, tokens, sep
        end_token()
        raw = "".join(buf).strip()
        if raw:
            segments.append((sep, raw, tokens))
        buf, tokens, sep = [], [], next_sep

    while i < len(text):
        c = text[i]
        if quote:
            buf.append(c)
            if c == quote:
                quote = None
            else:
                tok.append(c)
            i += 1
            continue
        two = text[i:i + 2]
        if two in ("&&", "||"):
            end_segment(two)
            i += 2
            continue
        if c in ";|&\n":
            end_segment(c)
            i += 1
            continue
        buf.append(c)
        if c in "'\"":
            quote, in_tok = c, True
        elif c.isspace():
            end_token()
        else:
            tok.append(c)
            in_tok = True
        i += 1
    end_segment("")
    return segments


HEREDOC = re.compile(r"<<-?\s*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\1")


def strip_heredocs(text):
    """Drop heredoc bodies unless they are fed to a shell, where they run."""
    out, lines, i = [], text.split("\n"), 0
    while i < len(lines):
        line = lines[i]
        out.append(line)
        m = HEREDOC.search(line)
        i += 1
        if not m:
            continue
        before = re.split(r"&&|\|\||[;|&]", line[:m.start()])[-1].split()
        runs = bool(before) and before[0].split("/")[-1] in SHELLS
        while i < len(lines) and lines[i].strip() != m.group(2):
            if runs:
                out.append(lines[i])
            i += 1
        i += 1
    return "\n".join(out)


REDIRECT = re.compile(r"^\d*[<>]")
VAR_REF = re.compile(r"\$\{?([A-Za-z_][A-Za-z0-9_]*)\}?")


def expand(token, env):
    return VAR_REF.sub(lambda m: env.get(m.group(1), m.group(0)), token)


def command_name(token):
    """The bare command name: /usr/bin/sudo and sudo.exe are both sudo."""
    name = token.replace("\\", "/").split("/")[-1].lower()
    return name[:-4] if name.endswith(".exe") else name


def strip_wrappers(tokens):
    i = 0
    while i < len(tokens):
        t = tokens[i]
        name = command_name(t)
        if re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", t):
            i += 1
        elif name in WRAPPERS:
            value_opts = WRAPPER_VALUE_OPTS.get(name, set())
            i += 1
            while i < len(tokens) and tokens[i].startswith("-") and tokens[i] != "--":
                opt = tokens[i]
                i += 1
                if opt in value_opts and i < len(tokens):
                    i += 1  # skip the option's value
            if i < len(tokens) and tokens[i] == "--":
                i += 1
            if name == "env":
                while i < len(tokens) and re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", tokens[i]):
                    i += 1
            i += min(WRAPPER_LEADING_VALUE.get(name, 0), max(len(tokens) - i - 1, 0))
        else:
            break
    return tokens[i:]


def shell_payload(args):
    """The command string a shell runs with -c, also in combined forms like -lc or -ec."""
    i = 0
    while i < len(args):
        a = args[i]
        if a in ("-o", "+o", "-O", "+O", "--rcfile", "--init-file"):
            i += 2
            continue
        if a.startswith("-") and not a.startswith("--") and "c" in a[1:]:
            rest = [x for x in args[i + 1:] if not x.startswith("-")]
            return rest[0] if rest else ""
        if not a.startswith(("-", "+")):
            return None  # a script file, not -c
        i += 1
    return None


def clean_path(path):
    p = path.strip().lower()
    while len(p) > 1 and p[-1] in "\\/":
        p = p[:-1]
    if p.endswith("/*") or p.endswith("\\*"):
        p = p[:-2] or "/"
    return p


def is_catastrophic_target(path):
    p = clean_path(path)
    return p in HOME_ROOTS or p in SYSTEM_DIRS or p in ("c:\\", "c:/")


TEMP_ROOT = re.compile(r"^(/tmp|/var/tmp|\$\{?(tmpdir|temp|tmp)\}?|\$\{?claude_job_dir\}?/tmp"
                       r"|.*/\.claude/jobs/[^/]+/tmp)(/|$)", re.I)


def is_temp(path):
    p = path.replace("\\", "/").strip('"\'')
    return ".." not in p.split("/") and bool(TEMP_ROOT.match(p))


def is_absolute(p):
    return p.startswith(("/", "~", "$")) or bool(re.match(r"^[A-Za-z]:", p))


def is_scratch(path, in_temp=False):
    p = path.replace("\\", "/")
    if ".." in p.split("/"):
        return False
    if is_temp(p) and not TEMP_ROOT.fullmatch(p.rstrip("/")):
        return True
    parts = [x for x in p.split("/") if x not in ("", ".")]
    if is_absolute(p):
        return any(x in SCRATCH_NAMES for x in parts[1:])
    if in_temp:
        return True
    parts = [x for x in p.split("/") if x not in ("", ".")]
    return any(x in SCRATCH_NAMES for x in parts)


def judge_delete(targets, what, in_temp=False):
    if any(is_catastrophic_target(t) for t in targets):
        return ("deny", what + " of a root, home or system folder")
    if targets and all(is_scratch(t, in_temp) for t in targets):
        return None
    return ("ask", what + ": " + " ".join(targets))


def check_rm(args, in_temp=False):
    recursive = any(a == "--recursive" or (a.startswith("-") and not a.startswith("--")
                                           and re.search("[rR]", a)) for a in args)
    if not recursive:
        return None
    return judge_delete([a for a in args if not a.startswith("-") and not REDIRECT.match(a)],
                        "recursive delete", in_temp)


def check_ps_delete(args, in_temp=False):
    low = [a.lower() for a in args]
    recurse = any(a == "/s" or (a.startswith("-r") and "-recurse".startswith(a)) for a in low)
    force = any(a.startswith("-fo") and "-force".startswith(a) for a in low)
    if not (recurse or force):
        return None
    targets = [a for a in args if not a.startswith("-") and not re.match(r"^/[A-Za-z]$", a)
               and not REDIRECT.match(a)]
    return judge_delete(targets, "recursive or forced delete", in_temp)


def short_flags(args):
    return "".join(a[1:] for a in args if a.startswith("-") and not a.startswith("--"))


def check_git(args):
    while args and args[0].startswith("-"):
        args = args[2:] if args[0] in ("-C", "-c") else args[1:]
    if not args:
        return None
    sub, rest = args[0], args[1:]
    if sub == "push":
        lease = any(a.startswith("--force-with-lease") for a in rest)
        positional = [a for a in rest if not a.startswith("-")]
        force = "--force" in rest or "f" in short_flags(rest) or any(a.startswith("+") for a in positional)
        refs = [a.lstrip("+").split(":")[-1] for a in positional]
        if force and not lease and any(r in PROTECTED_BRANCHES for r in refs):
            return ("deny", "force-push to main/master")
        if force or lease:
            return ("ask", "force-push rewrites remote history")
        if "--delete" in rest or "d" in short_flags(rest) or any(a.startswith(":") for a in positional):
            return ("ask", "deletes a remote branch")
        return None
    if sub == "reset" and "--hard" in rest:
        return ("ask", "git reset --hard discards uncommitted work")
    if sub == "clean" and ("f" in short_flags(rest) or "--force" in rest):
        return ("ask", "git clean deletes untracked files")
    if sub == "checkout" and ("--" in rest or "-f" in rest or "--force" in rest):
        return ("ask", "git checkout overwrites local changes")
    if sub == "restore":
        return ("ask", "git restore overwrites local changes")
    if sub == "stash" and rest[:1] in (["drop"], ["clear"]):
        return ("ask", "drops stashed work")
    if sub in ("filter-branch", "filter-repo"):
        return ("ask", "rewrites git history")
    if sub == "reflog" and rest[:1] == ["expire"]:
        return ("ask", "expires the reflog")
    if sub == "branch" and "-D" in rest:
        return ("ask", "force-deletes a branch")
    if sub == "worktree" and rest[:1] == ["remove"] and ("--force" in rest or "-f" in rest):
        return ("ask", "force-removes a worktree")
    return None


def check_sql(raw):
    s = raw.lower()
    if re.search(r"\bdrop\s+(table|database|schema)\b", s):
        return ("ask", "SQL DROP")
    if re.search(r"\btruncate\b", s):
        return ("ask", "SQL TRUNCATE")
    # Judge each statement alone, so a WHERE in another statement does not cover this DELETE
    for statement in s.split(";"):
        if re.search(r"\bdelete\s+from\b", statement) and not re.search(r"\bwhere\b", statement):
            return ("ask", "SQL DELETE with no WHERE")
    if re.search(r"\bflush(all|db)\b", s):
        return ("ask", "wipes a Redis database")
    return None


def payload_after(raw, flags):
    """The text after a -Command style flag, with its original quoting kept."""
    m = re.search(r"(?:^|\s)(?:" + flags + r")\s+(.*)$", raw, re.I | re.S)
    if not m:
        return ""
    text = m.group(1).strip()
    if len(text) >= 2 and text[0] == text[-1] and text[0] in "'\"":
        text = text[1:-1]
    return text


def check_segment(tokens, raw, depth, in_temp=False):
    tokens = strip_wrappers(tokens)
    if not tokens:
        return None
    cmd = command_name(tokens[0])
    args = tokens[1:]
    low = [a.lower() for a in args]

    if depth < 3:
        if cmd in SHELLS:
            payload = shell_payload(args)
            if payload:
                return check_command(payload, depth + 1)
        if cmd == "cmd" and low[:1] in (["/c"], ["/k"]):
            return check_command(payload_after(raw, r"/c|/k"), depth + 1)
        if cmd in ("pwsh", "powershell"):
            if any(a.startswith("-e") and "-encodedcommand".startswith(a) for a in low):
                return ("ask", "encoded PowerShell command can't be inspected")
            if "-command" in low or "-c" in low:
                return check_command(payload_after(raw, r"-command|-c"), depth + 1)
            return None

    if cmd == "rm":
        return check_rm(args, in_temp) if not any(a.lower().startswith("-rec") or a.lower().startswith("-fo")
                                                   for a in args) else check_ps_delete(args, in_temp)
    if cmd in PS_DELETE:
        return check_ps_delete(args, in_temp)
    if cmd == "git":
        return check_git(args)
    if cmd in SQL_CLIENTS:
        return check_sql(raw)
    if cmd == "dd" and any(a.startswith("of=/dev/") for a in args):
        return ("deny", "dd onto a raw disk")
    if cmd.startswith("mkfs") or cmd in ("format-volume", "clear-disk", "wipefs"):
        return ("deny", "formats or wipes a disk")
    if cmd == "find" and ("-delete" in args or ("-exec" in args and "rm" in args)):
        return ("ask", "find deletes files")
    if cmd == "rsync" and any(a.startswith("--delete") for a in args):
        return ("ask", "rsync --delete removes files at the destination")
    if cmd in ("shred", "unlink", "dropdb"):
        return ("ask", cmd + " deletes data")
    if cmd in ("terraform", "pulumi", "tofu") and "destroy" in low:
        return ("ask", "destroys cloud infrastructure")
    if cmd in ("aws", "gcloud", "az") and not ({"--dryrun", "--dry-run"} & set(low)):
        if any(re.match(r"^(rb|rm|delete|delete-\S+|terminate-instances|remove)$", a) for a in low):
            return ("ask", "deletes cloud resources")
    if cmd == "kubectl" and "delete" in low:
        return ("ask", "kubectl delete")
    if cmd == "docker" and ("prune" in low or ({"rm", "rmi"} & set(low) and "-f" in low)):
        return ("ask", "removes docker containers, images or volumes")
    if cmd in ("prisma", "npx") and "migrate" in low and "reset" in low:
        return ("ask", "resets the database")
    if cmd in ("iex", "invoke-expression"):
        return ("ask", "runs a string as code; can't be inspected")
    return None


def check_command(text, depth=0):
    worst, in_temp, env = None, False, {}
    for sep, raw, tokens in tokenize(strip_heredocs(text)):
        if tokens and all(re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", t) for t in tokens):
            for t in tokens:
                name, _, value = t.partition("=")
                env[name] = expand(value, env)
            continue
        tokens = [expand(t, env) for t in tokens]
        # A temp folder counts only while every step since the cd is joined by &&. After ; || | or &
        # the cd may have failed or run elsewhere, so a relative delete could hit the start folder.
        if sep != "&&":
            in_temp = False
        head = strip_wrappers(tokens)
        if head and command_name(head[0]) in DIR_CHANGES:
            name = command_name(head[0])
            moves_in = name in ("cd", "pushd", "chdir", "set-location", "sl", "push-location")
            in_temp = moves_in and len(head) > 1 and is_temp(head[1])
            continue
        found = check_segment(tokens, raw, depth, in_temp)
        if sep == "|":
            head = strip_wrappers(tokens)
            name = head[0].lower() if head else ""
            if (name in SHELLS and len(head) == 1) or name in ("iex", "invoke-expression"):
                found = found or ("ask", "pipes downloaded or generated text into a shell")
        if found and (worst is None or found[0] == "deny"):
            worst = found
            if found[0] == "deny":
                break
    return worst


def main():
    try:
        payload = json.loads(sys.stdin.read())
        if payload.get("tool_name") not in ("Bash", "PowerShell"):
            return 0
        command = payload.get("tool_input", {}).get("command", "")
        result = check_command(command) if isinstance(command, str) else None
    except Exception:
        return 0
    if result:
        decision, reason = result
        if decision == "ask" and "--codex" in sys.argv[1:]:
            decision = "deny"
            reason += (". Codex cannot pause to ask, so this is held: show the user the command"
                       " and why, and let them run it themselves if they agree")
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": decision,
            "permissionDecisionReason": "dySco-dayz guard: " + reason,
        }}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
