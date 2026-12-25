"""03-public-api.py — the export through GET/PUT/DELETE /api/public/organizations/audit-log-export.

An organization key creates, reads and deletes it; a project key, no key and a wrong body are refused.
The export is deleted again at the end, so step 04 starts from an empty UI.
"""

import lablib as L

log = L.Log("03-public-api", "set up through the public API")
s = L.state()
org, project = s["org_auth"], s["project_auth"]
P = L.EXPORT_API


def call(who, method, auth, body=None, note=""):
    status, out = L.api(method, P, auth, body)
    msg = f"HTTP {status}" + (f" {L.message(out)}" if status != 200 or method == "DELETE" else "")
    log.row(who, f"`{method} {P}`{note}", msg)
    return status, out, msg


st, _, msg = call("organization key", "GET", org, note=" before any export exists")
log.check("GET before setup", "HTTP 404 Audit log export is not configured for this organization", msg)

st, out, _ = call("organization key", "PUT", org, L.export_config(), " with a complete body")
log.check("PUT with an organization key", 200, st)
log.say("  response: " + ", ".join(f"{k}={out[k]}" for k in sorted(out) if k not in ("accessKeyId", "id")))
log.check("field groups when the body names none", ["audit_snapshots", "audit_query_details"], out["exportFieldGroups"])
log.check("the response holds the secret access key", False, "secretAccessKey" in out or L.S3_SECRET in str(out))

st, out, _ = call("organization key", "GET", org)
log.check("GET after the PUT: status, enabled, syncStatus", (200, True, "idle"), (st, out["enabled"], out["syncStatus"]))

for note, body in ((" with a prefix that lacks the trailing slash", L.export_config(prefix="langfuse")),
                   (" with a project export's field `exportSource`", L.export_config(exportSource="OBSERVATIONS_V2"))):
    st, out, msg = call("organization key", "PUT", org, body, note)
    log.check(f"PUT{note}", 400, st)
    log.say(f"    {str(out)[:300]}")

for who, auth in (("project key", project), ("no key", None)):
    want = 403 if auth else 401
    for method in ("GET", "PUT", "DELETE"):
        st, _, msg = call(who, method, auth, L.export_config(bucketName="somewhere-else") if method == "PUT" else None)
        log.check(f"{method} with {who}", want, st)
        log.say(f"    {msg}")
log.check("bucket after the refused PUTs", L.BUCKET, L.api("GET", P, org)[1]["bucketName"])

st, _, msg = call("organization key", "DELETE", org)
log.check("DELETE", "HTTP 200 Audit log export successfully deleted", msg)
st, _, msg = call("organization key", "DELETE", org, note=" a second time")
log.check("DELETE when there is none", 404, st)
log.check("objects written to the bucket so far", 0, len(L.objects()))
log.done()
