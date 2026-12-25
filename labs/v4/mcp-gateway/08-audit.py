"""Step 08, called by 08-audit.sh: make one change of each kind, then read the audit records.

  08-audit.py oss    make the changes, note how many records they left
  08-audit.py ee     the same with the licence, then judge both and take the screenshots
"""

import json
import sys
import time

import lablib as L
from lablib import Mcp, said

mode = sys.argv[1]
owner, st = L.owner(), L.state()
alice = L.Session(**{k: L.accounts()["alice"][k] for k in ("email", "password")})
run = L.Run(f"08-{mode}", f"Audit log, {'without a licence' if mode == 'oss' else 'with an Enterprise licence'}", screens=mode == "ee")
A = "aiGateway"
USER = [{"scope": "USER", "userId": st["people"]["bob"]["id"]}]


def ids(proc: str, key: str) -> dict[str, str]:
    return {r["name"]: r["id"] for r in owner.query(f"{A}.{proc}.list")[key]}


def records(resource_ids: list[str]) -> list[dict]:
    """audit_logs in Postgres and, where the table exists, in ClickHouse."""
    quoted = ",".join(f"'{i}'" for i in resource_ids)
    pg = L.psql(f"""SELECT coalesce(json_agg(json_build_object('type', resource_type, 'action', action, 'id', resource_id, 'user', user_id, 'after', after)
                    ORDER BY created_at), '[]') FROM audit_logs WHERE resource_id IN ({quoted})""")
    out = [{"store": "Postgres", **r} for r in json.loads(pg)]
    if L.ch("SELECT count() AS n FROM system.tables WHERE database = currentDatabase() AND name = 'audit_logs'")[0]["n"] not in (0, "0"):
        out += [{"store": "ClickHouse", **r} for r in L.ch(f"""SELECT resource_type AS type, action, resource_id AS id, user_id AS user, after
                 FROM audit_logs WHERE resource_id IN ({quoted}) ORDER BY timestamp""")]
    return out


owner.mutate(f"{A}.mcp.create", name="audit-probe", url="http://catalog-mcp:8000/mcp")
server = ids("mcp", "servers")["audit-probe"]
owner.mutate(f"{A}.mcpAccessPolicies.create", name="audit-probe", patterns=["audit-probe:*"], assignments=USER)
policy = ids("mcpAccessPolicies", "policies")["audit-probe"]
owner.mutate(f"{A}.mcpAccessPolicies.update", id=policy, name="audit-probe", patterns=["audit-probe:search"], assignments=USER)
owner.mutate(f"{A}.guardrails.create", name="audit-probe", type="REGEX", action="LOG", targets=["TOOL_CALL_RESULTS"], presets=["email"], containsWords=[], assignments=USER)
guardrail = ids("guardrails", "rows")["audit-probe"]
key = alice.mutate(f"{A}.createApiKey", name="audit-probe", metadata={"team": "support"}, issuedAs="user")["id"]
refused = alice.attempt(f"{A}.mcp.create", name="audit-probe-2", url="http://catalog-mcp:8000/mcp")
run.note("alice", "aiGateway.mcp.create", refused)
call = Mcp("alice").call("catalog__get_item", {"id": f"audit-{mode}"})
run.note("alice", "tools/call catalog__get_item", said(call))
denied = Mcp("alice").call("catalog__delete_item", {"id": f"audit-{mode}"})
run.note("alice", "tools/call catalog__delete_item", said(denied))
owner.mutate(f"{A}.guardrails.delete", target={"type": "ids", "ids": [guardrail]})
owner.mutate(f"{A}.mcpAccessPolicies.delete", target={"type": "ids", "ids": [policy]})
owner.mutate(f"{A}.mcp.delete", id=server)
alice.mutate(f"{A}.revokeApiKey", id=key)

resource = {server: "server", policy: "policy", guardrail: "guardrail", key: "gateway key"}
people = {st["people"][w]["id"]: w for w in ("alice", "bob")} | {owner.user["id"]: "owner"}
if mode == "ee":
    # Postgres has them at once; the page reads ClickHouse, which the worker fills from a staging table.
    secs, _ = L.until(lambda: records(list(resource)), lambda rows: sum(r["store"] == "ClickHouse" for r in rows) >= 9, limit=180)
    run.note("lab", "seconds until all nine records were in ClickHouse", str(secs))
else:
    time.sleep(15)  # records move to ClickHouse a little later, so give an absent one the same chance
rows = records(list(resource))
run.data["records"] = rows
for r in rows:
    run.note("lab", f"audit record in {r['store']}", f"{r['type']} · {r['action']} · {resource[r['id']]} audit-probe · by {people.get(r['user'], r['user'])}")
if mode == "oss":
    run.note("lab", "audit records of these nine changes", str(len(rows)))
    run.check("without a licence no record is written", rows == [], str(rows)[:300])
    run.finish()

got = {(resource[r["id"]], r["action"], people.get(r["user"])) for r in rows}
want = {("server", "create", "owner"), ("server", "delete", "owner"), ("policy", "create", "owner"), ("policy", "update", "owner"), ("policy", "delete", "owner"),
        ("guardrail", "create", "owner"), ("guardrail", "delete", "owner"), ("gateway key", "create", "alice"), ("gateway key", "delete", "alice")}
run.check("with the licence each change has a record with its author", want <= got, f"missing {want - got}")
everything = L.psql("SELECT coalesce(string_agg(audit_logs::text, ' '), '') FROM audit_logs")
if any(r["store"] == "ClickHouse" for r in rows):
    everything += json.dumps(L.ch("SELECT * FROM audit_logs"))
run.check("tool calls are not in the audit log, neither the allowed nor the refused one", f"audit-{mode}" not in everything and "catalog__" not in everything)
run.check("alice's refused attempt to register a server is not in it either", "audit-probe-2" not in everything)
page = {}
for who in ("owner", "alice"):
    page[who] = run.browse(who, "audit-logs", "Settings → Audit Logs", f"/organization/{L.ORG}/settings/audit-logs")
if run.ui:
    run.check("the owner sees the records in Settings, alice has no such page", "gatewayGuardrail" in page["owner"] and "gatewayGuardrail" not in page["alice"], page["owner"][-300:])
run.finish()
