#!/usr/bin/env bash
# Step 23 (#134): groups for budgets and guardrails, with and without the Enterprise licence.
#
#   PLAYWRIGHT=<playwright's index.mjs> labs/v4/ai-gateway/23-groups.sh     # after 01 (EE=1), 02 and 22
#
# 1. 23-groups.py with the licence (EE=1): groups, group budgets, a group guardrail, the restore.
# 2. web and worker recreated without LANGFUSE_EE_LICENSE_KEY; 23-groups.py with NOLICENCE=1.
# 3. web and worker recreated with the licence again, so the stack is as step 1 left it.
set -euo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
load_gateway_secrets
PY="${PY:-$LAB_DIR/../../../.venv-v4/bin/python}"
[[ -x "$PY" ]] || PY="$(cd "$LAB_DIR/../../.." && pwd)/../langfuse-hols/.venv-v4/bin/python"
cd "$LAB_DIR"

echo "▶ 23-groups.py with the licence"
EE=1 lab_compose up -d langfuse-web langfuse-worker >/dev/null 2>&1; wait_web
"$PY" 23-groups.py

echo "▶ web and worker without the licence"
EE=0 lab_compose up -d langfuse-web langfuse-worker 2>&1 | tail -2; wait_web
NOLICENCE=1 "$PY" 23-groups.py

echo "▶ web and worker with the licence again"
EE=1 lab_compose up -d langfuse-web langfuse-worker 2>&1 | tail -2; wait_web
echo "✅ 23 done — next: 24-guardrails-check.py"
