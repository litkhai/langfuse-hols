"""Step 04 — access policies: who may call which tool.

An entry is `server:tool` with `*` as wildcard; `-` in front excludes. Since 4.104.0 the two parts are
matched separately, and an entry without `:` checks only the tool name.
"""

import lablib as L
from lablib import Mcp, said

ORG = f"/organization/{L.ORG}/ai-gateway"
owner, st = L.owner(), L.state()
USER = {who: [{"scope": "USER", "userId": st["people"][who]["id"]}] for who in ("alice", "bob")}
P = "aiGateway.mcpAccessPolicies"


def policies() -> dict[str, dict]:
    return {p["name"]: p for p in owner.query(f"{P}.list")["policies"]}


old = [p["id"] for name, p in policies().items() if name != "Default"]
if old:
    owner.mutate(f"{P}.delete", target={"type": "ids", "ids": old})
run = L.Run("04", "Access policies per user, server and tool")
default = policies()
run.note("owner", "policies after the first server was added", str({n: p["patterns"] for n, p in default.items()}))
run.check("Langfuse created a Default policy that allows everything to everyone",
          default["Default"]["patterns"] == ["*"] and default["Default"]["assignments"][0]["scope"] == "ORGANIZATION")
everything = Mcp("alice").tools()


def client(who: str, server: str) -> Mcp:
    """helpdesk's own endpoint needs a 2025-11-25 client (03)."""
    return Mcp(who, server, L.LEGACY if server == "helpdesk" else L.MODERN)


def put(who: str, name: str, patterns: list[str]) -> None:
    have = policies().get(name)
    if have:
        owner.mutate(f"{P}.update", id=have["id"], name=name, patterns=patterns, assignments=USER[who])
    else:
        owner.mutate(f"{P}.create", name=name, patterns=patterns, assignments=USER[who])


def expect(who: str, patterns: list[str], why: str, want: list[str] | str, server: str = L.BUNDLE) -> None:
    """tools/list for `who`, polled until it is what we expect (at most 30 s), then recorded."""
    secs, got = L.until(lambda: client(who, server).tools(), lambda t: t == want if isinstance(want, list) else want in str(t), limit=30)
    run.note(who, f"policy {' , '.join(patterns)} — tools/list on /mcp/{server}", (", ".join(got) or "(empty list)") if isinstance(got, list) else got)
    run.check(f"{why} [{', '.join(patterns)} on {server}]", got == want if isinstance(want, list) else want in str(got), str(got))
    run.data.setdefault("policies", []).append({"who": who, "patterns": patterns, "server": server, "tools": got, "seconds_until_expected": secs})


def refused(who: str, tool: str, args: dict, code: str, why: str, server: str = L.BUNDLE) -> None:
    L.forget()
    r = client(who, server).call(tool, args)
    run.note(who, f"tools/call {tool} on /mcp/{server}", said(r))
    run.check(f"{why}; no upstream received it", code in str(r["raw"]) and not L.received("catalog") and not L.received("helpdesk"), said(r))


def allowed(who: str, tool: str, args: dict, why: str, server: str = L.BUNDLE) -> None:
    r = client(who, server).call(tool, args)
    run.note(who, f"tools/call {tool} on /mcp/{server}", said(r))
    run.check(why, r["result"] is not None, said(r))


# 1. alice: the bundle, without delete tools. Typing -delete_* in the form offers -*:delete_*, which means the same.
patterns = ["agent-tools:*", "-*:delete_*"]
if run.ui:
    run.browse("owner", "policy-support", "add access policy support for alice", f"{ORG}/mcp?tab=policies",
               [["css", "main button:has-text('policy'), header button:has-text('policy'), button:has-text('Add access policy'), button:has-text('Add policy')"],
                ["fill", "Name", "support"], ["focus", "Tools"], ["type", patterns[0]], ["press", "Enter"], ["type", "-delete_*"], ["press", "Enter"],
                ["press", "Tab"], ["focus", "Applies to"], ["type", "alice"], ["wait", 1200], ["press", "Enter"], ["press", "Tab"], ["snap", "filled"],
                ["click", "Add policy"], ["gone"]])
    run.check("the form stored the two entries", policies().get("support", {}).get("patterns") == patterns, str(policies().get("support")))
else:
    put("alice", "support", patterns)
