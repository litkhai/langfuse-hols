"""Step 02 — people, gateway keys and the recording project.

alice and bob sign up and get the organization role AI_GATEWAY: they may call the gateway and manage
their own keys, nothing else. Each creates a key; the owner creates a service account key. The gateway
records into the init project with ingestion mode FULL (inputs and outputs are stored).
Secrets stay in .run/state.json (mode 600).
"""

import secrets

import httpx

import lablib as L

owner = L.owner()
people = L.state().get("people", {})
for name in ("alice", "bob"):
    if name in people:
        continue
    people[name] = {"email": f"{name}@example.com", "password": secrets.token_hex(12) + "-Lf!"}
    r = httpx.post(f"{L.WEB}/api/auth/signup", json={"name": name.title(), **people[name]}, timeout=30)
    assert r.status_code == 200, f"signup {name}: HTTP {r.status_code} {r.text[:200]}"
    owner.mutate("members.create", emails=[people[name]["email"]], orgRole="AI_GATEWAY")
    people[name]["id"] = L.Session(people[name]["email"], people[name]["password"]).user["id"]
L.update_state(people=people)

owner.mutate("aiGateway.updateConfig", defaultIngestionProjectId=L.PROJECT_ID, ingestionMode="FULL")
keys = L.state().get("keys", {})
for who, name, kind in (("alice", "alice", "user"), ("bob", "bob", "user"), ("owner", "nightly-agent", "serviceAccount")):
    if name not in keys:
        s = owner if who == "owner" else L.Session(people[who]["email"], people[who]["password"])
        k = s.mutate("aiGateway.createApiKey", name=f"{name}-key", metadata={"team": {"alice": "support", "bob": "sales"}.get(who, "batch")}, issuedAs=kind)
        keys[name] = {"id": k["id"], "secret": k["secretKey"]}
L.update_state(keys=keys)

run = L.Run("02", "People, keys, recording")
org = f"/organization/{L.ORG}"
run.browse("owner", "members", "open Members", f"{org}/settings/members")
for who in ("owner", "alice", "bob"):
    run.browse(who, "keys", "open AI Gateway → API keys", f"{org}/ai-gateway/api-keys")
    run.browse(who, "mcp-empty", "open AI Gateway → MCP, nothing registered", f"{org}/ai-gateway/mcp")
cfg = owner.query("aiGateway.getConfig")["config"]
run.check("gateway records into the project in mode FULL", cfg["ingestionMode"] == "FULL" and cfg["defaultIngestionProjectId"] == L.PROJECT_ID)
run.check("three keys issued", len(keys) == 3)
run.finish()
