# env.sh — sourced by every script of this lab. Names, region and sizes; it creates nothing.
# Every name with a suffix must be globally unique (ACR, storage, Redis, PostgreSQL): the suffix is made
# once per checkout and kept in .state/suffix (gitignored), with every generated secret.
HERE="${HERE:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}"
STATE="$HERE/.state"; mkdir -p "$STATE"; chmod 700 "$STATE"
[ -f "$STATE/suffix" ] || openssl rand -hex 3 > "$STATE/suffix"
SFX=$(cat "$STATE/suffix")
export PYTHONWARNINGS=ignore              # azure-cli 2.94 on Python 3.14 prints SyntaxWarnings

LOC=koreacentral
RG=rg-langfuse-aks-lab
TAGS="purpose=langfuse-aks-lab delete-after=${DELETE_AFTER:-$(date -v+1d +%F 2>/dev/null || date -d tomorrow +%F)}"

VNET=vnet-langfuse;      VNET_CIDR=10.40.0.0/16
SNET_AKS=snet-aks;       SNET_AKS_CIDR=10.40.0.0/20      # nodes (Azure CNI overlay: pods use 10.244.0.0/16)
SNET_PE=snet-pe;         SNET_PE_CIDR=10.40.16.0/24      # private endpoints: ACR, Blob, Redis
SNET_JUMP=snet-jump;     SNET_JUMP_CIDR=10.40.17.0/24    # jump host
SNET_PG=snet-pg;         SNET_PG_CIDR=10.40.18.0/24      # PostgreSQL Flexible Server (delegated)

ACR=acrlangfuse$SFX                       # Premium: private endpoint
SA=salangfuse$SFX;       CONTAINER=langfuse
REDIS=redis-langfuse-$SFX; REDIS_SKU=Balanced_B5           # 6 GB, HA on by default
PG=pg-langfuse-$SFX;     PG_SKU=Standard_D2ds_v5; PG_VERSION=17; PG_STORAGE=128; PG_USER=langfuse
AKS=aks-langfuse;        AKS_VERSION=${AKS_VERSION:-1.36.5}
SYS_SIZE=Standard_D2s_v5;  SYS_COUNT=1    # production: 2+ (README)
APP_SIZE=Standard_D8s_v5;  APP_COUNT=3    # D4s_v5 fits 3 of the 4 web/worker pods at the HPA minimum (2026-12-03)
CH_SIZE=Standard_D8s_v5;   CH_COUNT=3
VM=vm-jump;              VM_SIZE=Standard_D2s_v5; VM_USER=azureuser
SSH_KEY="$STATE/id_ed25519"
