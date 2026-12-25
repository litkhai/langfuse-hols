# lib.sh — sourced by this lab's shell scripts. Not executed.
#
#   LAB_DIR       this directory
#   RUN_DIR       $LAB_DIR/.run (gitignored): gateway secrets, passwords, issued keys
#   LAB_PROJECT   lf-mcp-gateway-lab — the compose project; containers are lf-mcp-gateway-lab-<service>-1
#   lab_compose   docker compose for this lab: _base/docker-compose.yml plus this lab's overlay
#
# LF_ENV_FILE is the secrets file (default: _base/.env of this clone). It is only read.
LAB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$LAB_DIR/../../../_base/lib/env.sh" v4
RUN_DIR="$LAB_DIR/.run"
LAB_PROJECT=lf-mcp-gateway-lab
LF_ENV_FILE="${LF_ENV_FILE:-$BASE_DIR/.env}"
export LF_ENV_FILE
# Compose resolves relative paths from _base/ (the first -f file), so the overlay needs this directory by name.
export MCP_LAB_DIR="$LAB_DIR"
# Virtual MCP servers need 4.102.0, guardrails on tools/call and the policy matching of this lab 4.104.0.
# A shell value wins over both env files, so this pin applies to this project only.
export LANGFUSE_VERSION="${MCP_LAB_LANGFUSE_VERSION:-4.105.0}"
# The lab's own identities, so no personal address from the secrets file reaches the UI or a screenshot.
export LANGFUSE_INIT_ORG_ID=mcp-lab-org LANGFUSE_INIT_ORG_NAME="MCP gateway lab"
export LANGFUSE_INIT_PROJECT_ID=mcp-lab-project LANGFUSE_INIT_PROJECT_NAME="gateway-traces"
export LANGFUSE_INIT_USER_EMAIL=owner@example.com LANGFUSE_INIT_USER_NAME=Owner

lab_compose() {
  local envfiles=(--env-file "$TRACK_DIR/versions.env")
  [[ -f "$LF_ENV_FILE" ]] && envfiles+=(--env-file "$LF_ENV_FILE")
  local files=(-f "$BASE_DIR/docker-compose.yml" -f "$LAB_DIR/docker-compose.yml")
  # EE=1 adds the shared enterprise overlay (LANGFUSE_EE_LICENSE_KEY on web and worker): 07-audit.sh only.
  [[ "${EE:-0}" == "1" ]] && files+=(-f "$BASE_DIR/docker-compose.ee.yml")
  docker compose -p "$LAB_PROJECT" "${envfiles[@]}" "${files[@]}" "$@"
}

wait_web() {
  for i in $(seq 1 120); do
    curl -fsS -o /dev/null http://localhost:15000/api/public/health 2>/dev/null && return 0
    sleep 3
  done
  echo "✗ web not healthy; docker logs $LAB_PROJECT-langfuse-web-1" >&2
  return 1
}

load_lab_secrets() {
  GW_SERVICE_KEY="$(cat "$RUN_DIR/service-key")"
  GW_JWT_PRIVATE_KEY="$(cat "$RUN_DIR/jwt-private-key.pem")"
  LANGFUSE_INIT_USER_PASSWORD="$(cat "$RUN_DIR/owner-password")"
  export GW_SERVICE_KEY GW_JWT_PRIVATE_KEY LANGFUSE_INIT_USER_PASSWORD
}
