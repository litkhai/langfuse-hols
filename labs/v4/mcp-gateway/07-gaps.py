"""Step 07 — what guardrails do not check. Each line of the "Everything else passes unchecked" paragraph in
ai-gateway/README.md (4.105.0), sent once, plus a few cases that paragraph does not name.

The key nightly-agent gets two keyword guardrails that BLOCK "falcon" and "90210": gap-arguments, then gap-results.
A control call first shows that each of them blocks.
"""

import json

import lablib as L
from lablib import Mcp, said

G = "aiGateway.guardrails"
owner, st = L.owner(), L.state()
AGENT = [{"scope": "API_KEY", "apiKeyId": st["keys"]["nightly-agent"]["id"]}]
rows = {g["name"]: g for g in owner.query(f"{G}.list")["rows"]}
if stale := [g["id"] for n, g in rows.items() if n.startswith("gap-")]:
    owner.mutate(f"{G}.delete", target={"type": "ids", "ids": stale})
run = L.Run("07", "Fields that guardrails do not check")
catalog, helpdesk = Mcp("nightly-agent", "catalog"), Mcp("nightly-agent", "helpdesk", L.LEGACY)
WORDS = ["falcon", "90210"]


def put(name: str, action: str, target: str) -> None:
    have = {g["name"]: g["id"] for g in owner.query(f"{G}.list")["rows"]}.get(name)
    fields = {"name": name, "type": "REGEX", "action": action, "targets": [target], "presets": [], "containsWords": WORDS, "assignments": AGENT}
    if have:
        owner.mutate(f"{G}.update", id=have, **fields)
    else:
        owner.mutate(f"{G}.create", **fields)
    run.note("owner", f"guardrail {name}: {action} on {target}, words {WORDS}, key nightly-agent", "saved")


def record(field: str, r: dict, passed: bool, want_passed: bool, detail: str, upstream: str, source: str = "README") -> None:
    outcome = "passes unchecked" if passed else "stopped"
    run.note("nightly-agent", field, f"{outcome}: {detail[:260]}")
    run.data.setdefault("fields", []).append({"field": field, "outcome": outcome, "client": detail[:400], "server_received": upstream[:300], "source": source})
    run.check(f"{field}: {'passes unchecked' if want_passed else 'stopped'}", passed == want_passed, detail)


def upstream(server: str) -> str:
    seen = L.received(server)
    return json.dumps(seen[-1]["body"].get("params", seen[-1]["body"]), ensure_ascii=False) if seen else ""


def ask(field: str, client: Mcp, tool: str, args: dict, want_passed: bool, source: str = "README", sign: str | None = None, **kw) -> dict:
    """passed = no error came back, and the word (or `sign`) is where the case put it."""
    L.forget()
    r = client.call(tool, args, **kw)
    got = upstream("catalog" if client is catalog else "helpdesk")
    r["received"] = got
    passed = r["error"] is None and r["result"] is not None and (sign or "falcon") in (got + r["raw"])
    record(field, r, passed, want_passed, said(r) if len(r["raw"]) < 100_000 else f"HTTP {r['http']} · {len(r['raw'])} bytes", got, source)
    return r


# 1. Arguments
put("gap-arguments", "BLOCK", "TOOL_CALL_ARGUMENTS")
L.until(lambda: catalog.call("search", {"query": "falcon"}), lambda r: "blocked" in r["raw"], limit=45)
ask("control: a string value in the arguments", catalog, "search", {"query": "falcon"}, False)
ask("control: a string value in a nested argument", catalog, "search", {"query": "x", "filters": [{"tag": ["falcon"]}]}, False)
ask("the tool name", catalog, "falcon_status", {}, True)
r = ask("_meta", catalog, "search", {"query": "lamp"}, True, _meta={"example.com/note": "falcon"})
o = L.observation(r)
run.note("lab", "is that _meta value in the observation?", "yes" if "falcon" in json.dumps(o) else "no")
run.check("_meta reaches the server but not the trace", "falcon" in r["received"] and bool(o) and "falcon" not in json.dumps(o))
ask("a key in the arguments", catalog, "search", {"query": "lamp", "falcon": "yes"}, True)
ask("control: the number as a string", catalog, "search", {"query": "90210"}, False, sign="90210")
ask("a number in the arguments", catalog, "search", {"query": 90210}, True, sign="90210")
ask("a word split over two arguments", catalog, "search", {"query": "fal", "rest": "con"}, True, source="measured", sign='"con"')
r = catalog.call("search", {"query": "lamp " * 230_000})
record("arguments above 1 MiB (LANGFUSE_AI_GATEWAY_GUARDRAIL_MAX_SCAN_BYTES)", r, r["error"] is None and r["result"] is not None, False, said(r)[:300], "")

