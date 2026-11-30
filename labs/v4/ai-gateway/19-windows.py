"""Step 19 — weekly and monthly budget windows (#128), with real Claude Haiku 4.5 calls (max_tokens 5).
Needs 01–05 (people, keys). Results go to results/rerun/19-windows.json; screenshots and the step log
to results/rerun/ (through 16-screens.mjs, as in 18-screens.py).

  .venv-v4/bin/python labs/v4/ai-gateway/19-windows.py      # ~2 minutes

w1 weekly    alice puts a WEEKLY budget of about one call on a new key of hers: 200, then 429; the
             counter's window start (Monday 00:00 UTC), its TTL (window end + 10 min) and the reset
             time in the 429 message
w2 monthly   the owner puts a MONTHLY budget on a new key of bob's: the same, with the 1st of the month
w3 switch    the weekly budget of w1 is changed to MONTHLY with the same amount: which counter the next
             call reads, and whether the key is refused
w4 rollover  a second weekly key, blocked before the week ends, and the monthly key of w2:
               19-windows.py rollover     # run after the week's end (Monday 00:00 UTC)
             the weekly key answers again from a new counter; the monthly key stays blocked

The gateway computes windows in UTC (ai-gateway src/spend/window.rs at v4.88.0). w4 needs the stack to
stay up across a Monday 00:00 UTC; the monthly rollover (the 1st, 00:00 UTC) is read from the counter's
key and TTL and from the 429 message, not waited for.
"""

from __future__ import annotations

import json
import os
import subprocess
import time
from datetime import datetime, timedelta, timezone

import httpx

import sys

import lablib as L
from lablib import Session

MODE = sys.argv[1] if len(sys.argv) > 1 else "measure"

e = L.env()
st = L.state()
ORG = st["org_id"]
keys, people = st["keys"], st["people"]
owner = Session(e["LANGFUSE_INIT_USER_EMAIL"], e["LANGFUSE_INIT_USER_PASSWORD"])
alice = Session(people["alice"]["email"], people["alice"]["password"])
bob = Session(people["bob"]["email"], people["bob"]["password"])
REDIS = f"{L.PROJECT}-gateway-redis-1"
REDIS_AUTH = e.get("GW_REDIS_AUTH", "gateway-redis-lab")
RESULTS = L.LAB_DIR / "results" / "rerun"
SHOTS = RESULTS / "screens"
SHOTS.mkdir(parents=True, exist_ok=True)
LOG = RESULTS / "steps.md"
BUDGET = 0.00006  # one call of 15 input and up to 5 output tokens counted 0.00004 USD on 2026-11-29
JSON = RESULTS / "19-windows.json"
out: dict = json.loads(JSON.read_text()) if MODE == "rollover" else {"budget_usd": BUDGET}


def redis(*args: str) -> str:
    return subprocess.run(["docker", "exec", REDIS, "redis-cli", "-a", REDIS_AUTH, "--no-auth-warning", *args],
                          capture_output=True, text=True, check=True).stdout.strip()


def counters(limit_id: str) -> list[dict]:
    found = []
    for k in sorted(filter(None, redis("--scan", "--pattern", f"gateway-spend:*{limit_id}*").splitlines())):
        if ":alerted:" in k:
            continue
        found.append({"key": k, "value": redis("GET", k), "ttl": int(redis("TTL", k)),
                      "window_start": datetime.fromtimestamp(int(k.rsplit(":", 1)[1]), timezone.utc).isoformat()})
    return found


def call(key: str) -> dict:
    r = httpx.post(f"{L.GATEWAY}/anthropic/v1/messages", timeout=60,
                   headers={"x-api-key": key, "anthropic-version": "2023-06-01"},
                   json={"model": L.MODEL, "max_tokens": 5, "messages": [{"role": "user", "content": "Reply with exactly one word: pong"}]})
    res = {"status": r.status_code}
    if r.status_code != 200:
        try:
            err = r.json().get("error", {})
            res["error"] = (err.get("type", "") + " " + err.get("message", "")).strip()[:300]
        except ValueError:
            res["error"] = r.text[:300]
    return res


