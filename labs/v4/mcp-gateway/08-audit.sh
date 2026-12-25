#!/usr/bin/env bash
# Step 08 — the audit log: which gateway changes it records, with and without an Enterprise licence.
#
#   labs/v4/mcp-gateway/08-audit.sh      # needs LANGFUSE_EE_LICENSE_KEY in the secrets file
#
# A self-hosted Langfuse writes audit records only with the `audit-logs` entitlement
# (web/src/features/audit-logs/isAuditLogEnabled.ts). This step makes the same changes in OSS mode and
# after a restart of web and worker with the shared EE overlay. It leaves them in OSS mode.
set -euo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
load_env "$LF_ENV_FILE"
: "${LANGFUSE_EE_LICENSE_KEY:?set LANGFUSE_EE_LICENSE_KEY in $LF_ENV_FILE}"
load_lab_secrets
PY="${PYTHON:-python3}"

"$PY" "$LAB_DIR/08-audit.py" oss
echo "▶ restarting web and worker with the EE overlay"
EE=1 lab_compose up -d langfuse-web langfuse-worker >/dev/null 2>&1
sleep 5; wait_web
rc=0
"$PY" "$LAB_DIR/08-audit.py" ee || rc=$?
echo "▶ back to OSS mode"
lab_compose up -d langfuse-web langfuse-worker >/dev/null 2>&1
sleep 5; wait_web
exit "$rc"
