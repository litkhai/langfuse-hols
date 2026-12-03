#!/usr/bin/env bash
# 01-infra.sh — every Azure resource Langfuse needs, private as a regulated customer would have it.
# Run from your workstation with `az login` done. Creates (README, "What gets created"):
#
#   1. resource group, VNet with four subnets
#   2. ACR Premium + private endpoint (public access: only $MY_IP, so the portal can list repositories)
#   3. Storage account (ZRS) + container + private endpoint (public access: only $MY_IP)
#   4. Azure Managed Redis Balanced_B5: NoCluster, NoEviction, TLS 10000, access keys, private endpoint only
#   5. PostgreSQL Flexible Server 17, General Purpose D2ds_v5, zone-redundant HA, VNet-integrated (no public)
#   6. jump VM (Ubuntu 24.04) with a system-assigned identity, SSH from $MY_IP only
#   7. private AKS: system pool + app pool + clickhouse pool (label/taint as values-base.yaml), ACR attached
#   8. roles for the jump VM identity: AcrPush on ACR, Cluster Admin on AKS
#
# The long ones (Redis, PostgreSQL, AKS) start with --no-wait and are awaited at the end.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; . "$HERE/env.sh"
MY_IP=${MY_IP:-$(curl -s https://api.ipify.org)}
t0=$(date +%s); step() { echo; echo "════ $1  (+$(( $(date +%s) - t0 ))s) ════"; }
sid() { az "$@" --query id -o tsv; }
have() { az "$@" -o none 2>/dev/null; }   # have <show command…>: the resource already exists (re-runs skip it)

step "1. resource group, VNet, subnets"
az group create -n "$RG" -l "$LOC" --tags $TAGS -o none
if ! have network vnet show -g "$RG" -n "$VNET"; then
az network vnet create -g "$RG" -n "$VNET" --address-prefixes "$VNET_CIDR" \
  --subnet-name "$SNET_AKS" --subnet-prefixes "$SNET_AKS_CIDR" -o none
az network vnet subnet create -g "$RG" --vnet-name "$VNET" -n "$SNET_PE" --address-prefixes "$SNET_PE_CIDR" -o none
az network vnet subnet create -g "$RG" --vnet-name "$VNET" -n "$SNET_JUMP" --address-prefixes "$SNET_JUMP_CIDR" -o none
az network vnet subnet create -g "$RG" --vnet-name "$VNET" -n "$SNET_PG" --address-prefixes "$SNET_PG_CIDR" \
  --delegations Microsoft.DBforPostgreSQL/flexibleServers -o none
fi
VNET_ID=$(sid network vnet show -g "$RG" -n "$VNET")
echo "  $VNET $VNET_CIDR: $SNET_AKS $SNET_AKS_CIDR, $SNET_PE $SNET_PE_CIDR, $SNET_JUMP $SNET_JUMP_CIDR, $SNET_PG $SNET_PG_CIDR (delegated)"

# private endpoint + private DNS zone linked to the VNet + zone group (the A record)
pe() {  # pe <name> <resource id> <group id> <zone>
  have network private-endpoint show -g "$RG" -n "pe-$1" && { echo "  pe-$1 exists"; return; }
  az network private-dns zone show -g "$RG" -n "$4" -o none 2>/dev/null || az network private-dns zone create -g "$RG" -n "$4" -o none
  az network private-dns link vnet show -g "$RG" -z "$4" -n "link-$VNET" -o none 2>/dev/null ||
    az network private-dns link vnet create -g "$RG" -z "$4" -n "link-$VNET" -v "$VNET_ID" -e false -o none
  az network private-endpoint create -g "$RG" -n "pe-$1" --vnet-name "$VNET" --subnet "$SNET_PE" \
    --private-connection-resource-id "$2" --group-id "$3" --connection-name "pec-$1" -o none
  az network private-endpoint dns-zone-group create -g "$RG" --endpoint-name "pe-$1" -n default \
    --private-dns-zone "$4" --zone-name "$(echo "$4" | tr . -)" -o none
  echo "  private endpoint pe-$1 → $3, zone $4"
}

step "2. ACR Premium + private endpoint"
have acr show -n "$ACR" || az acr create -g "$RG" -n "$ACR" --sku Premium --admin-enabled false --public-network-enabled true \
  --default-action Deny --tags $TAGS -o none
az acr network-rule add -n "$ACR" --ip-address "$MY_IP" -o none 2>/dev/null || true   # re-run: already there
pe acr "$(sid acr show -n "$ACR")" registry privatelink.azurecr.io

step "3. Storage account (ZRS), container, private endpoint"
have storage account show -g "$RG" -n "$SA" || az storage account create -g "$RG" -n "$SA" -l "$LOC" --sku Standard_ZRS --kind StorageV2 --min-tls-version TLS1_2 \
  --allow-blob-public-access false --default-action Deny --tags $TAGS -o none
az storage account network-rule add -g "$RG" --account-name "$SA" --ip-address "$MY_IP" -o none 2>/dev/null || true
SA_KEY=$(az storage account keys list -g "$RG" -n "$SA" --query '[0].value' -o tsv)
printf '%s' "$SA_KEY" > "$STATE/storage-key"; chmod 600 "$STATE/storage-key"
for _ in $(seq 1 12); do  # the network rule takes a moment to apply
  az storage container create --account-name "$SA" --account-key "$SA_KEY" -n "$CONTAINER" -o none 2>/dev/null && break; sleep 10
done
az storage container show --account-name "$SA" --account-key "$SA_KEY" -n "$CONTAINER" --query name -o tsv
pe blob "$(sid storage account show -g "$RG" -n "$SA")" blob privatelink.blob.core.windows.net

step "4. Azure Managed Redis cluster (starts, --no-wait; the database follows once it runs)"
# With --no-wait, `create` fails on its database ("The cluster is not yet running", 2026-12-03): create the
# cluster alone here and the database at the end.
have redisenterprise show -g "$RG" -n "$REDIS" || az redisenterprise create -g "$RG" -n "$REDIS" -l "$LOC" --sku "$REDIS_SKU" \
  --minimum-tls-version 1.2 --public-network-access Disabled --no-database --tags $TAGS --no-wait -o none

step "5. PostgreSQL Flexible Server (starts in the background)"
[ -f "$STATE/pg-password" ] || { openssl rand -base64 30 | tr -d '/+=' | cut -c1-28 > "$STATE/pg-password"; chmod 600 "$STATE/pg-password"; }
# The zone is created first and passed by id: by name, azure-cli 2.94 refused both "<server>.private.postgres…"
# and "langfuse.private.postgres…" with PrivateDnsZoneNameNotValid (2026-12-03).
have network private-dns zone show -g "$RG" -n privatelink.postgres.database.azure.com ||
  az network private-dns zone create -g "$RG" -n privatelink.postgres.database.azure.com -o none
have network private-dns link vnet show -g "$RG" -z privatelink.postgres.database.azure.com -n "link-$VNET" ||
  az network private-dns link vnet create -g "$RG" -z privatelink.postgres.database.azure.com -n "link-$VNET" -v "$VNET_ID" -e false -o none
PG_ZONE_ID=$(sid network private-dns zone show -g "$RG" -n privatelink.postgres.database.azure.com)
pg_create() {
  have postgres flexible-server show -g "$RG" -n "$PG" && return
  az postgres flexible-server create -g "$RG" -n "$PG" -l "$LOC" --tier GeneralPurpose --sku-name "$PG_SKU" \
    --version "$PG_VERSION" --storage-size "$PG_STORAGE" --storage-auto-grow Enabled --zonal-resiliency Enabled \
    --vnet "$VNET" --subnet "$SNET_PG" --private-dns-zone "$PG_ZONE_ID" \
    --admin-user "$PG_USER" --admin-password "$(cat "$STATE/pg-password")" --tags $TAGS --yes -o none
}
# `flexible-server create` has no --no-wait, and --database-name is for elastic clusters only (azure-cli 2.94):
# run it in the background, create the database `langfuse` once it is up. The private DNS zone must not be
# "<server name>.private.postgres.database.azure.com" (PrivateDnsZoneNameNotValid, 2026-12-03).
pg_create > "$STATE/pg-create.log" 2>&1 &
PG_PID=$!

step "6. jump VM"
[ -f "$SSH_KEY" ] || ssh-keygen -q -t ed25519 -N '' -C langfuse-aks-lab -f "$SSH_KEY"
if ! have vm show -g "$RG" -n "$VM"; then
az network nsg create -g "$RG" -n nsg-jump -o none
az network nsg rule create -g "$RG" --nsg-name nsg-jump -n ssh-from-workstation --priority 100 --access Allow \
  --protocol Tcp --direction Inbound --source-address-prefixes "$MY_IP/32" --destination-port-ranges 22 -o none
az vm create -g "$RG" -n "$VM" --image Ubuntu2404 --size "$VM_SIZE" --admin-username "$VM_USER" \
  --ssh-key-values "$SSH_KEY.pub" --vnet-name "$VNET" --subnet "$SNET_JUMP" --nsg nsg-jump \
  --public-ip-sku Standard --os-disk-size-gb 128 --assign-identity '[system]' --tags $TAGS -o none
fi
echo "  $VM: $(az vm show -d -g "$RG" -n "$VM" --query publicIps -o tsv) (SSH from $MY_IP only)"

step "7. private AKS (system pool), then app and clickhouse pools"
have aks show -g "$RG" -n "$AKS" || az aks create -g "$RG" -n "$AKS" -l "$LOC" --tier free --kubernetes-version "$AKS_VERSION" \
  --network-plugin azure --network-plugin-mode overlay --vnet-subnet-id "$(sid network vnet subnet show -g "$RG" --vnet-name "$VNET" -n "$SNET_AKS")" \
  --enable-private-cluster --enable-managed-identity --no-ssh-key --zones 1 2 3 \
  --nodepool-name system --node-count "$SYS_COUNT" --node-vm-size "$SYS_SIZE" --nodepool-taints CriticalAddonsOnly=true:NoSchedule \
  --attach-acr "$ACR" --enable-app-routing --tags $TAGS -o none
have aks nodepool show -g "$RG" --cluster-name "$AKS" -n app || az aks nodepool add -g "$RG" --cluster-name "$AKS" -n app --mode User --node-count "$APP_COUNT" --node-vm-size "$APP_SIZE" \
  --zones 1 2 3 --labels workload=app -o none & P1=$!
have aks nodepool show -g "$RG" --cluster-name "$AKS" -n clickhouse || az aks nodepool add -g "$RG" --cluster-name "$AKS" -n clickhouse --mode User --node-count "$CH_COUNT" --node-vm-size "$CH_SIZE" \
  --zones 1 2 3 --labels workload=clickhouse --node-taints dedicated=clickhouse:NoSchedule -o none & P2=$!
wait $P1 $P2   # not a bare `wait`: that would also reap the PostgreSQL job
az aks nodepool list -g "$RG" --cluster-name "$AKS" --query '[].[name,count,vmSize,mode]' -o tsv

step "8. roles for the jump VM identity"
VM_MI=$(az vm show -g "$RG" -n "$VM" --query identity.principalId -o tsv)
az role assignment create --assignee-object-id "$VM_MI" --assignee-principal-type ServicePrincipal \
  --role AcrPush --scope "$(sid acr show -n "$ACR")" -o none
az role assignment create --assignee-object-id "$VM_MI" --assignee-principal-type ServicePrincipal \
  --role "Azure Kubernetes Service Cluster Admin Role" --scope "$(sid aks show -g "$RG" -n "$AKS")" -o none
echo "  AcrPush on $ACR, Cluster Admin on $AKS"

step "wait: Redis, PostgreSQL"
wait "$PG_PID" || { grep -v Warning "$STATE/pg-create.log"; exit 1; }
have postgres flexible-server db show -g "$RG" -s "$PG" -n langfuse || az postgres flexible-server db create -g "$RG" -s "$PG" -n langfuse -o none
az postgres flexible-server show -g "$RG" -n "$PG" --query '{version:version,sku:sku.name,ha:highAvailability.mode,haState:highAvailability.state,network:network.publicNetworkAccess,fqdn:fullyQualifiedDomainName}' -o tsv
until [ "$(az redisenterprise show -g "$RG" -n "$REDIS" --query resourceState -o tsv)" = Running ]; do sleep 30; done
have redisenterprise database show -g "$RG" --cluster-name "$REDIS" || az redisenterprise database create -g "$RG" \
  --cluster-name "$REDIS" --clustering-policy NoCluster --eviction-policy NoEviction --port 10000 \
  --client-protocol Encrypted --access-keys-auth Enabled -o none
az redisenterprise database show -g "$RG" --cluster-name "$REDIS" \
  --query '{port:port,clusteringPolicy:clusteringPolicy,evictionPolicy:evictionPolicy,clientProtocol:clientProtocol,accessKeys:accessKeysAuthentication}' -o tsv
pe redis "$(sid redisenterprise show -g "$RG" -n "$REDIS")" redisEnterprise privatelink.redis.azure.net
az redisenterprise database list-keys -g "$RG" --cluster-name "$REDIS" --query primaryKey -o tsv > "$STATE/redis-key"; chmod 600 "$STATE/redis-key"

step "done"
az resource list -g "$RG" --query '[].[type,name]' -o tsv | sort