def until_429(key: str, n: int = 5) -> list[dict]:
    seq = []
    for _ in range(n):
        seq.append(call(key))
        if seq[-1]["status"] != 200:
            break
        time.sleep(1.5)  # spend is added after the response
    return seq


def new_key(s: Session, name: str) -> dict:
    k = s.mutate("aiGateway.createApiKey", {"orgId": ORG, "name": name, "metadata": {"lab": "windows"}, "issuedAs": "user"})
    keys[name] = {"id": k["id"], "secret": k["secretKey"], "issued_as": "user", "owner": s.email}
    L.update_state(keys=keys)
    return keys[name]


def set_budget(s: Session, key_id: str, interval: str, amount: float):
    return s.mutate("aiGateway.setSpendLimits", {"orgId": ORG, "scope": "API_KEY", "subjects": {"type": "ids", "subjectIds": [key_id]},
                                                 "spendLimit": {"interval": interval, "limitUsd": amount}})


def limit_row(key_id: str) -> dict:
    rows = json.loads(L.psql("SELECT coalesce(json_agg(t), '[]') FROM (SELECT id, \"interval\", limit_usd::float AS limit_usd, "
                             f"counting_started_at FROM gateway_spend_limits WHERE api_key_id = '{key_id}' ORDER BY created_at) t"))
    return rows[-1]


def expected(interval: str, now: datetime) -> tuple[datetime, datetime]:
    d = now.date()
    if interval == "WEEKLY":
        start = d - timedelta(days=d.weekday())
        end = start + timedelta(days=7)
    else:
        start = d.replace(day=1)
        end = (start.replace(year=start.year + 1, month=1) if start.month == 12 else start.replace(month=start.month + 1))
    mid = lambda x: datetime(x.year, x.month, x.day, tzinfo=timezone.utc)  # noqa: E731
    return mid(start), mid(end)


def window(name: str, s: Session, who: str, interval: str) -> dict:
    k = new_key(s, name)
    set_budget(s, k["id"], interval, BUDGET)
    lim = limit_row(k["id"])
    seq = until_429(k["secret"])
    now = L.now()
    start, end = expected(interval, now)
    c = counters(lim["id"])
    res = {"key": name, "who": who, "interval": interval, "limit": lim, "sequence": seq, "counters": c, "measured_at": now.isoformat(),
           "expected_window_start": start.isoformat(), "expected_window_end": end.isoformat(),
           "expected_ttl_s": int((end - now).total_seconds()) + 600}
    print(f"{name:12} {interval:7} {[x['status'] for x in seq]} · counter window {[x['window_start'] for x in c]} TTL {[x['ttl'] for x in c]} "
          f"(expected start {start:%Y-%m-%d}, TTL ≈ {res['expected_ttl_s']} s) · {seq[-1].get('error', '')[:120]}")
    return res


# ── UI ──────────────────────────────────────────────────────────────────────────────────────
class Screens:
    def __init__(self):
        self.on = os.environ.get("SCREENS", "1") != "0"
        if not self.on:
            return
        accounts = {"admin": {"email": e["LANGFUSE_INIT_USER_EMAIL"], "password": e["LANGFUSE_INIT_USER_PASSWORD"]},
                    "alice": people["alice"], "bob": people["bob"]}
        self.p = subprocess.Popen(["node", str(L.LAB_DIR / "16-screens.mjs")], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
                                  env={**os.environ, "LAB_ORG": ORG, "LAB_ACCOUNTS": json.dumps(accounts),
                                       "LAB_SCREENS_DIR": str(SHOTS), "LAB_SHOT_START": str(len(list(SHOTS.glob("*.jpg"))))})
        print("· UI:", self.p.stdout.readline().strip())

    def __call__(self, **cmd) -> list[dict]:
        if not self.on:
            return []
        self.p.stdin.write(json.dumps(cmd) + "\n")
        self.p.stdin.flush()
        reply = json.loads(self.p.stdout.readline())
        if not reply.get("ok"):
            out.setdefault("ui_errors", []).append(f"{cmd.get('cmd')} {cmd.get('step')}: {reply.get('error')} ({reply.get('file')})")
            print("  !", out["ui_errors"][-1])
            return []
        return reply.get("shots", [])


