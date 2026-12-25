"""06-windows.py — four export windows, each with something different in it. Takes 45 to 70 minutes.

A run exports what ClickHouse stored up to 20 minutes ago, so the script writes events, waits for them to
come of age, and compares each file with audit_logs right after its export:

  window 1  scheduler tick  Parquet, all field groups     the events of steps 02–05
  window 2  "Run now"       Parquet, both groups off      a late row, a row inserted twice, a support-access row
  window 3  scheduler tick  JSONL + gzip, query details   one change and one read
  window 4  "Run now"       Parquet, all field groups     a row of window 1, inserted again

After window 1 it also stores a row whose inserted_at lies inside the window already exported.
"""

import time
import urllib.parse
import uuid
from datetime import timedelta

import lablib as L

log = L.Log("06-windows", "four export windows")
s = L.state()
org, project = s["org_auth"], s["project_auth"]
windows: dict[str, list[dict]] = {}


def status() -> dict:
    return L.api("GET", L.EXPORT_API, org)[1]


def put(**over) -> dict:
    st, out = L.api("PUT", L.EXPORT_API, org, L.export_config(**over))
    log.check(f"PUT {over}", 200, st)
    log.row("organization key", f"`PUT` {over}", f"HTTP {st} syncStatus={out['syncStatus']} lastSyncAt={out['lastSyncAt']}")
    return out


def exported_past(t, why, limit_min=4):
    """Wait until the export covers insert time `t`; returns the manifests that are new."""
    have = {m["manifest"] for ws in windows.values() for m in ws}
    end = L.now() + limit_min * L.MIN
    while L.now() < end:
        c = status()
        if c["lastSyncAt"] and L.parse(c["lastSyncAt"]) > t and c["syncStatus"] != "running":
            return [m for m in L.manifests() if m["manifest"] not in have]
        time.sleep(3)
    raise SystemExit(f"✗ {why}: not exported after {limit_min} min: {status()}")


def record(name: str, ms: list[dict]):
    windows[name] = []
    log.check(f"{name}: at least one new manifest", True, len(ms) >= 1)
    for m in ms:
        c = L.compare(m)
        windows[name].append({**m, "compare": c})
        log.say(f"  {name}: [{c['min']}, {c['max']}) → {c['key']} ({c['bytes']} B, {c['columns']} columns, extra: {c['extra_columns']})")
        log.check(f"{name}: ids in the file = ids in audit_logs for the window, manifest rowCount",
                  (c["table_ids"], 0, 0, c["file_rows"]), (c["file_ids"], c["only_in_file"], c["only_in_table"], c["manifest_rows"]))
        log.say(f"    file rows {c['file_rows']}, table rows {c['table_rows']}, core columns complete: {c['core_complete']}")
    L.save(windows=windows)


def copy_row(source_id: str, **replace) -> None:
    """Insert a copy of an audit_logs row, with a new inserted_at unless one is given."""
    rep = {"inserted_at": "now64(3)", **replace}
    # The source row comes from a subquery: next to REPLACE ('…' AS id), `WHERE id = …` would mean the new id.
    L.ch(f"INSERT INTO audit_logs SELECT * REPLACE ({', '.join(f'{v} AS {k}' for k, v in rep.items())}) FROM (SELECT * FROM audit_logs FINAL WHERE id = '{source_id}')")


def make_events(tag: str) -> list[str]:
    before = {r["id"] for r in L.audit_rows()}
    L.api("POST", "/api/public/v2/prompts", project, {"name": f"prompt-{tag}", "type": "text", "prompt": f"Prompt text of {tag}.", "labels": []})
    L.api("GET", "/api/public/v2/observations?" + urllib.parse.urlencode({"limit": 10, "name": "retrieve"}), project)
    rows = L.audit_rows(before)
    log.say(f"  events for {tag}: " + ", ".join(f"{r['event_kind']}.{r['resource_type']}.{r['action']}" for r in rows))
    return [r["id"] for r in rows]


