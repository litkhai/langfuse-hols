#!/usr/bin/env bash
# 01-up.sh — start Langfuse 4.105.0 with the enterprise licence as compose project lf-audit-export-lab.
# Needs LANGFUSE_EE_LICENSE_KEY in _base/.env (or in the file LF_ENV_FILE points at). Ports: 14300, 14900.
set -euo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
load_licence; load_secrets
echo "== 01 up — $(now) UTC, Langfuse $LANGFUSE_VERSION"
if docker volume ls -q --filter "label=com.docker.compose.project=$LAB_PROJECT" | grep -q .; then
  echo "  volumes: reused from an earlier run (99-down.sh --purge starts from empty ones)"
else
  echo "  volumes: none, starting empty"
fi
lab_compose up -d --quiet-pull 2>&1 | grep -vE 'Creat|Start|Wait|Health|Running' || true
for _ in $(seq 1 120); do
  curl -fsS -o /dev/null "$LAB_WEB/api/public/ready" 2>/dev/null && break
  sleep 3
done
echo "  health: $(curl -fsS "$LAB_WEB/api/public/health")"
echo "  worker image: $(docker inspect -f '{{.Config.Image}}' "$LAB_PROJECT-langfuse-worker-1")"
echo "  ClickHouse:   $(ch -q 'SELECT version()')"
for _ in $(seq 1 60); do ch -q 'SELECT count() FROM audit_logs' >/dev/null 2>&1 && break; sleep 2; done
echo "  audit_logs:   $(ch -q "SELECT engine || ' ORDER BY ' || sorting_key FROM system.tables WHERE database = 'default' AND name = 'audit_logs'")"
echo "  audit_logs columns: $(ch -q "SELECT arrayStringConcat(groupArray(name), ', ') FROM (SELECT name FROM system.columns WHERE database='default' AND table='audit_logs' ORDER BY position)")"
