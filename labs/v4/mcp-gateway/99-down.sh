#!/usr/bin/env bash
# Stop this lab's containers (project lf-mcp-gateway-lab). --purge also deletes its volumes and .run/.
set -euo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
export GW_SERVICE_KEY=x GW_JWT_PRIVATE_KEY=x LANGFUSE_INIT_USER_PASSWORD=x   # only for interpolation
if [[ "${1:-}" == "--purge" ]]; then
  lab_compose down -v
  rm -rf "$RUN_DIR"
else
  lab_compose down
fi
