#!/usr/bin/env bash
# jump/03-checks.sh — on the jump VM: does Langfuse on AKS come up as intended on the Azure services, from
# images that came in as files, and does it keep working when parts fail? langfuse-k8s/03-checks.sh on kind,
# with the Azure services in place of the stand-ins.
#
#   A. placement   ClickHouse 3 replicas on 3 `clickhouse` nodes in 3 zones; web, worker, Keeper on `app`;
#                  HPA, PDBs; 1 shard × 3 replicas; replicated tables
#   B. images      every pod of langfuse, cert-manager and clickhouse-operator runs an image from ACR
#   C. wiring      ClickHouse cluster mode, Blob in Azure mode, Azure Database for PostgreSQL over TLS,
#                  Azure Managed Redis on 10000 over TLS; the ingress on an internal load balancer
#   D. data path   a trace through the public API lands on all 3 replicas, its raw event in the Blob
#                  container, the project in PostgreSQL
#   E. failover    one ClickHouse replica deleted, then one Keeper: ingestion and reads go on, rows catch up
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"; . "$D/lab.env"; . "$D/secrets.env"
K="kubectl -n langfuse"
PORT=13000
ROWS=""; FAILS=0
row() {  # row <check> <expected> <observed> <ok:0|1>
  local res=PASS; [ "$4" = 1 ] || { res=FAIL; FAILS=$((FAILS+1)); }
  printf -v ROWS '%s%s\t%s\t%s\t%s\n' "$ROWS" "$1" "$2" "$3" "$res"
  echo "  $res  $1 | expected: $2 | observed: $3"
}
chq() { $K exec "$1" -- clickhouse-client --password "$CLICKHOUSE_PASSWORD" -q "$2"; }
label() { kubectl get node "$1" -o jsonpath="{.metadata.labels.$2}"; }
nodes_of() { $K get pods -l "$1" -o jsonpath='{range .items[*]}{.spec.nodeName}{"\n"}{end}'; }
command -v psql >/dev/null || sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq postgresql-client >/dev/null

echo "════ A. Placement ════"
nodes=$(nodes_of clickhouse.com/role=clickhouse-server | sort -u)
pools=$(for n in $nodes; do label "$n" workload; echo; done | sort -u | paste -sd, -)
zones=$(for n in $nodes; do label "$n" 'topology\.kubernetes\.io/zone'; echo; done | sort -u | paste -sd, -)
o="$(echo "$nodes" | grep -c .) nodes, $pools, $(echo "$zones" | tr ',' '\n' | grep -c .) zones"
[ "$o" = "3 nodes, clickhouse, 3 zones" ] && ok=1 || ok=0
row "ClickHouse replicas: nodes, pool, zones" "3 nodes, clickhouse, 3 zones" "$o" $ok
other="$(nodes_of 'app in (web,worker)')
$(nodes_of clickhouse.com/role=clickhouse-keeper)"
pools=$(for n in $(echo "$other" | grep .); do label "$n" workload; echo; done | sort -u | paste -sd, -)
[ "$pools" = app ] && ok=1 || ok=0; row "web, worker, Keeper pool" app "$pools" $ok
# Every web and worker pod scheduled: on 2026-12-03 an app pool of 3 × D4s_v5 left one of the four pods at the
# HPA minimum Pending (Insufficient cpu); `app.kubernetes.io/name in (web,worker)` matched none, so it went unseen.
o=$($K get pods -l 'app in (web,worker)' --no-headers | awk '{print $3}' | sort | uniq -c | awk '{printf "%s %s ", $1, $2}' | xargs)
[ "$o" = "4 Running" ] && ok=1 || ok=0; row "web + worker pods at the HPA minimum" "4 Running" "$o" $ok
o=$($K get clickhousecluster langfuse -o jsonpath='{.status.readyReplicas}/{.spec.replicas}'); [ "$o" = 3/3 ] && ok=1 || ok=0
row "ClickHouseCluster ready replicas" 3/3 "$o" $ok
o=$($K get keepercluster langfuse -o jsonpath='{.status.readyReplicas}/{.spec.replicas}'); [ "$o" = 3/3 ] && ok=1 || ok=0
row "KeeperCluster ready replicas" 3/3 "$o" $ok
o=$($K get hpa langfuse-web langfuse-worker -o jsonpath='{range .items[*]}{.spec.minReplicas}-{.spec.maxReplicas} {end}' | xargs)
[ "$o" = "2-4 2-6" ] && ok=1 || ok=0; row "HPA web, worker (min-max)" "2-4 2-6" "$o" $ok
o=$($K get pdb --no-headers | awk '{print $1}' | sort | paste -sd' ' -)
row "PodDisruptionBudgets" "clickhouse, keeper, web, worker" "$o" "$([ "$(echo "$o" | wc -w | tr -d ' ')" = 4 ] && echo 1 || echo 0)"
CH0=langfuse-clickhouse-0-0-0
o=$(chq $CH0 "SELECT concat(toString(max(shard_num)), ' shard, ', toString(uniqExact(replica_num)), ' replicas') FROM system.clusters WHERE cluster = 'default'")
[ "$o" = "1 shard, 3 replicas" ] && ok=1 || ok=0; row "cluster 'default'" "1 shard, 3 replicas" "$o" $ok
o=$(chq $CH0 "SELECT groupUniqArray(engine) FROM system.tables WHERE database = 'default' AND name IN ('events_full', 'events_core', 'scores')")
[ "$o" = "['ReplicatedReplacingMergeTree']" ] && ok=1 || ok=0; row "engine of events_full, events_core, scores" "['ReplicatedReplacingMergeTree']" "$o" $ok

