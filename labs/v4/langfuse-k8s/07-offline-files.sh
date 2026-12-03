#!/usr/bin/env bash
# 07-offline-files.sh — images delivered as FILES (a regulated customer on AKS + ACR: no node reaches a public
# registry; images arrive as files, someone loads them on a jump host and pushes them to ACR). Two halves:
#
#   ./07-offline-files.sh export      SENDER, with internet. Every image of $IMAGES, linux/amd64 only, as files
#                                     five ways (docker: each in an empty Docker daemon of its own, docker:29-dind):
#       docker-ctr/      docker pull --platform linux/amd64 + docker save --platform linux/amd64, containerd image store
#       docker-classic/  the same on the classic overlay2 store (a Docker host that was upgraded, not installed fresh)
#       skopeo-oci/      skopeo copy --override-os linux --override-arch amd64 docker://… oci-archive:…
#       skopeo-oci-pd/   the same with --preserve-digests (and on the receiver): Docker v2 manifests stay Docker v2
#       skopeo-darchive/ the same to docker-archive:…
#     EXPORT_ONLY=<skopeo method> redoes only that folder (the source digests and other files are kept).
#     Per image: the source index digest, the linux/amd64 platform manifest digest (from `skopeo inspect --raw` on
#     the index, not the index digest), its compressed size; per file: size and sha256 (SHA256SUMS in each folder,
#     what the receiver checks). Written to .offline-files/ (gitignored, several GB).
#
#   OFFLINE_FILES=1 ./05-private-registry.sh   RECEIVER: 05 calls `./07-offline-files.sh receive` in place of its
#                                     crane mirroring, once the registry is up. The jump host has NO internet: an
#                                     `--internal` Docker network whose only other member is the registry.
#       1. shasum -c of every file
#       2. two empty jump-host daemons (docker:29-dind): containerd store and classic store; skopeo in a container
#       3. docker load + docker tag + docker push (each docker folder × each jump host); skopeo copy archive → registry
#       4. pushed manifest digest vs the source platform digest, per image and per method; config digest too
#     The copies of $INSTALL_METHOD go to <registry>/<source reference>, which the install pulls; every other method
#     to <registry>/files/<method>/<source reference>, for the comparison only. The install method's rows go to
#     .private-registry/mirrored.tsv, which 06-private-registry-checks.sh compares the pods' imageIDs with.
#
#   ./07-offline-files.sh clean       remove the files, the jump hosts and their network
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CHART_VERSION="${CHART_VERSION:-2.3.2}"      # → IMAGES=private-registry-images-2.3.2.txt (private-registry.inc.sh)
. "$HERE/private-registry.inc.sh"
INSTALL_METHOD="${INSTALL_METHOD:-skopeo-oci-pd}"
FILES="$HERE/.offline-files"
DIND_IMAGE=docker.io/library/docker:29-dind
SKOPEO_IMAGE=quay.io/skopeo/stable:v1.24.1
JUMP_NET=langfuse-k8s-jumphost
OS=linux; ARCH=amd64
SENDERS="docker-ctr docker-classic"; RECEIVERS="ctr classic"; SKOPEOS="skopeo-oci skopeo-oci-pd skopeo-darchive"
METHODS="$SENDERS $SKOPEOS"   # the five file folders
skopeo_args() {  # skopeo_args <method> → transport and flags for that folder
  case "$1" in skopeo-oci) echo oci-archive ;; skopeo-oci-pd) echo "oci-archive --preserve-digests" ;; skopeo-darchive) echo docker-archive ;; esac
}
fname() { echo "$1" | tr '/:' '__'; }   # docker.io/clickhouse/clickhouse-server:26.8.36.3 → docker.io_clickhouse_clickhouse-server_26.8.36.3
images() { awk '$1 == "image" {print $2}' "$IMAGES"; }
ROWS=""; FAILS=0
row() {  # row <check> <expected> <observed> <ok:0|1>
  local res=PASS; [ "$4" = 1 ] || { res=FAIL; FAILS=$((FAILS+1)); }
  printf -v ROWS '%s%s\t%s\t%s\t%s\n' "$ROWS" "$1" "$2" "$3" "$res"
  echo "  $res  $1 | expected: $2 | observed: $3"
}
summary() {
  echo; echo "════ Summary ════"; printf '%s' "$ROWS" | column -t -s $'\t'; echo
  if [ "$FAILS" = 0 ]; then echo "✅ all $(printf '%s' "$ROWS" | grep -vc $'\tINFO$') checks passed (INFO rows: measured, not judged)"; else echo "✗ $FAILS check(s) failed"; return 1; fi
}
dind() {  # dind <container> <containerd-snapshotter true|false> <network> [docker run args…] → an empty daemon
  local name="$1" snap="$2" net="$3"; shift 3
  docker rm -f -v "$name" >/dev/null 2>&1 || true
  mkdir -p "$FILES/.daemon"; printf '{"features":{"containerd-snapshotter":%s}}\n' "$snap" > "$FILES/.daemon/$name.json"
  docker run -d --privileged --name "$name" --network "$net" -v "$FILES/.daemon/$name.json:/etc/docker/daemon.json:ro" "$@" "$DIND_IMAGE" >/dev/null
  for _ in $(seq 1 60); do docker exec "$name" docker info >/dev/null 2>&1 && return; sleep 1; done
  echo "✗ $name did not start"; docker logs --tail 20 "$name"; return 1
}
store() { docker exec "$1" docker info --format '{{.ServerVersion}} {{.Driver}}{{range .DriverStatus}}{{if eq (index . 0) "driver-type"}} ({{index . 1}}){{end}}{{end}}, {{.Images}} images'; }
sha() { shasum -a 256 "$1" | cut -d' ' -f1; }
bytes() { stat -f %z "$1" 2>/dev/null || stat -c %s "$1"; }