no_delete = [t for t in everything if "delete_" not in t]
expect("alice", patterns, "an exclude hides the tool", no_delete)
allowed("alice", "catalog__get_item", {"id": "p-1"}, "alice may read")
refused("alice", "catalog__delete_item", {"id": "p-1"}, "mcp_tool_not_allowed", "alice may not delete")
refused("alice", "delete_ticket", {"id": "T-1"}, "mcp_server_not_allowed", "the source server's own endpoint is closed to alice", "helpdesk")
expect("bob", ["Default: *"], "bob, without a policy of his own, keeps the Default", everything)
allowed("bob", "catalog__delete_item", {"id": "p-1"}, "bob may delete under the Default policy")

# 2. bob: an exclude for a source server, applied inside the virtual server
put("bob", "sales", ["agent-tools:*", "-helpdesk:*"])
expect("bob", ["agent-tools:*", "-helpdesk:*"], "a source exclude removes that source from the bundle", [t for t in everything if t.startswith("catalog__")])
refused("bob", "helpdesk__search", {"query": "x"}, "mcp_tool_not_allowed", "helpdesk__search is refused")
put("bob", "sales", ["agent-tools:*", "-helpdesk:search"])
expect("bob", ["agent-tools:*", "-helpdesk:search"], "excluding one source's search keeps the other source's search", [t for t in everything if t != "helpdesk__search"])
allowed("bob", "catalog__search", {"query": "lamp"}, "catalog__search still answers")

# 3. entries without ':' check only the tool name
put("bob", "sales", ["search"])
expect("bob", ["search"], "an entry without ':' allows that tool name on every server", ["catalog__search", "helpdesk__search"])
expect("bob", ["search"], "also on a remote server's own endpoint", ["search"], "helpdesk")
refused("bob", "catalog__get_item", {"id": "p-1"}, "mcp_tool_not_allowed", "any other tool is refused")
put("bob", "sales", ["*", "-help*"])
expect("bob", ["*", "-help*"], "-help* does not block the server helpdesk, only tools named help*", everything)
put("bob", "sales", ["*", "-help*:*"])
expect("bob", ["*", "-help*:*"], "-help*:* does block it", [t for t in everything if t.startswith("catalog__")])
expect("bob", ["*", "-help*:*"], "and closes its own endpoint", "mcp_server_not_allowed", "helpdesk")

# 4. forms that give nothing
put("bob", "sales", ["agent-tools:helpdesk__*"])
expect("bob", ["agent-tools:helpdesk__*"], "an entry that spells out the prefix matches no tool", [])
put("bob", "sales", ["helpdesk:*"])
expect("bob", ["helpdesk:*"], "allowing a source server does not open the virtual server", "mcp_server_not_allowed")

# 5. two policies for one user are combined, so one policy's exclude does not hold against the other
put("bob", "sales", ["*", "-delete_*"])
expect("bob", ["*", "-delete_*"], "one policy with an exclude", [t for t in ["delete_item", "falcon_status", "get_item", "get_photo", "search"] if t != "delete_item"], "catalog")
put("bob", "sales-extra", ["catalog:*"])
expect("bob", ["*", "-delete_*", "+ second policy catalog:*"], "a second policy brings the excluded tool back", ["delete_item", "falcon_status", "get_item", "get_photo", "search"], "catalog")
owner.mutate(f"{P}.delete", target={"type": "ids", "ids": [policies()["sales-extra"]["id"]]})

# Final state, as each account sees it
put("bob", "sales", ["agent-tools:*", "-helpdesk:create_ticket"])
expect("bob", ["agent-tools:*", "-helpdesk:create_ticket"], "bob's final policy", [t for t in everything if t != "helpdesk__create_ticket"])
bundle = st["servers"][L.BUNDLE]
run.browse("owner", "policies", "MCP Gateway → Access policies", f"{ORG}/mcp?tab=policies")
text = {who: run.browse(who, "policies", "open the Access policies address", f"{ORG}/mcp?tab=policies") for who in ("alice", "bob")}
for who in ("owner", "alice", "bob"):
    run.browse(who, "bundle-tools", "agent-tools → Tools, with the policies in place", f"{ORG}/mcp/{bundle}")
answer = L.Session(**{k: L.accounts()["alice"][k] for k in ("email", "password")}).attempt(f"{P}.list")
run.note("alice", "mcpAccessPolicies.list", answer)
run.check("alice cannot read the policies", answer.startswith("FORBIDDEN"), answer)
run.finish()
