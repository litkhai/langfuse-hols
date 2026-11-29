"""Step 17 — judge what 16-budgets.py recorded (results/budgets/16-budgets.json and screens/).

  .venv-v4/bin/python labs/v4/ai-gateway/17-budgets-check.py
  FAULT=1 .venv-v4/bin/python labs/v4/ai-gateway/17-budgets-check.py   # injected faults: must fail

Reads only the recorded results, so it also runs after 99-down.sh. One positive and one negative
check per scenario where the scenario has both. FAULT=1 changes the loaded results the way a broken
run would look (the key works past its budget, the warning email never came, the reset did not
move the counting start, a screenshot is missing) and the script must then exit non-zero.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

LAB_DIR = Path(__file__).resolve().parent
RES = LAB_DIR / "results" / "budgets"
r = json.loads((RES / "16-budgets.json").read_text())
FAULT = os.environ.get("FAULT") == "1"
if FAULT:
    r["b1"]["after_block"]["status"] = 200
    r["b10"]["emails_after_first"] = []
    r["b11"]["row_after_reset"] = r["b11"]["row_before"]
    first_step = next(iter(r["screens"]))
    r["screens"][first_step][0]["file"] = "missing.jpg"

results: list[tuple[str, str, str]] = []


def check(ok: bool, name: str, detail: str = "") -> None:
    results.append(("PASS" if ok else "FAIL", name, detail))


def info(name: str, detail: str) -> None:
    results.append(("INFO", name, detail))


def usd(counter: list[dict]) -> float:
    return sum(float(c["value"]) for c in counter if c["type"] == "string")


def st(seq: list[dict]) -> list[int]:
    return [c["status"] for c in seq]


# b1 key budget
b = r["b1"]
s = st(b["calls"])
check(b["key_spend_before_usd"] > b["limit_usd"] and s[0] == 200,
      "b1 spend before the budget does not count", f"${b['key_spend_before_usd']} before, first call {s[0]}")
check(s[-1] == 429 and s.count(200) >= 1 and b["after_block"]["status"] == 429,
      "b1 calls until 429, and the key stays blocked", f"{s} · then {b['after_block']['status']}")
check(usd(b["counter"]) >= b["limit_usd"], "b1 the counter passed the budget at the block (overrun)",
      f"${usd(b['counter']):.6f} on ${b['limit_usd']}")

# b2 concurrent
b = r["b2"]
check(st(b["burst"]).count(200) > 1, "b2 concurrent calls all pass the check (soft limit)", f"{sorted(st(b['burst']))}")
check(b["next"]["status"] == 429 and usd(b["counter"]) > b["limit_usd"], "b2 the next call is blocked",
      f"next {b['next']['status']} · counter ${usd(b['counter']):.6f} on ${b['limit_usd']}")

# b3 stream dropped
b = r["b3"]
# The gateway README says a stream the client leaves before usage arrives adds nothing; Anthropic sends
# input usage in message_start, so a stream dropped after the first delta is what was measured.
info("b3 a stream dropped after the first delta", f"HTTP {b['drop_status']} · events {b['events_seen']} · "
     f"counted ${usd(b['counter_after_drop']):.6f}")
check(b["full_status"] == 200 and usd(b["counter_after_full"]) > 0, "b3 a complete stream adds its cost",
      f"${usd(b['counter_after_full']):.6f}")

# b4 user budget
b = r["b4"]
used = {c["key"] for c in b["calls"] if c["status"] == 200}
check(used == {"bob-laptop", "bob-desk"} and b["calls"][-1]["status"] == 429,
      "b4 one user budget counts across both of bob's keys", f"{[(c['key'], c['status']) for c in b['calls']]}")
check(all(c["status"] == 429 for c in b["after"].values()), "b4 after the block both keys get 429",
      f"{[(k, c['status']) for k, c in b['after'].items()]}")

# b5 who sets what
b = r["b5"]
for k in ("alice_user_budget_self", "alice_set_default", "alice_changes_owner_budget", "alice_removes_owner_budget"):
    check(not b[k]["ok"] and b[k]["code"] == "FORBIDDEN", f"b5 {k.replace('_', ' ')}: refused", f"{b[k].get('code')} {b[k].get('message', '')[:90]}")
check(not b["alice_budget_on_bobs_key"]["ok"], "b5 alice budget on bob's key: refused",
      f"{b['alice_budget_on_bobs_key'].get('code')} {b['alice_budget_on_bobs_key'].get('message', '')[:90]}")
check(b["owner_sets_alice_key"]["ok"] and b["limit_row_after"][0]["limit_usd"] == 0.02,
      "b5 the owner may change the budget alice set; it stays as the owner set it", f"${b['limit_row_after'][0]['limit_usd']}")

# b6 key default
b = r["b6"]
check(st(b["calls"])[-1] == 429 and 200 in st(b["calls"]) and b["default_rows"], "b6 a key without a budget hits the key default",
      f"{st(b['calls'])}")
check(b["own_budget_call"]["status"] == 200, "b6 an own budget replaces the default", f"{b['own_budget_call']['status']}")

# b7 user default
b = r["b7"]
ttls = [v["ttl"] for v in b["counters"].values() if v["ttl"] > 0]
check(st(b["calls"])[-1] == 429 and 200 in st(b["calls"]), "b7 a new member hits the daily user default", f"{st(b['calls'])}")
check(b["after_removing_default"]["status"] == 200, "b7 removing the default lifts it at once", f"{b['after_removing_default']['status']}")
check(bool(ttls) and max(ttls) <= 86400 + 600, "b7 daily counters expire (TTL at most a day plus 10 minutes)", f"{sorted(set(ttls))}")

# b8 NONE mode
b = r["b8"]
if b.get("set_none", {}).get("ok"):
    info("b8 ingestion mode NONE on a key with a budget",
         f"calls {st(b['calls'])} · counter ${usd(b['counter_before']):.6f} → ${usd(b['counter_after']):.6f}")
else:
    info("b8 ingestion mode NONE", f"not accepted: {b.get('set_none')}")

# b9 Redis down
b = r["b9"]
check(all(c["status"] == 503 for c in b["down"]["with_budget"]), "b9 Redis down: a key with a budget gets 503",
      f"{st(b['down']['with_budget'])} in {[c['ms'] for c in b['down']['with_budget']]} ms")
check(b["down"]["without_budget"]["status"] == 200, "b9 Redis down: a key without a budget still works", f"{b['down']['without_budget']['status']}")
check(st(b["up"]) == [200, 200] and usd(b["b1_counter_after_restart"]) > 0, "b9 Redis back: calls work and counters survived (AOF)",
      f"{st(b['up'])} · b1 counter ${usd(b['b1_counter_after_restart']):.6f}")

# b10 warning thresholds
b = r["b10"]
warn_rows = [a for a in b["after_first"]["alerts_pg"] if a["type"] == "WARNING"]
warn_mail = [m for m in b["emails_after_first"] if "alice-warn" in m.get("mentions", [])]
nowarn_mail = [m for m in b["emails_after_first"] if "alice-nowarn" in m.get("mentions", [])]
check(b["first_calls"]["warn"]["status"] == 200 and b["after_first"]["warn"]["counter"] >= 0.85 * b["limit_usd"]
      and bool(warn_rows) and bool(warn_mail),
      "b10 one call past 85 % on a budget with 85/95/100 emails a warning",
      f"{b['after_first']['warn']['counter'] / b['limit_usd']:.0%} · alerts {warn_rows} · {[(m['to'], m['subject']) for m in warn_mail]}")
check(b["first_calls"]["nowarn"]["status"] == 200 and b["after_first"]["nowarn"]["counter"] >= 0.85 * b["limit_usd"]
      and not b["after_first"]["nowarn"]["flags"] and not nowarn_mail,
      "b10 the same spend on a budget with only 100 % emails nothing",
      f"{b['after_first']['nowarn']['counter'] / b['limit_usd']:.0%} · flags {b['after_first']['nowarn']['flags']} · emails {len(nowarn_mail)}")

# b11 reset
b = r["b11"]
check(not b["alice_resets_bob"]["ok"] and b["alice_resets_bob"]["code"] == "FORBIDDEN" and b["bob_after_alice_try"]["status"] == 429
      and b["row_after_alice_try"] == b["row_before"],
      "b11 a member may not reset a user budget; bob stays blocked", f"{b['alice_resets_bob'].get('code')} · bob {b['bob_after_alice_try']['status']}")
rb, ra = b["row_before"][0], b["row_after_reset"][0]
check(ra["counting_started_at"] > rb["counting_started_at"] and ra["limit_usd"] == rb["limit_usd"]
      and all(c["status"] == 200 for c in b["bob_after_reset"]),
      "b11 the owner's reset starts counting afresh, keeps the limit, and bob calls again",
      f"{rb['counting_started_at']} → {ra['counting_started_at']} · ${ra['limit_usd']} · {st(b['bob_after_reset'])}")
check(b["alice_laptop_before"]["status"] == 429 and b["alice_laptop_after"]["status"] == 200,
      "b11 a member resets a budget she set on her own key", f"{b['alice_laptop_before']['status']} → {b['alice_laptop_after']['status']}")

# b12 organization budget
b = r["b12"]
check(not b["alice_sets_org"]["ok"] and b["alice_sets_org"]["code"] == "FORBIDDEN", "b12 a member may not set the organization budget",
      f"{b['alice_sets_org'].get('code')}")
cs = [(c["key"], c["status"]) for c in b["calls"]]
check(cs[0][1] == 200 and cs[-1] == ("no-budget-service", 429) and b["after_removing"]["status"] == 200,
      "b12 the organization budget blocks a key with no budget of its own; removing it lifts it",
      f"{cs} · {b['calls'][-1].get('error', '')[:80]} · removed → {b['after_removing']['status']}")

# b13 emails and the screenshots
b = r["b13"]
check(len(b["emails"]) > 0 and any(a["type"] == "EXCEEDED" for a in b["alerts_pg"]), "b13 limit emails reached Mailpit",
      f"{len(b['emails'])} emails · {len(b['alerts_pg'])} alert rows")
missing = [s["file"] for shots in r["screens"].values() for s in shots if not (RES / "screens" / s["file"]).is_file()]
who = {s["who"] for shots in r["screens"].values() for s in shots}
check(not missing and {"admin", "alice", "bob", "carol", "mailpit"} <= who,
      "every step has its screenshots, for admin, alice, bob, carol and Mailpit",
      f"{sum(len(v) for v in r['screens'].values())} shots in {len(r['screens'])} steps · missing {missing[:3]}")
ui_errors = r.get("ui_errors", []) + r["b11"].get("ui_errors", [])
check(not ui_errors, "every UI step worked (no fallback to tRPC)", f"{ui_errors[:2]}")
looked = [step for step, shots in r["screens"].items() if not shots]
check(not looked, "no step without a screenshot", f"{looked}")

for status, name, detail in results:
    print(f"{status:5} {name}  — {detail}")
fails = sum(1 for s, *_ in results if s == "FAIL")
print(f"── {sum(1 for s, *_ in results if s == 'PASS')} PASS · {fails} FAIL · {sum(1 for s, *_ in results if s == 'INFO')} INFO"
      f"{' (FAULT=1)' if FAULT else ''}")
sys.exit(1 if fails else 0)
