# lib.sh — sourced by this lab's shell scripts. Not executed.
#
#   LAB_DIR       this directory
#   RUN_DIR       $LAB_DIR/.run (gitignored): generated passwords, issued keys, state of the run
#   LAB_PROJECT   lf-audit-export-lab — the compose project; containers are lf-audit-export-lab-<service>-1
#   lab_compose   docker compose for this lab: the _base files, the enterprise overlay and this lab's overlay
#
# The secrets file (_base/.env of this clone, or LF_ENV_FILE) is read for ONE value,
# LANGFUSE_EE_LICENSE_KEY. It is not passed to compose, so no other key in it reaches a container:
# the lab makes no model calls and needs none.
LAB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$LAB_DIR/../../../_base/lib/env.sh" v4
RUN_DIR="$LAB_DIR/.run"
LAB_PROJECT=lf-audit-export-lab
LF_ENV_FILE="${LF_ENV_FILE:-$BASE_DIR/.env}"
# The organization audit log export needs Langfuse >= 4.103.0; the v4 track pin is older. The value
# in the shell wins over versions.env, so this pin applies to this project only.
export LANGFUSE_VERSION="${AUDIT_EXPORT_LANGFUSE_VERSION:-4.105.0}"
LAB_WEB=http://localhost:14300
export LAB_WEB

lab_compose() {
  docker compose -p "$LAB_PROJECT" --env-file "$TRACK_DIR/versions.env" \
    -f "$BASE_DIR/docker-compose.yml" -f "$BASE_DIR/docker-compose.ee.yml" -f "$LAB_DIR/docker-compose.yml" "$@"
}

# load_licence — LANGFUSE_EE_LICENSE_KEY from the secrets file, unless the shell already has it.
load_licence() {
  [[ -n "${LANGFUSE_EE_LICENSE_KEY:-}" ]] && { export LANGFUSE_EE_LICENSE_KEY; return 0; }
  [[ -f "$LF_ENV_FILE" ]] || { echo "✗ no secrets file; set LF_ENV_FILE or LANGFUSE_EE_LICENSE_KEY" >&2; return 1; }
  LANGFUSE_EE_LICENSE_KEY="$(. "$BASE_DIR/lib/env.sh" v4; unset LANGFUSE_EE_LICENSE_KEY; load_env "$LF_ENV_FILE"; printf %s "${LANGFUSE_EE_LICENSE_KEY:-}")"
  [[ -n "$LANGFUSE_EE_LICENSE_KEY" ]] || { echo "✗ LANGFUSE_EE_LICENSE_KEY is empty in the secrets file" >&2; return 1; }
  export LANGFUSE_EE_LICENSE_KEY
}

# load_secrets — this run's own values, generated once into .run/env (mode 600).
load_secrets() {
  mkdir -p "$RUN_DIR"; chmod 700 "$RUN_DIR"
  if [[ ! -f "$RUN_DIR/env" ]]; then
    ( umask 077
      { echo "ADMIN_API_KEY=$(openssl rand -hex 24)"
        echo "NEXTAUTH_SECRET=$(openssl rand -hex 24)"
        echo "SALT=$(openssl rand -hex 12)"
        echo "ENCRYPTION_KEY=$(openssl rand -hex 32)"
        echo "LANGFUSE_INIT_PROJECT_PUBLIC_KEY=pk-lf-$(uuidgen | tr 'A-Z' 'a-z')"
        echo "LANGFUSE_INIT_PROJECT_SECRET_KEY=sk-lf-$(uuidgen | tr 'A-Z' 'a-z')"
        echo "LANGFUSE_INIT_USER_PASSWORD=Aa1!$(openssl rand -hex 10)"
      } > "$RUN_DIR/env" )
  fi
  set -a; . "$RUN_DIR/env"; set +a
}

ch() { docker exec -i "$LAB_PROJECT-clickhouse-1" clickhouse-client -u clickhouse --password clickhouse "$@"; }
now() { date -u '+%Y-%m-%d %H:%M:%S'; }
