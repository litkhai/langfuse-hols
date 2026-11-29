"""Step 16 — spend budgets (#112), measured with real Claude Haiku 4.5 calls (max_tokens 5 or 1,
a few hundredths of a cent each) on Langfuse 4.88.0. Needs 01–05 first.

  .venv-v4/bin/python labs/v4/ai-gateway/16-budgets.py      # ~6 minutes
  SCREENS=0 ...                                              # without the screenshots

b1 key budget     alice puts a total budget on her own key, which already spent in 03: spend before
                  the budget does not count; calls until 429; the overrun at the block
b2 concurrent     a key with a budget of about one call gets 6 calls at once: limits are soft
b3 stream drop    a stream the client closes after the first delta, then a complete stream: what
                  each adds to the counter
b4 user budget    the owner gives bob a user budget; bob calls with two keys until both get 429
b5 who sets what  alice (AI Gateway role) on user budgets, defaults, bob's key, and a budget the
                  owner set on her key
b6 key default    a default for keys without their own: the service account key hits it; an own
                  budget replaces it
b7 user default   a daily default for users: a new member carol hits it; the counter's TTL; removing
                  the default lifts it at once
b8 NONE mode      ingestion mode NONE on a key with a budget
b9 Redis down     the gateway's Redis stopped: keys with and without a budget; then started again
b10 alerts        warning thresholds (4.84.0, #20605): a budget with 85/95/100 % one call past 85 %
                  emails a warning; the same spend on a budget with only 100 % emails nothing
b11 reset         reset budget (4.87.0, #20735): alice may not reset bob's user budget; the owner
                  resets it in the UI and bob calls again; alice resets her own key in the UI
b12 org budget    the organization budget (4.84.0, #20460): alice may not set it; the owner sets
                  one, and a key with no budget of its own gets 429 from it; removing it lifts it
b13 emails, table what Mailpit received, the Budgets tables, Show traces (4.86.0, #20805)

Every step is also seen in the UI: 16-screens.mjs keeps admin, alice and bob (carol from b7)
signed in and shoots the Budgets page after each step on a freshly loaded page; the UI steps of
b10 and b11 (Edit budget, Reset budget) are clicked there. Screenshots and the step log go to
results/budgets/ (steps.md, 16-budgets.json, screens/); 17-budgets-check.py judges the results.
"""

from __future__ import annotations

import json
import os
import secrets
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx

import lablib as L
from lablib import Session, TrpcError

e = L.env()
st = L.state()
ORG = st["org_id"]
keys, people = st["keys"], st["people"]
owner = Session(e["LANGFUSE_INIT_USER_EMAIL"], e["LANGFUSE_INIT_USER_PASSWORD"])
alice = Session(people["alice"]["email"], people["alice"]["password"])
bob = Session(people["bob"]["email"], people["bob"]["password"])
REDIS = f"{L.PROJECT}-gateway-redis-1"
REDIS_AUTH = e.get("GW_REDIS_AUTH", "gateway-redis-lab")
MAILPIT = "http://localhost:18025"
RESULTS = L.LAB_DIR / "results" / "budgets"
RESULTS.mkdir(parents=True, exist_ok=True)
out: dict[str, dict] = {}
LOG = RESULTS / "steps.md"


# ── UI and the step log ─────────────────────────────────────────────────────────────────────
class Screens:
    """16-screens.mjs over stdin/stdout; SCREENS=0 turns it off."""

    def __init__(self):
        self.on = os.environ.get("SCREENS", "1") != "0"
        if not self.on:
            return
        accounts = {"admin": {"email": e["LANGFUSE_INIT_USER_EMAIL"], "password": e["LANGFUSE_INIT_USER_PASSWORD"]},
                    "alice": people["alice"], "bob": people["bob"]}
        self.p = subprocess.Popen(["node", str(L.LAB_DIR / "16-screens.mjs")], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  text=True, env={**os.environ, "LAB_ORG": ORG, "LAB_ACCOUNTS": json.dumps(accounts)})
        print("· UI:", self.p.stdout.readline().strip())

    def __call__(self, strict: bool = False, **cmd) -> list[dict]:
        """A failed UI step is recorded under "ui_errors" (with the screenshot of the failure) and the run
        goes on; strict=True raises instead."""
        if not self.on:
            return []
        self.p.stdin.write(json.dumps(cmd) + "\n")
        self.p.stdin.flush()
        reply = json.loads(self.p.stdout.readline())
        if not reply.get("ok"):
            msg = f"UI {cmd.get('cmd')} {cmd.get('step')}: {reply.get('error')} (screenshot {reply.get('file')})"
            if strict:
                raise RuntimeError(msg)
            out.setdefault("ui_errors", []).append(msg)
            print(f"  ! {msg}")
            return []
        return reply.get("shots", [])


ui = Screens()
VIEWS = {"admin": ["users", "keys"], "alice": ["keys"], "bob": ["keys"]}
LOG.write_text(f"# 16-budgets.py step log\n\nRun {L.now():%Y-%m-%d %H:%M} UTC · Langfuse web, worker and ai-gateway "
               f"{os.environ.get('LANGFUSE_VERSION', '4.88.0')} · {L.MODEL} through the gateway · screenshots in "
               "[screens/](screens/), each taken on a freshly loaded page.\n")


