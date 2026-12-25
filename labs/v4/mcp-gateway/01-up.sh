#!/usr/bin/env bash
# Start Langfuse with the AI Gateway and two local MCP servers as compose project lf-mcp-gateway-lab
# (web :15000, gateway :15080, ClickHouse HTTP :15123, upstream logs :15201 and :15202).
#
#   labs/v4/mcp-gateway/01-up.sh           # LF_ENV_FILE=<path> reads another clone's _base/.env
#
# First run: generates the gateway service key, the ES256 signing key and the owner's password into
# .run/ (mode 600).
set -euo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
[[ -f "$LF_ENV_FILE" ]] || { echo "✗ no secrets file at $LF_ENV_FILE (copy _base/.env.example, or set LF_ENV_FILE)" >&2; exit 1; }

mkdir -p "$RUN_DIR" && chmod 700 "$RUN_DIR"
if [[ ! -s "$RUN_DIR/service-key" ]]; then
  ( umask 077
    openssl rand -hex 32 > "$RUN_DIR/service-key"
    printf '%s-Lf!' "$(openssl rand -hex 12)" > "$RUN_DIR/owner-password"
    openssl ecparam -name prime256v1 -genkey -noout -out "$RUN_DIR/jwt-private-key.pem" )
  echo "▶ generated the gateway service key, the signing key and the owner's password in .run/"
fi
load_lab_secrets

echo "▶ Starting $LAB_PROJECT (Langfuse $LANGFUSE_VERSION)…"
lab_compose up -d --quiet-pull 2>&1 | tail -3
echo "▶ Waiting for web (first boot runs the migrations)…"
wait_web
for i in $(seq 1 40); do
  body="$(curl -fsS http://localhost:15080/ready 2>/dev/null || true)"
  [[ -n "$body" ]] && { echo "  gateway /ready → $body"; break; }
  [[ $i -eq 40 ]] && { echo "✗ gateway not ready; docker logs $LAB_PROJECT-ai-gateway-1" >&2; exit 1; }
  sleep 1
done
for c in langfuse-web langfuse-worker ai-gateway clickhouse catalog-mcp; do
  printf '  %-16s %s\n' "$c" "$(docker inspect -f '{{.Config.Image}}' "$LAB_PROJECT-$c-1")"
done
echo "  web reports $(curl -fsS http://localhost:15000/api/public/health)"
echo "✅ UI http://localhost:15000 (owner@example.com, password in .run/owner-password) · gateway http://localhost:15080"
