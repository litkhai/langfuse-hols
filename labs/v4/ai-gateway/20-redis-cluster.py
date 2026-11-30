"""Helper of 20-redis-cluster.sh (#128): budgets on a gateway whose spend counters live in a three-node
Redis Cluster. Real Claude Haiku 4.5 calls (max_tokens 5). Results: results/rerun/20-redis-cluster.json.

r1 budget      a new key of alice's with a total budget of about one call: 200, then 429, as on the single
               Redis; which node holds the counter, and its slot (the {org} hash tag)
r2 holder down the node with the organization's slot is stopped: the key with a budget gets 503, a key
               without one still 200
r3 other down  that node is back; another node is stopped: the budgeted key is still answered (429, its
               counter is on a node that is up)
r4 back        every node up: the budgeted key still 429, the counter kept (AOF)
"""

from __future__ import annotations

import json
import os
import subprocess
import time

import httpx

import lablib as L
from lablib import Session

e = L.env()
st = L.state()
ORG = st["org_id"]
keys, people = st["keys"], st["people"]
alice = Session(people["alice"]["email"], people["alice"]["password"])
AUTH = e.get("GW_REDIS_AUTH", "gateway-redis-lab")
NODES = ["gw-redis-c1", "gw-redis-c2", "gw-redis-c3"]
RESULTS = L.LAB_DIR / "results" / "rerun"
SHOTS = RESULTS / "screens"
LOG = RESULTS / "steps.md"
out: dict = {}


def cli(node: str, *args: str) -> str:
    return subprocess.run(["docker", "exec", f"{L.PROJECT}-{node}-1", "redis-cli", "-a", AUTH, "--no-auth-warning", *args],
                          capture_output=True, text=True, check=True).stdout.strip()


def where() -> dict[str, list[str]]:
    """gateway-spend:* keys per node (SCAN on a cluster node returns only its own keys)."""
    found = {}
    for n in NODES:
        try:
            found[n] = sorted(filter(None, cli(n, "--scan", "--pattern", "gateway-spend:*").splitlines()))
        except subprocess.CalledProcessError:
            found[n] = ["(down)"]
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


def until(key: str, status: int, limit_s: float = 40) -> dict:
    t0, seen = time.monotonic(), []
    while True:
        r = call(key)
        seen.append(r["status"])
        if r["status"] == status or time.monotonic() - t0 > limit_s:
            return {"reached": r["status"] == status, "after_s": round(time.monotonic() - t0, 1), "statuses": seen, "last": r}
        time.sleep(1)


def docker(*args: str) -> None:
    subprocess.run(["docker", *args], check=True, capture_output=True)


shots_all: dict[str, list[dict]] = {}


def shoot(step: str) -> list[dict]:
    if os.environ.get("SCREENS", "1") == "0":
        return []
    accounts = {"admin": {"email": e["LANGFUSE_INIT_USER_EMAIL"], "password": e["LANGFUSE_INIT_USER_PASSWORD"]}, "alice": people["alice"]}
    p = subprocess.Popen(["node", str(L.LAB_DIR / "16-screens.mjs")], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
                         env={**os.environ, "LAB_ORG": ORG, "LAB_ACCOUNTS": json.dumps(accounts), "LAB_SCREENS_DIR": str(SHOTS),
                              "LAB_SHOT_START": str(len(list(SHOTS.glob("*.jpg"))))})
    p.stdout.readline()
    p.stdin.write(json.dumps({"cmd": "shot", "step": step, "views": {"admin": ["keys"], "alice": ["keys"]}}) + "\n")
    p.stdin.flush()
    reply = json.loads(p.stdout.readline())
    p.stdin.close()
    p.wait(timeout=60)
    shots_all[step] = reply.get("shots", [])
    return shots_all[step]


def log(step: str, title: str, measured: list[str]) -> None:
    shots = shoot(step)
    lines = [f"\n## {step} — {title}\n", f"Logged {L.now():%Y-%m-%d %H:%M} UTC.\n", "Measured:\n"] + [f"- {m}" for m in measured]
    if shots:
        lines.append("\nUI (freshly loaded):\n")
        for s in shots:
            lines.append(f"- **{s['who']}** · {s['view']} · `{s.get('url', '')}` → [{s['file']}](screens/{s['file']})")
            for r in s.get("rows", [])[:12]:
                lines.append(f"  - `{r[:200]}`")
    with LOG.open("a") as f:
        f.write("\n".join(lines) + "\n")


# r1 ───────────────────────────────────────────────────────────────────────────────────────────
k = alice.mutate("aiGateway.createApiKey", {"orgId": ORG, "name": "rc-key", "metadata": {"lab": "redis-cluster"}, "issuedAs": "user"})
keys["rc-key"] = {"id": k["id"], "secret": k["secretKey"], "issued_as": "user", "owner": alice.email}
L.update_state(keys=keys)
alice.mutate("aiGateway.setSpendLimits", {"orgId": ORG, "scope": "API_KEY", "subjects": {"type": "ids", "subjectIds": [k["id"]]},
                                          "spendLimit": {"interval": "TOTAL", "limitUsd": 0.00006}})
