#!/usr/bin/env bash
# 10-export.sh — exports on Langfuse >= 4.95.0, on a compose project of its own (langfuse-hols-v4export, web :23000).
#
#   up                  Langfuse $LF10_VERSION (default 4.101.0) + EE + docker-compose.export.yml
#   seed <rows>         <rows> observations straight into events_full (SQL generator, ~1 KB of input/output each)
#   run <label> [fmt…]  one events batch export per format (default CSV JSONL) through the UI's tRPC route;
#                       per export: duration (Postgres created_at → finished_at), worker peak memory and CPU
#                       (docker stats every second), file bytes and lines from the download link
#   path <mode>         recreate the worker: clickhouse (default path) | js (LF10_DISABLED='*', the old path)
#   orgaudit            an organization-level change (a project created in the UI), then
#                       GET /api/organization/<org>/audit-logs/download?format=csv|json|jsonl (4.95.0)
#   down                remove the project and its volumes
#
# Secrets: _base/.env (or LF_ENV_FILE) with LANGFUSE_EE_LICENSE_KEY. Output: results/10-export.txt, results/10-export.tsv.
set -euo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
export LANGFUSE_VERSION="${LF10_VERSION:-4.101.0}"
AP=langfuse-hols-v4export
ENVF="${LF_ENV_FILE:-$BASE_DIR/.env}"
H=http://localhost:23000
PROJ="${LANGFUSE_INIT_PROJECT_ID:?}"
ORG="${LANGFUSE_INIT_ORG_ID:?}"
OUT="$RESULTS/10-export.txt"
TSV="$RESULTS/10-export.tsv"
: "${LANGFUSE_EE_LICENSE_KEY:?missing in _base/.env}"
JAR="$(mktemp)"; trap 'rm -f "$JAR"' EXIT
exec > >(tee -a "$OUT") 2>&1
[[ -f "$TSV" ]] || printf 'date\tversion\tpath\tlabel\tformat\trows_in_table\tstatus\tseconds\tworker_peak_mib\tworker_cpu_peak_pct\tfile_bytes\tfile_lines\n' > "$TSV"

ac() { LF_TRACK=v4 docker compose -p "$AP" --env-file "$TRACK_DIR/versions.env" --env-file "$ENVF" \
         -f "$BASE_DIR/docker-compose.yml" -f "$BASE_DIR/docker-compose.ee.yml" -f "$HERE/docker-compose.export.yml" "$@"; }
ach() { docker exec -i "$AP-clickhouse-1" clickhouse-client -u "${CLICKHOUSE_USER:-clickhouse}" --password "${CLICKHOUSE_PASSWORD:-clickhouse}" "$@"; }
apg() { docker exec -i "$AP-postgres-1" psql -U "${POSTGRES_USER:-postgres}" -tA -P pager=off "$@"; }
now() { date -u '+%Y-%m-%d %H:%M:%S'; }

wait_up() {
  local i
  for i in $(seq 1 120); do
    curl -fsS -o /dev/null "$H/api/public/health" 2>/dev/null && curl -fsS -o /dev/null http://localhost:23030/api/health 2>/dev/null && return 0
    sleep 3
  done
  echo "✗ not healthy after 360 s"; return 1
}
login() {
  rm -f "$JAR"
  local csrf; csrf=$(curl -s -c "$JAR" -b "$JAR" "$H/api/auth/csrf" | jq -r .csrfToken)
  curl -s -o /dev/null -c "$JAR" -b "$JAR" -X POST "$H/api/auth/callback/credentials" \
    --data-urlencode "email=$LANGFUSE_INIT_USER_EMAIL" --data-urlencode "password=$LANGFUSE_INIT_USER_PASSWORD" \
    --data-urlencode "csrfToken=$csrf" --data-urlencode "callbackUrl=$H" --data-urlencode "json=true"
}
trpc_post() {   # trpc_post <procedure> <json input>  → body on stdout
  curl -s -b "$JAR" -H 'Content-Type: application/json' -X POST "$H/api/trpc/$1?batch=1" --data "{\"0\":{\"json\":$2}}"
}
current_path() { [[ "$(docker exec "$AP-langfuse-worker-1" printenv LANGFUSE_BATCH_EXPORT_CLICKHOUSE_FORMAT_DISABLED_PROJECT_IDS 2>/dev/null || true)" == "*" ]] && echo js || echo clickhouse; }

