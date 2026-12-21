#!/bin/sh
# Runs guard.py with the first Python that works. If none does, the command is allowed
# (a missing Python must never block your shell), but the guard says it is off instead of
# passing in silence: nothing is being checked until Python is on PATH.
here=$(dirname "$0")
for py in python3 python py; do
  if "$py" -c "" >/dev/null 2>&1; then
    exec "$py" "$here/guard.py" "$@"
  fi
done
printf '%s\n' '{"systemMessage": "dySco-dayz guard is OFF: no working Python found (tried python3, python, py), so destructive commands are not being checked. Put Python 3 on PATH to turn it back on."}'
exit 0
