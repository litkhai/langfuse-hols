"""10-empty-window.py — what a run leaves when nothing was stored in its window.

Presses "Run now" (the call behind the button) until a window holds no event: the first of these runs
still picks up what happened 20 minutes ago.
"""

import time

import lablib as L

log = L.Log("10-empty-window", "a window without events")
s = L.state()
admin = L.session("admin")
have = {m["manifest"] for m in L.manifests()}
empty = None
for _ in range(8):
    st, out = admin.trpc("auditLogExport.runNow", {"orgId": L.ORG}, True)
    log.row("admin", "tRPC `auditLogExport.runNow`", f"HTTP {st}")
    new = []
    for _ in range(20):
        time.sleep(2)
        new = [m for m in L.manifests() if m["manifest"] not in have]
        if new:
            break
    for m in new:
        have.add(m["manifest"])
        log.say(f"  {m['window']['minTimestamp']} – {m['window']['maxTimestamp']}  {m['files'][0]['rowCount']} rows, {m['files'][0]['sizeBytes']} B")
        if m["files"][0]["rowCount"] == 0:
            empty = m
    if empty:
        break
    time.sleep(15)
log.check("a window without events still gets a manifest", True, empty is not None)
log.check("events stored in that window", 0, L.compare(empty)["table_ids"])
log.check("its file exists", True, empty["files"][0]["key"] in {o["key"] for o in L.objects()})
log.check("rows s3() reads from it", 0, L.ch(f"SELECT count() AS n FROM {L.s3(empty['files'][0]['key'])}")[0]["n"])
log.done()
