#!/usr/bin/env bash
# 08-backup-restore.sh — ClickHouse's own BACKUP / RESTORE to Azure Blob (Azurite here): a full backup,
# an incremental one on top, then the database dropped on every replica and restored in place.
# Run after 01 + 02 (or the dev install of values-dev.yaml); it stops web and worker during the restore.
#
# What it shows: no extra tool. BACKUP DATABASE … ON CLUSTER … TO AzureBlobStorage(…) is SQL in ClickHouse
# itself; an incremental backup is the same command with SETTINGS base_backup = <the previous backup>; the
# RESTORE reads the chain and puts the rows back on every replica. Langfuse starts on the restored database
# without re-running its migrations (schema_migrations is restored with the rest).
#
# The storage account key sits in a named collection (created once, ON CLUSTER), so backup commands carry
# only its name. ClickHouse 26.8 also masks AccountKey in a literal connection string ([HIDDEN] in
# system.backups and system.query_log, 2026-12-10), so the named collection is a convenience, not a fix.
#
# Not run here: a real storage account, a Private Endpoint, managed identity, large data, a restore onto
# a new cluster. ClickHouse only needs to reach the account's blob URL; behind a Private Endpoint that
# name resolves to the endpoint's private IP (Private DNS zone), so nothing in ClickHouse changes.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
K="kubectl --context kind-langfuse-k8s"
NS=langfuse
CLUSTER="${CLUSTER:-default}"          # the operator's cluster: 1 shard × N replicas
DB=default                             # the Langfuse database (engine Replicated, created by the operator)
CONTAINER=chbackup                     # its own container, next to Langfuse's `langfuse` container
A="${A:-1000}"; B="${B:-300}"          # traces before the full backup, and between full and incremental
STAMP=$(date -u +%Y%m%dT%H%M%S); FULL="lf-$STAMP-full"; INC="lf-$STAMP-inc"
sec() { $K -n "$1" get secret "$2" -o "jsonpath={.data.$3}" | base64 -d; }
CHPW=$(sec $NS langfuse clickhouse-password); PK=$(sec $NS langfuse init-public-key); SK=$(sec $NS langfuse init-secret-key)
AZKEY=$(sec standins standins azurite-accounts | cut -d: -f2-)
q() {  # q [replica] "SQL"
  local i=0; [ $# -ge 2 ] && { i=$1; shift; }
  # errors echo the query, so the account key is masked on the way out
  $K -n $NS exec "langfuse-clickhouse-0-$i-0" -c clickhouse-server -- clickhouse-client --password "$CHPW" -q "$1" 2> >(sed -E 's/AccountKey=[^;]*/AccountKey=***/g' >&2)
}
N_REP=$(q "SELECT uniqExact(replica_num) FROM system.clusters WHERE cluster='$CLUSTER'")
counts() { for i in $(seq 0 $((N_REP - 1))); do
  printf '  replica %s: events_full %s, events_core %s, schema_migrations %s, tables %s\n' "$i" \
    $(q "$i" "SELECT (SELECT count() FROM $DB.events_full FINAL), (SELECT count() FROM $DB.events_core FINAL), (SELECT count() FROM $DB.schema_migrations), (SELECT count() FROM system.tables WHERE database='$DB')"); done; }

PORT=3108; H="http://127.0.0.1:$PORT"; PF=""
pf() { $K -n $NS port-forward svc/langfuse-web $PORT:3000 >/dev/null 2>&1 & PF=$!
       for _ in $(seq 1 60); do curl -sf -o /dev/null "$H/api/public/health" && return; sleep 1; done; }
trap '[ -n "$PF" ] && kill $PF 2>/dev/null || true' EXIT
load() {  # load <traces> <tag>: OTLP spans in requests of 100, one trace each (~3 KB in + out)
  local n=$1 r=0
  while [ "$n" -gt 0 ]; do r=$((r + 1)); local c=$(( n < 100 ? n : 100 )); n=$((n - c))
    python3 - "$c" "$2-$r" <<'PY' | curl -sS -m 60 -o /dev/null -w '%{http_code} ' -u "$PK:$SK" -X POST "$H/api/public/otel/v1/traces" \
        -H "Content-Type: application/json" -H "x-langfuse-ingestion-version: 4" -d @-
import json,os,sys,time
n,tag=int(sys.argv[1]),sys.argv[2]; now=time.time_ns()
spans=[{"traceId":os.urandom(16).hex(),"spanId":os.urandom(8).hex(),"name":"backup-lab","kind":1,
  "startTimeUnixNano":str(now),"endTimeUnixNano":str(now+1000000),
  "attributes":[{"key":"langfuse.observation.input","value":{"stringValue":f"{tag}-{i} "+"x"*2000}},
                {"key":"langfuse.observation.output","value":{"stringValue":"y"*1000}}]} for i in range(n)]
print(json.dumps({"resourceSpans":[{"resource":{"attributes":[{"key":"service.name","value":{"stringValue":"backup-lab"}}]},
  "scopeSpans":[{"scope":{"name":"backup-lab"},"spans":spans}]}]}))
PY
  done; echo
}
wait_rows() { for _ in $(seq 1 60); do [ "$(q "SELECT count() FROM $DB.events_full FINAL")" -ge "$1" ] && return; sleep 3; done; echo "  ✗ rows never reached $1"; exit 1; }
blob_sizes() {  # bytes and blob count per top-level prefix in the backup container (Azure SDK in the Langfuse image)
  local img; img=$($K -n $NS get deploy langfuse-web -o jsonpath='{.spec.template.spec.containers[0].image}')
  local sdk=/app/node_modules/.pnpm/@azure+storage-blob@12.26.0_supports-color@8.1.1/node_modules/@azure/storage-blob
  $K -n standins delete pod bk-sdk --ignore-not-found >/dev/null
  $K -n standins run bk-sdk --restart=Never --image="$img" --overrides='{"spec":{"nodeSelector":{"workload":"app"}}}' \
    --env="AZKEY=$AZKEY" --command -- node -e "
const {BlobServiceClient,StorageSharedKeyCredential}=require('$sdk');
(async()=>{const c=new BlobServiceClient('http://azurite.standins.svc.cluster.local:10000/langfuselab',
  new StorageSharedKeyCredential('langfuselab', process.env.AZKEY)).getContainerClient('$CONTAINER');
 await c.createIfNotExists(); const s={};
 for await (const b of c.listBlobsFlat()) { const p=b.name.split('/')[0]; s[p]=s[p]||{blobs:0,bytes:0}; s[p].blobs++; s[p].bytes+=b.properties.contentLength; }
 for (const [p,v] of Object.entries(s)) console.log('  '+p+': '+v.blobs+' blobs, '+v.bytes+' bytes'); if(!Object.keys(s).length) console.log('  (empty)');})();" >/dev/null
  $K -n standins wait --for=jsonpath='{.status.phase}'=Succeeded pod/bk-sdk --timeout=300s >/dev/null
  $K -n standins logs bk-sdk; $K -n standins delete pod bk-sdk >/dev/null
}

echo "════ 0. ClickHouse $(q 'SELECT version()'), cluster $CLUSTER: $N_REP replica(s) ════"
pf; base=$(q "SELECT count() FROM $DB.events_full FINAL"); echo "  rows now: $base"

echo "════ 1. Container $CONTAINER and named collection azbk (key kept out of the backup commands) ════"
blob_sizes >/dev/null   # creates the container if missing
CONN="DefaultEndpointsProtocol=http;AccountName=langfuselab;AccountKey=$AZKEY;BlobEndpoint=http://azurite.standins.svc.cluster.local:10000/langfuselab;"
# Created once, without ON CLUSTER: the operator keeps named collections in Keeper, so every replica sees it
# (ON CLUSTER made the second replica fail with NAMED_COLLECTION_ALREADY_EXISTS, 2026-12-10).
[ "$(q "SELECT count() FROM system.named_collections WHERE name='azbk'")" = 1 ] ||
  q "CREATE NAMED COLLECTION azbk AS connection_string = '$CONN', container = '$CONTAINER'" 2>&1 | sed -E 's/AccountKey=[^;]*/AccountKey=***/g'
q "SELECT name, value FROM system.server_settings WHERE name LIKE 'named_collections_storage%' FORMAT TSV" | sed 's/^/  /' || true
echo "  azbk visible on $(q "SELECT count() FROM clusterAllReplicas('$CLUSTER', system.named_collections) WHERE name='azbk'") of $N_REP replica(s)"

echo "════ 2. $A traces, then a full backup ════"
load "$A" phaseA; wait_rows $((base + A))
t0=$(date +%s); q "BACKUP DATABASE $DB ON CLUSTER '$CLUSTER' TO AzureBlobStorage(azbk, blob_path = '$FULL')" | sed 's/^/  /'
echo "  took $(( $(date +%s) - t0 )) s"

echo "════ 3. $B more traces, then an incremental backup on top of the full one ════"
load "$B" phaseB; wait_rows $((base + A + B))
t0=$(date +%s); q "BACKUP DATABASE $DB ON CLUSTER '$CLUSTER' TO AzureBlobStorage(azbk, blob_path = '$INC') SETTINGS base_backup = AzureBlobStorage(azbk, blob_path = '$FULL')" | sed 's/^/  /'
echo "  took $(( $(date +%s) - t0 )) s"
q "SELECT name, status, num_files, total_size FROM system.backups WHERE name LIKE '%lf-$STAMP%' ORDER BY start_time FORMAT PrettyCompactMonoBlock"
echo "  stored in Blob (the incremental holds only parts the full one lacks; merges after the full add new parts):"
blob_sizes | grep "lf-$STAMP" || true
TA=$(q "SELECT trace_id FROM $DB.events_full WHERE input LIKE 'phaseA-1-0 %' LIMIT 1")
TB=$(q "SELECT trace_id FROM $DB.events_full WHERE input LIKE 'phaseB-%' ORDER BY input DESC LIMIT 1")
echo "  rows at the incremental backup:"; counts

echo "════ 4. Loss: web and worker stopped, database dropped on every replica ════"
kill $PF 2>/dev/null || true; PF=""
$K -n $NS scale deploy/langfuse-web deploy/langfuse-worker --replicas=0 >/dev/null
$K -n $NS wait --for=delete pod -l 'app in (web,worker)' --timeout=180s >/dev/null 2>&1 || true
q "DROP DATABASE $DB ON CLUSTER '$CLUSTER' SYNC" >/dev/null
for i in $(seq 0 $((N_REP - 1))); do echo "  replica $i databases: $(q "$i" "SELECT groupArray(name) FROM system.databases")"; done

echo "════ 5. RESTORE from the incremental backup (it reads the full one through base_backup) ════"
t0=$(date +%s); q "RESTORE DATABASE $DB ON CLUSTER '$CLUSTER' FROM AzureBlobStorage(azbk, blob_path = '$INC')" | sed 's/^/  /'
echo "  took $(( $(date +%s) - t0 )) s"; sleep 3; counts

echo "════ 6. Langfuse back on the restored database ════"
REPL=$(helm --kube-context kind-langfuse-k8s get values langfuse -n $NS -a -o json | python3 -c 'import json,sys; v=json.load(sys.stdin)["langfuse"]; print(v["web"].get("replicas") or v.get("replicas") or 1, v["worker"].get("replicas") or v.get("replicas") or 1)')
read -r RW RK <<<"$REPL"
$K -n $NS scale deploy/langfuse-web --replicas="$RW" >/dev/null; $K -n $NS scale deploy/langfuse-worker --replicas="$RK" >/dev/null
$K -n $NS rollout status deploy/langfuse-web --timeout=15m >/dev/null; $K -n $NS rollout status deploy/langfuse-worker --timeout=15m >/dev/null
echo "  web log: $($K -n $NS logs deploy/langfuse-web --tail=300 | grep -m1 -i 'pending migrations' || echo '(no migration line)')"
pf
for t in "$TA" "$TB"; do
  v=$(curl -s -u "$PK:$SK" "$H/api/public/v2/observations?traceId=$t&fields=core,io" | jq -r '.data[0].input // "MISSING"' | cut -d' ' -f1)
  echo "  trace ${t:0:8}… input: $v"
done
echo
echo "✅ done. Next: ./03-checks.sh (new ingestion, replication and failover on the restored database)"
