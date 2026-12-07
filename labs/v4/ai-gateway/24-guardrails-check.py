"""Step 24 — judge what 22-guardrails.py and 23-groups.sh recorded (#134).

  .venv-v4/bin/python labs/v4/ai-gateway/24-guardrails-check.py
  FAULT=1 .venv-v4/bin/python labs/v4/ai-gateway/24-guardrails-check.py   # injected faults: must fail

Reads only results/guardrails/, results/groups/ and results/groups-nolicence/, so it also runs after
99-down.sh. PASS and FAIL judge what the release notes and the gateway README say; INFO records a
measured behaviour that no document states. FAULT=1 changes the loaded results the way a broken
run would look (the redacted email reached the trace, a secret passed, the group total did not
stop a member, a screenshot is missing) and the script must then exit non-zero.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

LAB_DIR = Path(__file__).resolve().parent
RES = LAB_DIR / "results"
g = json.loads((RES / "guardrails" / "22-guardrails.json").read_text())["steps"]
gr_run = json.loads((RES / "groups" / "23-groups.json").read_text())
gr = gr_run["steps"]
nl_run = json.loads((RES / "groups-nolicence" / "23-groups-nolicence.json").read_text())
nl = nl_run["steps"]
FAULT = os.environ.get("FAULT") == "1"
if FAULT:
    g["g04"]["trace_input"] = g["g04"]["trace_input"].replace("[REDACTED]", "jane.doe@example.com", 1)
    g["g06"]["bob"]["status"] = 200
    gr["gr04"]["carol"]["status"] = 429
    g["g01"]["screens"] = ["missing.jpg"]

results: list[tuple[str, str, str]] = []


def check(ok: bool, name: str, detail: str = "") -> None:
    results.append(("PASS" if ok else "FAIL", name, detail))


def info(name: str, detail: str) -> None:
    results.append(("INFO", name, detail))


def msg(c: dict) -> str:
    return f"{c.get('status')} {(c.get('text') if c.get('status') == 200 else c.get('error')) or ''}"[:110]


# ── guardrails ───────────────────────────────────────────────────────────────────────────────────
s = g["g02"]
check(s["alice_list"]["ok"] and not s["alice_create"]["ok"] and not s["bob_create"]["ok"],
      "g02 AI Gateway members may list guardrails but not create them",
      f"alice list {s['alice_list']['ok']} · create {s['alice_create'].get('code')} · bob create {s['bob_create'].get('code')}")
s = g["g03"]
check(len(s["pii"]["matches"]) >= 3 and len(s["korean"]["matches"]) == 2, "g03 the preview finds the PII and both Korean words",
      f"pii {len(s['pii']['matches'])} · korean {len(s['korean']['matches'])}")
s = g["g04"]
ti = s["trace_input"] or ""
check(s["call"]["status"] == 200 and "jane.doe" not in ti and "[REDACTED]" in ti and "jane.doe" not in (s["call"].get("text") or ""),
      "g04 REDACT: the model, the caller and the trace see [REDACTED]", f"{msg(s['call'])} · trace “{ti[:90]}”")
check(s["level"] == "WARNING" and s["meta"].get("guardrails.outcome") == "redact", "g04 the trace is a WARNING with outcome redact",
      f"{s['level']} · {s['meta'].get('guardrails.outcome')}")
s = g["g05"]
check("jane.doe" in (s["last_turn_input"] or "") and "jane.doe" not in (s["entire_input_input"] or ""),
      "g05 LAST_TURN leaves earlier turns; ENTIRE_INPUT redacts them", f"applied after {s['seconds_to_apply']} s")
s = g["g06"]
check(s["bob"]["status"] == 400 and "secrets-block" in (s["bob"].get("error") or "") and s["alice"]["status"] == 400,
      "g06 BLOCK: a GitHub token is refused with 400 naming the guardrail", msg(s["bob"]))
check(s["bob_trace_found"] and s["bob_meta"].get("error.type") == "guardrail_blocked", "g06 the refused call is still traced",
      f"{s['bob_meta'].get('error.type')}")
info("g06 a refused request keeps the secret in the trace unless a REDACT guardrail also applies",
     f"bob (BLOCK only): kept {s['bob_trace_kept_secret']} · alice (BLOCK + REDACT): kept {s['alice_trace_kept_secret']}, "
     f"input_omitted {s['alice_meta'].get('request.input_omitted')}")
s = g["g07"]
check(s["call"]["status"] == 200 and s["meta"].get("guardrails.outcome") == "log", "g07 LOG: the call passes, the trace records log",
      f"{msg(s['call'])} · {s['meta'].get('guardrails.outcome')}")
check(sum(p["count"] for p in s["flagged"]["points"]) > 0, "g07 the flagged-requests series counts the matches",
      f"{s['flagged']['points']}")
s = g["g08"]
check(s["bob"]["status"] == 400 and s["alice"]["status"] == 200, "g08 a Korean keyword list blocks bob (USER) and not alice",
      f"bob {msg(s['bob'])} · alice {s['alice']['status']}")
s = g["g09"]
check(s["json"]["status"] == 400 and "Response blocked" in (s["json"].get("error") or ""),
      "g09 OUTPUT: a JSON answer with an email is refused", msg(s["json"]))
check(s["stream"]["status"] == 400 and s["stream_clean"]["status"] == 200, "g09 OUTPUT: a stream with an email is refused, one without passes",
      f"stream {s['stream']['status']} · clean {s['stream_clean']['status']} “{s['stream_clean'].get('text')}”")
lg, fr = s["stream_long_guarded"], s["stream_long_free"]
info("g09 a stream under an OUTPUT guardrail arrives only when it is complete",
     f"guarded: headers {lg.get('headers_ms')} of {lg['ms']} ms · unguarded: headers {fr.get('headers_ms')} of {fr['ms']} ms")
s = g["g10"]
check(not s["create"]["ok"] and "decision models" in s["create"].get("message", ""),
      "g10 a decision-model guardrail is refused on an Anthropic connection", s["create"].get("message", "")[:100])
s = g["g11"]
check(s["call"]["status"] == 200, "g11 deleting a guardrail lifts it", f"after {s['seconds']} s")

# ── groups ───────────────────────────────────────────────────────────────────────────────────────
s = gr["gr02"]
check(not s["alice groups.create"]["ok"] and not s["alice groups.list"]["ok"], "gr02 AI Gateway members may not manage groups",
      f"{s['alice groups.create'].get('code')} · {s['alice groups.list'].get('code')}")
s = gr["gr04"]
check(s["alice"]["status"] == 429 and "group" in (s["alice"].get("error") or "") and s["bob"]["status"] == 200 and s["carol"]["status"] == 200,
      "gr04 a group total stops its member and nobody else", f"alice call {s['calls']} {msg(s['alice'])} · bob {s['bob']['status']} · carol {s['carol']['status']}")
check(not s["alice_try_remove"]["ok"], "gr04 a member may not remove her group's budget", s["alice_try_remove"].get("code", ""))
check(s["alice_own_budget"]["status"] == 429, "gr04 a user's own budget does not lift a group total (layers add up)",
      msg(s["alice_own_budget"]))
s = gr["gr05"]
check(s["bob"]["status"] == 429 and s["carol_first"]["status"] == 200 and s["carol"]["status"] == 429,
      "gr05 a member default counts each member on their own", f"bob call {s['bob_calls']} · carol first {s['carol_first']['status']} · carol later {s['carol']['status']}")
check(s["bob_own_budget"]["status"] == 200, "gr05 a user's own budget replaces the member default", f"after {s['bob_own_s']} s")
info("gr05 the refusal names a user budget, not the group default", (s["bob"].get("error") or "")[:120])
s = gr["gr06"]
check(s["joined"]["status"] == 429 and s["left"]["status"] == 200, "gr06 joining a spent group stops a user, leaving lifts it",
      f"joined → 429 after {s['joined_s']} s · left → 200 after {s['left_s']} s")
s = gr["gr06b"]
check(all(c["status"] == 200 for c in s["both"]) and s["ops_only"]["status"] == 429,
      "gr06b with two member defaults the more permissive applies", f"both {[c['status'] for c in s['both']]} · ops only {s['ops_only']['status']}")
s = gr["gr07"]
check(s["calls"]["bob"]["status"] == 400 and s["calls"]["carol"]["status"] == 400 and s["calls"]["alice"]["status"] != 400,
      "gr07 a group guardrail applies to its members only", f"{ {n: c['status'] for n, c in s['calls'].items()} }")
s = gr["gr08"]
info("gr08 a group counter lost within 30 days starts again at zero", f"{msg(s['fresh_call'])} · counter after {s['fresh_after']}")
check(s["backdated_call"]["status"] == 429, "gr08 a total counter of a limit counting > 30 days is restored from Langfuse (4.94.0)",
      f"{msg(s['backdated_call'])} after {s['backdated_s']} s · counter {s['backdated_after']}")
s = gr["gr09"]
check(s["spend"]["ok"], "gr09 the group spend query answers the owner", str(s["spend"].get("result", ""))[:80])

# ── without the licence ─────────────────────────────────────────────────────────────────────────
s = nl["n01"]
refused = [k for k, v in s["probes"].items() if not v["ok"] and "admin-api" in v.get("message", "")]
check(len(refused) == len(s["probes"]), "n01 without the licence every group API is refused (admin-api)", f"{refused}")
info("n01 without the licence the gateway still applies what groups set up",
     f"alice (spent platform total) {msg(s['alice'])} · bob (data guardrail) {msg(s['bob'])}")

# ── screenshots ─────────────────────────────────────────────────────────────────────────────────
for folder, steps in (("guardrails", g), ("groups", gr), ("groups-nolicence", nl)):
    missing = [f for st in steps.values() for f in st["screens"] if not (RES / folder / "screens" / f).is_file()]
    shot_steps = [k for k, st in steps.items() if st["screens"]]
    check(not missing and shot_steps, f"{folder}: every screenshot named in the log exists",
          f"{sum(len(st['screens']) for st in steps.values())} shots in {len(shot_steps)} steps · missing {missing[:3]}")
ui_errors = gr_run.get("ui_errors", []) + nl_run.get("ui_errors", []) + json.loads((RES / "guardrails" / "22-guardrails.json").read_text()).get("ui_errors", [])
check(not ui_errors, "every UI step worked", f"{ui_errors[:2]}")
retaken = json.loads((RES / "guardrails" / "22-guardrails.json").read_text()).get("ui_errors_fixed_by_g12b", [])
if retaken:
    info("UI captures that failed in the run and were taken again (g12b)", f"{len(retaken)}: {retaken[0][:120]}")

for status, name, detail in results:
    print(f"{status:5} {name}  — {detail}")
fails = sum(1 for s, *_ in results if s == "FAIL")
print(f"── {sum(1 for s, *_ in results if s == 'PASS')} PASS · {fails} FAIL · {sum(1 for s, *_ in results if s == 'INFO')} INFO"
      f"{' (FAULT=1)' if FAULT else ''}")
sys.exit(1 if fails else 0)
