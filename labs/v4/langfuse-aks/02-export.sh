#!/usr/bin/env bash
# 02-export.sh — the sender side: every image of images.txt as one linux/amd64 file in `docker save`
# format (docker-archive, made with skopeo so no Docker daemon is needed), every chart as a .tgz, and
# SHA256SUMS for the receiver. Each tar is gzipped (`docker load` reads .tar.gz): 3.0 GB → 0.95 GB on 2026-12-03. Output: .state/bundle/ (gitignored). Needs skopeo, helm, shasum.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; . "$HERE/env.sh"
B="$STATE/bundle"; rm -rf "$B"; mkdir -p "$B/images" "$B/charts"
: > "$B/images.tsv"
while read -r kind ref _; do
  [ "$kind" = image ] || continue
  f="$(echo "${ref#*/}" | tr '/:' '__').tar"
  pd=$(skopeo inspect --raw "docker://$ref" | python3 -c 'import sys,json;d=json.load(sys.stdin);print(next(m["digest"] for m in d.get("manifests",[]) if m["platform"]["os"]=="linux" and m["platform"]["architecture"]=="amd64") if "manifests" in d else "")')
  skopeo copy -q --override-os linux --override-arch amd64 "docker://$ref" "docker-archive:$B/images/$f:$ref"
  sz() { stat -f %z "$1" 2>/dev/null || stat -c %s "$1"; }
  t=$(sz "$B/images/$f"); gzip -6 "$B/images/$f"; g=$(sz "$B/images/$f.gz")
  printf '%s\t%s\t%s\t%s\t%s\n' "$ref" "images/$f.gz" "$pd" "$t" "$g" >> "$B/images.tsv"
  echo "  $ref → images/$f.gz (tar $((t/1000000)) MB, gzip $((g/1000000)) MB), amd64 manifest $pd"
done < "$HERE/images.txt"
helm repo add langfuse https://langfuse.github.io/langfuse-k8s >/dev/null 2>&1 || true; helm repo update langfuse >/dev/null
helm pull langfuse/langfuse --version 2.3.2 -d "$B/charts"
helm pull oci://ghcr.io/clickhouse/clickhouse-operator-helm --version 0.0.8 -d "$B/charts" 2>/dev/null
helm pull oci://quay.io/jetstack/charts/cert-manager --version v1.20.2 -d "$B/charts" 2>/dev/null
(cd "$B" && shasum -a 256 images/*.tar.gz charts/*.tgz > SHA256SUMS)
echo; ls -la "$B/charts"; du -sh "$B/images" "$B"; wc -l < "$B/SHA256SUMS"