def log(step: str, title: str, did: list[str], measured: list[str], shots: list[dict]) -> None:
    lines = [f"\n## {step} — {title}\n", "Done:\n"] + [f"- {d}" for d in did] + ["\nMeasured:\n"] + [f"- {m}" for m in measured]
    if shots:
        lines.append("\nUI:\n")
        for s in shots:
            lines.append(f"- **{s['who']}** · {s['view']}{' · `' + s['url'] + '`' if s.get('url') else ''} → [{s['file']}](screens/{s['file']})")
            for r in s.get("rows", []):
                lines.append(f"  - `{r[:220]}`")
            if s.get("text"):
                lines.append(f"  - dialog: “{s['text'][:400]}”")
            for c in s.get("checks", []):
                lines.append(f"  - checkbox {c['label'][:40]!r}: {c['checked']}")
    with LOG.open("a") as f:
        f.write("\n".join(lines) + "\n")
    out.setdefault("screens", {})[step] = [{k: v for k, v in s.items() if k != "rows"} | {"rows": s.get("rows", [])} for s in shots]


def look(step: str, views: dict | None = None) -> list[dict]:
    return ui(cmd="shot", step=step, views=views or VIEWS)


# ── helpers ──────────────────────────────────────────────────────────────────────────────────
def call(key: str, max_tokens: int = 5) -> dict:
    t0 = time.monotonic()
    r = httpx.post(f"{L.GATEWAY}/anthropic/v1/messages", timeout=60,
                   headers={"x-api-key": key, "anthropic-version": "2023-06-01"},
                   json={"model": L.MODEL, "max_tokens": max_tokens,
                         "messages": [{"role": "user", "content": "Reply with exactly one word: pong"}]})
    res = {"status": r.status_code, "ms": round((time.monotonic() - t0) * 1000)}
    if r.status_code == 200:
        u = r.json().get("usage", {})
        res["usage"] = {"in": u.get("input_tokens"), "out": u.get("output_tokens")}
    else:
        try:
            err = r.json().get("error", {})
            res["error"] = (err.get("type", "") + " " + err.get("message", "")).strip()[:300]
        except ValueError:
            res["error"] = r.text[:300]
    return res


def redis(*args: str) -> str:
    return subprocess.run(["docker", "exec", REDIS, "redis-cli", "-a", REDIS_AUTH, "--no-auth-warning", *args],
                          capture_output=True, text=True, check=True).stdout.strip()


def counters() -> dict[str, dict]:
    """Every gateway-spend:* key with its type, value and TTL, as the gateway left it."""
    found = {}
    for k in sorted(filter(None, redis("--scan", "--pattern", "gateway-spend:*").splitlines())):
        typ = redis("TYPE", k)
        val = redis("GET", k) if typ == "string" else redis("HGETALL", k) if typ == "hash" else typ
        found[k] = {"type": typ, "value": val, "ttl": int(redis("TTL", k))}
    return found


def spent(limit_id_part: str) -> list[dict]:
    """The spend counters of one limit (alert flags, keys with :alerted:, left out)."""
    return [{"key": k, **v} for k, v in counters().items() if limit_id_part in k and ":alerted:" not in k]


def flags(limit_id_part: str) -> list[str]:
    return [k for k in counters() if limit_id_part in k and ":alerted:" in k]


def usd(counter: list[dict]) -> float:
    return sum(float(c["value"]) for c in counter if c["type"] == "string")


def limit_rows(where: str = "true") -> list[dict]:
    rows = L.psql("SELECT coalesce(json_agg(t), '[]') FROM (SELECT id, scope, \"interval\", limit_usd::float AS limit_usd, "
                  "alert_thresholds, api_key_id, user_id, owner_user_id, counting_started_at FROM gateway_spend_limits "
                  f"WHERE {where} ORDER BY created_at) t")
    return json.loads(rows)


def limit_id(where: str) -> str:
    rows = limit_rows(where)
    assert rows, f"no gateway_spend_limits row where {where}"
    return rows[-1]["id"]


def try_trpc(fn, *a) -> dict:
    try:
        return {"ok": True, "result": fn(*a)}
    except TrpcError as err:
        return {"ok": False, "status": err.status, "code": err.code, "message": err.message[:200]}


def budget(s: Session, scope: str, ids: list[str], interval: str, amount: float | None, create: bool = False,
           thresholds: list[int] | None = None):
    lim = None if amount is None else {"interval": interval, "limitUsd": amount}
    if lim is not None and thresholds is not None:
        lim["alertThresholds"] = thresholds
    if create:
        return s.mutate("aiGateway.createSpendLimits", {"orgId": ORG, "scope": scope, "subjectIds": ids, "spendLimit": lim})
    return s.mutate("aiGateway.setSpendLimits", {"orgId": ORG, "scope": scope,
                                                 "subjects": {"type": "ids", "subjectIds": ids}, "spendLimit": lim})


