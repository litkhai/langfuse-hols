"""Step 06 — what is recorded about each call, and whether a redacted or blocked value is stored anywhere.

Run after 05-guardrails.py: it reads the made-up values of that run from .run/state.json. The values of the
control cases (no guardrail, or LOG) must turn up, otherwise "not found" would prove nothing.
"""

import os
import secrets
import subprocess
from datetime import timedelta

import lablib as L
from lablib import Mcp, said

owner, st = L.owner(), L.state()
cases = st["cases"]
people = {who: L.Session(**{k: L.accounts()[who][k] for k in ("email", "password")}) for who in ("alice", "bob")}
KEPT_OUT = ["arg-redact", "arg-header", "arg-block", "res-redact", "res-key", "res-stream", "res-block"]
CONTROL = ["arg-control", "arg-block-control", "arg-log", "res-control", "res-block-control", "res-log"]
run = L.Run("06", "Traces, overview numbers, and a search for the redacted values")

# 1. One observation per call
seen = {name: L.observation(c) for name, c in cases.items()}
for name, o in seen.items():
    guard = {k: v for k, v in o.get("meta", {}).items() if k.startswith("guardrails.")}
    run.note(cases[name]["who"], f"[{name}] observation", f"{o.get('name')} · {o.get('level')} · {o.get('status_message') or '-'} · user {o.get('user_id')} · "
             f"input {o.get('input') or '(empty)'} · output {o.get('output') or '(empty)'} · {guard.get('guardrails.outcome', 'no guardrail matched')}")
run.data["observations"] = seen
run.check("every call of step 05 has an observation", all(seen.values()), str([n for n, o in seen.items() if not o]))
run.check("user = the email of the key's owner, and the key's name for a service account",
          {(cases[n]["who"], o["user_id"]) for n, o in seen.items()} ==
          {("alice", "alice@example.com"), ("bob", "bob@example.com"), ("nightly-agent", "nightly-agent-key")})
run.check("REDACT: level WARNING, input stored with the placeholder", seen["arg-redact"]["level"] == "WARNING" and "[REDACTED]" in seen["arg-redact"]["input"])
run.check("BLOCK on arguments: level ERROR, the guardrail named in the status, input and output empty",
          seen["arg-block"]["level"] == "ERROR" and "no-tokens" in seen["arg-block"]["status_message"] and not seen["arg-block"]["input"] and not seen["arg-block"]["output"])
run.check("BLOCK on results: arguments stored, output empty", bool(seen["res-block"]["input"]) and not seen["res-block"]["output"])
run.check("LOG: level WARNING, everything stored in clear", seen["arg-log"]["level"] == "WARNING" and "projectfalcon" in seen["arg-log"]["input"])
run.check("no match: level DEFAULT and no guardrail metadata", all(seen[n]["level"] == "DEFAULT" and "guardrails.outcome" not in seen[n]["meta"] for n in ("harmless", "arg-clean", "arg-control")))

# 2. Refused calls, tools/list, and a trace the client started
started = L.ch("SELECT toString(now64(3)) AS t")[0]["t"]
refusals = {"policy (tool)": Mcp("alice").call("catalog__delete_item", {"id": "p-1"}),
            "not in the bundle": Mcp("alice").call("helpdesk__delete_ticket", {"id": "T-1"}),
            "policy (server)": Mcp("alice", "helpdesk", L.LEGACY).call("search", {"query": "x"}),
            "tools/list": Mcp("alice").rpc("tools/list")}
for why, r in refusals.items():
    o = L.observation(r, 20)
    if not o and r["trace_id"]:
        o = {"by_trace": L.ch(f"SELECT name, level FROM events_full WHERE trace_id = '{r['trace_id']}'")}
    refusals[why] = o
    run.note("alice", f"[{why}] observation", f"{o['name']} · {o['level']} · {o['status_message']} · user {o['user_id']}" if o.get("name") else f"none (trace header {'present' if r['trace_id'] else 'absent'}); client got {said(r)[:120]}")