# ───────────────────────────────────────── sender ─────────────────────────────────────────
do_export() {
  command -v skopeo >/dev/null || { echo "✗ please install skopeo"; exit 1; }
  local redo="${EXPORT_ONLY:-$METHODS}" m
  mkdir -p "$FILES"; for m in $redo; do rm -rf "${FILES:?}/$m"; mkdir -p "$FILES/$m"; done
  local T="$FILES/source.tsv"
  if [ -n "${EXPORT_ONLY:-}" ]; then echo "  EXPORT_ONLY=$EXPORT_ONLY: source digests and the other folders kept"; else
  printf 'source\tindex_digest\tplatform_digest\tplatform_bytes\tconfig_digest\n' > "$T"
  echo "════ 1. Source digests: index and the $OS/$ARCH platform manifest ($(images | wc -l | tr -d ' ') images) ════"
  local src raw idx pd pm size cfg
  for src in $(images); do
    raw=$(mktemp); skopeo inspect --raw "docker://$src" > "$raw"; idx="sha256:$(sha "$raw")"
    if jq -e '.manifests' "$raw" >/dev/null; then
      pd=$(jq -r --arg o "$OS" --arg a "$ARCH" '[.manifests[] | select(.platform.os == $o and .platform.architecture == $a)][0].digest' "$raw")
      pm=$(skopeo inspect --raw "docker://${src%:*}@$pd")
    else pd="$idx"; pm=$(cat "$raw"); fi
    size=$(echo "$pm" | jq '.config.size + ([.layers[].size] | add)'); cfg=$(echo "$pm" | jq -r .config.digest); rm -f "$raw"
    printf '%s\t%s\t%s\t%s\t%s\n' "$src" "$idx" "$pd" "$size" "$cfg" >> "$T"
    printf '  %-56s index %s  %s/%s %s  %s MB\n' "$src" "${idx:7:12}" "$OS" "$ARCH" "${pd:7:12}" "$((size / 1000000))"
  done

  echo "════ 2. docker pull --platform $OS/$ARCH + docker save, one empty daemon per image store ════"
  for m in $SENDERS; do
    local snap=true; [ "$m" = docker-classic ] && snap=false
    local d="lfk-send-$m"; dind "$d" "$snap" bridge -v "$FILES/$m:/out"
    echo "  $m: Docker $(store "$d")"
    local t0=$SECONDS
    for src in $(images); do
      docker exec "$d" docker pull -q --platform "$OS/$ARCH" "$src" >/dev/null
      docker exec "$d" docker save --platform "$OS/$ARCH" -o "/out/$(fname "$src").tar" "$src" 2>"$FILES/$m/.err" ||
        { echo "    $src: save --platform failed ($(head -c 120 "$FILES/$m/.err")), saving without it"
          docker exec "$d" docker save -o "/out/$(fname "$src").tar" "$src"; }
      printf '%s\t%s\n' "$src" "$(docker exec "$d" docker image inspect --format '{{.Id}}' "$src")" >> "$FILES/$m/image-ids.tsv"
    done
    echo "  $m: $(images | wc -l | tr -d ' ') files in $((SECONDS - t0)) s"
    docker rm -f -v "$d" >/dev/null
  done
  fi

  echo "════ 3. skopeo copy --override-os $OS --override-arch $ARCH → oci-archive (± --preserve-digests), docker-archive ════"
  local t0 tr fl
  for m in $SKOPEOS; do
    case " $redo " in *" $m "*) ;; *) continue ;; esac
    t0=$SECONDS; read -r tr fl <<< "$(skopeo_args "$m")"
    for src in $(images); do
      skopeo copy -q ${fl:+$fl} --override-os "$OS" --override-arch "$ARCH" "docker://$src" "$tr:$FILES/$m/$(fname "$src").tar:$src"
    done
    echo "  $m (skopeo $(skopeo --version | awk '{print $3}') ${fl:+$fl }→ $tr): $(images | wc -l | tr -d ' ') files in $((SECONDS - t0)) s"
  done

  echo "════ 4. Sizes and sha256 (SHA256SUMS per folder: what travels with the files) ════"
  local F="$FILES/files.tsv"; printf 'method\tsource\tfile\tbytes\tsha256\n' > "$F"
  for m in $METHODS; do
    ( cd "$FILES/$m" && shasum -a 256 ./*.tar | sed 's# \./# #' > SHA256SUMS )
    local tot=0 f
    for src in $(images); do
      f="$FILES/$m/$(fname "$src").tar"; printf '%s\t%s\t%s\t%s\t%s\n' "$m" "$src" "$(basename "$f")" "$(bytes "$f")" "$(sha "$f")" >> "$F"
      tot=$((tot + $(bytes "$f")))
    done
    printf '  %-16s %3s files  %6s MB\n' "$m" "$(images | wc -l | tr -d ' ')" "$((tot / 1000000))"
  done
  local n; n=$(awk -F'\t' 'NR > 1' "$F" | wc -l | tr -d ' ')
  local want=$(( $(images | wc -l) * $(echo $METHODS | wc -w) ))
  row "files written ($(echo $METHODS | wc -w | tr -d ' ') methods × $(images | wc -l | tr -d ' ') images)" "$want" "$n" "$([ "$n" = "$want" ] && echo 1 || echo 0)"
  summary
  echo "Next (receiver): OFFLINE_FILES=1 CHART_VERSION=2.3.2 ./05-private-registry.sh"
}

# ───────────────────────────────────────── receiver ─────────────────────────────────────────
head_digest() {  # head_digest <repo path>:<tag> → "<digest> <media type> <config digest>" as the registry serves it
  local p="${1%:*}" t="${1##*:}" acc h d mt cfg
  acc='application/vnd.oci.image.index.v1+json,application/vnd.docker.distribution.manifest.list.v2+json,application/vnd.oci.image.manifest.v1+json,application/vnd.docker.distribution.manifest.v2+json'
  h=$(curl -sfI --cacert "$CA_FILE" -u "$REG_USER:$(cat "$STATE/password")" -H "Accept: $acc" "https://$HELM_HOST/v2/$p/manifests/$t")
  d=$(echo "$h" | awk -F': ' 'tolower($1) == "docker-content-digest" {print $2}' | tr -d '\r')
  mt=$(echo "$h" | awk -F': ' 'tolower($1) == "content-type" {print $2}' | tr -d '\r')
  cfg=$(curl -sf --cacert "$CA_FILE" -u "$REG_USER:$(cat "$STATE/password")" -H "Accept: $acc" "https://$HELM_HOST/v2/$p/manifests/$d" | jq -r '.config.digest // "index"')
  echo "$d ${mt##*/} $cfg"
}
dest() {  # dest <method> <source> → where this method's copy goes
  if [ "$1" = "$INSTALL_METHOD" ]; then echo "$REG_HOST/$2"; else echo "$REG_HOST/files/$1/$2"; fi
}
do_receive() {
  [ -f "$FILES/source.tsv" ] || { echo "✗ no files: ./07-offline-files.sh export first"; exit 1; }
  docker ps --format '{{.Names}}' | grep -qx "$REG_CONTAINER" || { echo "✗ registry not running: run OFFLINE_FILES=1 ./05-private-registry.sh"; exit 1; }
  echo "════ R1. sha256 of every file against SHA256SUMS (what the sender sent along) ════"
  local m n bad
  for m in $METHODS; do
    n=$(cd "$FILES/$m" && shasum -a 256 -c SHA256SUMS 2>&1 | grep -c ': OK$' || true); bad=$(cd "$FILES/$m" && shasum -a 256 -c SHA256SUMS 2>&1 | grep -vc ': OK$' || true)
    row "sha256 $m" "$(images | wc -l | tr -d ' ') OK" "$n OK, $bad not" "$([ "$bad" = 0 ] && echo 1 || echo 0)"
  done

  echo "════ R2. Jump hosts on --internal network $JUMP_NET (registry only, no internet) ════"
  docker network inspect "$JUMP_NET" >/dev/null 2>&1 || docker network create --internal "$JUMP_NET" >/dev/null
  docker network connect --alias "$REG_HOST" "$JUMP_NET" "$REG_CONTAINER" 2>/dev/null || true
  local r d o
  for r in $RECEIVERS; do
    local snap=true; [ "$r" = classic ] && snap=false
    d="lfk-jump-$r"
    dind "$d" "$snap" "$JUMP_NET" -v "$FILES:/files:ro" -v "$CA_FILE:/etc/docker/certs.d/$REG_HOST/ca.crt:ro"
    o=$(store "$d"); echo "  $d: Docker $o"
    case "$o" in *", 0 images") ok=1 ;; *) ok=0 ;; esac; row "jump host $r: empty image store" "0 images" "${o##*, }" $ok
    docker exec -i "$d" docker login -u "$REG_USER" --password-stdin "$REG_HOST" < "$STATE/password" >/dev/null 2>&1 ||
      { echo "✗ docker login on $d failed"; exit 1; }
  done
  o=$(docker exec lfk-jump-ctr sh -c 'wget -T 5 -q -O /dev/null https://registry-1.docker.io/v2/ 2>&1 || true; wget -T 5 -q -O /dev/null https://1.1.1.1/ 2>&1 || true' | tr '\n' ' ')
  case "$o" in *"bad address"*) ok=1 ;; *) ok=0 ;; esac
  row "jump host reaches the internet" "no (DNS fails, no route)" "$(echo "$o" | grep -oE 'bad address|unreachable|timed out' | sort -u | paste -sd, -)" $ok
  # busybox wget cannot take a CA file; TLS trust through the lab CA is what docker login / push below prove
  o=$(docker exec lfk-jump-ctr sh -c "wget -q -O /dev/null --no-check-certificate https://$REG_HOST/v2/ 2>&1 || true")
  case "$o" in *401*|*nauthorized*) ok=1 ;; *) ok=0 ;; esac; row "jump host reaches the registry" "401 (login needed)" "$(echo "$o" | grep -oE '[0-9]{3} [A-Za-z]+' | head -1)" $ok

  echo "════ R3. Load and push: docker load + tag + push; skopeo copy archive → registry ════"
  local R="$FILES/received.tsv"; printf 'method\tsource\tdestination\tpushed_digest\tmedia_type\tconfig_digest\tseconds\n' > "$R"
  local src dst t0 sender
  for sender in $SENDERS; do for r in $RECEIVERS; do
    m="$sender-to-$r"; d="lfk-jump-$r"; t0=$SECONDS
    for src in $(images); do
      dst=$(dest "$m" "$src")
      docker exec "$d" docker load -q -i "/files/$sender/$(fname "$src").tar" >/dev/null
      docker exec "$d" docker tag "$src" "$dst"
      docker exec "$d" docker push -q "$dst" >/dev/null
      printf '%s\t%s\t%s\t%s\t%s\n' "$m" "$src" "$dst" "$(head_digest "${dst#"$REG_HOST/"}" | tr ' ' '\t')" "-" >> "$R"
    done
    echo "  $m: $(images | wc -l | tr -d ' ') images loaded and pushed in $((SECONDS - t0)) s"
    docker exec "$d" sh -c 'docker image rm -f $(docker image ls -q) >/dev/null 2>&1; docker image prune -af >/dev/null' || true
  done; done
  local tr fl
  for m in $SKOPEOS; do
    t0=$SECONDS; read -r tr fl <<< "$(skopeo_args "$m")"
    for src in $(images); do
      dst=$(dest "$m" "$src")
      docker run --rm --network "$JUMP_NET" -v "$FILES:/files:ro" -v "$STATE/ca:/certs:ro" -v "$STATE/docker:/auth:ro" "$SKOPEO_IMAGE" \
        copy -q ${fl:+$fl} --dest-cert-dir /certs --dest-authfile /auth/config.json "$tr:/files/$m/$(fname "$src").tar" "docker://$dst" >/dev/null
      printf '%s\t%s\t%s\t%s\t%s\n' "$m" "$src" "$dst" "$(head_digest "${dst#"$REG_HOST/"}" | tr ' ' '\t')" "-" >> "$R"
    done
    echo "  $m: $(images | wc -l | tr -d ' ') archives copied in $((SECONDS - t0)) s"
  done

  echo "════ R4. Pushed digest vs source $OS/$ARCH platform digest, per method ════"
  local S="$FILES/source.tsv" C="$FILES/compare.tsv"
  awk -F'\t' 'NR == FNR {if (FNR > 1) {pd[$1] = $3; cfg[$1] = $5}; next} FNR > 1 {
      printf "%s\t%s\t%s\t%s\t%s\t%s\t%s\n", $1, $2, pd[$2], $4, ($4 == pd[$2] ? "kept" : "changed"), $5, ($6 == cfg[$2] ? "same" : "different")}' \
    "$S" "$R" > "$C"
  printf '  %-26s %-8s %-8s %s\n' method digest config "media type of the pushed manifest"
  for m in $(cut -f1 "$C" | awk '!s[$0]++'); do
    local k c t mts
    t=$(awk -F'\t' -v m="$m" '$1 == m' "$C" | wc -l | tr -d ' ')
    k=$(awk -F'\t' -v m="$m" '$1 == m && $5 == "kept"' "$C" | wc -l | tr -d ' ')
    c=$(awk -F'\t' -v m="$m" '$1 == m && $7 == "same"' "$C" | wc -l | tr -d ' ')
    mts=$(awk -F'\t' -v m="$m" '$1 == m {print $6}' "$C" | sort | uniq -c | awk '{printf "%s%s×%s", (NR>1?", ":""), $1, $2}')
    printf '  %-26s %2s/%-5s %2s/%-5s %s\n' "$m" "$k" "$t" "$c" "$t" "$mts"
    printf -v ROWS '%s%s\t%s\t%s\t%s\n' "$ROWS" "digest kept: $m" "measured" "$k of $t kept, config same $c of $t" "INFO"
  done
  # 06-private-registry-checks.sh compares every pod's imageID with column 3 (the source platform digest).
  awk -F'\t' -v m="$INSTALL_METHOD" -v r="$REG_HOST/" '$1 == m {printf "%s\t%s%s\t%s\t%s\n", $2, r, $2, $3, $4}' "$C" >> "$STATE/mirrored.tsv"
  k=$(awk -F'\t' -v m="$INSTALL_METHOD" '$1 == m && $5 == "kept"' "$C" | wc -l | tr -d ' ')
  row "install method $INSTALL_METHOD at $REG_HOST/<source>: digest = source platform digest" "$(images | wc -l | tr -d ' ') of $(images | wc -l | tr -d ' ')" "$k of $(images | wc -l | tr -d ' ')" "$([ "$k" = "$(images | wc -l | tr -d ' ')" ] && echo 1 || echo 0)"
  for r in $RECEIVERS; do docker rm -f -v "lfk-jump-$r" >/dev/null; done
  summary
}

do_clean() {
  for c in lfk-send-docker-ctr lfk-send-docker-classic lfk-jump-ctr lfk-jump-classic; do docker rm -f -v "$c" >/dev/null 2>&1 || true; done
  docker network disconnect "$JUMP_NET" "$REG_CONTAINER" >/dev/null 2>&1 || true
  docker network rm "$JUMP_NET" >/dev/null 2>&1 || true
  rm -rf "${FILES:?}"; echo "  removed $FILES, the jump hosts and $JUMP_NET"
}

case "${1:-}" in
  export) do_export ;; receive) do_receive ;; clean) do_clean ;;
  *) echo "usage: $0 export | receive | clean"; exit 2 ;;
esac
