#!/usr/bin/env bash
# jump/01-load-push.sh — the receiver side, on the jump VM: check the files against SHA256SUMS, load each
# image with `docker load`, tag it as <acr>/<source reference>, push it to ACR through its private
# endpoint, and push the three charts as OCI artifacts. Records the pushed digests (results/push.tsv).
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"; . "$D/lab.env"; B="$D/bundle"
echo "════ 1. sha256 of the delivered files ════"
(cd "$B" && sha256sum -c SHA256SUMS | sed 's/^/  /')
echo "════ 2. ACR login (managed identity) via the private endpoint ════"
echo "  $ACR_LOGIN_SERVER → $(getent hosts "$ACR_LOGIN_SERVER" | awk '{print $1}') (private IP expected)"
az acr login -n "$ACR" -o none
TOKEN=$(az acr login -n "$ACR" --expose-token --query accessToken -o tsv 2>/dev/null)
echo "$TOKEN" | helm registry login "$ACR_LOGIN_SERVER" --username 00000000-0000-0000-0000-000000000000 --password-stdin >/dev/null
echo "════ 3. docker load → tag → push ════"
: > "$D/push.tsv"
while IFS=$'\t' read -r ref file src_digest _; do
  t0=$(date +%s)
  loaded=$(docker load -i "$B/$file" | sed -n 's/^Loaded image: //p' | tail -1)
  dst="$ACR_LOGIN_SERVER/$ref"
  docker tag "$loaded" "$dst"
  pushed=$(docker push "$dst" | sed -n 's/.*digest: \(sha256:[0-9a-f]*\).*/\1/p')
  id=$(docker image inspect "$loaded" --format '{{.Id}}')
  same=$([ "$pushed" = "$src_digest" ] && echo same || echo differs)
  printf '%s\t%s\t%s\t%s\t%s\t%ss\n' "$ref" "$src_digest" "$pushed" "$same" "$id" "$(( $(date +%s) - t0 ))" >> "$D/push.tsv"
  echo "  $ref: source amd64 $src_digest | pushed $pushed ($same) | image ID $id"
done < "$B/images.tsv"
echo "════ 4. charts → oci://$ACR_LOGIN_SERVER/charts ════"
for c in "$B"/charts/*.tgz; do helm push "$c" "oci://$ACR_LOGIN_SERVER/charts" 2>&1 | sed -n 's/^Pushed: /  pushed /p;s/^Digest: /    digest /p'; done
echo "════ 5. what ACR holds ════"
az acr repository list -n "$ACR" -o tsv | sed 's/^/  /'