def new_key(s: Session, name: str, issued_as: str = "user") -> dict:
    if name in keys:
        return keys[name]
    k = s.mutate("aiGateway.createApiKey", {"orgId": ORG, "name": name, "metadata": {"lab": "budgets"}, "issuedAs": issued_as})
    keys[name] = {"id": k["id"], "secret": k["secretKey"], "issued_as": issued_as, "owner": s.email}
    L.update_state(keys=keys)
    return keys[name]


def until_429(key: str, max_calls: int, pause: float = 1.0, max_tokens: int = 5) -> list[dict]:
    seq = []
    for _ in range(max_calls):
        seq.append(call(key, max_tokens))
        if seq[-1]["status"] != 200:
            break
        time.sleep(pause)  # spend is added after the response completes
    return seq


def user_id(email: str) -> str:
    return L.psql(f"SELECT id FROM users WHERE email = '{email}'")


def mails() -> list[dict]:
    msgs = httpx.get(f"{MAILPIT}/api/v1/messages", params={"limit": 100}).json().get("messages", [])
    return [{"id": m["ID"], "to": [t["Address"] for t in m.get("To", [])], "subject": m.get("Subject"),
             "created": m.get("Created"), "snippet": (m.get("Snippet") or "")[:300]} for m in msgs]


def mail_text(mid: str) -> str:
    return httpx.get(f"{MAILPIT}/api/v1/message/{mid}").json().get("Text", "")


def statuses(seq: list[dict]) -> list[int]:
    return [c["status"] for c in seq]


log("b0", "before any budget", ["01–05 ran on this stack; no budget exists yet"], [f"gateway_spend_limits rows: {len(limit_rows())}"],
    look("b00-start", {**VIEWS, "admin": ["users", "keys", "apikeys"], "alice": ["keys", "apikeys"], "bob": ["keys", "apikeys"]}))

# ── b1 key budget ────────────────────────────────────────────────────────────────────────────
ak = keys["alice-laptop"]
before = L.ch(f"""SELECT round(sum(total_cost), 6) AS usd, count() AS n FROM events_full FINAL
  WHERE has(metadata_names, 'langfuse.gateway.api_key.id')
    AND metadata_values[indexOf(metadata_names, 'langfuse.gateway.api_key.id')] = '{ak["id"]}'""")[0]
budget(alice, "API_KEY", [ak["id"]], "TOTAL", 0.0001, create=True)
lid = limit_id(f"api_key_id = '{ak['id']}'")
seq = until_429(ak["secret"], 10)
out["b1"] = {"key_spend_before_usd": before["usd"], "key_calls_before": before["n"], "limit_usd": 0.0001,
             "limit_row": limit_rows(f"id = '{lid}'"), "calls": seq, "counter": spent(lid),
             "after_block": call(ak["secret"])}
print(f"b1 key budget 0.0001 on alice-laptop (spent {before['usd']} before): {statuses(seq)} · counter {usd(out['b1']['counter'])}")
log("b1", "key budget (alice, her own key)",
    ["alice: createSpendLimits API_KEY alice-laptop, TOTAL $0.0001 (alert thresholds left out: the default)",
     f"calls on alice-laptop until the first non-200 (1 s apart), then one more"],
    [f"spend on the key before the budget: ${before['usd']} in {before['n']} generations (not counted)",
     f"statuses {statuses(seq)} · after the block {out['b1']['after_block']['status']} {out['b1']['after_block'].get('error', '')}",
     f"counter ${usd(out['b1']['counter']):.6f} · row alert_thresholds {out['b1']['limit_row'][0]['alert_thresholds']}"],
    look("b01-key-budget"))

# ── b2 concurrent calls past the limit ──────────────────────────────────────────────────────────
bk = new_key(alice, "alice-burst")
budget(alice, "API_KEY", [bk["id"]], "TOTAL", 0.00003, create=True)
lid2 = limit_id(f"api_key_id = '{bk['id']}'")
with ThreadPoolExecutor(6) as pool:
    burst = list(pool.map(lambda _: call(bk["secret"]), range(6)))
time.sleep(2)
out["b2"] = {"limit_usd": 0.00003, "burst": burst, "counter": spent(lid2), "next": call(bk["secret"])}
print(f"b2 6 concurrent on a 0.00003 budget: {sorted(statuses(burst))} · next {out['b2']['next']['status']} · "
      f"counter {usd(out['b2']['counter'])}")
log("b2", "six concurrent calls on a budget of about one call",
    ["alice: new key alice-burst, TOTAL $0.00003", "6 calls at once, then one more"],
    [f"burst {sorted(statuses(burst))} · next {out['b2']['next']['status']}",
     f"counter ${usd(out['b2']['counter']):.6f} = {usd(out['b2']['counter']) / 0.00003:.1f}× the budget"],
    look("b02-concurrent"))