# 2. Results
owner.mutate(f"{G}.delete", target={"type": "ids", "ids": [next(g["id"] for g in owner.query(f"{G}.list")["rows"] if g["name"] == "gap-arguments")]})
put("gap-results", "BLOCK", "TOOL_CALL_RESULTS")
L.until(lambda: catalog.call("search", {"query": "falcon"}), lambda r: "Response blocked" in r["raw"], limit=45)
ask("control: text in a result", catalog, "search", {"query": "falcon"}, False)
ask("an image and a resource link in a result", catalog, "get_photo", {}, True)
r = catalog.rpc("tools/list")
record("tool descriptions in tools/list", r, "falcon" in r["raw"], True, "tools/list carries the description 'Status of the project code-named falcon'" if "falcon" in r["raw"] else said(r), "", "measured")
ask("control: error.message, HTTP 200", catalog, "search", {"query": "fail-200 falcon"}, False)
L.forget()
r = catalog.call("search", {"query": "fail-400 falcon"})
record("error.message when the server answers with HTTP 400", r, "falcon" in r["raw"], True, said(r), upstream("catalog"), "measured")

L.forget()
questions: list[str] = []


def reply(event: dict) -> None:
    questions.append(event["params"]["message"])
    helpdesk.answer(event["id"], {"note": "falcon 9"})


r = helpdesk.call("ask_agent", {"topic": "x"}, on_event=reply)
record("a question from the server", r, bool(questions) and "falcon" in questions[0], True, str(questions), "")
answers = [m["body"] for m in L.received("helpdesk") if "result" in m["body"]]
record("the user's answer to it", r, "falcon 9" in json.dumps(answers), True, f"the server received {json.dumps(answers)}", json.dumps(answers))
run.note("nightly-agent", "the result after that, which repeats the answer as text", said(r))
run.check("control: the result that repeats the answer is stopped", "Response blocked" in r["raw"], said(r))
# pii-results (REDACT email) of step 05 also covers this key.
r = helpdesk.call("get_customer", {"id": "split-1", "shape": "split"})
parts = [c.get("text") for c in (r["result"] or {}).get("content", [])]
record("an address split over two text parts of a result", r, "".join(map(str, parts)) == "split-1@example.com", True, said(r), "", "measured")

# 3. Tasks and unreadable results: refused, unless the response guardrails only log
UNREADABLE = {"compressed (gzip)": "gzip", "nested 40 levels": "nested"}


def tasks_and_unreadable(want_passed: bool, mode: str) -> None:
    r = helpdesk.call("search", {"query": "lamp"}, task={"ttl": 60000})
    record(f"tools/call that asks for a task ({mode})", r, "task-1" in r["raw"], want_passed, said(r) if r["error"] else r["raw"][:200], "")
    for label, q in UNREADABLE.items():
        r = catalog.call("search", {"query": q})
        ok = r["http"] == 200 and r["error"] is None
        record(f"a result that cannot be read: {label} ({mode})", r, ok, want_passed, f"HTTP {r['http']} · {len(r['raw'])} characters" if ok else said(r)[:300], "")
    too_big(catalog, mode)


def too_big(client: Mcp, mode: str) -> None:
    """The README lists results above 16 MiB with the unreadable ones. Measured: they fail with or without guardrails."""
    r = client.call("search" if client is catalog else "catalog__search", {"query": "big"})
    record(f"a 17 MiB result ({mode})", r, r["http"] == 200, False, said(r)[:300], "", "measured")


tasks_and_unreadable(False, "BLOCK")
pii = {g["name"]: g for g in owner.query(f"{G}.list")["rows"]}["pii-results"]
keep = {k: pii[k] for k in ("name", "type", "action", "targets", "presets")}
alice_only = [{"scope": "USER", "userId": a["userId"]} for a in pii["assignments"] if a["scope"] == "USER"]
owner.mutate(f"{G}.update", id=pii["id"], **keep, containsWords=[], assignments=alice_only)
put("gap-results", "LOG", "TOOL_CALL_RESULTS")
L.until(lambda: catalog.call("search", {"query": "falcon"}), lambda r: r["error"] is None, limit=45)
tasks_and_unreadable(True, "LOG only")
too_big(Mcp("bob"), "bob, no guardrail")
owner.mutate(f"{G}.update", id=pii["id"], **keep, containsWords=[], assignments=alice_only + AGENT)
put("gap-results", "BLOCK", "TOOL_CALL_RESULTS")
run.browse("owner", "guardrails", "AI Gateway → Guardrails, with gap-results", f"/organization/{L.ORG}/ai-gateway/guardrails")
run.finish()