echo "════ B. Images ════"
imgs=$(for ns in langfuse cert-manager clickhouse-operator; do
  kubectl get pods -n "$ns" -o jsonpath='{range .items[*]}{range .status.containerStatuses[*]}{.imageID}{"\n"}{end}{range .status.initContainerStatuses[*]}{.imageID}{"\n"}{end}{end}'
done | grep . | sort -u)
n=$(echo "$imgs" | grep -c .); a=$(echo "$imgs" | grep -c "^$ACR_LOGIN_SERVER/" || true)
[ "$n" -gt 0 ] && [ "$n" = "$a" ] && ok=1 || ok=0
row "images of langfuse, cert-manager, clickhouse-operator pods" "all from $ACR_LOGIN_SERVER" "$a of $n" $ok
echo "$imgs" | sed "s#^#    #"
o=$(kubectl get events -A --field-selector reason=Failed -o jsonpath='{range .items[*]}{.message}{"\n"}{end}' | grep -ci 'pull' || true)
[ "$o" = 0 ] && ok=1 || ok=0; row "image pull failures (events)" 0 "$o" $ok

echo "════ C. Wiring (langfuse-web environment) ════"
envv() { $K exec deploy/langfuse-web -- printenv "$1" 2>/dev/null || true; }
o="$(envv CLICKHOUSE_CLUSTER_ENABLED) $(envv LANGFUSE_USE_AZURE_BLOB) $(envv DATABASE_HOST)"
[ "$o" = "true true $PG_HOST" ] && ok=1 || ok=0
row "CLICKHOUSE_CLUSTER_ENABLED, LANGFUSE_USE_AZURE_BLOB, DATABASE_HOST" "true true $PG_HOST" "$o" $ok
o="$(envv DATABASE_ARGS)"; [ "$o" = "sslmode=require" ] && ok=1 || ok=0; row "PostgreSQL TLS (DATABASE_ARGS)" sslmode=require "$o" $ok
o="$(envv REDIS_TLS_ENABLED) $(envv REDIS_CONNECTION_STRING | sed -E 's#//[^@]*@#//***@#')"
[ "$o" = "true rediss://***@$REDIS_HOST:10000/0" ] && ok=1 || ok=0
row "Redis TLS, connection string" "true rediss://***@$REDIS_HOST:10000/0" "$o" $ok
o=$(envv LANGFUSE_S3_EVENT_UPLOAD_ENDPOINT); [ "$o" = "https://$SA.blob.core.windows.net" ] && ok=1 || ok=0
row "Blob endpoint" "https://$SA.blob.core.windows.net" "$o" $ok
for h in "$PG_HOST" "$REDIS_HOST" "$SA.blob.core.windows.net" "$ACR_LOGIN_SERVER"; do
  ip=$(getent hosts "$h" | awk '{print $1}' | head -1); case "$ip" in 10.40.*) ok=1 ;; *) ok=0 ;; esac
  row "$h resolves to" "10.40.x.x (private)" "${ip:-nothing}" $ok