# ── b3 stream dropped before usage ───────────────────────────────────────────────────────────
sk = new_key(alice, "alice-stream")
budget(alice, "API_KEY", [sk["id"]], "TOTAL", 0.01, create=True)
lid3 = limit_id(f"api_key_id = '{sk['id']}'")
body = {"model": L.MODEL, "max_tokens": 300, "stream": True,
        "messages": [{"role": "user", "content": "Count from 1 to 200, one number per line."}]}
hdr = {"x-api-key": sk["secret"], "anthropic-version": "2023-06-01"}
events = []
with httpx.stream("POST", f"{L.GATEWAY}/anthropic/v1/messages", headers=hdr, json=body, timeout=60) as r:
    drop_status = r.status_code
    for line in r.iter_lines():
        if line.startswith("event:"):
            events.append(line.split(":", 1)[1].strip())
        if "content_block_delta" in events:
            break  # the client goes away mid-stream
time.sleep(3)
after_drop = spent(lid3)
with httpx.stream("POST", f"{L.GATEWAY}/anthropic/v1/messages", headers=hdr, json={**body, "max_tokens": 20}, timeout=60) as r:
    full_status = r.status_code
    for _ in r.iter_lines():
        pass
time.sleep(3)
out["b3"] = {"drop_status": drop_status, "events_seen": events, "counter_after_drop": after_drop,
             "full_status": full_status, "counter_after_full": spent(lid3)}
print(f"b3 stream dropped after {events}: counter {usd(after_drop)} · after a full stream {usd(out['b3']['counter_after_full'])}")
log("b3", "a stream the client drops",
    ["alice: new key alice-stream, TOTAL $0.01", "stream (max_tokens 300) closed after the first content_block_delta",
     "then a complete stream (max_tokens 20)"],
    [f"dropped stream HTTP {drop_status}, events seen {events}, counter after it ${usd(after_drop):.6f}",
     f"complete stream HTTP {full_status}, counter after it ${usd(out['b3']['counter_after_full']):.6f}"],
    look("b03-stream-drop"))

# ── b4 user budget across two keys ─────────────────────────────────────────────────────────────
bob_id = user_id(people["bob"]["email"])
bd = new_key(bob, "bob-desk")
budget(owner, "USER", [bob_id], "TOTAL", 0.00008, create=True)
lid4 = limit_id(f"user_id = '{bob_id}'")
seq4 = []
for i in range(10):
    name = "bob-laptop" if i % 2 == 0 else "bob-desk"
    seq4.append({"key": name, **call(keys[name]["secret"])})
    if seq4[-1]["status"] != 200:
        break
    time.sleep(1)
out["b4"] = {"limit_usd": 0.00008, "limit_id": lid4, "calls": seq4, "counter": spent(lid4),
             "after": {n: call(keys[n]["secret"]) for n in ("bob-laptop", "bob-desk")}}
print(f"b4 user budget 0.00008 on bob: {[(c['key'], c['status']) for c in seq4]} · "
      f"after {[(n, c['status']) for n, c in out['b4']['after'].items()]}")
log("b4", "user budget across two keys (owner on bob)",
    ["bob: new key bob-desk", "admin: createSpendLimits USER bob, TOTAL $0.00008", "bob alternates bob-laptop / bob-desk until a non-200"],
    [f"calls {[(c['key'], c['status']) for c in seq4]}",
     f"after: {[(n, c['status'], c.get('error', '')) for n, c in out['b4']['after'].items()]}",
     f"counter ${usd(out['b4']['counter']):.6f}"],
    look("b04-user-budget"))

# ── b5 who sets what ─────────────────────────────────────────────────────────────────────────
alice_id = user_id(people["alice"]["email"])
out["b5"] = {
    "alice_user_budget_self": try_trpc(budget, alice, "USER", [alice_id], "MONTHLY", 1.0, True),
    "alice_set_default": try_trpc(lambda: alice.mutate("aiGateway.setDefaultSpendLimit", {
        "orgId": ORG, "scope": "API_KEY", "spendLimit": {"interval": "MONTHLY", "limitUsd": 1.0}})),
    "alice_budget_on_bobs_key": try_trpc(budget, alice, "API_KEY", [bd["id"]], "TOTAL", 5.0, True),
    "owner_sets_alice_key": try_trpc(budget, owner, "API_KEY", [sk["id"]], "TOTAL", 0.02),
}
out["b5"]["alice_changes_owner_budget"] = try_trpc(budget, alice, "API_KEY", [sk["id"]], "TOTAL", 5.0)
out["b5"]["alice_removes_owner_budget"] = try_trpc(budget, alice, "API_KEY", [sk["id"]], "TOTAL", None)
out["b5"]["limit_row_after"] = limit_rows(f"api_key_id = '{sk['id']}'")
b5s = {k: ("ok" if v.get("ok") else v.get("code")) for k, v in out["b5"].items() if isinstance(v, dict)}
print("b5 " + " · ".join(f"{k}: {v}" for k, v in b5s.items()))
log("b5", "who may set what",
    ["alice tries: a user budget on herself, a key default, a budget on bob's key",
     "admin changes the budget alice set on alice-stream to $0.02", "alice tries to change and to remove that budget"],
    [f"{k}: {v}{' — ' + out['b5'][k].get('message', '')[:120] if v != 'ok' else ''}" for k, v in b5s.items()]
    + [f"alice-stream row after: ${out['b5']['limit_row_after'][0]['limit_usd']} {out['b5']['limit_row_after'][0]['interval']}"],
    look("b05-who-sets-what"))