run.data["refusals"] = refusals
trace = secrets.token_hex(16)
r = Mcp("alice").call("catalog__get_item", {"id": "p-9"}, headers={"traceparent": f"00-{trace}-{secrets.token_hex(8)}-01"})
o = L.observation(r)
run.note("alice", "tools/call with a traceparent of the agent", f"observation in trace {o.get('trace_id')}, sent {trace}")
run.check("a tool call joins the agent's own trace", o.get("trace_id") == trace)

mine = sorted(row["name"] for row in L.ch(f"SELECT name FROM events_full FINAL WHERE user_id = 'alice@example.com' AND start_time >= '{started}'"))
run.note("lab", "everything recorded for alice in this part", ", ".join(mine))
run.check("refused tool calls are recorded as ERROR; tools/list and the refusal of a whole server are not recorded",
          mine == ["catalog__delete_item", "catalog__get_item", "helpdesk__delete_ticket"] and refusals["policy (tool)"].get("level") == refusals["not in the bundle"].get("level") == "ERROR",
          str(mine))

# 3. Numbers in the UI's own queries
frm, to = L.now() - timedelta(days=1), L.now() + timedelta(minutes=1)
query = {"view": "observations", "dimensions": [{"field": "level"}], "metrics": [{"measure": "count", "aggregation": "count"}], "timeDimension": None,
         "filters": [{"column": "metadata", "type": "stringObject", "key": "langfuse.gateway.mcp.server.id", "operator": "is set", "value": ""}],
         "fromTimestamp": frm.isoformat().replace("+00:00", "Z"), "toTimestamp": to.isoformat().replace("+00:00", "Z"), "orderBy": None}
levels, charts = {}, {}
for who, s in {"owner": owner, **people}.items():
    res = s.query("aiGateway.executeAnalyticsQuery", query=query)
    levels[who] = {row["level"]: int(row["count_count"]) for row in (res if isinstance(res, list) else res.get("rows", res.get("data", [])))}
    points = s.query("aiGateway.mcp.getCallsTimeSeries", fromTimestamp=frm, toTimestamp=to, granularity="day")["points"]
    charts[who] = sum(int(v) for p in points for k, v in p.items() if k in ("count", "calls", "value"))
    run.note(who, "Overview → MCP: calls by level (executeAnalyticsQuery)", str(levels[who]))
    run.note(who, "MCP Gateway → Calls chart, last day (mcp.getCallsTimeSeries)", str(charts[who]))
run.data |= {"levels": levels, "calls_chart": charts}
db = {row["user_id"]: int(row["n"]) for row in L.ch("""SELECT user_id, count() n FROM events_full FINAL
      WHERE has(metadata_names, 'langfuse.gateway.mcp.server.id') GROUP BY user_id""")}
run.note("owner", "observations in ClickHouse per user", str(db))
run.check("the overview counts the whole organization for the owner, only their own calls for alice and bob",
          sum(levels["owner"].values()) == sum(db.values()) and all(sum(levels[w].values()) == db[f"{w}@example.com"] for w in people), f"{levels} {db}")
run.check("the Calls chart shows alice and bob the count of the whole organization", charts["owner"] == charts["alice"] == charts["bob"] > max(db["alice@example.com"], db["bob@example.com"]), str(charts))
flagged = owner.query("aiGateway.guardrails.list")["rows"]
run.note("owner", "guardrails with their flagged count (7 days)", str({g["name"]: g["flaggedCount7d"] for g in flagged}))
run.check("every guardrail has a flagged count", all(g["flaggedCount7d"] > 0 for g in flagged))

# 4. Search every store. In SQL the value is split, so that the search does not put it into a query log.
canaries = {name: cases[name]["canary"] for name in KEPT_OUT + CONTROL}
L.ch("SYSTEM FLUSH LOGS")
found: dict[str, dict[str, list[str]]] = {}
tables = L.ch("""SELECT database, name FROM system.tables WHERE database NOT IN ('INFORMATION_SCHEMA', 'information_schema')
                 AND (database != 'system' OR name LIKE '%\\_log%') AND engine LIKE '%MergeTree%' AND total_rows > 0""")