step_up() {
  echo "== 10 up — $(now) UTC, Langfuse $LANGFUSE_VERSION + EE, project $AP"
  ac up -d >/dev/null 2>&1
  wait_up
  echo "  health: $(curl -fsS "$H/api/public/health") · worker path: $(current_path) · ClickHouse $(ach -q 'SELECT version()')"
}

step_seed() {   # seed <rows>: same generator shape as labs/v4/langfuse-ch-mv/05-bench.sh, 3 observations per trace
  local n="${1:-1000000}" c=250000 o
  echo "== 10 seed — $(now) UTC, $n observations into events_full"
  for ((o = 0; o < n; o += c)); do
    ach --max_memory_usage 3000000000 -q "
      INSERT INTO events_full (project_id, trace_id, span_id, parent_span_id, start_time, end_time, name, type, trace_name,
        user_id, session_id, tags, level, provided_model_name, usage_details, cost_details, input, output,
        metadata_names, metadata_values, source, service_name, event_ts, created_at, updated_at, is_deleted)
      SELECT '$PROJ', lower(hex(MD5(toString(k)))),
        substring(lower(hex(MD5(concat(toString(k), '-', toString(i))))), 1, 16),
        if(i = 0, '', substring(lower(hex(MD5(concat(toString(k), '-0')))), 1, 16)),
        t0 + toIntervalMillisecond(i * 20), t0 + toIntervalMillisecond(i * 20 + 300 + h % 2000),
        ['rag-answer', 'retrieve', 'generate'][i + 1], if(i = 2, 'GENERATION', 'SPAN'), 'rag-answer',
        concat('user-', toString(h % 500)), concat('sess-', toString(intDiv(k, 4))), ['export-10', concat('team:', toString(h % 5))],
        if(i = 2 AND h % 50 = 0, 'ERROR', 'DEFAULT'), if(i = 2, 'claude-haiku-4-5', ''),
        if(i = 2, map('input', 400 + h % 300, 'output', 120 + h % 200, 'total', 520 + h % 500), map()),
        if(i = 2, map('total', toDecimal64((520 + h % 500) * 0.000001, 12)), map()),
        concat('{\"question\":\"Summarise request ', toString(k), ' with the policy context.\",\"context\":\"', repeat('policy text ', 30), '\"}'),
        concat('\"', repeat('answer text ', 25), toString(k), '\"'),
        ['batch'], ['export-10'], 'otel', 'rag-api', t0, t0, t0, toUInt8(0)
      FROM (SELECT intDiv(number, 3) AS k, number % 3 AS i, cityHash64(k) AS h,
                   now64(3) - toIntervalSecond(86400 - intDiv(k * 86400, $n / 3 + 1)) AS t0
            FROM numbers($o, $c))"
    echo "  inserted $((o + c > n ? n : o + c))"
  done
  echo "  events_full rows for the project: $(ach -q "SELECT count() FROM events_full WHERE project_id = '$PROJ'")"
}

sample_worker() {   # sample_worker <file>: one line per second until killed — "<mem MiB> <cpu %>"
  while :; do
    docker stats --no-stream --format '{{.MemUsage}} {{.CPUPerc}}' "$AP-langfuse-worker-1" 2>/dev/null |
      awk '{u=$1; v=u+0; if (u ~ /GiB/) v*=1024; else if (u ~ /KiB/) v/=1024; gsub("%","",$4); print v, $4}' >> "$1"
    sleep 1
  done
}