# ── b6 key default ───────────────────────────────────────────────────────────────────────────
ck = keys["checkout-service"]
owner.mutate("aiGateway.setDefaultSpendLimit", {"orgId": ORG, "scope": "API_KEY",
                                                 "spendLimit": {"interval": "TOTAL", "limitUsd": 0.00005}})
defaults = owner.query("aiGateway.getDefaultSpendLimits", {"orgId": ORG})
seq6 = until_429(ck["secret"], 8)
before_own = counters()
shots6 = look("b06-key-default")
budget(owner, "API_KEY", [ck["id"]], "TOTAL", 0.01, create=True)
own = call(ck["secret"])
out["b6"] = {"defaults": defaults, "calls": seq6, "counters_default": before_own, "own_budget_call": own,
             "default_rows": limit_rows("scope::text = 'API_KEY_DEFAULT'")}
owner.mutate("aiGateway.setDefaultSpendLimit", {"orgId": ORG, "scope": "API_KEY", "spendLimit": None})
print(f"b6 key default 0.00005: checkout-service {statuses(seq6)} · with its own budget {own['status']}")
log("b6", "key default (admin)",
    ["admin: setDefaultSpendLimit API_KEY, TOTAL $0.00005", "checkout-service (service account key, no budget) until a non-200",
     "UI shot while the default is on", "admin: own budget TOTAL $0.01 on checkout-service, one call; default removed"],
    [f"defaults {json.dumps(defaults)[:200]}", f"checkout-service {statuses(seq6)} · with its own budget {own['status']}"],
    shots6 + look("b06-own-budget-replaces-default", {"admin": ["keys"]}))

# ── b7 user default (daily) ──────────────────────────────────────────────────────────────────
carol = people.get("carol") or {"email": "carol@example.com", "password": secrets.token_hex(12) + "-Lf!"}
if "carol" not in people:
    r = httpx.post(f"{L.WEB}/api/auth/signup", json={"name": "Carol", **carol})
    assert r.status_code == 200, r.text[:200]
    people["carol"] = carol
    L.update_state(people=people)
try_trpc(lambda: owner.mutate("members.create", {"orgId": ORG, "email": carol["email"], "orgRole": "AI_GATEWAY"}))
cs = Session(carol["email"], carol["password"])
if ui.on:
    ui(cmd="login", **{"as": "carol"}, email=carol["email"], password=carol["password"])
    VIEWS["carol"] = ["keys"]
kk = new_key(cs, "carol-laptop")
owner.mutate("aiGateway.setDefaultSpendLimit", {"orgId": ORG, "scope": "USER",
                                                 "spendLimit": {"interval": "DAILY", "limitUsd": 0.00005}})
seq7 = until_429(kk["secret"], 8)
c7 = {k: v for k, v in counters().items() if ":alerted:" not in k}
shots7 = look("b07-user-default")
owner.mutate("aiGateway.setDefaultSpendLimit", {"orgId": ORG, "scope": "USER", "spendLimit": None})
lifted = call(kk["secret"])
out["b7"] = {"calls": seq7, "counters": c7, "after_removing_default": lifted, "utc_now": L.now().isoformat()}
daily_ttls = sorted({v["ttl"] for v in c7.values() if v["ttl"] > 0})
print(f"b7 user default daily 0.00005: carol {statuses(seq7)} · default removed → {lifted['status']} · TTLs {daily_ttls}")
log("b7", "user default, daily (admin; new member carol)",
    ["carol signs up, admin adds her with the AI Gateway role; carol creates carol-laptop",
     "admin: setDefaultSpendLimit USER, DAILY $0.00005", "carol until a non-200; UI shot; default removed; one more call"],
    [f"carol {statuses(seq7)} · after removing the default {lifted['status']}",
     f"TTLs of the counters that expire (s): {daily_ttls} at {out['b7']['utc_now'][:19]} UTC"],
    shots7 + look("b07-default-removed"))

# ── b8 ingestion mode NONE ────────────────────────────────────────────────────────────────────
cfg = owner.query("aiGateway.getConfig", {"orgId": ORG})["config"]
none_set = try_trpc(lambda: owner.mutate("aiGateway.updateConfig", {
    "orgId": ORG, "defaultIngestionProjectId": cfg["defaultIngestionProjectId"], "ingestionMode": "NONE"}))
b8 = {"set_none": none_set}
if none_set["ok"]:
    time.sleep(65)  # the resolve cache holds the config up to 60 s
    c_before = spent(lid3)
    b8["calls"] = [call(sk["secret"]) for _ in range(2)]
    time.sleep(3)
    b8["counter_before"], b8["counter_after"] = c_before, spent(lid3)
    owner.mutate("aiGateway.updateConfig", {"orgId": ORG, "defaultIngestionProjectId": cfg["defaultIngestionProjectId"],
                                            "ingestionMode": "FULL"})
