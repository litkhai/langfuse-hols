#!/usr/bin/env bash
# jump/00-tools.sh — on the jump VM: Docker, Azure CLI, kubectl + kubelogin, helm; sign in with the VM's
# managed identity (no password, no key) and get the private AKS cluster's admin kubeconfig.
# A jump host with no internet would get these tools as files too; this one has outbound internet.
set -euo pipefail
. "$(dirname "$0")/lab.env"
if ! command -v docker >/dev/null; then sudo apt-get update -qq && sudo apt-get install -y -qq docker.io jq >/dev/null; sudo usermod -aG docker "$USER"; fi
command -v az >/dev/null || curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash >/dev/null
command -v kubectl >/dev/null || sudo az aks install-cli >/dev/null 2>&1
command -v helm >/dev/null || curl -fsSL https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash >/dev/null
az login --identity -o none
az aks get-credentials -g "$RG" -n "$AKS" --admin --overwrite-existing -o none
echo "docker $(sudo docker version --format '{{.Server.Version}}'), az $(az version --query '"azure-cli"' -o tsv), kubectl $(kubectl version --client -o json | jq -r .clientVersion.gitVersion), helm $(helm version --short)"
kubectl get nodes -L workload -L topology.kubernetes.io/zone
