#!/usr/bin/env bash
# Stop this lab's containers (project lf-gateway-lab, LiteLLM included). Volumes stay unless --purge is given;
# --purge also deletes .run/ (gateway secrets, issued keys, run results).
set -euo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
GW_SERVICE_KEY=x GW_JWT_PRIVATE_KEY=x   # only needed for interpolation
export GW_SERVICE_KEY GW_JWT_PRIVATE_KEY
# RC=1 includes the Redis Cluster nodes of 20-redis-cluster.sh, in case a run stopped before removing them.
if [[ "${1:-}" == "--purge" ]]; then
  RC=1 lab_compose --profile litellm down -v
  rm -rf "$RUN_DIR"
else
  RC=1 lab_compose --profile litellm down
fi
