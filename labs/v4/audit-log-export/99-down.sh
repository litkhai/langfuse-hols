#!/usr/bin/env bash
# 99-down.sh — stop this lab's containers (project lf-audit-export-lab). Volumes stay unless --purge is
# given; --purge also deletes .run/ (generated passwords, issued keys, run state).
set -euo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
export LANGFUSE_EE_LICENSE_KEY=unused   # only needed for interpolation
if [[ "${1:-}" == "--purge" ]]; then
  lab_compose down -v
  rm -rf "$RUN_DIR"
else
  lab_compose down
fi
