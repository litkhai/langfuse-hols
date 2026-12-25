"""05-events.py — do known things, and write down which audit event each of them left.

Every action below runs alone. After it the script waits until the worker has moved the staged events to
ClickHouse and takes the new rows of audit_logs as that action's events. Three groups:

  changes      always recorded
  reads        with Access Logging off, then the same reads with it on
  not recorded reads that leave no event even with Access Logging on

The result goes to results/events.tsv; step 07 looks every id up in the exported files.
"""

import json
import time
import urllib.parse

import lablib as L

log = L.Log("05-events", "known actions and the audit events they leave")
s = L.state()
org, project, trace = s["org_auth"], s["project_auth"], s["trace"]
ui = L.UI("owner")
owner, outsider = L.session("owner"), L.session("outsider")
seen = {r["id"] for r in L.audit_rows()}
known: list[dict] = []


def step(group: str, who: str, what: str, fn, want: list[str]):
    """want: the events expected, as kind.resource.action, in any order. Duplicates count once."""
    out = fn()
    time.sleep(0.5)
    rows = L.audit_rows(seen)
    seen.update(r["id"] for r in rows)
    got = sorted({f"{r['event_kind']}.{r['resource_type']}.{r['action']}" for r in rows})
    log.check(f"[{group}] {who}: {what} ({out})", sorted(want), got)
    for r in rows:
        log.say(f"      {r['route'] or '(no route)'} · {r['surface'] or '(no surface)'} · {r['outcome']} {r['outcome_reason']} · "
                f"rows {r['result_count']}, refs {r['refs']}, before/after {r['before_len']}/{r['after_len']} B")
        known.append({"group": group, "account": who, "what": what, **r})
    if not rows:
        known.append({"group": group, "account": who, "what": what, "id": ""})
    if not str(out).startswith("page"):
        log.row(who, what, str(out))


def call(method, path, auth, body=None):
    return lambda: f"HTTP {L.api(method, path, auth, body)[0]}"


def page(path, name, wait=None, account="owner"):
    def go():
        r = ui.do(account, name, path=path, do=[["wait", wait]] if wait else [])
        log.shots(account, f"open `{path.split('?')[0]}`", r)
        return "page"
    return go


# ── changes ─────────────────────────────────────────────────────────────────────────────────────
made = {}


def create_project():
    st, body = L.api("POST", "/api/public/projects", org, {"name": "billing", "retention": 0})
    made["billing"] = body["id"]
    return f"HTTP {st}"


step("changes", "organization key", "create project `billing`", create_project, ["change.project.create"])
step("changes", "organization key", "rename project `billing` to `invoicing`",
     lambda: call("PUT", f"/api/public/projects/{made['billing']}", org, {"name": "invoicing", "retention": 0})(), ["change.project.update"])
step("changes", "project key", "create prompt `greeting`",
     call("POST", "/api/public/v2/prompts", project, {"name": "greeting", "type": "text", "prompt": "Greet {{customer}} politely.", "labels": ["production"]}),
     ["change.prompt.create"])
step("changes", "project key", "delete prompt `greeting`", call("DELETE", "/api/public/v2/prompts/greeting", project), ["change.prompt.delete"])

# ── reads, Access Logging off ───────────────────────────────────────────────────────────────────
OBS = "/api/public/v2/observations?" + urllib.parse.urlencode({"limit": 10, "name": "retrieve"})
TRACES, TRACE = f"/project/{L.APP}/traces", f"/project/{L.APP}/traces/{trace}"
step("reads, logging off", "owner", "open the tracing table", page(TRACES, "traces-logging-off"), [])
step("reads, logging off", "owner", "open the trace", page(TRACE, "trace-logging-off"), [])
step("reads, logging off", "project key", "GET /api/public/v2/observations", call("GET", OBS, project), [])


def switch_on():
    r = ui.do("owner", "access-logging-on", path=L.AUDIT_PAGE, height=1250, reload=True,
              do=[["shot", "off"], ["set", "Record an audit event whenever a user or API key reads traces, observations, or scores in this organization.", True]])
    log.shots("owner", "turn on Access Logging", r)
    return "page"


step("changes", "owner", "turn on Access Logging", switch_on, ["change.organization.update"])

# ── the same reads, Access Logging on ───────────────────────────────────────────────────────────
owner = L.session("owner")
# One page view is several queries, and each of them leaves its own event.
step("reads, logging on", "owner", "open the tracing table", page(TRACES, "traces-logging-on"),
     ["access.observation.list", "access.observation.read"])
step("reads, logging on", "owner", "open the trace", page(TRACE, "trace-logging-on"),
     ["access.trace.read", "access.observation.read", "access.score.list"])
