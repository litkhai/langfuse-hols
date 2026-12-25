"""Shared helpers for this lab's Python steps (standard library only).

- env()          .run/env, the values 01-up.sh generated for this run
- state()/save() .run/state.json: ids, issued keys, boundaries of the export windows (gitignored, mode 600)
- api()          one public API call, returns (status, body)
- Session        a NextAuth login, and tRPC calls the way the Langfuse UI makes them
- ch(), pg()     a query against this lab's ClickHouse / Postgres, through docker exec
- UI             the Playwright driver ui.mjs; SCREENS=0 runs a step without a browser where it can
- Log            results/run/<step>.txt (raw output), results/checks.tsv, results/steps.md (step table)
"""

from __future__ import annotations

import base64
import http.cookiejar
import json
import os
import re
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

LAB = Path(__file__).resolve().parent
RUN = LAB / ".run"
RESULTS = LAB / "results"
WEB = "http://localhost:14300"
PROJECT_NAME = "lf-audit-export-lab"
ORG = "audit-lab-org"
APP = "audit-lab-app"
BUCKET = "audit-archive"
PREFIX = "langfuse/"
S3 = f"http://minio:9000/{BUCKET}"
S3_USER, S3_SECRET = "minio", "miniosecret"  # the _base stack's local defaults
EXPORT_API = "/api/public/organizations/audit-log-export"
EXPORT_PAGE = f"/organization/{ORG}/settings/audit-log-export"
AUDIT_PAGE = f"/organization/{ORG}/settings/audit-logs"
CORE = ("id timestamp org_id project_id event_kind outcome outcome_reason actor_type user_id api_key_id actor_name "
        "actor_email user_org_role user_project_role resource_type resource_id action surface route").split()
SNAPSHOTS = ["before", "after"]
QUERY_DETAILS = ["params", "resource_refs", "result_count"]


def now() -> datetime:
    return datetime.now(timezone.utc)


def iso(d: datetime) -> str:
    return d.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"