ui = Screens()
VIEWS = {"admin": ["keys"], "alice": ["keys"], "bob": ["keys"]}


def log(step: str, title: str, measured: list[str], shots: list[dict]) -> None:
    lines = [f"\n## {step} — {title}\n", f"Logged {L.now():%Y-%m-%d %H:%M} UTC.\n", "Measured:\n"] + [f"- {m}" for m in measured]
    if shots:
        lines.append("\nUI (freshly loaded):\n")
        for s in shots:
            lines.append(f"- **{s['who']}** · {s['view']}{' · `' + s['url'] + '`' if s.get('url') else ''} → [{s['file']}](screens/{s['file']})")
            for r in s.get("rows", [])[:12]:
                lines.append(f"  - `{r[:200]}`")
            if s.get("text"):
                lines.append(f"  - dialog: “{s['text'][:400]}”")
    with LOG.open("a") as f:
        f.write("\n".join(lines) + "\n")
    out.setdefault("screens", {})[step] = len(shots)  # the file names are in steps.md


def summary(r: dict) -> list[str]:
    return [f"{r['who']}'s key `{r['key']}`, {r['interval']} budget ${BUDGET}: calls {[x['status'] for x in r['sequence']]}",
            f"429: “{r['sequence'][-1].get('error', '')[:200]}”",
            f"counter keys: {[(c['window_start'], c['ttl'], c['value']) for c in r['counters']]} (window start, TTL s, USD)",
            f"expected from the UTC calendar at {r['measured_at'][:19]}Z: window {r['expected_window_start'][:10]} – "
            f"{r['expected_window_end'][:10]}, TTL ≈ {r['expected_ttl_s']} s"]


if MODE == "rollover":
    # w4 after the window end ───────────────────────────────────────────────────────────────────
    end = datetime.fromisoformat(out["w4_prep"]["expected_window_end"])
    assert L.now() >= end, f"run after {end.isoformat()}"
    seq_w = until_429(keys["win-week-roll"]["secret"], 4)
    seq_m = [call(keys["win-monthly"]["secret"])]
    lim_w, lim_m = limit_row(keys["win-week-roll"]["id"]), limit_row(keys["win-monthly"]["id"])
    out["w4"] = {"measured_at": L.now().isoformat(), "weekly": {"sequence": seq_w, "counters": counters(lim_w["id"])},
                 "monthly": {"sequence": seq_m, "counters": counters(lim_m["id"])}}
    print(f"w4 rollover  {L.now():%Y-%m-%d %H:%M:%S} UTC · weekly key {[x['status'] for x in seq_w]} "
          f"{seq_w[-1].get('error', '')[:100]} · counters {[(c['window_start'], c['ttl'], c['value']) for c in out['w4']['weekly']['counters']]}")
    print(f"             monthly key {[x['status'] for x in seq_m]} {seq_m[-1].get('error', '')[:100]}")
    shots = ui(cmd="shot", step="w4-after-rollover", views={"admin": ["keys"], "alice": ["keys"], "bob": ["keys"]})
    log("w4-after-rollover", "after Monday 00:00 UTC: the weekly key and the monthly key", [
        f"run at {out['w4']['measured_at'][:19]}Z, after the week's end {end.isoformat()}",
        f"weekly key `win-week-roll` (blocked before): {[x['status'] for x in seq_w]} {seq_w[-1].get('error', '')[:160]}",
        f"its counters: {[(c['window_start'], c['ttl'], c['value']) for c in out['w4']['weekly']['counters']]}",
        f"monthly key `win-monthly` (blocked before): {[x['status'] for x in seq_m]} {seq_m[-1].get('error', '')[:160]}",
        f"its counters: {[(c['window_start'], c['ttl'], c['value']) for c in out['w4']['monthly']['counters']]}"], shots)