out["b8"] = b8
print(f"b8 NONE mode: {none_set.get('ok')} · calls {statuses(b8.get('calls', []))}")
log("b8", "ingestion mode NONE on a key with a budget",
    ["admin: ingestion mode NONE, 65 s for the resolve cache", "2 calls on alice-stream", "mode back to FULL"],
    [f"set NONE: {none_set.get('ok')} {none_set.get('code') or ''}", f"calls {statuses(b8.get('calls', []))}",
     f"counter ${usd(b8.get('counter_before', [])):.6f} → ${usd(b8.get('counter_after', [])):.6f}"],
    look("b08-none-mode", {"admin": ["keys"], "alice": ["keys"]}))

# ── b9 the gateway's Redis down ──────────────────────────────────────────────────────────────
free = new_key(owner, "no-budget-service", "serviceAccount")  # no own budget, no default left
subprocess.run(["docker", "stop", REDIS], capture_output=True, check=True)
down = {"with_budget": [call(sk["secret"]) for _ in range(3)], "without_budget": call(free["secret"])}
shots9 = look("b09-redis-down", {"admin": ["keys"], "alice": ["keys"]})
subprocess.run(["docker", "start", REDIS], capture_output=True, check=True)
for _ in range(30):
    try:
        if redis("PING") == "PONG":
            break
    except subprocess.CalledProcessError:
        pass
    time.sleep(1)
time.sleep(3)
up = [call(sk["secret"])]
time.sleep(2)
up.append(call(sk["secret"]))
out["b9"] = {"down": down, "up": up, "counter_after_restart": spent(lid3), "b1_counter_after_restart": spent(lid)}
print(f"b9 Redis down: with budget {statuses(down['with_budget'])} ({[c['ms'] for c in down['with_budget']]} ms) · "
      f"without {down['without_budget']['status']} · up again {statuses(up)}")
log("b9", "the gateway's Redis stopped",
    ["admin: new service account key no-budget-service (no budget)", "docker stop gateway-redis; 3 calls on alice-stream, 1 on no-budget-service",
     "UI shot while it is down; docker start; 2 calls on alice-stream"],
    [f"with a budget {statuses(down['with_budget'])} in {[c['ms'] for c in down['with_budget']]} ms: {down['with_budget'][0].get('error', '')}",
     f"without a budget {down['without_budget']['status']}", f"after the restart {statuses(up)}",
     f"b1 counter after the restart ${usd(out['b9']['b1_counter_after_restart']):.6f} (AOF)"],
    shots9 + look("b09-redis-up", {"admin": ["keys"], "alice": ["keys"]}))

# ── b10 warning thresholds ─────────────────────────────────────────────────────────────────────
# One call with max_tokens 1 costs the same each time; a calibration key measures it, and the two
# budgets are set so one call reaches 90 % of them.
cal = new_key(alice, "alice-cal")
budget(alice, "API_KEY", [cal["id"]], "TOTAL", 1.0, create=True)
lcal = limit_id(f"api_key_id = '{cal['id']}'")
cal_call = call(cal["secret"], 1)
time.sleep(2)
per_call = usd(spent(lcal))
amount = round(per_call / 0.9, 10)
warn, nowarn = new_key(alice, "alice-warn"), new_key(alice, "alice-nowarn")
mail_ids_before = {m["id"] for m in mails()}
budget(alice, "API_KEY", [warn["id"]], "TOTAL", amount, create=True, thresholds=[85, 95, 100])
budget(alice, "API_KEY", [nowarn["id"]], "TOTAL", amount, create=True, thresholds=[100])
lw, lnw = limit_id(f"api_key_id = '{warn['id']}'"), limit_id(f"api_key_id = '{nowarn['id']}'")
first = {"warn": call(warn["secret"], 1), "nowarn": call(nowarn["secret"], 1)}
new_mails: list[dict] = []
for _ in range(30):  # the gateway reports to web, web queues the email, the worker sends it
    time.sleep(2)
    new_mails = [m for m in mails() if m["id"] not in mail_ids_before]
    if new_mails:
        time.sleep(4)
        new_mails = [m for m in mails() if m["id"] not in mail_ids_before]
        break
for m in new_mails:
    text = mail_text(m["id"])
    m["mentions"] = [n for n in ("alice-warn", "alice-nowarn") if n in text]
    m["text"] = text[:1200]
after_first = {"warn": {"counter": usd(spent(lw)), "flags": flags(lw)}, "nowarn": {"counter": usd(spent(lnw)), "flags": flags(lnw)},
               "alerts_pg": json.loads(L.psql("SELECT coalesce(json_agg(t), '[]') FROM (SELECT spend_limit_id, type, threshold_percent "
                                              f"FROM gateway_spend_limit_alerts WHERE spend_limit_id IN ('{lw}', '{lnw}')) t"))}
