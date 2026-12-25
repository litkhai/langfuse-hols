"""02-setup.py — accounts, keys, one trace, and a second organization.

Olivia (OWNER) comes from the headless init. This step adds Adam (ADMIN), Mia (MEMBER) and Oscar, who
belongs to no organization, an organization API key and one trace with a score, so that there is
something to read. No model is called: the spans are written over OTLP with fixed text.
"""

import secrets
import time

import lablib as L

log = L.Log("02-setup", "accounts, keys, one trace")
e = L.env()
admin_api = e["ADMIN_API_KEY"]

people = {}
for name, full, role in (("admin", "Adam Admin", "ADMIN"), ("member", "Mia Member", "MEMBER"), ("outsider", "Oscar Outsider", None)):
    people[name] = {"email": f"{name}@example.com", "password": "Aa1!" + secrets.token_hex(10), "role": role}
    status, body = L.api("POST", "/api/auth/signup", body={"name": full, "email": people[name]["email"], "password": people[name]["password"]})
    log.check(f"sign up {name}", 200, status)
L.save(people=people)

status, key = L.api("POST", f"/api/admin/organizations/{L.ORG}/apiKeys", bearer=admin_api, body={"note": "audit export lab"})
log.check("organization API key (admin API)", 201, status)
org_auth = f"{key['publicKey']}:{key['secretKey']}"
project_auth = f"{e['LANGFUSE_INIT_PROJECT_PUBLIC_KEY']}:{e['LANGFUSE_INIT_PROJECT_SECRET_KEY']}"
L.save(org_auth=org_auth, project_auth=project_auth)

for name in ("admin", "member"):
    uid = L.session(name).user["id"]
    status, _ = L.api("PUT", "/api/public/organizations/memberships", org_auth, {"userId": uid, "role": people[name]["role"]})
    log.check(f"{name} joins the organization as {people[name]['role']}", 200, status)

# A second organization with its own change event: none of it may show up in the first one's files.
status, other = L.api("POST", "/api/admin/organizations", bearer=admin_api, body={"name": "Other Org"})
log.check("second organization (admin API)", 201, status)

trace, root, child = secrets.token_hex(16), secrets.token_hex(8), secrets.token_hex(8)
t = time.time_ns()


def attr(k, v):
    return {"key": k, "value": {"stringValue": v}}


spans = [
    {"traceId": trace, "spanId": root, "name": "answer-question", "kind": 1, "startTimeUnixNano": str(t - 2 * 10**9), "endTimeUnixNano": str(t),
     "attributes": [attr("langfuse.observation.input", "How long are audit logs kept?"), attr("langfuse.observation.output", "As long as the archive keeps them."),
                    attr("langfuse.trace.name", "answer-question")]},
    {"traceId": trace, "spanId": child, "parentSpanId": root, "name": "retrieve", "kind": 1, "startTimeUnixNano": str(t - 10**9), "endTimeUnixNano": str(t - 10**8)},
]
status, _ = L.api("POST", "/api/public/otel/v1/traces", project_auth,
                  {"resourceSpans": [{"resource": {"attributes": [attr("service.name", "audit-lab")]}, "scopeSpans": [{"scope": {"name": "lab"}, "spans": spans}]}]})
log.check("two spans over OTLP", 200, status)
status, _ = L.api("POST", "/api/public/scores", project_auth, {"traceId": trace, "name": "helpful", "value": 1, "dataType": "NUMERIC"})
log.check("one score", 200, status)
for _ in range(60):
    if L.ch(f"SELECT count() AS n FROM events_full WHERE trace_id = '{trace}'")[0]["n"] >= 2:
        break
    time.sleep(2)
log.check("spans in ClickHouse", 2, L.ch(f"SELECT uniqExact(span_id) AS n FROM events_full WHERE trace_id = '{trace}'")[0]["n"])
L.save(trace=trace, root=root, other_org=other["id"])

log.say("  audit events so far:")
for r in L.audit_rows():
    log.say(f"    {r['org_id']} · {r['event_kind']} · {r['resource_type']}.{r['action']} · actor {r['actor_type']} {r['actor_name']}")
log.done()