for t in tables:
    counts = ", ".join(f"countIf(position(row, concat('{v[:9]}', '{v[9:]}')) > 0) AS `{n}`" for n, v in canaries.items())
    row = L.ch(f"SELECT {counts} FROM (SELECT toString(tuple(*)) AS row FROM `{t['database']}`.`{t['name']}`)")[0]
    found[f"ClickHouse {t['database']}.{t['name']}"] = [n for n, k in row.items() if int(k)]


def grep(where: str, data: bytes) -> None:
    found[where] = [n for n, v in canaries.items() if v.encode() in data]


def raw(service: str, script: str) -> bytes:
    return subprocess.run(["docker", "exec", f"{L.PROJECT}-{service}-1", "sh", "-c", script], capture_output=True, check=True).stdout


e = L.env()
grep("Postgres (pg_dump)", raw("postgres", f"pg_dump -U {e.get('POSTGRES_USER', 'postgres')} {e.get('POSTGRES_DB', 'postgres')}"))
grep("MinIO (/data)", subprocess.run(["docker", "cp", f"{L.PROJECT}-minio-1:/data", "-"], capture_output=True, check=True).stdout)  # a tar stream
for service, password in (("redis", e.get("REDIS_AUTH", "myredissecret")), ("gateway-redis", "gateway-redis-lab")):
    script = "redis-cli config set rdbcompression no >/dev/null; redis-cli save >/dev/null; cat /data/dump.rdb"
    grep(f"Redis {service} (snapshot)", subprocess.run(["docker", "exec", "-e", "REDISCLI_AUTH", f"{L.PROJECT}-{service}-1", "sh", "-c", script],
                                                       env={**os.environ, "REDISCLI_AUTH": password}, capture_output=True, check=True).stdout)
for service in ("langfuse-web", "langfuse-worker", "ai-gateway"):
    p = subprocess.run(["docker", "logs", f"{L.PROJECT}-{service}-1"], capture_output=True)
    grep(f"container log {service}", p.stdout + p.stderr)
run.data["found"] = {k: v for k, v in found.items() if v}
run.data["searched"] = sorted(found)
for where, names in found.items():
    if names or not where.startswith("ClickHouse"):
        run.note("lab", f"search {where}", ", ".join(names) or "none of the values")
run.note("lab", "search ClickHouse, other tables", f"none of the values in {sum(1 for w, n in found.items() if w.startswith('ClickHouse') and not n)} tables with rows")
everywhere = {n for names in found.values() for n in names}
run.check("no redacted or blocked value is stored anywhere we searched", not everywhere & set(KEPT_OUT), str(everywhere & set(KEPT_OUT)))
run.check("the control values are found, so the search works", set(CONTROL) <= everywhere, str(set(CONTROL) - everywhere))

# 5. In the UI
base = f"/organization/{L.ORG}/ai-gateway"
for who in ("owner", "alice", "bob"):
    run.browse(who, "overview-mcp", "AI Gateway → Overview → MCP", f"{base}?tab=mcp", full=True)
run.browse("owner", "tracing", "gateway-traces → Tracing", f"/project/{L.PROJECT_ID}/traces")
for name in ("arg-redact", "arg-block", "res-redact", "res-log"):
    run.browse("owner", f"trace-{name}", f"[{name}] trace", f"/project/{L.PROJECT_ID}/traces/{cases[name]['trace_id']}")
text = run.browse("alice", "trace-denied", "alice opens the trace of her own call", f"/project/{L.PROJECT_ID}/traces/{cases['arg-redact']['trace_id']}")
if run.ui:
    run.check("alice (AI_GATEWAY) cannot open the recording project", "helpdesk__search" not in text, text[:200])
run.finish()
