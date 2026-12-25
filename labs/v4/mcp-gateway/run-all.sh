#!/usr/bin/env bash
# The whole lab from empty volumes: purge, steps 01–08, then results/steps.md and results/run.txt. About 10 minutes.
#
#   PYTHON=<python with httpx and pillow> PLAYWRIGHT=<playwright>/index.mjs labs/v4/mcp-gateway/run-all.sh
#
# SCREENS=0 leaves out the browser. Deletes this lab's volumes and its earlier results.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
export PYTHON="${PYTHON:-python3}"
./99-down.sh --purge >/dev/null 2>&1
rm -rf results && mkdir -p results

steps() {
  set -e
  echo "run-all.sh, $(date -u '+%Y-%m-%d %H:%M:%S') UTC"
  ./01-up.sh
  for s in 02-setup 03-servers 04-policies; do "$PYTHON" -u "$s.py"; done
  echo "▶ step 05 with every guardrail set to LOG (FAULT=1): its checks have to fail"
  if FAULT=1 "$PYTHON" -u 05-guardrails.py; then echo "✗ no check noticed the fault"; exit 1; fi
  for s in 05-guardrails 06-traces 07-gaps; do "$PYTHON" -u "$s.py"; done
  ./08-audit.sh
}
rc=0
( steps ) 2>&1 | tee results/run.txt || rc=$?

{
  echo "# Steps as they ran"
  echo
  echo "Written by \`run-all.sh\`. Times are UTC; the account is a Langfuse user (owner, alice, bob), a key (nightly-agent), an MCP server, or the lab itself."
  for f in .run/steps/*.md; do echo; cat "$f"; done
} > results/steps.md
echo "results/steps.md: $(grep -c '^| [0-9]' results/steps.md) rows · results/screens: $(ls results/screens 2>/dev/null | wc -l | tr -d ' ') images"
exit "$rc"