done
LB=$(kubectl get svc -n app-routing-system nginx -o jsonpath='{.status.loadBalancer.ingress[0].ip}' 2>/dev/null || true)
case "$LB" in 10.40.*) ok=1 ;; *) ok=0 ;; esac; row "ingress load balancer IP" "10.40.x.x (internal)" "${LB:-none}" $ok
o=$(curl -sk -o /dev/null -w '%{http_code}' --resolve "langfuse.lab.internal:443:$LB" https://langfuse.lab.internal/api/public/health || true)
[ "$o" = 200 ] && ok=1 || ok=0; row "health through the ingress (TLS, Host langfuse.lab.internal)" 200 "$o" $ok

echo "════ D. Data path ════"
$K port-forward svc/langfuse-web $PORT:3000 >/dev/null 2>&1 & PF=$!
trap 'kill $PF 2>/dev/null || true' EXIT
for _ in $(seq 1 30); do curl -sf -o /dev/null "http://127.0.0.1:$PORT/api/public/health" && break; sleep 1; done
H="http://127.0.0.1:$PORT"
send() {  # send <text> → trace id
  local tid; tid=$(openssl rand -hex 16); local nano; nano="$(date +%s)000000000"
  jq -n --arg tid "$tid" --arg sid "$(openssl rand -hex 8)" --arg n "$nano" --arg v "$1" \
    '{resourceSpans:[{resource:{attributes:[{key:"service.name",value:{stringValue:"aks-lab"}}]},
      scopeSpans:[{scope:{name:"aks-lab"},spans:[{traceId:$tid,spanId:$sid,name:"aks-lab",kind:1,
      startTimeUnixNano:$n,endTimeUnixNano:$n,attributes:[{key:"langfuse.observation.input",value:{stringValue:$v}}]}]}]}]}' |
    curl -sS -m 30 -o /dev/null -w '%{http_code}' -u "$INIT_PK:$INIT_SK" -X POST "$H/api/public/otel/v1/traces" \
      -H "Content-Type: application/json" -H "x-langfuse-ingestion-version: 4" -d @- >/dev/null
  echo "$tid"
}
read_back() {  # read_back <trace id> <expected input> → "ok" or what came back (waits for async ingestion)
  local v=""
  for _ in $(seq 1 60); do
    v=$(curl -s -m 30 -u "$INIT_PK:$INIT_SK" "$H/api/public/v2/observations?traceId=$1&fields=core,io" | jq -r '.data[0].input // empty' 2>/dev/null || true)
    [ "$v" = "$2" ] && { echo ok; return; }; sleep 3
  done
  echo "${v:-nothing}"
}
on_replicas() {  # on_replicas <trace id> → "a b c": rows of that trace on each replica
  local out=""
  for p in langfuse-clickhouse-0-0-0 langfuse-clickhouse-0-1-0 langfuse-clickhouse-0-2-0; do
    out="$out $(chq $p "SELECT count() FROM default.events_full WHERE trace_id = '$1'" 2>/dev/null || echo x)"
  done
  echo "${out# }"
}
wait_replicas() {  # wait_replicas <trace id> → counts once every replica has the row (or after 90 s)
  local c=""
  for _ in $(seq 1 30); do c=$(on_replicas "$1"); [ "$c" = "1 1 1" ] && break; sleep 3; done
  echo "$c"
}
since=$(date -u -d "-2 min" +%Y-%m-%dT%H:%M:%SZ)   # margin for clock skew against Storage; the content match is exact
S1="aks-lab-$(openssl rand -hex 8)"; T1=$(send "$S1"); echo "    trace $T1 input $S1"
o=$(read_back "$T1" "$S1"); [ "$o" = ok ] && ok=1 || ok=0; row "trace through the public API" "read back" "$o" $ok
o=$(wait_replicas "$T1"); [ "$o" = "1 1 1" ] && ok=1 || ok=0; row "its row on replica 0, 1, 2" "1 1 1" "$o" $ok
AZS=(--account-name "$SA" --account-key "$STORAGE_KEY" -c "$CONTAINER" --only-show-errors)
blobs=$(az storage blob list "${AZS[@]}" --query "[?properties.lastModified>='$since'].name" -o tsv)
hit=""; for b in $blobs; do
  az storage blob download "${AZS[@]}" -n "$b" -f /tmp/blob.json -o none --overwrite 2>/dev/null && grep -q "$S1" /tmp/blob.json && { hit=$b; break; }
done; rm -f /tmp/blob.json
[ -n "$hit" ] && ok=1 || ok=0; row "raw event in Blob container $CONTAINER" ">=1 blob holds the input" "${hit:-none of $(echo "$blobs" | grep -c .)}" $ok
o=$(PGPASSWORD="$PG_PASSWORD" psql "host=$PG_HOST dbname=langfuse user=langfuse sslmode=require" -tAc \
  "SELECT count(*) FROM projects WHERE id = 'lab-project'")
[ "$o" = 1 ] && ok=1 || ok=0; row "project in Azure Database for PostgreSQL" 1 "$o" $ok

echo "════ E. Failover ════"
$K delete pod langfuse-clickhouse-0-1-0 --wait=false >/dev/null
S2="aks-lab-$(openssl rand -hex 8)"; T2=$(send "$S2")
o=$(read_back "$T2" "$S2"); [ "$o" = ok ] && ok=1 || ok=0; row "replica 1 deleted: trace ingested and read" "read back" "$o" $ok
$K wait --for=condition=Ready pod/langfuse-clickhouse-0-1-0 --timeout=600s >/dev/null
o=$(wait_replicas "$T2"); [ "$o" = "1 1 1" ] && ok=1 || ok=0; row "replica 1 back: rows of that trace on 0, 1, 2" "1 1 1" "$o" $ok

$K delete pod langfuse-keeper-1-0 --wait=false >/dev/null
S3="aks-lab-$(openssl rand -hex 8)"; T3=$(send "$S3")
o=$(read_back "$T3" "$S3"); [ "$o" = ok ] && ok=1 || ok=0; row "Keeper 1 deleted: trace ingested and read" "read back" "$o" $ok
$K wait --for=condition=Ready pod/langfuse-keeper-1-0 --timeout=600s >/dev/null
o=$(wait_replicas "$T3"); [ "$o" = "1 1 1" ] && ok=1 || ok=0; row "Keeper 1 back: rows of that trace on 0, 1, 2" "1 1 1" "$o" $ok

echo; echo "════ Summary ════"; printf '%s' "$ROWS" | column -t -s $'\t'; echo
if [ "$FAILS" = 0 ]; then echo "✅ all $(printf '%s' "$ROWS" | grep -c .) checks passed"; else echo "✗ $FAILS check(s) failed"; exit 1; fi
