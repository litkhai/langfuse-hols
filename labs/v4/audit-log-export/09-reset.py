"""09-reset.py — Reset in the UI, set the export up again, and see what FULL_HISTORY exports.

Reset deletes the configuration, not the files. A new export with FULL_HISTORY starts at the oldest event
again, so every event arrives a second time; the archive keeps one row per id.
"""

import time

import lablib as L

log = L.Log("09-reset", "reset, set up again, load again")
s = L.state()
org = s["org_auth"]
before = {o["key"] for o in L.objects()}
old = {m["manifest"] for m in L.manifests()}
ui = L.UI("owner", "admin")
r = ui.do("admin", "reset", path=L.EXPORT_PAGE, height=2650, reload=True, do=[["click", "Reset"]])
log.shots("admin", "Reset", r)
st, out = L.api("GET", L.EXPORT_API, org)
log.row("organization key", f"`GET {L.EXPORT_API}` after Reset", f"HTTP {st} {L.message(out)}")
log.check("GET after Reset", 404, st)
log.check("files in the bucket after Reset", len(before), len(L.objects()))
log.shots("owner", "open Audit Logs after Reset", ui.do("owner", "audit-page-after-reset", path=L.AUDIT_PAGE, height=1700, reload=True))

# The same event stored twice within one window. Merges are stopped until the export is done: otherwise
# ClickHouse may remove the second row first, and the file would say nothing about the export.
twice = s["special"]["twice"]
L.ch("SYSTEM STOP MERGES audit_logs")
L.ch(f"INSERT INTO audit_logs SELECT * FROM audit_logs WHERE id = '{twice}' LIMIT 1")
log.check("rows of that event in audit_logs before the export (merges stopped)", 2, L.ch(f"SELECT count() AS n FROM audit_logs WHERE id = '{twice}'")[0]["n"])

st, out = L.api("PUT", L.EXPORT_API, org, L.export_config())
log.row("organization key", f"`PUT {L.EXPORT_API}` again, FULL_HISTORY", f"HTTP {st} syncStatus={out['syncStatus']} lastSyncAt={out['lastSyncAt']}")
t0 = L.now()
log.shots("admin", "Run now", ui.do("admin", "run-now-after-reset", path=L.EXPORT_PAGE, height=2650, reload=True, do=[["click", "Run now"]]))
ui.close()
for _ in range(60):
    c = L.api("GET", L.EXPORT_API, org)[1]
    if c["lastSyncAt"] and L.parse(c["lastSyncAt"]) > t0 - 20.1 * L.MIN and c["syncStatus"] == "up_to_date":
        break
    time.sleep(2)
new = [m for m in L.manifests() if m["manifest"] not in old]
log.say(f"  one Run now, {len(new)} new windows (20 min each, queued one after the other until the lag buffer):")
for m in new:
    log.say(f"    {m['window']['minTimestamp']} – {m['window']['maxTimestamp']}  {m['files'][0]['rowCount']} rows")
log.check("one Run now catches up over several windows", True, len(new) > 1)
log.check("rows of that event in audit_logs after the export", 2, L.ch(f"SELECT count() AS n FROM audit_logs WHERE id = '{twice}'")[0]["n"])
log.check("rows of that event in the new files: the export keeps one per id", 1,
          sum(L.ch(f"SELECT count() AS n FROM {L.s3(m['files'][0]['key'])} WHERE id = '{twice}'")[0]["n"] for m in new))
L.ch("SYSTEM START MERGES audit_logs")
new_ids = {r["id"] for m in new for r in L.ch(f"SELECT id FROM {L.s3(m['files'][0]['key'])}")}
prev = {r["id"] for r in L.ch("SELECT id FROM audit.audit_archive FINAL")}
log.check("events of the first four windows that were exported again", len(prev), len(prev & new_ids))
log.check("the row stored behind the window is in the new files", True, s["special"]["skew"] in new_ids)
log.check("the support-access row is in the new files", False, s["special"]["support"] in new_ids)

L.sql_file("02-load.sql")
r = L.ch("SELECT count() AS final, uniqExact(id) AS ids FROM audit.audit_archive FINAL")[0]
log.check("archive after the load: one row per id", (len(prev | new_ids),) * 2, (r["final"], r["ids"]))
log.check("the change of window 2 now has its snapshot: the newest export wins", 1,
          L.ch(f"SELECT countIf(after != '') AS n FROM audit.audit_archive FINAL WHERE id = '{s['ids2'][0]}'")[0]["n"])
log.done()
