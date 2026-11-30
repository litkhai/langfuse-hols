"""Step log and screenshots for the re-run of steps 01–15 (#128): after a step, every account looks at the UI
on a freshly loaded page, and the step's own output goes into the log next to the screenshots.

  .venv-v4/bin/python labs/v4/ai-gateway/18-screens.py STEP "title" OUTPUT_FILE [--views JSON] [--note TEXT]

  STEP         short id, e.g. s06-ee-audit; it names the screenshots
  OUTPUT_FILE  what the step printed (its PASS/FAIL/INFO, ✓ and arrow lines go into the log; "-" for none)
  --views      {"admin": ["overview", "/project/<id>/traces"], …}; default: admin overview, keys and traces,
               alice and bob their keys and traces. A view starting with "/" is a path on the web host.
  --note       one more line under "Done"

Runs 16-screens.mjs (same browser settings: 1440 wide, light, UTC, JPEG 70) with LAB_SCREENS_DIR =
results/rerun/screens and appends to results/rerun/steps.md. LAB_WEB points it at another web host (Helm).
SCREENS=0 writes the log without screenshots.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
from pathlib import Path

import lablib as L

ap = argparse.ArgumentParser()
ap.add_argument("step")
ap.add_argument("title")
ap.add_argument("output")
ap.add_argument("--views")
ap.add_argument("--note", action="append", default=[])
a = ap.parse_args()

e = L.env()
st = L.state()
OUT = L.LAB_DIR / "results" / "rerun"
SHOTS = OUT / "screens"
SHOTS.mkdir(parents=True, exist_ok=True)
LOG = OUT / "steps.md"
if not LOG.exists():
    LOG.write_text("# Re-run of steps 01–15 on 4.88.0 — step log (#128)\n\nEach step: what ran, the lines it printed, "
                   "and what admin, alice and bob saw on a freshly loaded page afterwards. Screenshots in "
                   "[screens/](screens/), 1440 wide, light theme, UTC.\n")

pid = st.get("project_id", "")
views = json.loads(a.views) if a.views else {
    "admin": ["overview", "apikeys", f"/project/{pid}/traces"],
    "alice": ["apikeys", f"/project/{pid}/traces"],
    "bob": ["apikeys", f"/project/{pid}/traces"],
}

# What the step printed: result lines only, keys never appear in them (the scripts print key names, not secrets).
printed: list[str] = []
if a.output != "-" and Path(a.output).exists():
    pat = re.compile(r"^\s*(PASS|FAIL|INFO|✓|✗|·|→|──|[A-H] |s\d|l\d|exit|▶|✅|  [a-z]+: )")
    printed = [ln.rstrip() for ln in Path(a.output).read_text(errors="replace").splitlines() if pat.match(ln)][:80]

shots: list[dict] = []
errors: list[str] = []
if os.environ.get("SCREENS", "1") != "0":
    people = st.get("people", {})
    accounts = {"admin": {"email": e["LANGFUSE_INIT_USER_EMAIL"], "password": e["LANGFUSE_INIT_USER_PASSWORD"]}}
    accounts |= {w: people[w] for w in views if w != "admin" and w in people}
    start = len(list(SHOTS.glob("*.jpg")))
    p = subprocess.Popen(["node", str(L.LAB_DIR / "16-screens.mjs")], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
                         env={**os.environ, "LAB_ORG": st.get("org_id", ""), "LAB_ACCOUNTS": json.dumps(accounts),
                              "LAB_SCREENS_DIR": str(SHOTS), "LAB_SHOT_START": str(start)})
    ready = p.stdout.readline().strip()
    print("· UI:", ready)
    if ready:
        p.stdin.write(json.dumps({"cmd": "shot", "step": a.step, "views": {w: v for w, v in views.items() if w in accounts}}) + "\n")
        p.stdin.flush()
        reply = json.loads(p.stdout.readline())
        if reply.get("ok"):
            shots = reply["shots"]
        else:
            errors.append(f"{reply.get('error')} (screenshot {reply.get('file')})")
    else:
        errors.append("16-screens.mjs did not start (sign-in failed?)")
    p.stdin.close()
    p.wait(timeout=60)

lines = [f"\n## {a.step} — {a.title}\n", f"Logged {L.now():%Y-%m-%d %H:%M} UTC.\n"]
lines += [f"- {n}" for n in a.note]
if printed:
    lines += ["\nPrinted:\n", "```"] + printed + ["```"]
if shots:
    lines.append("\nUI (freshly loaded):\n")
    for s in shots:
        lines.append(f"- **{s['who']}** · {s['view']} · `{s.get('url', '')}` → [{s['file']}](screens/{s['file']})")
        for r in s.get("rows", [])[:12]:
            lines.append(f"  - `{r[:200]}`")
for err in errors:
    lines.append(f"- UI error: {err}")
with LOG.open("a") as f:
    f.write("\n".join(lines) + "\n")
print(f"→ {len(shots)} screenshots, {len(printed)} printed lines → {LOG.relative_to(L.REPO)}{' · UI errors: ' + str(len(errors)) if errors else ''}")
