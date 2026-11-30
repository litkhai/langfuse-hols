#!/usr/bin/env bash
# Step 20 — the gateway's spend counters in a Redis Cluster (#128). After 01–05; ~3 minutes.
#
#   labs/v4/ai-gateway/20-redis-cluster.sh      # LF_ENV_FILE as for the other steps; PYTHON=<path> for another venv
#
# Starts three cluster nodes (docker-compose.redis-cluster.yml), creates the cluster, first starts the
# gateway with the node list but without LANGFUSE_AI_GATEWAY_REDIS_CLUSTER_ENABLED (negative: it must
# refuse to start), then recreates it on the cluster and runs 20-redis-cluster.py (budget, where the
# counter lands, a node down). At the end the gateway goes back to its single gateway-redis and the
# cluster nodes are removed.
set -euo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
load_env "$LF_ENV_FILE"
load_gateway_secrets
PY="${PYTHON:-$(cd "$LAB_DIR/../../.." && pwd)/.venv-v4/bin/python}"
AUTH="${GW_REDIS_AUTH:-gateway-redis-lab}"
OUT="$LAB_DIR/results/rerun"; mkdir -p "$OUT"
cli() { docker exec "$LAB_PROJECT-$1-1" redis-cli -a "$AUTH" --no-auth-warning "${@:2}"; }

echo "▶ three Redis Cluster nodes ($(grep -o 'redis:\${REDIS_VERSION:-[0-9.]*' "$LAB_DIR/docker-compose.redis-cluster.yml" | head -1 | sed 's/.*-//'))"
RC=1 lab_compose up -d --wait gw-redis-c1 gw-redis-c2 gw-redis-c3 >/dev/null 2>&1
ips=()
for n in gw-redis-c1 gw-redis-c2 gw-redis-c3; do
  ips+=("$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' "$LAB_PROJECT-$n-1"):6379")
done
if [[ "$(cli gw-redis-c1 cluster info | tr -d '\r' | awk -F: '/cluster_state/{print $2}')" != "ok" ]]; then
  cli gw-redis-c1 --cluster create "${ips[@]}" --cluster-replicas 0 --cluster-yes | grep -E '^\[OK\]|slots' | head -5
fi
for i in $(seq 1 30); do
  [[ "$(cli gw-redis-c1 cluster info | tr -d '\r' | awk -F: '/cluster_state/{print $2}')" == "ok" ]] && break
  sleep 1
done
echo "  cluster_state: $(cli gw-redis-c1 cluster info | tr -d '\r' | awk -F: '/cluster_state/{print $2}') · $(cli gw-redis-c1 cluster info | tr -d '\r' | grep -E 'cluster_known_nodes|cluster_slots_assigned' | tr '\n' ' ')"

echo "▶ negative: the node list without LANGFUSE_AI_GATEWAY_REDIS_CLUSTER_ENABLED"
docker rm -f lf-gw-rc-negative >/dev/null 2>&1 || true
RC=1 lab_compose run -d --no-deps --name lf-gw-rc-negative -e LANGFUSE_AI_GATEWAY_REDIS_CLUSTER_ENABLED= ai-gateway >/dev/null
sleep 8
neg_state="$(docker inspect -f '{{.State.Status}} exit {{.State.ExitCode}}' lf-gw-rc-negative)"
neg_log="$(docker logs lf-gw-rc-negative 2>&1 | grep -i -m1 -E 'cluster|redis' | cut -c1-300 || true)"
docker rm -f lf-gw-rc-negative >/dev/null
echo "  $neg_state · ${neg_log:-no log line}"
printf '{"state": "%s", "log": %s}\n' "$neg_state" "$(printf '%s' "$neg_log" | "$PY" -c 'import json,sys; print(json.dumps(sys.stdin.read()))')" > "$OUT/20-negative.json"

echo "▶ gateway on the cluster"
RC=1 lab_compose up -d --no-deps --force-recreate ai-gateway >/dev/null 2>&1
for i in $(seq 1 30); do curl -fsS -o /dev/null http://localhost:18480/ready 2>/dev/null && break; sleep 1; done
echo "  /ready → $(curl -fsS http://localhost:18480/ready) · REDIS_CLUSTER_ENABLED=$(docker inspect -f '{{range .Config.Env}}{{println .}}{{end}}' "$LAB_PROJECT-ai-gateway-1" | grep -c 'REDIS_CLUSTER_ENABLED=true')"
rc=0
"$PY" -u "$LAB_DIR/20-redis-cluster.py" || rc=$?

echo "▶ gateway back on its single gateway-redis; cluster nodes removed"
lab_compose up -d --no-deps --force-recreate ai-gateway >/dev/null 2>&1
for i in $(seq 1 30); do curl -fsS -o /dev/null http://localhost:18480/ready 2>/dev/null && break; sleep 1; done
RC=1 lab_compose rm -sfv gw-redis-c1 gw-redis-c2 gw-redis-c3 >/dev/null 2>&1
echo "  /ready → $(curl -fsS http://localhost:18480/ready)"
exit "$rc"
