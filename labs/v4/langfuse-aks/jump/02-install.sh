#!/usr/bin/env bash
# jump/02-install.sh — on the jump VM: cert-manager and clickhouse-operator from ACR, the `langfuse`
# Secret, then chart langfuse 2.3.2 from ACR in three steps the first time (data stores, one web pod for
# the migrations, full values), as langfuse-k8s/02-install.sh does on kind.
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"; . "$D/lab.env"; . "$D/secrets.env"
K="kubectl -n langfuse"; R="oci://$ACR_LOGIN_SERVER/charts"
echo "════ 1. cert-manager v1.20.2 and clickhouse-operator 0.0.8 from ACR ════"
helm upgrade --install cert-manager "$R/cert-manager" --version v1.20.2 -n cert-manager --create-namespace \
  --set crds.enabled=true --set imageRegistry="$ACR_LOGIN_SERVER/quay.io" --wait >/dev/null
helm upgrade --install clickhouse-operator "$R/clickhouse-operator-helm" --version 0.0.8 -n clickhouse-operator \
  --create-namespace --set global.imageRegistry="$ACR_LOGIN_SERVER" --wait >/dev/null
kubectl wait --for=condition=Established crd/clickhouseclusters.clickhouse.com crd/keeperclusters.clickhouse.com --timeout=120s >/dev/null
kubectl get pods -n cert-manager -o wide --no-headers | awk '{print "  "$1, $3, $7}'
kubectl get pods -n clickhouse-operator -o wide --no-headers | awk '{print "  "$1, $3, $7}'
echo "════ 2. namespace, Secret \`langfuse\`, ingress TLS Secret ════"
kubectl create namespace langfuse --dry-run=client -o yaml | kubectl apply -f - >/dev/null
$K create secret generic langfuse --dry-run=client -o yaml \
  --from-literal=nextauth-secret="$NEXTAUTH_SECRET" --from-literal=salt="$SALT" --from-literal=encryption-key="$ENCRYPTION_KEY" \
  --from-literal=clickhouse-password="$CLICKHOUSE_PASSWORD" --from-literal=postgresql-password="$PG_PASSWORD" \
  --from-literal=redis-password="$REDIS_KEY" --from-literal=azure-storage-key="$STORAGE_KEY" \
  --from-literal=init-public-key="$INIT_PK" --from-literal=init-secret-key="$INIT_SK" \
  --from-literal=init-user-password="$INIT_USER_PASSWORD" | kubectl apply -f - >/dev/null
openssl req -x509 -newkey rsa:2048 -nodes -days 7 -subj "/CN=langfuse.lab.internal" -addext "subjectAltName=DNS:langfuse.lab.internal" \
  -keyout /tmp/tls.key -out /tmp/tls.crt 2>/dev/null
$K create secret tls langfuse-tls --cert=/tmp/tls.crt --key=/tmp/tls.key --dry-run=client -o yaml | kubectl apply -f - >/dev/null; rm -f /tmp/tls.key
echo "  keys: $($K get secret langfuse -o json | jq -r '.data | keys | join(" ")')"
echo "════ 3. chart langfuse 2.3.2 ════"
H=(helm upgrade --install langfuse "$R/langfuse" --version 2.3.2 -n langfuse
   -f "$D/values-base.yaml" -f "$D/values-aks.yaml" -f "$D/values-acr.yaml" -f "$D/values-lab.yaml"
   --set postgresql.host="$PG_HOST" --set redis.host="$REDIS_HOST" --set s3.endpoint="https://$SA.blob.core.windows.net"
   --set s3.accessKeyId.value="$SA" --set s3.bucket="$CONTAINER" --timeout 20m)
scaled() { echo --set langfuse.replicas="$1" --set langfuse.web.replicas=null --set langfuse.worker.replicas=null \
  --set langfuse.web.hpa.enabled=false --set langfuse.worker.hpa.enabled=false; }
t0=$(date +%s)
if ! helm status langfuse -n langfuse >/dev/null 2>&1; then
  echo "  step 1/3: ClickHouse and Keeper only"; "${H[@]}" $(scaled 0) >/dev/null
  # Wait for all 3 replicas, not condition=Ready: clickhouse-operator 0.0.8 sets Ready once one replica runs.
  # On the first AKS run (2026-12-03) the migrations then ran while replicas 1 and 2 were still starting, and
  # ALTER … ON CLUSTER (migration 5) failed there with UNKNOWN_TABLE: "Dirty database version 5".
  $K wait --for=jsonpath='{.status.readyReplicas}'=3 keepercluster/langfuse --timeout=20m >/dev/null
  $K wait --for=jsonpath='{.status.readyReplicas}'=3 clickhousecluster/langfuse --timeout=20m >/dev/null
  $K wait --for=condition=SchemaInSync clickhousecluster/langfuse --timeout=10m >/dev/null
  echo "    Ready (+$(( $(date +%s) - t0 ))s)"
  echo "  step 2/3: one web pod runs the migrations"; "${H[@]}" $(scaled 1) >/dev/null
  $K rollout status deploy/langfuse-web --timeout=20m >/dev/null
  echo "    web ready (+$(( $(date +%s) - t0 ))s)"
  echo "  step 3/3: full values"
fi
"${H[@]}" >/dev/null
$K rollout status deploy/langfuse-web deploy/langfuse-worker --timeout=20m >/dev/null
echo "    done (+$(( $(date +%s) - t0 ))s)"
$K get pods -o wide --no-headers | awk '{print "  "$1, $3, $7}'