step_run() {   # run <label> [formats]
  local label="$1"; shift; local fmts=("${@:-CSV JSONL}"); [[ $# -gt 0 ]] || fmts=(CSV JSONL)
  local path rows; path=$(current_path); rows=$(ach -q "SELECT count() FROM events_full WHERE project_id = '$PROJ'")
  echo "== 10 run $label — $(now) UTC, worker path $path, $rows rows in events_full"
  login
  local f
  for f in "${fmts[@]}"; do
    local name="exp10-$label-$path-$f-$(date +%s)" samples resp id st="" i
    samples="$(mktemp)"
    sample_worker "$samples" & local sp=$!
    resp=$(trpc_post batchExport.create "{\"projectId\":\"$PROJ\",\"name\":\"$name\",\"format\":\"$f\",\"query\":{\"tableName\":\"events\",\"filter\":[],\"orderBy\":{\"column\":\"startTime\",\"order\":\"DESC\"}}}")
    echo "  create $f → $(head -c 200 <<<"$resp")"
    for i in $(seq 1 900); do
      st=$(apg -c "SELECT status FROM batch_exports WHERE name = '$name'")
      [[ "$st" == COMPLETED || "$st" == FAILED || "$st" == CANCELLED ]] && break
      sleep 2
    done
    kill "$sp" 2>/dev/null; wait "$sp" 2>/dev/null || true
    local secs url bytes=0 lines=0 peak cpu
    secs=$(apg -c "SELECT round(extract(epoch FROM (finished_at - created_at))::numeric, 1) FROM batch_exports WHERE name = '$name'")
    url=$(apg -c "SELECT url FROM batch_exports WHERE name = '$name'")
    peak=$(sort -n "$samples" | tail -1 | awk '{printf "%.0f", $1}'); cpu=$(sort -k2 -n "$samples" | tail -1 | awk '{print $2}'); rm -f "$samples"
    if [[ -n "$url" ]]; then
      local tmp; tmp="$(mktemp)"; curl -s -o "$tmp" "$url"; bytes=$(wc -c < "$tmp" | tr -d ' '); lines=$(wc -l < "$tmp" | tr -d ' ')
      head -c 300 "$tmp" | tr '\n' ' ' | sed 's/^/  head: /'; echo; rm -f "$tmp"
    fi
    echo "  $f → $st in ${secs:-?} s · worker peak ${peak:-?} MiB, CPU peak ${cpu:-?} % · file $bytes bytes, $lines lines"
    [[ "$st" == FAILED ]] && echo "  log: $(apg -c "SELECT left(log, 400) FROM batch_exports WHERE name = '$name'")"
    printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$(now)" "$LANGFUSE_VERSION" "$path" "$label" "$f" "$rows" "$st" \
      "${secs:-}" "${peak:-}" "${cpu:-}" "$bytes" "$lines" >> "$TSV"
  done
}

step_path() {   # path clickhouse|js
  case "${1:?clickhouse or js}" in clickhouse) export LF10_DISABLED="";; js) export LF10_DISABLED='*';; *) echo "✗ clickhouse or js"; exit 2;; esac
  echo "== 10 path $1 — $(now) UTC (LANGFUSE_BATCH_EXPORT_CLICKHOUSE_FORMAT_DISABLED_PROJECT_IDS='$LF10_DISABLED')"
  ac up -d --no-deps --force-recreate langfuse-worker >/dev/null 2>&1
  wait_up
  echo "  worker path now: $(current_path)"
}

step_orgaudit() {
  echo "== 10 orgaudit — $(now) UTC"
  login
  local resp f code tmp
  resp=$(trpc_post projects.create "{\"name\":\"audit-export-10-$(date +%s)\",\"orgId\":\"$ORG\"}")
  echo "  project create (an organization-level change) → $(head -c 160 <<<"$resp")"
  sleep 15   # the worker relays staged audit events from Postgres to ClickHouse
  for f in CSV JSON JSONL; do
    tmp="$(mktemp)"
    code=$(curl -s -o "$tmp" -w '%{http_code}' -b "$JAR" "$H/api/organization/$ORG/audit-logs/download?format=$f")
    echo "  download $f → $code, $(wc -c < "$tmp" | tr -d ' ') bytes, $(wc -l < "$tmp" | tr -d ' ') lines; head: $(head -c 260 "$tmp" | tr '\n' ' ')"
    rm -f "$tmp"
  done
  code=$(curl -s -o /dev/null -w '%{http_code}' "$H/api/organization/$ORG/audit-logs/download?format=CSV")
  echo "  same download without a session → $code"
  echo "  audit_logs rows with an empty project id (organization level): $(ach -q "SELECT count() FROM audit_logs WHERE project_id = ''" 2>/dev/null || echo '?')"
}

step_down() { echo "== 10 down — $(now) UTC"; ac down -v >/dev/null 2>&1; echo "  removed $AP and its volumes"; }

case "${1:-}" in
  up) step_up ;; seed) step_seed "${2:-}" ;; run) shift; step_run "$@" ;; path) step_path "${2:-}" ;;
  orgaudit) step_orgaudit ;; down) step_down ;;
  *) sed -n '2,15p' "$0"; exit 2 ;;
esac
