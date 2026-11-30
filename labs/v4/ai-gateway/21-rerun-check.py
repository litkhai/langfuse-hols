"""Step 21 — checks on 19-windows.py and 20-redis-cluster.sh (#128): budget windows and the Redis Cluster.

  .venv-v4/bin/python labs/v4/ai-gateway/21-rerun-check.py
  FAULT=1 .venv-v4/bin/python labs/v4/ai-gateway/21-rerun-check.py   # injected faults: must fail

Reads results/rerun/19-windows.json and 20-redis-cluster.json; a positive and a negative check per scenario
where it has both. w4 (the rollover) is checked only when 19-windows.py rollover has run. FAULT=1 changes
the loaded results the way a broken gateway would: the weekly key not refused, the monthly counter in the
wrong window, the budgeted key still answered with its counter node down, and the gateway starting on a
node list without cluster mode. Exit 1 when a check fails.
"""

from __future__ import annotations

import json
import os
import sys

import lablib as L

R = L.LAB_DIR / "results" / "rerun"
win = json.loads((R / "19-windows.json").read_text())
rc = json.loads((R / "20-redis-cluster.json").read_text())
FAULT = os.environ.get("FAULT") == "1"
if FAULT:
    win["w1"]["sequence"][-1] = {"status": 200}
    for c in win["w2"]["counters"]:
        c["window_start"] = "2026-11-23T00:00:00+00:00"
    rc["r2"]["budgeted"] = {"reached": False, "statuses": [429, 429], "after_s": 40.0, "last": {"status": 429}}
    rc["negative"] = {"state": "running exit 0", "log": ""}
rows: list[tuple[bool | None, str, str]] = []


def check(ok, what, detail=""):
    ok = None if ok is None else bool(ok)
    rows.append((ok, what, detail))
    print(f"{ {True: 'PASS', False: 'FAIL', None: 'INFO'}[ok] }  {what}{'  — ' + detail if detail else ''}")


def statuses(seq):
    return [x["status"] for x in seq]


def window_checks(tag: str, r: dict) -> None:
    seq = r["sequence"]
    check(seq[0]["status"] == 200, f"{tag} {r['interval'].lower()}: the first call, under the budget, is answered", f"{statuses(seq)}")
    check(seq[-1]["status"] == 429, f"{tag} {r['interval'].lower()}: once spend passes the budget the key gets 429",
          f"{statuses(seq)} {seq[-1].get('error', '')[:90]}")
    c = r["counters"]
    starts = {x["window_start"][:19] for x in c}
    exp_start = r["expected_window_start"][:19]
    check(starts == {exp_start}, f"{tag} counter window starts {exp_start[:10]} 00:00 UTC (the UTC calendar)", f"{sorted(starts)}")
    # TTL = window end + 10 min, read a few seconds after measured_at
    ttl_ok = all(abs(x["ttl"] - r["expected_ttl_s"]) <= 120 for x in c) and c
    check(ttl_ok, f"{tag} counter TTL runs to the window end plus 10 minutes",
          f"TTL {[x['ttl'] for x in c]} s · expected ≈ {r['expected_ttl_s']} s (end {r['expected_window_end'][:10]})")
    end = r["expected_window_end"][:19] + "Z"
    check(end in seq[-1].get("error", ""), f"{tag} the 429 message names the window end", f"looks for {end}")


print(f"── re-run checks{' (FAULT=1)' if FAULT else ''} · windows measured {win['w1']['measured_at'][:16]}Z")
window_checks("w1", win["w1"])
window_checks("w2", win["w2"])
w3 = win["w3"]
check(None, "w3 weekly → monthly on the same budget",
      f"same row {w3['before']['id'] == w3['after']['id']} · counting started {w3['before']['counting_started_at']} → "
      f"{w3['after']['counting_started_at']} · calls {statuses(w3['sequence'])} · counters "
      f"{[(c['window_start'][:10], c['value']) for c in w3['counters']]}")
if "w4" in win:
    w4 = win["w4"]
    new = [c for c in w4["weekly"]["counters"] if c["window_start"][:19] == win["w4_prep"]["expected_window_end"][:19]]
    check(w4["weekly"]["sequence"][0]["status"] == 200, "w4 after Monday 00:00 UTC the weekly key that was blocked is answered again",
          f"{statuses(w4['weekly']['sequence'])} at {w4['measured_at'][:19]}Z")
    check(bool(new), "w4 its spend counts in a new counter for the new week",
          f"{[(c['window_start'][:10], c['ttl'], c['value']) for c in w4['weekly']['counters']]}")
    check(w4["monthly"]["sequence"][0]["status"] == 429, "w4 the monthly key stays blocked across the week boundary",
          f"{statuses(w4['monthly']['sequence'])} {w4['monthly']['sequence'][0].get('error', '')[:80]}")
else:
    check(None, "w4 rollover not run (19-windows.py rollover after Monday 00:00 UTC)")
check(not win.get("ui_errors") and all(win.get("screens", {}).get(s) for s in ("w1-weekly", "w2-monthly", "w3-switch")),
      "windows: every step has its screenshots, no UI step failed", f"{sum(win.get('screens', {}).values())} screenshots")

r1, r2, r3, r4, neg = rc["r1"], rc["r2"], rc["r3"], rc["r4"], rc["negative"]
check(statuses(r1["sequence"])[0] == 200 and r1["sequence"][-1]["status"] == 429,
      "cluster r1: a key budget is enforced with the counters in the Redis Cluster", f"{statuses(r1['sequence'])}")
check(r1["slot"] == r1["org_tag_slot"] and sum(1 for v in r1["keys_per_node"].values() if v) == 1,
      "cluster r1: the organization's counters share the slot of its {org} hash tag, on one node",
      f"slot {r1['slot']} · tag slot {r1['org_tag_slot']} · keys per node { {n: len(v) for n, v in r1['keys_per_node'].items()} }")
check(r2["budgeted"]["reached"], "cluster r2: the node with that slot down — the key with a budget gets 503",
      f"{r2['budgeted']['statuses']} after {r2['budgeted']['after_s']} s")
check(r2["unbudgeted"]["status"] == 200, "cluster r2: a key without a budget is still answered", f"HTTP {r2['unbudgeted']['status']}")
check(r3["holder_back"]["reached"] and all(x["status"] == 429 for x in r3["budgeted"]),
      "cluster r3: another node down — the budgeted key is still judged from its counter (429)",
      f"back {r3['holder_back']['statuses']} · {r3['stopped']} down {statuses(r3['budgeted'])}")
check(r4["budgeted"]["status"] == 429 and float(r4["counter_value"]) > 0, "cluster r4: all nodes back, the counter kept (AOF)",
      f"HTTP {r4['budgeted']['status']} · counter {r4['counter_value']} USD")
check(neg and not neg["state"].startswith("running") and "CLUSTER_ENABLED" in neg["log"],
      "cluster negative: the node list without LANGFUSE_AI_GATEWAY_REDIS_CLUSTER_ENABLED — the gateway refuses to start",
      f"{neg['state'] if neg else '-'} · {neg['log'][:120] if neg else ''}")

fails = [r for r in rows if r[0] is False]
print(f"── {sum(1 for ok, *_ in rows if ok)} PASS · {len(fails)} FAIL · {sum(1 for ok, *_ in rows if ok is None)} INFO")
sys.exit(1 if fails else 0)