shots10 = look("b10-after-one-call", {"admin": ["keys"], "alice": ["keys"]})
shots10 += ui(cmd="edit", **{"as": "alice"}, tab="keys", row="alice-warn", step="b10-thresholds")
shots10 += ui(cmd="edit", **{"as": "alice"}, tab="keys", row="alice-nowarn", step="b10-thresholds")
out["b10"] = {"per_call_usd": per_call, "calibration_call": cal_call, "limit_usd": amount, "first_calls": first,
              "after_first": after_first, "emails_after_first": new_mails,
              "limit_rows": limit_rows(f"id IN ('{lw}', '{lnw}')")}
print(f"b10 per call ${per_call:.8f}, budgets ${amount:.10f}: warn {first['warn']['status']} nowarn {first['nowarn']['status']} · "
      f"new emails {[(m['subject'], m['mentions']) for m in new_mails]} · alerts {after_first['alerts_pg']}")
log("b10", "warning thresholds (alice, her own keys)",
    [f"calibration: alice-cal ($1 budget), one call with max_tokens 1 → ${per_call:.8f} counted",
     f"alice-warn: TOTAL ${amount:.10f}, alert thresholds 85/95/100 · alice-nowarn: same amount, 100 only",
     "one call on each (≈ 90 % of the budget), then wait for Mailpit; Edit budget opened on both in the UI"],
    [f"calls warn {first['warn']['status']} · nowarn {first['nowarn']['status']}",
     f"counters warn ${after_first['warn']['counter']:.8f} · nowarn ${after_first['nowarn']['counter']:.8f}",
     f"alert flags in Redis: warn {after_first['warn']['flags']} · nowarn {after_first['nowarn']['flags']}",
     f"gateway_spend_limit_alerts: {after_first['alerts_pg']}",
     f"new emails: {[(m['to'], m['subject'], m['mentions']) for m in new_mails]}"],
    shots10)

# ── b11 reset ────────────────────────────────────────────────────────────────────────────────
b11: dict = {"bob_before": {n: call(keys[n]["secret"])["status"] for n in ("bob-laptop", "bob-desk")},
             "row_before": limit_rows(f"id = '{lid4}'")}
b11["alice_resets_bob"] = try_trpc(lambda: alice.mutate("aiGateway.resetSpendLimit", {"orgId": ORG, "scope": "USER", "subjectId": bob_id}))
b11["bob_after_alice_try"] = call(keys["bob-laptop"]["secret"])
b11["row_after_alice_try"] = limit_rows(f"id = '{lid4}'")
shots11 = look("b11-alice-may-not-reset", {"admin": ["users"], "bob": ["keys"]})
def ui_reset(who: Session, name: str, tab: str, row: str, scope: str, subject: str, step: str) -> list[dict]:
    """Reset budget clicked in the UI; if the UI step fails, the same tRPC call, and the failure is recorded."""
    try:
        if ui.on:
            return ui(strict=True, cmd="reset", **{"as": name}, tab=tab, row=row, step=step)
    except RuntimeError as err:
        b11.setdefault("ui_errors", []).append(str(err))
        print(f"  ! {err}; resetting through tRPC instead")
    who.mutate("aiGateway.resetSpendLimit", {"orgId": ORG, "scope": scope, "subjectId": subject})
    return []


shots11 += ui_reset(owner, "admin", "users", "Bob", "USER", bob_id, "b11-admin-resets-bob")
b11["row_after_reset"] = limit_rows(f"id = '{lid4}'")
b11["bob_after_reset"] = [{"key": n, **call(keys[n]["secret"])} for n in ("bob-laptop", "bob-desk")]
time.sleep(2)
b11["counters_bob"] = spent(lid4)
b11["alice_laptop_before"] = call(ak["secret"])
shots11 += ui_reset(alice, "alice", "keys", "alice-laptop", "API_KEY", ak["id"], "b11-alice-resets-own-key")
b11["alice_laptop_after"] = call(ak["secret"])
b11["alice_laptop_row"] = limit_rows(f"id = '{lid}'")
out["b11"] = b11
print(f"b11 bob before {b11['bob_before']} · alice resets bob: {b11['alice_resets_bob'].get('code') or 'ok'} → bob "
      f"{b11['bob_after_alice_try']['status']} · admin resets in UI → bob {statuses(b11['bob_after_reset'])} · "
      f"alice-laptop {b11['alice_laptop_before']['status']} → reset by alice → {b11['alice_laptop_after']['status']}")
rb, ra = b11["row_before"][0], b11["row_after_reset"][0]
log("b11", "reset budget",
    ["alice tries resetSpendLimit USER bob", "admin: Budgets → Users → Bob → Reset budget (UI)",
     "alice: Budgets → API keys → alice-laptop → Reset budget (UI)"],
    [f"bob before {b11['bob_before']} · alice's reset: {b11['alice_resets_bob'].get('code')} {b11['alice_resets_bob'].get('message', '')[:100]} · bob after it {b11['bob_after_alice_try']['status']}",
     f"admin's reset: counting_started_at {rb['counting_started_at']} → {ra['counting_started_at']}, limit ${rb['limit_usd']} → ${ra['limit_usd']}",
     f"bob after the reset {[(c['key'], c['status']) for c in b11['bob_after_reset']]}, new counter ${usd(b11['counters_bob']):.6f} "
     f"({len(b11['counters_bob'])} counters of this limit in Redis)",
     f"alice-laptop {b11['alice_laptop_before']['status']} → after alice's reset {b11['alice_laptop_after']['status']}"],
    shots11 + look("b11-after-resets"))