step("reads, logging on", "project key", "GET /api/public/v2/observations", call("GET", OBS, project), ["access.observation.list"])
step("reads, logging on", "project key", "GET /api/public/v3/scores", call("GET", "/api/public/v3/scores?limit=10", project), ["access.score.list"])
HOUR = {"fromStartTime": L.iso(L.now() - 60 * L.MIN), "toStartTime": L.iso(L.now() + 60 * L.MIN)}
step("reads, logging on", "project key", "GET /api/public/experiments",
     call("GET", "/api/public/experiments?" + urllib.parse.urlencode({"limit": 10, **HOUR}), project), ["access.experiment.list"])


def mcp():
    st, out = L.api("POST", "/api/public/mcp", project, {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                                                          "params": {"name": "listObservations", "arguments": {"limit": 10, **HOUR}}},
                    accept="application/json, text/event-stream")
    return f"HTTP {st}" + (" isError" if '"isError":true' in str(out) else "")


step("reads, logging on", "project key", "MCP tool listObservations", mcp, ["access.observation.list"])
step("reads, logging on", "owner", "download the trace as JSON",
     lambda: f"HTTP {owner.get(f'/api/traces/{trace}/download?projectId={L.APP}')[0]}", ["access.trace.download"])
step("reads, logging on", "outsider", "read the trace without access",
     lambda: "HTTP %s %s" % outsider.trpc("traces.byId", {"projectId": L.APP, "traceId": trace}), ["access.trace.read"])


def batch_export():
    st, out = owner.trpc("batchExport.create", {"projectId": L.APP, "name": "lab", "format": "JSONL",
                                                "query": {"tableName": "events", "filter": [], "orderBy": {"column": "startTime", "order": "DESC"}}}, True)
    return f"HTTP {st}" + (f" {out}" if st != 200 else "")


step("exports", "owner", "start a batch export of the tracing table", batch_export, ["access.batchExport.export", "change.batchExport.create"])


def batch_download():
    for _ in range(30):
        job = owner.trpc("batchExport.all", {"projectId": L.APP, "limit": 1, "page": 0})[1]["exports"][0]
        if job["status"] == "COMPLETED":
            break
        time.sleep(1)
    st, out = owner.trpc("batchExport.downloadUrl", {"projectId": L.APP, "batchExportId": job["id"]}, True)
    return f"HTTP {st}" + (f" {out}" if st != 200 else "")


step("exports", "owner", "download the file of that batch export", batch_download, ["change.batchExport.download"])
step("exports", "owner", "download the organization audit log",
     lambda: f"HTTP {owner.get(f'/api/organization/{L.ORG}/audit-logs/download?format=CSV')[0]}", ["change.organization.downloadAuditLogs"])

# ── reads without an event ──────────────────────────────────────────────────────────────────────
step("not recorded", "owner", "open the organization audit log", page(L.AUDIT_PAGE, "org-audit-log"), [])
step("not recorded", "owner", "open the project audit log", page(f"/project/{L.APP}/settings/audit-logs", "project-audit-log"), [])
step("not recorded", "owner", "open Prompts", page(f"/project/{L.APP}/prompts", "prompts"), [])
step("not recorded", "organization key", "GET the audit log export", call("GET", L.EXPORT_API, org), [])
step("not recorded", "organization key", "GET /api/public/organizations/memberships", call("GET", "/api/public/organizations/memberships", org), [])
step("not recorded", "project key", "GET /api/public/v2/prompts", call("GET", "/api/public/v2/prompts", project), [])
step("not recorded", "project key", "GET /api/public/v2/datasets", call("GET", "/api/public/v2/datasets", project), [])
Q = {"view": "observations", "metrics": [{"measure": "count", "aggregation": "count"}], "dimensions": [], "filters": [],
     "fromTimestamp": L.iso(L.now() - 60 * L.MIN), "toTimestamp": L.iso(L.now())}
step("not recorded", "project key", "GET /api/public/v2/metrics",
     call("GET", "/api/public/v2/metrics?" + urllib.parse.urlencode({"query": json.dumps(Q)}), project), [])
step("not recorded", "wrong key", "GET /api/public/v2/observations", call("GET", OBS, project + "x"), [])
ui.close()

cols = ["group", "account", "action", "event_kind", "resource_type", "outcome", "surface", "route", "result_count", "refs", "project_id", "id"]
with (L.RESULTS / "events.tsv").open("w") as f:
    f.write("\t".join(["group", "account", "action", "event_kind", "resource_type", "event_action", *cols[5:]]) + "\n")
    rows_by_id = {r["id"]: r for r in L.audit_rows()}
    for k in known:
        r = rows_by_id.get(k["id"], {})
        f.write("\t".join(str(x) for x in [k["group"], k["account"], k["what"], r.get("event_kind", "none"), r.get("resource_type", ""), r.get("action", ""),
                                           *[r.get(c, "") for c in cols[5:-1]], k["id"]]) + "\n")
L.save(phase_a_end=L.iso(L.now()), billing=made["billing"], known_ids=[k["id"] for k in known if k["id"]])
log.done()
