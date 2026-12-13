#!/usr/bin/env bash
# 01-up.sh — bring up the shared v4 stack and install this lab's extra packages.
# Keys this lab reads from _base/.env: ANTHROPIC_API_KEY (all arms, judge), EXA_API_KEY (A1, A2),
# BRAVE_SEARCH_API_KEY (B1, B2 — optional, not used in the measured run). Values are never printed.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$here/../../.." && pwd)"
"$root/_base/bin/up.sh" v4
"$root/_base/bin/check.sh" v4
py="${PYTHON:-$root/.venv-v4/bin/python}"
"$py" -m pip install -q -r "$root/_base/v4/requirements.txt" -r "$here/requirements.txt"
for k in ANTHROPIC_API_KEY EXA_API_KEY BRAVE_SEARCH_API_KEY; do
  if grep -qE "^$k=.+" "$root/_base/.env"; then echo "  $k: set"; else echo "  $k: not set"; fi
done