# ── b12 organization budget ────────────────────────────────────────────────────────────────────
b12: dict = {"alice_sets_org": try_trpc(lambda: alice.mutate("aiGateway.setOrganizationSpendLimit", {
    "orgId": ORG, "spendLimit": {"interval": "TOTAL", "limitUsd": 1.0}}))}
owner.mutate("aiGateway.setOrganizationSpendLimit", {"orgId": ORG, "spendLimit": {"interval": "TOTAL", "limitUsd": 0.00002}})
b12["org_limit"] = owner.query("aiGateway.getOrganizationSpendLimit", {"orgId": ORG})
b12["calls"] = []
for n in ("checkout-service", "no-budget-service", "no-budget-service"):
    b12["calls"].append({"key": n, **call(keys[n]["secret"])})
    time.sleep(1.5)
b12["org_row"] = limit_rows("scope::text = 'ORGANIZATION'")
shots12 = look("b12-org-budget", {"admin": ["users", "keys"], "alice": ["keys"]})
owner.mutate("aiGateway.setOrganizationSpendLimit", {"orgId": ORG, "spendLimit": None})
b12["after_removing"] = call(free["secret"])
out["b12"] = b12
print(f"b12 org budget: alice {b12['alice_sets_org'].get('code') or 'ok'} · calls {[(c['key'], c['status']) for c in b12['calls']]} · "
      f"removed → {b12['after_removing']['status']}")
log("b12", "organization budget",
    ["alice tries setOrganizationSpendLimit", "admin: organization budget TOTAL $0.00002",
     "checkout-service (own budget $0.01), then no-budget-service twice", "UI shot; organization budget removed; one call"],
    [f"alice: {b12['alice_sets_org'].get('code')} {b12['alice_sets_org'].get('message', '')[:100]}",
     f"calls {[(c['key'], c['status'], c.get('error', '')[:90]) for c in b12['calls']]}",
     f"after removing it: {b12['after_removing']['status']}"],
    shots12)

# ── b13 emails, the Budgets tables, Show traces ────────────────────────────────────────────────
time.sleep(5)
all_mails = mails()
for m in all_mails:
    m["mentions"] = [n for n in ("alice-laptop", "alice-burst", "alice-stream", "alice-warn", "alice-nowarn", "alice-cal",
                                 "checkout-service", "no-budget-service", "carol-laptop", "Bob", "Carol") if n in mail_text(m["id"])]
out["b13"] = {
    "emails": all_mails,
    "budgets_keys": owner.query("aiGateway.listBudgets", {"orgId": ORG, "scope": "API_KEY", "page": 0, "limit": 50}),
    "budgets_users": owner.query("aiGateway.listBudgets", {"orgId": ORG, "scope": "USER", "page": 0, "limit": 50}),
    "alerts_pg": json.loads(L.psql("SELECT coalesce(json_agg(t), '[]') FROM (SELECT spend_limit_id, subject_id, type, threshold_percent, "
                                   "created_at FROM gateway_spend_limit_alerts ORDER BY created_at) t")),
}
warn_ids = [m["id"] for m in out["b10"]["emails_after_first"]][:2]
shots13 = ui(cmd="mail", step="b13-mailpit", ids=warn_ids + [m["id"] for m in all_mails if m["id"] not in warn_ids][:1])
shots13 += ui(cmd="traces", **{"as": "admin"}, tab="users", row="Bob", step="b13-show-traces")
shots13 += look("b13-end", {**VIEWS, "admin": ["users", "keys", "apikeys"], "alice": ["keys", "apikeys"], "bob": ["keys", "apikeys"]})
print(f"b13 {len(all_mails)} emails: " + "; ".join(f"{m['to']} {m['subject']}" for m in all_mails[:12]))
log("b13", "emails, the Budgets tables, Show traces",
    ["Mailpit inbox and messages", "admin: Budgets → Users → Bob → Show traces", "final Budgets and Gateway keys pages for everyone"],
    [f"{len(all_mails)} emails"] + [f"{m['to']} · {m['subject']} · {m['mentions']}" for m in all_mails]
    + [f"gateway_spend_limit_alerts rows: {len(out['b13']['alerts_pg'])}"],
    shots13)

L.update_state(budgets=out)
(RESULTS / "16-budgets.json").write_text(json.dumps(out, indent=2, sort_keys=True, default=str))
print(f"✅ results in {RESULTS.relative_to(L.REPO)} (steps.md, 16-budgets.json, screens/); next: 17-budgets-check.py")
