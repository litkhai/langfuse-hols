"""Shared by 22-guardrails.py and 23-groups.py (#134): the UI driver (16-screens.mjs), the step log,
gateway calls that keep the Langfuse trace ID, the generation as ClickHouse stored it, and the
gateway's Redis.

Every step is logged to results/<folder>/steps.md with the UTC time, the account, what was done,
the exact gateway or UI message, and the screenshots taken after it on freshly loaded pages.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import time

import httpx

import lablib as L
from lablib import Session, TrpcError

e = L.env()
st = L.state()
ORG, PROJECT_ID = st["org_id"], st["project_id"]
REDIS = f"{L.PROJECT}-gateway-redis-1"
REDIS_AUTH = e.get("GW_REDIS_AUTH", "gateway-redis-lab")
# 22's fake tokens show up in the traces table; the step log keeps only their prefix
FAKE_TOKEN = re.compile(r"\b(ghp_)[A-Za-z0-9]{20,}")


def scrub(text: str) -> str:
    return FAKE_TOKEN.sub(r"\1<fake token, cut from the log>", text)


class Run:
    """One step script's results folder, step log, JSON results and UI driver."""

    def __init__(self, folder: str, title: str, accounts: dict[str, dict], shot_start: int = 0):
        self.dir = L.LAB_DIR / "results" / folder
        (self.dir / "screens").mkdir(parents=True, exist_ok=True)
        self.out: dict = {"steps": {}}
        self.log_file = self.dir / "steps.md"
        self.log_file.write_text(
            f"# {title} — step log\n\nRun {L.now():%Y-%m-%d %H:%M} UTC · Langfuse web, worker and ai-gateway "
            f"{os.environ.get('LANGFUSE_VERSION', '4.94.0')} · {L.MODEL} through the gateway · screenshots in "
            "[screens/](screens/), each taken on a freshly loaded page.\n")
        self.on = os.environ.get("SCREENS", "1") != "0"
        if self.on:
            env = {**os.environ, "LAB_ORG": ORG, "LAB_ACCOUNTS": json.dumps(accounts),
                   "LAB_SCREENS_DIR": str(self.dir / "screens"), "LAB_SHOT_START": str(shot_start)}
            self.p = subprocess.Popen(["node", str(L.LAB_DIR / "16-screens.mjs")], stdin=subprocess.PIPE,
                                      stdout=subprocess.PIPE, text=True, env=env)
            print("· UI:", self.p.stdout.readline().strip())

    def ui(self, **cmd) -> list[dict]:
        if not self.on:
            return []
        self.p.stdin.write(json.dumps(cmd) + "\n")
        self.p.stdin.flush()
        reply = json.loads(self.p.stdout.readline())
        if not reply.get("ok"):
            msg = f"UI {cmd.get('cmd')} {cmd.get('step')}: {reply.get('error')} (screenshot {reply.get('file')})"
            self.out.setdefault("ui_errors", []).append(msg)
            print(f"  ! {msg}")
            return []
        return reply.get("shots", [])

    def look(self, step: str, views: dict) -> list[dict]:
        if self.on:
            time.sleep(6)  # let ingestion and the flagged counts catch up before the pages load
        return self.ui(cmd="shot", step=step, views=views)

    def log(self, step: str, title: str, did: list[str], measured: list[str], shots: list[dict], data: dict) -> None:
        stamp = f"{L.now():%H:%M:%S} UTC"
        lines = [f"\n## {step} — {title}\n", f"Time: {stamp}\n", "Done:\n"] + [f"- {d}" for d in did]
        lines += ["\nMeasured:\n"] + [f"- {m}" for m in measured]
        if shots:
            lines.append("\nUI:\n")
            for s in shots:
                lines.append(f"- **{s['who']}** · {s['view']}{' · `' + s['url'] + '`' if s.get('url') else ''} → "
                             f"[{s['file']}](screens/{s['file']})")
                for r in s.get("rows", [])[:12]:
                    lines.append(f"  - `{scrub(r[:220])}`")
                if s.get("text"):
                    lines.append(f"  - shown: “{scrub(s['text'][:400])}”")
        with self.log_file.open("a") as f:
            f.write("\n".join(lines) + "\n")
        self.out["steps"][step] = {"title": title, "time": stamp, **data,
                                   "screens": [s["file"] for s in shots]}
        print(f"✓ {step} {title}")
        for m in measured:
            print(f"    {m}")

    def save(self, name: str) -> None:
        (self.dir / name).write_text(json.dumps(self.out, indent=2, ensure_ascii=False, default=str))


