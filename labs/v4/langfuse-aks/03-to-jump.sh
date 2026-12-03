#!/usr/bin/env bash
# 03-to-jump.sh — from the workstation: carry the delivery to the jump VM, as the customer's operator
# would carry the files they received. Writes jump/lab.env (names, private hosts) and jump/secrets.env
# (generated secrets and the keys of the managed services; never committed), copies the bundle, the jump
# scripts and the values files, then runs jump/00-tools.sh and jump/01-load-push.sh on the VM.
# ENV_ONLY=1: refresh lab.env and secrets.env on the VM only (once PostgreSQL and Redis exist).
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; . "$HERE/env.sh"
K8S="$HERE/../langfuse-k8s"
IP=$(az vm show -d -g "$RG" -n "$VM" --query publicIps -o tsv)
SSH=(ssh -i "$SSH_KEY" -o StrictHostKeyChecking=accept-new -o ServerAliveInterval=30 "$VM_USER@$IP")
gen() { [ -f "$STATE/$1" ] || { openssl rand -hex "$2" > "$STATE/$1"; chmod 600 "$STATE/$1"; }; cat "$STATE/$1"; }

cat > "$STATE/lab.env" <<EOF
RG=$RG
AKS=$AKS
ACR=$ACR
ACR_LOGIN_SERVER=$(az acr show -n "$ACR" --query loginServer -o tsv)
SA=$SA
CONTAINER=$CONTAINER
PG_HOST=$(az postgres flexible-server show -g "$RG" -n "$PG" --query fullyQualifiedDomainName -o tsv 2>/dev/null || true)
REDIS_HOST=$(az redisenterprise show -g "$RG" -n "$REDIS" --query hostName -o tsv 2>/dev/null || true)
EOF
umask 077
cat > "$STATE/secrets.env" <<EOF
NEXTAUTH_SECRET=$(gen nextauth-secret 32)
SALT=$(gen salt 32)
ENCRYPTION_KEY=$(gen encryption-key 32)
CLICKHOUSE_PASSWORD=$(gen clickhouse-password 16)
PG_PASSWORD=$(cat "$STATE/pg-password")
REDIS_KEY=$(cat "$STATE/redis-key" 2>/dev/null || true)
STORAGE_KEY=$(cat "$STATE/storage-key")
INIT_PK=pk-lf-$(gen init-pk 8)
INIT_SK=sk-lf-$(gen init-sk 16)
INIT_USER_PASSWORD=$(gen init-user-password 12)
EOF
sed "s#ACR_LOGIN_SERVER#$(. "$STATE/lab.env"; echo "$ACR_LOGIN_SERVER")#" "$HERE/values-acr.yaml" > "$STATE/values-acr.yaml"
grep -v '^#' "$STATE/lab.env"

if [ -n "${ENV_ONLY:-}" ]; then
  scp -q -i "$SSH_KEY" "$STATE/lab.env" "$STATE/secrets.env" "$VM_USER@$IP:delivery/"; "${SSH[@]}" 'chmod 600 ~/delivery/secrets.env'; exit 0
fi
echo "════ copy to $VM_USER@$IP:~/delivery ════"
"${SSH[@]}" 'mkdir -p ~/delivery/bundle && chmod 700 ~/delivery'
t0=$(date +%s)
rsync -a --info=progress2 -e "ssh -i $SSH_KEY" "$STATE/bundle/" "$VM_USER@$IP:delivery/bundle/" 2>/dev/null ||
  scp -q -i "$SSH_KEY" -r "$STATE/bundle/." "$VM_USER@$IP:delivery/bundle/"
echo "  bundle $(du -sh "$STATE/bundle" | cut -f1) in $(( $(date +%s) - t0 ))s"
scp -q -i "$SSH_KEY" "$HERE"/jump/*.sh "$STATE/lab.env" "$STATE/secrets.env" "$STATE/values-acr.yaml" \
  "$HERE/values-lab.yaml" "$K8S/values-base.yaml" "$K8S/values-aks.yaml" "$VM_USER@$IP:delivery/"
"${SSH[@]}" 'chmod 600 ~/delivery/secrets.env; ls ~/delivery ~/delivery/bundle'

echo "════ jump/00-tools.sh ════"; "${SSH[@]}" 'bash ~/delivery/00-tools.sh'
echo "════ jump/01-load-push.sh ════"; "${SSH[@]}" 'sg docker -c "bash ~/delivery/01-load-push.sh"'
scp -q -i "$SSH_KEY" "$VM_USER@$IP:delivery/push.tsv" "$STATE/push.tsv"