def parse(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def env() -> dict[str, str]:
    return dict(line.split("=", 1) for line in (RUN / "env").read_text().splitlines() if "=" in line)


def state() -> dict:
    f = RUN / "state.json"
    return json.loads(f.read_text()) if f.exists() else {}


def save(**kv) -> dict:
    data = {**state(), **kv}
    f = RUN / "state.json"
    f.touch(mode=0o600)
    f.write_text(json.dumps(data, indent=2, sort_keys=True))
    return data


# ── HTTP ────────────────────────────────────────────────────────────────────────────────────────
def _send(opener, method: str, url: str, headers: dict, data: bytes | None) -> tuple[int, str]:
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with opener.open(req, timeout=90) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as err:
        return err.code, err.read().decode("utf-8", "replace")


def _body(text: str):
    try:
        return json.loads(text)
    except ValueError:
        return text


def api(method: str, path: str, auth: str | None = None, body: dict | None = None, bearer: str | None = None,
        accept: str = "application/json"):
    """auth is "public:secret" (basic), bearer an admin API key."""
    h = {"Accept": accept}
    if auth:
        h["Authorization"] = "Basic " + base64.b64encode(auth.encode()).decode()
    if bearer:
        h["Authorization"] = f"Bearer {bearer}"
    data = None
    if body is not None:
        h["Content-Type"] = "application/json"
        data = json.dumps(body).encode()
    status, text = _send(urllib.request.build_opener(), method, WEB + path, h, data)
    return status, _body(text)


def message(body) -> str:
    """The message of an error body, whatever envelope the route uses."""
    if isinstance(body, dict):
        for key in ("message", "error"):
            if isinstance(body.get(key), str):
                return body[key]
    return str(body)[:200]


class Session:
    def __init__(self, email: str, password: str):
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
        csrf = json.loads(self.get("/api/auth/csrf")[1])["csrfToken"]
        form = urllib.parse.urlencode({"csrfToken": csrf, "email": email, "password": password,
                                       "callbackUrl": WEB, "json": "true"}).encode()
        _send(self.opener, "POST", WEB + "/api/auth/callback/credentials",
              {"Content-Type": "application/x-www-form-urlencoded"}, form)
        self.user = json.loads(self.get("/api/auth/session")[1]).get("user") or {}
        assert self.user, f"login failed for {email}"

    def get(self, path: str) -> tuple[int, str]:
        return _send(self.opener, "GET", WEB + path, {}, None)

    def trpc(self, proc: str, value: dict, mutate: bool = False):
        """(status, data or "CODE: message")."""
        if mutate:
            status, text = _send(self.opener, "POST", f"{WEB}/api/trpc/{proc}", {"Content-Type": "application/json"},
                                 json.dumps({"json": value}).encode())
        else:
            status, text = self.get(f"/api/trpc/{proc}?" + urllib.parse.urlencode({"input": json.dumps({"json": value})}))
        body = _body(text)
        if isinstance(body, dict) and "error" in body:
            e = body["error"]["json"]
            return status, f"{e['data']['code']}: {e['message']}"
        return status, body["result"]["data"].get("json") if isinstance(body, dict) else body


def session(name: str) -> Session:
    a = accounts()[name]
    return Session(a["email"], a["password"])


def accounts() -> dict[str, dict]:
    return {"owner": {"email": "owner@example.com", "password": env()["LANGFUSE_INIT_USER_PASSWORD"]},
            **state().get("people", {})}


# ── databases ───────────────────────────────────────────────────────────────────────────────────
def ch(sql: str, **settings) -> list[dict]:
    out = subprocess.run(
        ["docker", "exec", "-i", f"{PROJECT_NAME}-clickhouse-1", "clickhouse-client", "-u", "clickhouse", "--password",
         "clickhouse", *[f"--{k}={v}" for k, v in settings.items()], "--output_format_json_quote_64bit_integers=0",
         "--format", "JSONEachRow"], input=sql, capture_output=True, text=True)
    if out.returncode:
        raise RuntimeError(re.sub(r"\s+", " ", out.stderr)[:700])
    return [json.loads(line) for line in out.stdout.splitlines() if line.strip()]


def ch_error(sql: str, **settings) -> str:
    """'' when the query works, else the ClickHouse error (code and first sentence)."""
    try:
        ch(sql, **settings)
        return ""
    except RuntimeError as err:
        m = re.search(r"Code: (\d+)\..*?DB::Exception: (?:Received from \S+ DB::Exception: )?(.{0,220})", str(err))
        return f"Code {m[1]}: {m[2]}" if m else str(err)[:240]


def pg(sql: str) -> str:
    return subprocess.run(["docker", "exec", "-i", f"{PROJECT_NAME}-postgres-1", "psql", "-U", "postgres", "-tA"],
                          input=sql, capture_output=True, text=True, check=True).stdout.strip()


def relay_drained() -> None:
    """Every staged audit event is in ClickHouse: the worker moves them every 10 s."""
    while pg("SELECT count(*) FROM audit_log_staging") != "0":
        time.sleep(1)


def audit_rows(since_ids: set[str] = frozenset()) -> list[dict]:
    relay_drained()
    rows = ch("SELECT id, org_id, project_id, event_kind, outcome, outcome_reason, actor_type, actor_name, resource_type, "
              "resource_id, action, surface, route, result_count, length(resource_refs) AS refs, params, "
              "length(before) AS before_len, length(after) AS after_len, toString(inserted_at) AS inserted_at "
              "FROM audit_logs ORDER BY timestamp, id")
    return [r for r in rows if r["id"] not in since_ids]


# ── the export ──────────────────────────────────────────────────────────────────────────────────
def s3(key: str, fmt: str = "Parquet", structure: str = "") -> str:
    extra = f", '{structure}'" if structure else ""
    return f"s3('{S3}/{key}', '{S3_USER}', '{S3_SECRET}', '{fmt}'{extra})"


def objects() -> list[dict]:
    return ch(f"SELECT substring(_path, {len(BUCKET) + 2}) AS key, _size AS bytes, toString(_time) AS modified "
              f"FROM {s3('**', 'One')} ORDER BY key SETTINGS s3_throw_on_zero_files_match = 0")


def manifests() -> list[dict]:
    rows = ch(f"SELECT substring(_path, {len(BUCKET) + 2}) AS key, raw_blob FROM "
              f"{s3(f'{PREFIX}{ORG}/manifests/*.json', 'RawBLOB')} ORDER BY key "
              "SETTINGS s3_throw_on_zero_files_match = 0")
    return [{"manifest": r["key"], **json.loads(r["raw_blob"])} for r in rows]


def export_config(**over) -> dict:
    return {"type": "S3_COMPATIBLE", "bucketName": BUCKET, "endpoint": "http://minio:9000", "region": "auto",
            "accessKeyId": S3_USER, "secretAccessKey": S3_SECRET, "prefix": PREFIX, "exportFrequency": "every_20_minutes",
            "enabled": True, "forcePathStyle": True, "fileType": "PARQUET", "exportMode": "FULL_HISTORY", **over}


def ch_time(isotime: str) -> str:
    return f"toDateTime64('{isotime.replace('T', ' ').rstrip('Z')}', 3)"


def file_format(f: dict) -> str:
    return {"PARQUET": "Parquet", "JSONL": "JSONEachRow", "CSV": "CSVWithNames"}[f["fileType"]]


def compare(m: dict) -> dict:
    """One manifest's file against audit_logs, now: rows whose inserted_at is in the manifest's window."""
    f = m["files"][0]
    src = s3(f["key"], file_format(f))
    lo, hi = ch_time(m["window"]["minTimestamp"]), ch_time(m["window"]["maxTimestamp"])
    where = f"org_id = '{ORG}' AND inserted_at >= {lo} AND inserted_at < {hi}"
    r = ch(f"""WITH f AS (SELECT id FROM {src}), t AS (SELECT id FROM audit_logs WHERE {where} AND support_access = false)
        SELECT (SELECT count() FROM f) AS file_rows, (SELECT uniqExact(id) FROM f) AS file_ids,
               (SELECT count() FROM t) AS table_rows, (SELECT uniqExact(id) FROM t) AS table_ids,
               (SELECT count() FROM f WHERE id NOT IN (SELECT id FROM t)) AS only_in_file,
               (SELECT uniqExact(id) FROM t WHERE id NOT IN (SELECT id FROM f)) AS only_in_table""")[0]
    cols = [c["name"] for c in ch(f"DESCRIBE TABLE {src}")]
    extra = [c for c in cols if c not in CORE]
    return {**r, "manifest_rows": f["rowCount"], "columns": len(cols), "extra_columns": extra,
            "core_complete": [c for c in cols if c in CORE] == CORE, "key": f["key"], "bytes": f["sizeBytes"],
            "min": m["window"]["minTimestamp"], "max": m["window"]["maxTimestamp"]}


# ── output ──────────────────────────────────────────────────────────────────────────────────────
class Log:
    """Raw output of one step, its checks and its rows of the step table."""

    def __init__(self, step: str, title: str):
        (RESULTS / "run").mkdir(parents=True, exist_ok=True)
        self.step, self.fails = step, 0
        self.file = (RESULTS / "run" / f"{step}.txt").open("w")
        self.say(f"== {step} {title} — {now():%Y-%m-%d %H:%M:%S} UTC")
        self.table, self.checks = RESULTS / "steps.md", RESULTS / "checks.tsv"
        if not self.table.exists():
            self.table.write_text(
                f"# Step table\n\nRun of {now():%Y-%m-%d} (UTC) on Langfuse {api('GET', '/api/public/health')[1]['version']}, ClickHouse "
                f"{ch('SELECT version() AS v')[0]['v']}. One row per action an account took in the UI or through the API: the message is "
                "what the page or the response said, word for word. Emails and keys are pixelated in the images.\n\n"
                "| UTC | Step | Account | Action | Message | Image |\n|---|---|---|---|---|---|\n")
            self.checks.write_text("utc\tstep\tcheck\texpected\tmeasured\tresult\n")

    def say(self, text: str = "") -> None:
        print(text, flush=True)
        self.file.write(text + "\n")
        self.file.flush()

    def check(self, what: str, expected, measured, ok: bool | None = None) -> None:
        ok = (expected == measured) if ok is None else ok
        self.fails += not ok
        res = "PASS" if ok else "FAIL"
        self.say(f"  {res}  {what} | expected: {expected} | measured: {measured}")
        with self.checks.open("a") as f:
            f.write("\t".join([f"{now():%H:%M:%S}", self.step, what, str(expected), str(measured), res]) + "\n")

    def row(self, account: str, action: str, msg: str, image: str = "", at: str | None = None) -> None:
        link = f"[{image}](screens/{image})" if image else "—"
        cell = re.sub(r"\s+", " ", str(msg)).replace("|", "\\|")
        with self.table.open("a") as f:
            f.write(f"| {at or f'{now():%H:%M:%S}'} | {self.step[:2]} | {account} | {action.replace('|', '/')} | {cell} | {link} |\n")

    def shots(self, account: str, action: str, reply: dict) -> None:
        for s in reply["shots"]:
            self.say(f"  UI {s['at']} {account}: {action} — {s['what']}: “{s['message'][:300]}” → {s['file']}")
            self.row(account, f"{action} — {s['what']}", s["message"][:300] or "(no message)", s["file"], s["at"])

    def done(self) -> None:
        self.say(f"== {self.step} done {now():%H:%M:%S} UTC — {self.fails} failed checks")
        self.file.close()
        raise SystemExit(1 if self.fails else 0)


class UI:
    """ui.mjs as a child process: one JSON command per line, one JSON reply per line."""

    def __init__(self, *names: str):
        shots = RESULTS / "screens"
        shots.mkdir(parents=True, exist_ok=True)
        acc = {n: a for n, a in accounts().items() if n in names}
        self.p = subprocess.Popen(["node", str(LAB / "ui.mjs")], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
                                  env={**os.environ, "LAB_WEB": WEB, "LAB_ACCOUNTS": json.dumps(acc), "LAB_SHOTS": str(shots)})
        ready = json.loads(self.p.stdout.readline() or "{}")
        assert ready.get("ok"), f"ui.mjs did not start: {ready}"

    def do(self, who: str, name: str, **cmd) -> dict:
        self.p.stdin.write(json.dumps({"as": who, "name": name, **cmd}) + "\n")
        self.p.stdin.flush()
        reply = json.loads(self.p.stdout.readline())
        if not reply["ok"]:
            raise RuntimeError(f"UI {who} {name}: {reply['error']}")
        return reply

    def close(self) -> None:
        self.p.stdin.close()
        self.p.wait(timeout=60)


def sleep_until(t: datetime, log: Log, why: str) -> None:
    if t > now():
        log.say(f"  … waiting until {t:%H:%M:%S} UTC: {why}")
    while now() < t:
        time.sleep(min(15, max(0.2, (t - now()).total_seconds())))


MIN = timedelta(minutes=1)


def sql_file(name: str, fmt: str = "TSVWithNames") -> str:
    """Run a file of sql/ and return what clickhouse-client printed."""
    out = subprocess.run(["docker", "exec", "-i", f"{PROJECT_NAME}-clickhouse-1", "clickhouse-client", "-u", "clickhouse", "--password",
                          "clickhouse", "--multiquery", "--format", fmt], input=(LAB / "sql" / name).read_text(), capture_output=True, text=True)
    if out.returncode:
        raise RuntimeError(out.stderr[:700])
    return out.stdout