else:
    # w1 weekly ──────────────────────────────────────────────────────────────────────────────────
    out["w1"] = window("win-weekly", alice, "alice", "WEEKLY")
    shots = ui(cmd="shot", step="w1-weekly", views=VIEWS) + ui(**{"cmd": "edit", "as": "alice", "tab": "keys", "row": "win-weekly", "step": "w1-weekly"})
    log("w1-weekly", "a weekly key budget", summary(out["w1"]), shots)

    # w2 monthly ─────────────────────────────────────────────────────────────────────────────────
    # The owner cannot issue a user key for bob; bob issues it, the owner sets its budget.
    k = new_key(bob, "win-monthly")
    set_budget(owner, k["id"], "MONTHLY", BUDGET)
    lim = limit_row(k["id"])
    seq = until_429(k["secret"])
    now = L.now()
    start, end = expected("MONTHLY", now)
    out["w2"] = {"key": "win-monthly", "who": "bob (budget set by the owner)", "interval": "MONTHLY", "limit": lim, "sequence": seq,
                 "counters": counters(lim["id"]), "measured_at": now.isoformat(), "expected_window_start": start.isoformat(),
                 "expected_window_end": end.isoformat(), "expected_ttl_s": int((end - now).total_seconds()) + 600}
    print(f"win-monthly  MONTHLY {[x['status'] for x in seq]} · counter {[(c['window_start'], c['ttl']) for c in out['w2']['counters']]} "
          f"(expected start {start:%Y-%m-%d}, TTL ≈ {out['w2']['expected_ttl_s']} s) · {seq[-1].get('error', '')[:120]}")
    shots = ui(cmd="shot", step="w2-monthly", views={"admin": ["keys"], "bob": ["keys"]})
    log("w2-monthly", "a monthly key budget set by the admin on bob's key", summary(out["w2"]), shots)

    # w3 switch weekly → monthly ─────────────────────────────────────────────────────────────────
    k = keys["win-weekly"]
    before = limit_row(k["id"])
    set_budget(alice, k["id"], "MONTHLY", BUDGET)
    after = limit_row(k["id"])
    time.sleep(65)  # the gateway caches a key's resolution (and its limits) for 60 s
    seq = until_429(k["secret"], 3)
    out["w3"] = {"before": before, "after": after, "sequence": seq, "counters": counters(after["id"])}
    print(f"w3 switch    WEEKLY → MONTHLY: limit id kept {before['id'] == after['id']} · counting_started_at "
          f"{before['counting_started_at']} → {after['counting_started_at']} · calls {[x['status'] for x in seq]} · "
          f"counters {[(c['window_start'], c['value']) for c in out['w3']['counters']]}")
    shots = ui(cmd="shot", step="w3-switch", views={"admin": ["keys"], "alice": ["keys"]})
    log("w3-switch", "alice changes her weekly budget to monthly", [
        f"limit row before: {before['interval']} · counting started {before['counting_started_at']} · after: {after['interval']} · "
        f"counting started {after['counting_started_at']} · same row: {before['id'] == after['id']}",
        f"calls after the change (65 s later, past the 60 s resolve cache): {[x['status'] for x in seq]} {seq[-1].get('error', '')[:160]}",
        f"counter keys: {[(c['window_start'], c['ttl'], c['value']) for c in out['w3']['counters']]}"], shots)


    # w4, before the week ends: a second weekly key, blocked now ────────────────────────────────
    out["w4_prep"] = window("win-week-roll", alice, "alice", "WEEKLY")
    shots = ui(cmd="shot", step="w4-before-rollover", views={"admin": ["keys"], "alice": ["keys"]})
    log("w4-before-rollover", "a second weekly key, blocked before the week ends", summary(out["w4_prep"]), shots)

JSON.write_text(json.dumps(out, indent=1, default=str) + "\n")
print(f"→ results/rerun/19-windows.json{' · UI errors ' + str(len(out.get('ui_errors', []))) if out.get('ui_errors') else ''}")