def call(key: str, text: str | list[dict], max_tokens: int = 40, stream: bool = False, **headers) -> dict:
    """One Anthropic Messages call through the gateway. text is the last user turn, or a whole
    message list. Returns status, the text the caller got, the error message, the trace ID."""
    messages = text if isinstance(text, list) else [{"role": "user", "content": text}]
    body = {"model": L.MODEL, "max_tokens": max_tokens, "messages": messages, "stream": stream}
    h = {"x-api-key": key, "anthropic-version": "2023-06-01", **headers}
    t0 = time.monotonic()
    res: dict = {}
    with httpx.Client(timeout=90) as c, c.stream("POST", f"{L.GATEWAY}/anthropic/v1/messages", headers=h, json=body) as r:
        res["headers_ms"] = round((time.monotonic() - t0) * 1000)  # status line and headers arrived
        raw = r.read().decode("utf-8", "replace")
        res["status"] = r.status_code
        res["trace_id"] = r.headers.get("langfuse-trace-id")
        res["observation_id"] = r.headers.get("langfuse-observation-id")
    res["ms"] = round((time.monotonic() - t0) * 1000)
    if stream and res["status"] == 200:
        parts, events, errors = [], [], []
        for line in raw.splitlines():
            if line.startswith("event:"):
                events.append(line[6:].strip())
            if line.startswith("data:"):
                try:
                    d = json.loads(line[5:])
                except ValueError:
                    continue
                if d.get("type") == "content_block_delta":
                    parts.append(d.get("delta", {}).get("text", ""))
                if d.get("type") == "error":
                    errors.append(d.get("error", {}).get("message", ""))
        res.update(text="".join(parts), events=sorted(set(events)), stream_errors=errors,
                   ended=("message_stop" in events))
    elif res["status"] == 200:
        d = json.loads(raw)
        res["text"] = "".join(b.get("text", "") for b in d.get("content", []))
    else:
        try:
            err = json.loads(raw).get("error", {})
            res["error"] = f"{err.get('type', '')} {err.get('message', '')}".strip()[:300]
        except ValueError:
            res["error"] = raw[:300]
    return res


def gen(trace_id: str | None, wait: float = 40) -> dict:
    """The gateway generation of a trace as events_full stores it (FINAL), metadata as a dict.
    Waits for ingestion; {} if it never came."""
    if not trace_id:
        return {}
    deadline = time.monotonic() + wait
    while time.monotonic() < deadline:
        rows = L.ch(f"""SELECT trace_id, span_id, level, status_message, input, output, user_id, total_cost,
                              metadata_names, metadata_values FROM events_full FINAL
                       WHERE trace_id = '{trace_id}' AND type = 'GENERATION' ORDER BY start_time LIMIT 1""")
        if rows:
            r = rows[0]
            r["meta"] = dict(zip(r.pop("metadata_names"), r.pop("metadata_values")))
            return r
        time.sleep(2)
    return {}


def guardrail_meta(g: dict) -> dict:
    return {k.removeprefix("langfuse.gateway."): v for k, v in g.get("meta", {}).items()
            if "guardrail" in k or "omitted" in k or ".error." in k or "status_code" in k}


def redis(*args: str) -> str:
    return subprocess.run(["docker", "exec", REDIS, "redis-cli", "-a", REDIS_AUTH, "--no-auth-warning", *args],
                          capture_output=True, text=True, check=True).stdout.strip()


def try_trpc(fn, *a, **kw) -> dict:
    try:
        return {"ok": True, "result": fn(*a, **kw)}
    except TrpcError as err:
        return {"ok": False, "status": err.status, "code": err.code, "message": err.message[:300]}


def owner() -> Session:
    return Session(e["LANGFUSE_INIT_USER_EMAIL"], e["LANGFUSE_INIT_USER_PASSWORD"])


def short(res: dict) -> str:
    """One line for the log: status, then the caller's text or the error message."""
    body = res.get("text") if res.get("status") == 200 else res.get("error")
    return f"HTTP {res.get('status')} in {res.get('ms')} ms — “{(body or '')[:160]}”"
