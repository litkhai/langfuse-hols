"""Step 03 — two remote servers, bundled into one virtual server at /mcp/agent-tools.

catalog speaks MCP 2026-07-28, helpdesk 2025-11-25. The bundle leaves out helpdesk's delete_ticket.
"""

import lablib as L
from lablib import Mcp, said

ORG = f"/organization/{L.ORG}/ai-gateway"
BUNDLED = {"catalog": ["search", "get_item", "delete_item"],
           "helpdesk": ["search", "create_ticket", "get_customer", "read_page", "get_config"]}
owner = L.owner()
rows = owner.query("aiGateway.mcp.list")
for row in sorted(rows["servers"], key=lambda r: r["type"] == "REMOTE"):  # a rerun starts clean
    owner.mutate("aiGateway.mcp.delete", id=row["id"])
L.forget()
run = L.Run("03", "Register two servers, bundle tools in a virtual server")


def register(name: str, url: str) -> list:
    return [["click", "Add MCP server"], ["css", "[role=dialog] button:has-text('Remote server')"], ["fill", "Name", name],
            ["fill", "Server URL", url], ["snap", "filled"], ["click", "Create server"], ["wait", 2500]]


def pick(server: str) -> list:
    return [["click", "Add server"], ["click", server, "menuitem"], ["wait", 1200],
            *[["click", t, "checkbox"] for t in BUNDLED[server]], ["snap", f"pick-{server}"], ["click", "Add server"]]


# 1. The private-address check, and its documented exemption
text = run.browse("owner", "register-unlisted", "add server catalog with http://unlisted-mcp:8000/mcp (private address, not exempt)",
                  f"{ORG}/mcp", register("catalog", "http://unlisted-mcp:8000/mcp"), reload=False)
answer = owner.attempt("aiGateway.mcp.create", name="catalog", url="http://unlisted-mcp:8000/mcp")
run.check("a private address that is not exempt is refused", "Blocked IP address detected" in answer, answer)
run.note("owner", "aiGateway.mcp.create with the same URL", answer)

# 2. Register both. Without a browser (SCREENS=0) the same tRPC calls are sent directly.
for name in ("catalog", "helpdesk"):
    url = f"http://{name}-mcp:8000/mcp"
    if run.ui:
        run.browse("owner", f"register-{name}", f"add server {name} with {url}", f"{ORG}/mcp", register(name, url))
    else:
        owner.mutate("aiGateway.mcp.create", name=name, url=url)
ids = {r["name"]: r["id"] for r in owner.query("aiGateway.mcp.list")["servers"]}
run.check("both remote servers are registered", set(ids) == {"catalog", "helpdesk"}, str(sorted(ids)))
alice = L.Session(**{k: L.accounts()["alice"][k] for k in ("email", "password")})
answer = alice.attempt("aiGateway.mcp.create", name="alices", url="http://catalog-mcp:8000/mcp")
run.note("alice", "aiGateway.mcp.create (role AI_GATEWAY)", answer)
run.check("a member with the role AI_GATEWAY cannot register a server", answer.startswith("FORBIDDEN"), answer)

# 3. The virtual server
instructions = "Look up products and tickets. Ask before you delete anything."
if run.ui:
    run.browse("owner", "bundle", "create the virtual server agent-tools from both", f"{ORG}/mcp/virtual/new",
               [*pick("catalog"), *pick("helpdesk"), ["fill", "Name", L.BUNDLE], ["fill", "Instructions", instructions], ["snap", "filled"],
                ["click", "Create virtual server"], ["wait", 2500]])
else:
    owner.mutate("aiGateway.mcp.createVirtual", name=L.BUNDLE, instructions=instructions,
                 sources=[{"serverId": ids[s], "tools": t} for s, t in BUNDLED.items()])
ids = {r["name"]: r["id"] for r in owner.query("aiGateway.mcp.list")["servers"]}
run.check("the virtual server exists", L.BUNDLE in ids, str(sorted(ids)))
L.update_state(servers=ids)
for who in ("owner", "alice", "bob"):
    run.browse(who, "servers", "MCP Gateway → Servers", f"{ORG}/mcp")
    run.browse(who, "virtual", "MCP Gateway → Virtual servers", f"{ORG}/mcp?tab=virtual-servers")
    run.browse(who, "bundle-tools", "agent-tools → Tools", f"{ORG}/mcp/{ids[L.BUNDLE]}")
