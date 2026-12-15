#!/bin/sh
# Runs guard.py with the first Python that works. If none does, allows the command
# (a missing Python must never block your shell).
here=$(dirname "$0")
for py in python3 python py; do
  if "$py" -c "" >/dev/null 2>&1; then
    exec "$py" "$here/guard.py" "$@"
  fi
done
exit 0
