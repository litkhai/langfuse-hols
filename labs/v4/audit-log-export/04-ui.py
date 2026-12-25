"""04-ui.py — the export through Organization settings → Audit Logs, as each account sees it.

Adam (ADMIN) fills in the form, saves, validates and runs it. Olivia (OWNER) sees the same export. Mia
(MEMBER) is refused on the page and in every tRPC call behind it.
"""

import lablib as L

log = L.Log("04-ui", "set up through the UI")
ui = L.UI("owner", "admin", "member")
FORM = 2650  # viewport height that shows the whole form

log.shots("admin", "open Audit Logs before setup", ui.do("admin", "audit-page-empty", path=L.AUDIT_PAGE, height=1250, reload=True))
log.shots("member", "open Audit Logs", ui.do("member", "audit-page", path=L.AUDIT_PAGE, reload=True))
log.shots("member", "open Scheduled audit log export", ui.do("member", "export-page", path=L.EXPORT_PAGE, reload=True))

r = ui.do("admin", "export-save", path=L.EXPORT_PAGE, height=FORM, reload=True, do=[
    ["shot", "empty form"],
    ["select", "Storage Provider", "S3 Compatible Storage"],
    ["fill", "Bucket Name", L.BUCKET], ["fill", "Endpoint URL", "http://minio:9000"], ["fill", "Region", "auto"],
    ["set", "Force Path Style", True],
    ["fill", "Access Key ID", L.S3_USER], ["fill", "Secret Access Key", L.S3_SECRET], ["fill", "Export Prefix", L.PREFIX],
    ["select", "Export Frequency", "Every 20 Minutes"],
    ["set", "Export enabled", True],
    ["shot", "filled in"], ["click", "Save"]])
log.shots("admin", "fill in the form and Save", r)
st, conf = L.api("GET", L.EXPORT_API, L.state()["org_auth"])
log.check("the API returns what the UI saved", ("every_20_minutes", "PARQUET", "FULL_HISTORY", True),
          (conf["exportFrequency"], conf["fileType"], conf["exportMode"], conf["enabled"]))
log.check("field groups of a new export in the UI", ["audit_snapshots", "audit_query_details"], conf["exportFieldGroups"])

r = ui.do("admin", "export-validate", path=L.EXPORT_PAGE, height=FORM, reload=True, do=[["click", "Validate"], ["wait", "Validation succeeded"]])
log.shots("admin", "Validate", r)
log.check("Validate says it succeeded", True, "Validation succeeded" in r["shots"][0]["message"])
log.check("objects in the bucket after Validate (the test file is deleted again)", 0, len(L.objects()))

r = ui.do("admin", "export-run-now-early", path=L.EXPORT_PAGE, height=FORM, reload=True, do=[["click", "Run now"]])
log.shots("admin", "Run now, minutes after the first event", r)
log.shots("owner", "open Scheduled audit log export", ui.do("owner", "export-page", path=L.EXPORT_PAGE, height=FORM, reload=True))
log.shots("owner", "open Audit Logs with the export set up", ui.do("owner", "audit-page", path=L.AUDIT_PAGE, height=1250, reload=True))
ui.close()

oldest = L.parse(L.ch(f"SELECT min(inserted_at) AS t FROM audit_logs WHERE org_id = '{L.ORG}'")[0]["t"].replace(" ", "T") + "Z")
age = (L.now() - oldest).total_seconds() / 60
log.say(f"  oldest audit event stored {age:.1f} min ago; the export leaves out the last 20 min")
log.check("manifests after that Run now", 0, len(L.manifests()), ok=None if age < 20 else True)
conf = L.api("GET", L.EXPORT_API, L.state()["org_auth"])[1]
log.say(f"  API: syncStatus={conf['syncStatus']} lastSyncAt={conf['lastSyncAt']} nextSyncAt={conf['nextSyncAt']} lastError={conf['lastError']}")

mia = L.session("member")
for proc, mutate in (("get", False), ("update", True), ("runNow", True), ("validate", True), ("delete", True)):
    body = {"orgId": L.ORG}
    if proc == "update":
        body |= {k: v for k, v in L.export_config(bucketName="somewhere-else").items()} | {"exportStartDate": None}
    st, out = mia.trpc(f"auditLogExport.{proc}", body, mutate)
    log.row("member", f"tRPC `auditLogExport.{proc}`", f"HTTP {st} {out}")
    log.check(f"member calls auditLogExport.{proc}", 403, st)
    log.say(f"    {out}")
log.check("bucket after the member's calls", L.BUCKET, L.api("GET", L.EXPORT_API, L.state()["org_auth"])[1]["bucketName"])
log.done()