run.browse("alice", "bundle-connect", "agent-tools → Connect", f"{ORG}/mcp/{ids[L.BUNDLE]}?tab=connect")

# 4. tools/list and tools/call through the one endpoint
want = sorted(f"{s}__{t}" for s, tools in BUNDLED.items() for t in tools)
for era in (L.MODERN, L.LEGACY):
    c = Mcp("alice", era=era)
    if era == L.LEGACY:
        hello = c.initialize()
        got_instructions = hello["result"].get("instructions")
    else:
        got_instructions = c.rpc("server/discover")["result"].get("instructions")
    tools = c.tools()
    run.note("alice", f"tools/list on /mcp/agent-tools, client protocol {era}", ", ".join(tools))
    if era == L.MODERN:
        run.check(f"tools/list returns exactly the bundle, prefixed ({era})", tools == want, str(tools))
    else:  # catalog speaks 2026-07-28 only: a 2025-11-25 client gets a shorter list and no word about it
        run.check(f"a {era} client loses the tools of the {L.MODERN}-only server, without an error",
                  tools == [t for t in want if t.startswith("helpdesk__")], str(tools))
    run.check(f"the instructions reach the client ({era})", got_instructions == instructions, str(got_instructions))
c = Mcp("alice")
L.forget()
for server, tool, args in (("catalog", "get_item", {"id": "p-7"}), ("helpdesk", "search", {"query": "printer"})):
    r = c.call(f"{server}__{tool}", args)
    seen = L.received(server)
    run.note("alice", f"tools/call {server}__{tool} {args}", said(r))
    run.note(server, "received", f"name {seen[-1]['body']['params']['name']} · headers {seen[-1]['headers']}")
    run.check(f"{server}__{tool} answers, and the server received its own tool name",
              r["result"] is not None and seen[-1]["body"]["params"]["name"] == tool, said(r))

old = Mcp("alice", era=L.LEGACY)
for tool, args in (("helpdesk__search", {"query": "printer"}), ("catalog__get_item", {"id": "p-7"})):
    r = old.call(tool, args)
    run.note("alice", f"tools/call {tool}, client protocol {L.LEGACY}", said(r))
    if tool.startswith("helpdesk"):
        run.check(f"a {L.LEGACY} client reaches the {L.LEGACY} server", r["result"] is not None, said(r))
    else:
        run.check(f"a {L.LEGACY} client is refused for the {L.MODERN}-only server", r["http"] == 502 and "upstream_protocol_error" in r["raw"], said(r))

# 5. A tool left out of the bundle
L.forget()
r = c.call("helpdesk__delete_ticket", {"id": "T-1"})
run.note("alice", "tools/call helpdesk__delete_ticket (not in the bundle)", said(r))
run.check("a tool left out is not callable through the bundle", (r["error"] or {}).get("data", {}).get("code") == "mcp_tool_not_found", said(r))
run.check("the server never received that call", L.received("helpdesk") == [])
r = Mcp("alice", "helpdesk").call("delete_ticket", {"id": "T-2"})
run.note("alice", f"tools/call delete_ticket on /mcp/helpdesk, client protocol {L.MODERN}", said(r))
run.check(f"a remote server's own endpoint does not translate: a {L.MODERN} client fails on a {L.LEGACY} server", r["http"] == 400, said(r))
r = Mcp("alice", "helpdesk", L.LEGACY).call("delete_ticket", {"id": "T-2"})
run.note("alice", "tools/call delete_ticket on /mcp/helpdesk, only the Default policy in place", said(r))
run.check("the same tool stays callable on the server's own endpoint: the bundle alone is not access control", r["result"] is not None, said(r))
r = Mcp("alice", "no-such-server").rpc("tools/list")
run.note("alice", "tools/list on /mcp/no-such-server", said(r))
run.check("an unknown server name is refused", r["http"] == 404, said(r))
run.finish()