seq = []
for _ in range(5):
    seq.append(call(k["secretKey"]))
    if seq[-1]["status"] != 200:
        break
    time.sleep(1.5)
placed = where()
lid = L.psql(f"SELECT id FROM gateway_spend_limits WHERE api_key_id = '{k['id']}' ORDER BY created_at DESC LIMIT 1")
print(f"   calls {[x['status'] for x in seq]} · limit {lid} · keys per node { {n: len(v) for n, v in placed.items()} }")
holder = next(n for n, ks in placed.items() if any(lid in x for x in ks))
counter = next(x for x in placed[holder] if lid in x and ":alerted:" not in x)
slot = cli(holder, "CLUSTER", "KEYSLOT", counter)
tag_slot = cli(holder, "CLUSTER", "KEYSLOT", "{" + ORG + "}")
slots = {n: [ln for ln in cli(n, "CLUSTER", "NODES").splitlines() if "myself" in ln][0].split()[8:] for n in NODES}
per_node = {n: len(v) for n, v in placed.items()}
other = next(n for n in NODES if n != holder)
out["r1"] = {"sequence": seq, "keys_per_node": placed, "holder": holder, "counter": counter, "slot": int(slot),
             "org_tag_slot": int(tag_slot), "node_slots": slots}
print(f"r1 budget      {[x['status'] for x in seq]} {seq[-1].get('error', '')[:90]} · counter on {holder}, slot {slot} "
      f"(slot of the org tag: {tag_slot}) · gateway-spend keys per node {per_node}")
log("c1-cluster-budget", "a key budget with the counters in a Redis Cluster", [
    f"alice's key `rc-key`, total budget $0.00006: {[x['status'] for x in seq]} — {seq[-1].get('error', '')[:160]}",
    f"counter `{counter}` on {holder}, slot {slot}; the slot of the hash tag {{{ORG}}} is {tag_slot}",
    f"gateway-spend keys per node: {per_node}",
    f"slots per node: {slots}"])

# r2 ───────────────────────────────────────────────────────────────────────────────────────────
docker("stop", f"{L.PROJECT}-{holder}-1")
budgeted = until(k["secretKey"], 503)
free = call(keys["alice-laptop"]["secret"])
out["r2"] = {"stopped": holder, "budgeted": budgeted, "unbudgeted": free}
print(f"r2 holder down {holder} stopped · rc-key → {budgeted['statuses']} ({budgeted['after_s']} s) {budgeted['last'].get('error', '')[:80]} "
      f"· alice-laptop (no budget) → {free['status']}")
log("c2-holder-down", f"the node holding the organization's slot ({holder}) is stopped", [
    f"rc-key (budget): {budgeted['statuses']} after {budgeted['after_s']} s — {budgeted['last'].get('error', '')[:160]}",
    f"alice-laptop (no budget): {free['status']}"])

# r3 ───────────────────────────────────────────────────────────────────────────────────────────
docker("start", f"{L.PROJECT}-{holder}-1")
time.sleep(8)
back = until(k["secretKey"], 429, 60)
docker("stop", f"{L.PROJECT}-{other}-1")
time.sleep(7)  # past cluster-node-timeout (5 s)
other_down = [call(k["secretKey"]) for _ in range(3)]
docker("start", f"{L.PROJECT}-{other}-1")
out["r3"] = {"holder_back": back, "stopped": other, "budgeted": other_down}
print(f"r3 other down  {holder} back → rc-key {back['statuses']} · {other} stopped → rc-key {[x['status'] for x in other_down]}")
log("c3-other-down", f"{holder} back; another node ({other}) stopped", [
    f"rc-key once {holder} is back: {back['statuses']} after {back['after_s']} s",
    f"rc-key while {other} is down: {[x['status'] for x in other_down]} — {other_down[-1].get('error', '')[:160]}"])

# r4 ───────────────────────────────────────────────────────────────────────────────────────────
time.sleep(8)
final = call(k["secretKey"])
value = cli(holder, "GET", counter)
out["r4"] = {"budgeted": final, "counter_value": value, "cluster_state": [ln for ln in cli(holder, "CLUSTER", "INFO").splitlines() if ln.startswith("cluster_state")]}
print(f"r4 back        rc-key → {final['status']} · counter {value} USD on {holder} · {out['r4']['cluster_state']}")
log("c4-all-back", "every node up again", [f"rc-key: {final['status']} — {final.get('error', '')[:160]}",
                                            f"counter value after the restarts: {value} USD (AOF on)", f"{out['r4']['cluster_state']}"])

neg = RESULTS / "20-negative.json"
out["negative"] = json.loads(neg.read_text()) if neg.exists() else None
out["screens"] = {s: [x["file"] for x in v] for s, v in shots_all.items()}
(RESULTS / "20-redis-cluster.json").write_text(json.dumps(out, indent=1, default=str) + "\n")
print("→ results/rerun/20-redis-cluster.json")
