"""07-files.py — what the four windows left in the bucket, and what is in the files.

Reads the manifests and files step 06 produced and compares them with results/events.tsv (step 05), with
the rows step 06 planted, and with the audit_logs table.
"""

import json

import lablib as L

log = L.Log("07-files", "files, manifests and contents")
s = L.state()
W = s["windows"]
sp = s["special"]

# ── layout ──────────────────────────────────────────────────────────────────────────────────────
log.say("  objects in the bucket:")
for o in L.objects():
    log.say(f"    {o['bytes']:>7} B  {o['key']}")
ms = L.manifests()
log.say("  the first manifest:\n" + "\n".join("    " + line for line in json.dumps({k: v for k, v in ms[0].items() if k != "manifest"}, indent=2).splitlines()))
log.check("windowColumn, exportSource, orgId of every manifest", [("inserted_at", "AUDIT_LOGS", L.ORG)],
          sorted({(m["windowColumn"], m["exportSource"], m["orgId"]) for m in ms}))
log.check("one file per manifest", [1], sorted({len(m["files"]) for m in ms}))
stem = lambda key: key.rsplit("/", 1)[1].split(".")[0]
log.check("file and manifest are named after the window end, to the second", True,
          all(stem(m["manifest"]) == stem(m["files"][0]["key"]) == m["maxTimestamp"][:19].replace(":", "-") for m in ms))
log.check("each window starts where the one before it ended", True,
          all(a["window"]["maxTimestamp"] == b["window"]["minTimestamp"] for a, b in zip(ms, ms[1:])))
log.say("  windows: " + " | ".join(f"{m['window']['minTimestamp'][11:19]}–{m['window']['maxTimestamp'][11:19]} {m['files'][0]['rowCount']} rows" for m in ms))

# ── columns per field group setting ─────────────────────────────────────────────────────────────
for name, want in (("window 1", L.SNAPSHOTS + L.QUERY_DETAILS), ("window 2", []), ("window 3", L.QUERY_DETAILS), ("window 4", L.SNAPSHOTS + L.QUERY_DETAILS)):
    log.check(f"{name}: columns after the {len(L.CORE)} core columns", want, W[name][-1]["compare"]["extra_columns"])
    log.check(f"{name}: core columns complete", True, W[name][-1]["compare"]["core_complete"])

all_cols = [c["name"] for c in L.ch("SELECT name FROM system.columns WHERE database = 'default' AND table = 'audit_logs' ORDER BY position")]
missing = [c for c in all_cols if c not in L.CORE + L.SNAPSHOTS + L.QUERY_DETAILS]
log.check("columns of audit_logs that no field group exports", ["support_access", "ip", "user_agent", "request_id", "inserted_at"], missing)
filled = L.ch(f"SELECT countIf(ip != '') AS ip, countIf(user_agent != '') AS user_agent, countIf(request_id != '') AS request_id, count() AS all FROM audit_logs FINAL WHERE org_id = '{L.ORG}'")[0]
log.say(f"  rows where the table has them: {filled}")


def ids(name: str) -> dict[str, int]:
    out: dict[str, int] = {}
    for m in W[name]:
        for r in L.ch(f"SELECT id, count() AS n FROM {L.s3(m['files'][0]['key'], L.file_format(m['files'][0]))} GROUP BY id"):
            out[r["id"]] = out.get(r["id"], 0) + r["n"]
    return out


F = {name: ids(name) for name in W}

# ── the known events of step 05 ─────────────────────────────────────────────────────────────────
known = set(s["known_ids"])
log.check("events of step 05 found in window 1, each once", (len(known), len(known)), (len(known & F["window 1"].keys()), sum(F["window 1"].get(i, 0) for i in known)))
log.check("events of step 05 found in windows 2 and 3 (control: they belong to window 1)", 0, len(known & (F["window 2"].keys() | F["window 3"].keys())))
files1 = [L.s3(m["files"][0]["key"]) for m in W["window 1"]]
union1 = " UNION ALL ".join(f"SELECT * FROM {f}" for f in files1)
log.say("  events in window 1 by kind, resource and action:")
for r in L.ch(f"SELECT event_kind, resource_type, action, surface, route, outcome, count() AS n FROM ({union1}) GROUP BY ALL ORDER BY ALL"):
    log.say(f"    {r['n']:>2} × {r['event_kind']} {r['resource_type']}.{r['action']} {r['surface']} {r['route']} {r['outcome']}")
cols = ", ".join(L.CORE + ["ifNull(before, '') AS before", "ifNull(after, '') AS after", "ifNull(params, '') AS params", "resource_refs", "result_count"])
table_cols = ", ".join(L.CORE + ["before", "after", "params", "resource_refs", "result_count"])
diff = L.ch(f"SELECT count() AS n FROM (SELECT {cols} FROM ({union1}) EXCEPT SELECT {table_cols} FROM audit_logs)")[0]["n"]
log.check("rows of window 1 whose values differ from audit_logs, over all 24 columns", 0, diff)
orgs = L.ch(f"SELECT groupUniqArray(org_id) AS o, groupUniqArray(project_id) AS p FROM ({union1})")[0]
log.check("organizations in window 1 (the second organization has an event of its own)", [L.ORG], orgs["o"])
log.check("projects in window 1: organization level, app, invoicing", sorted(["", L.APP, s["billing"]]), sorted(orgs["p"]))
other = L.ch(f"SELECT count() AS n FROM audit_logs WHERE org_id = '{s['other_org']}'")[0]["n"]
log.check("events of the second organization in the table (control)", True, other > 0)