# ── window 1: the scheduler, every 20 minutes on the clock ──────────────────────────────────────
a_end = L.parse(s["phase_a_end"])
t = a_end + 20 * L.MIN + timedelta(seconds=5)
tick = t.replace(minute=0, second=0, microsecond=0) + 20 * L.MIN * (t.minute // 20 + 1)
log.say(f"  last event of step 05 stored by {a_end:%H:%M:%S}; the first scheduler tick that covers it is {tick:%H:%M}")
boundary = tick - 20 * L.MIN
L.sleep_until(boundary + timedelta(seconds=20), log, "window 1 ends 20 min before that tick; what follows belongs to window 2")

prompt_id = L.ch(f"SELECT id FROM audit_logs WHERE org_id = '{L.ORG}' AND resource_type = 'prompt' AND action = 'create' LIMIT 1")[0]["id"]
special = {k: str(uuid.uuid4()) for k in ("late", "twice", "support", "skew")}
copy_row(prompt_id, id=f"'{special['late']}'", timestamp="now64(3) - INTERVAL 5 DAY", resource_id="'late-row'")
copy_row(prompt_id, id=f"'{special['twice']}'", resource_id="'inserted-twice'")
copy_row(special["twice"])
copy_row(prompt_id, id=f"'{special['support']}'", support_access="true", resource_id="'support-access-row'")
planted = L.ch(f"SELECT id, count() AS n FROM audit_logs WHERE id IN {tuple(special.values())} GROUP BY id")
log.check("planted rows are in audit_logs", {special["late"], special["twice"], special["support"]}, {r["id"] for r in planted})
log.say("  rows stored for the one inserted twice: " + ", ".join(str(r["n"]) for r in planted if r["id"] == special["twice"]))
ids2 = make_events("window-2")
b_end = L.now()
time.sleep(75)  # window 2 ends in this gap
ids3 = make_events("window-3")
log.check("window 3's events are stored before the tick", True, L.now() < tick)
L.save(special=special, ids2=ids2, ids3=ids3)

L.sleep_until(tick, log, "scheduler tick")
record("window 1", exported_past(a_end, "window 1"))
c = status()
log.say(f"  API: syncStatus={c['syncStatus']} lastSyncAt={c['lastSyncAt']} nextSyncAt={c['nextSyncAt']}")
log.row("organization key", f"`GET {L.EXPORT_API}` after the first scheduled run", f"syncStatus={c['syncStatus']} lastSyncAt={c['lastSyncAt']} nextSyncAt={c['nextSyncAt']}")
w1 = windows["window 1"][-1]["window"]
log.check("window 1 ends 20 min before the run (s)", 1200, round((L.parse(windows["window 1"][-1]["createdAt"]) - L.parse(w1["maxTimestamp"])).total_seconds()),
          ok=abs((L.parse(windows["window 1"][-1]["createdAt"]) - L.parse(w1["maxTimestamp"])).total_seconds() - 1200) < 30)

inside = L.ch_time(L.iso(L.parse(w1["maxTimestamp"]) - 2 * L.MIN))
copy_row(prompt_id, id=f"'{special['skew']}'", inserted_at=inside, resource_id="'inserted-behind-the-window'")
copy_row(prompt_id)  # the same event a second time, as a retried insert would write it
dup_at = L.now()
L.save(dup=prompt_id)
log.say(f"  stored: one row with inserted_at {inside}, and event {prompt_id} once more")

# ── window 2: both field groups off, "Run now" ──────────────────────────────────────────────────
ui = L.UI("owner", "admin")
FORM = 2650
log.shots("owner", "open the export after the first scheduled run", ui.do("owner", "after-window-1", path=L.EXPORT_PAGE, height=FORM, reload=True))
r = ui.do("admin", "field-groups-off", path=L.EXPORT_PAGE, height=FORM, reload=True,
          do=[["set", "Change snapshots", False], ["set", "Query details", False], ["shot", "unticked"], ["click", "Save"]])
log.shots("admin", "untick Change snapshots and Query details, Save", r)
log.check("field groups after the save", [], status()["exportFieldGroups"])
L.sleep_until(b_end + 20 * L.MIN + timedelta(seconds=30), log, "window 2's events are 20 min old")
r = ui.do("admin", "run-now-window-2", path=L.EXPORT_PAGE, height=FORM, reload=True, do=[["click", "Run now"]])
log.shots("admin", "Run now", r)
record("window 2", exported_past(b_end, "window 2"))
log.shots("owner", "open the export after Run now", ui.do("owner", "after-window-2", path=L.EXPORT_PAGE, height=FORM, reload=True))

# ── window 3: JSONL + gzip, query details only, the next scheduler tick ─────────────────────────
put(fileType="JSONL", compressed=True, exportFieldGroups=["audit_query_details"])
c = status()
log.check("next scheduled run", L.iso(tick + 20 * L.MIN), c["nextSyncAt"])
L.sleep_until(tick + 20 * L.MIN, log, "scheduler tick")
record("window 3", exported_past(L.parse(windows["window 2"][-1]["window"]["maxTimestamp"]) + L.MIN, "window 3"))

# ── window 4: all groups again, "Run now"; it holds the repeated event ──────────────────────────
put(fileType="PARQUET", exportFieldGroups=["audit_snapshots", "audit_query_details"])
L.sleep_until(dup_at + 20 * L.MIN + timedelta(seconds=30), log, "the repeated event is 20 min old")
log.shots("admin", "Run now", ui.do("admin", "run-now-window-4", path=L.EXPORT_PAGE, height=FORM, reload=True, do=[["click", "Run now"]]))
record("window 4", exported_past(dup_at, "window 4"))
ui.close()
log.done()