# ── the content that leaves the instance ────────────────────────────────────────────────────────
blob = f"concat(ifNull(before, ''), ifNull(after, ''), ifNull(params, ''))"
hits = L.ch(f"""SELECT countIf(position({blob}, 'Greet {{{{customer}}}} politely') > 0) AS prompt_text, countIf(position({blob}, '{L.S3_SECRET}') > 0) AS storage_secret,
    countIf(position({blob}, '{s['project_auth'].split(':')[1]}') > 0) AS project_secret_key, countIf(position({blob}, '{s['org_auth'].split(':')[1]}') > 0) AS org_secret_key,
    countIf(actor_email != '') AS with_email, countIf(position({blob}, 'How long are audit logs kept') > 0) AS trace_input FROM ({union1})""")[0]
log.check("rows with the deleted prompt's text in a snapshot (create and delete)", 2, hits["prompt_text"])
log.check("rows with the bucket secret, a project secret key, an organization secret key", (0, 0, 0), (hits["storage_secret"], hits["project_secret_key"], hits["org_secret_key"]))
log.check("rows with the input text of the trace that was read", 0, hits["trace_input"])
log.say(f"  rows with an actor email: {hits['with_email']}")
for label, where in (("a change (prompt.create)", "resource_type = 'prompt' AND action = 'create'"), ("a read (GET v2/observations)", "route = 'GET /api/public/v2/observations'")):
    r = L.ch(f"SELECT params, resource_refs, result_count, before, substring(after, 1, 160) AS after FROM ({union1}) WHERE {where} LIMIT 1")[0]
    log.say(f"  {label}: {json.dumps(r)}")

# ── a refused change: step 04 had the member call all five procedures, each answered with 403 ─────
r = L.ch(f"SELECT action, outcome, JSONExtractString(ifNull(after, ''), 'outcome') AS in_after, JSONExtractString(ifNull(after, ''), 'error') AS error "
         f"FROM ({union1}) WHERE actor_name = 'Mia Member' ORDER BY action")
log.check("the member's refused calls in the file: action, outcome column, outcome and error inside `after`",
          [("runNow", "success", "failure", "FORBIDDEN"), ("validate", "success", "failure", "FORBIDDEN")], [tuple(x.values()) for x in r])

# ── the planted rows ────────────────────────────────────────────────────────────────────────────
where_is = lambda i: {n: F[n][i] for n in F if i in F[n]}
r = L.ch(f"SELECT toString(timestamp) AS t FROM {L.s3(W['window 2'][-1]['files'][0]['key'])} WHERE id = '{sp['late']}'")
log.check("late row (event time 5 days ago) is in the window of its insert", {"window 2": 1}, where_is(sp["late"]))
log.say(f"    its timestamp in the file: {r[0]['t']}; window 2 starts at {W['window 2'][0]['window']['minTimestamp']}")
stored = L.ch(f"SELECT count() AS n FROM audit_logs WHERE id = '{sp['twice']}'")[0]["n"]
log.say(f"  rows of the event inserted twice that audit_logs still holds: {stored} (1 = merged by ClickHouse; step 09 repeats this with merges stopped)")
log.check("row inserted twice within one window is in the file once", {"window 2": 1}, where_is(sp["twice"]))
log.check("support-access row is in no file", {}, where_is(sp["support"]))
log.check("support-access row is in the table (control)", 1, L.ch(f"SELECT count() AS n FROM audit_logs FINAL WHERE id = '{sp['support']}'")[0]["n"])
log.check("event inserted again after window 1 is in two files", {"window 1": 1, "window 4": 1}, where_is(s["dup"]))
log.check("row stored behind the exported window is in no file", {}, where_is(sp["skew"]))
log.check("row stored behind the exported window is in the table (control)", 1, L.ch(f"SELECT count() AS n FROM audit_logs FINAL WHERE id = '{sp['skew']}'")[0]["n"])
end = L.ch_time(W["window 4"][-1]["window"]["maxTimestamp"])
lost = L.ch(f"SELECT groupArray(id) AS i FROM audit_logs FINAL WHERE org_id = '{L.ORG}' AND inserted_at < {end} AND id NOT IN ({', '.join(repr(i) for n in F for i in F[n])})")[0]["i"]
log.check("ids stored before the end of window 4 that no file has: the support-access row and the row behind the window", sorted([sp["support"], sp["skew"]]), sorted(lost))
total = sum(sum(v.values()) for v in F.values())
uniq = len(set().union(*[v.keys() for v in F.values()]))
log.check("rows in all files minus distinct ids", 1, total - uniq)
log.say(f"  {total} rows, {uniq} distinct ids in {len(ms)} files")
L.save(total_rows=total, distinct_ids=uniq)
log.done()
