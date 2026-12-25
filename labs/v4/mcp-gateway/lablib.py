"""Shared helpers for this lab's Python steps (stdlib + httpx).

- Session: a NextAuth login with a cookie jar, and tRPC calls the way the Langfuse UI makes them.
  The gateway's control plane has no public API; its procedures are in
  web/src/features/ai-gateway/server/router.ts.
- Mcp: an MCP client for one gateway key (2026-07-28 by default, 2025-11-25 with a session)
- received(): what an upstream saw. observation(): one tool call as ClickHouse stored it.
- Run: results/<step>.json, the rows of results/steps.md, and the browser (screens.mjs)
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

import httpx

LAB_DIR = Path(__file__).resolve().parent
REPO = LAB_DIR.parents[2]
RUN_DIR = LAB_DIR / ".run"
RESULTS = LAB_DIR / "results"
STATE = RUN_DIR / "state.json"
WEB, GATEWAY = "http://localhost:15000", "http://localhost:15080"
CLICKHOUSE = "http://localhost:15123"
UPSTREAM = {"catalog": "http://localhost:15201", "helpdesk": "http://localhost:15202"}
PROJECT = "lf-mcp-gateway-lab"
ORG, PROJECT_ID, OWNER = "mcp-lab-org", "mcp-lab-project", "owner@example.com"
BUNDLE = "agent-tools"
MODERN, LEGACY = "2026-07-28", "2025-11-25"
GW_KEY = re.compile(r"(sk-lf-gw-|lf-gw-|lf_gw_|sk-lf-|ghp_)[A-Za-z0-9_-]{8,}")


def env() -> dict[str, str]:
    path = Path(os.environ.get("LF_ENV_FILE", REPO / "_base" / ".env"))
    out: dict[str, str] = {}
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        val = val.split(" #", 1)[0].strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in "\"'":
            val = val[1:-1]
        out[key.strip()] = val
    return out


def state() -> dict:
    return json.loads(STATE.read_text()) if STATE.exists() else {}


def update_state(**kv) -> dict:
    data = {**state(), **kv}
    STATE.touch(mode=0o600)
    STATE.write_text(json.dumps(data, indent=2, sort_keys=True))
    return data


def now() -> datetime:
    return datetime.now(timezone.utc)


def scrub(text: str) -> str:
    return GW_KEY.sub(r"\1…", text)


# Langfuse web -----------------------------------------------------------------------------------
class TrpcError(Exception):
    def __init__(self, status: int, body: dict):
        err = (body or {}).get("error", {}).get("json", {})
        self.status, self.code, self.message = status, err.get("data", {}).get("code"), err.get("message", "")
        super().__init__(f"HTTP {status} {self.code}: {self.message[:400]}")


def _superjson(value: dict) -> dict:
    out, meta = {}, {}
    for key, val in value.items():
        if isinstance(val, datetime):
            out[key], meta[key] = val.astimezone(timezone.utc).isoformat().replace("+00:00", "Z"), ["Date"]
        else:
            out[key] = val
    return {"json": out, **({"meta": {"values": meta}} if meta else {})}


class Session:
    def __init__(self, email: str, password: str):
        self.http = httpx.Client(base_url=WEB, timeout=90)
        csrf = self.http.get("/api/auth/csrf").json()["csrfToken"]
        self.http.post("/api/auth/callback/credentials", data={"csrfToken": csrf, "email": email, "password": password,
                                                               "callbackUrl": f"{WEB}/", "json": "true"})
        self.user = self.http.get("/api/auth/session").json().get("user")
        if not self.user:
            raise SystemExit(f"✗ login failed for {email}")

    def query(self, proc: str, **value):
        return self._result(self.http.get(f"/api/trpc/{proc}", params={"input": json.dumps(_superjson({"orgId": ORG, **value}))}))

    def mutate(self, proc: str, **value):
        return self._result(self.http.post(f"/api/trpc/{proc}", json=_superjson({"orgId": ORG, **value})))

    def attempt(self, proc: str, **value) -> str:
        """"allowed", or the refusal as Langfuse words it."""
        try:
            (self.query if proc.rsplit(".", 1)[-1].startswith(("list", "get")) else self.mutate)(proc, **value)
            return "allowed"
        except TrpcError as err:
            return f"{err.code}: {err.message}"

    @staticmethod
    def _result(r: httpx.Response):
        try:
            body = r.json()
        except ValueError:
            body = {}
        if r.status_code != 200 or "error" in body:
            raise TrpcError(r.status_code, body)
        return body["result"]["data"]["json"]


def owner() -> Session:
    return Session(OWNER, (RUN_DIR / "owner-password").read_text().strip())


def accounts() -> dict[str, dict]:
    return {"owner": {"email": OWNER, "password": (RUN_DIR / "owner-password").read_text().strip()}, **state().get("people", {})}


# MCP through the gateway ------------------------------------------------------------------------
class Mcp:
    """who = the name of a gateway key in .run/state.json."""

    def __init__(self, who: str, server: str = BUNDLE, era: str = MODERN):
        self.who, self.url, self.era = who, f"{GATEWAY}/mcp/{server}", era
        self.secret = state()["keys"][who]["secret"]
        self.session: str | None = None
        self.n = 0

    def headers(self, **extra: str) -> dict[str, str]:
        h = {"Authorization": f"Bearer {self.secret}", "Accept": "application/json, text/event-stream", "MCP-Protocol-Version": self.era}
        if self.session:
            h["Mcp-Session-Id"] = self.session
        return h | extra

    def rpc(self, method: str, params: dict | None = None, headers: dict | None = None, on_event=None) -> dict:
        """One request. Returns HTTP status, JSON-RPC result or error, trace ID, and the raw text the client got."""
        self.n += 1
        params = dict(params or {})
        if self.era == MODERN:
            params["_meta"] = {"io.modelcontextprotocol/protocolVersion": MODERN, "io.modelcontextprotocol/clientCapabilities": {},
                               **params.get("_meta", {})}
        elif method != "initialize" and not self.session:
            self.initialize()
        body = {"jsonrpc": "2.0", "id": self.n, "method": method, "params": params}
        t0 = time.monotonic()
        with httpx.stream("POST", self.url, json=body, headers=self.headers(**(headers or {})), timeout=60) as r:
            if "event-stream" in r.headers.get("content-type", ""):
                raw, message = "", {}
                for line in r.iter_lines():
                    if line.startswith("data:"):
                        raw += line + "\n"
                        event = json.loads(line[5:])
                        if event.get("id") == self.n:
                            message = event
                        elif on_event:
                            on_event(event)
            else:
                raw = r.read().decode("utf-8", "replace")
                try:
                    message = json.loads(raw)
                except ValueError:
                    message = {}
            out = {"http": r.status_code, "ms": round((time.monotonic() - t0) * 1000), "raw": raw, "result": message.get("result"),
                   "error": message.get("error"), "trace_id": r.headers.get("langfuse-trace-id"),
                   "observation_id": r.headers.get("langfuse-observation-id"), "session": r.headers.get("mcp-session-id")}
        return out

    def initialize(self) -> dict:
        r = self.rpc("initialize", {"protocolVersion": LEGACY, "capabilities": {"elicitation": {}}, "clientInfo": {"name": "lab", "version": "1"}})
        self.session = r["session"]
        httpx.post(self.url, json={"jsonrpc": "2.0", "method": "notifications/initialized"}, headers=self.headers(), timeout=30)
        return r

    def answer(self, request_id, content: dict) -> int:
        """The user's answer to a question from the server (2025-11-25)."""
        return httpx.post(self.url, json={"jsonrpc": "2.0", "id": request_id, "result": {"action": "accept", "content": content}},
                          headers=self.headers(), timeout=30).status_code

    def tools(self) -> list[str] | str:
        r = self.rpc("tools/list")
        return sorted(t["name"] for t in r["result"]["tools"]) if r["result"] else said(r)

    def call(self, tool: str, args: dict | None = None, headers: dict | None = None, on_event=None, **params) -> dict:
        return self.rpc("tools/call", {"name": tool, "arguments": args or {}, **params}, headers=headers, on_event=on_event)


def said(r: dict) -> str:
    """What the client got, in one line."""
    if r["error"] is not None:
        err = r["error"]
        code = (err.get("data") or {}).get("code") if isinstance(err.get("data"), dict) else None
        return scrub(f"HTTP {r['http']} · error {err.get('code')}{f' ({code})' if code else ''}: {err.get('message')}")
    if r["result"] is not None:
        parts = [c.get("text", f"[{c.get('type')}]") for c in r["result"].get("content", [])]
        extra = f" · structuredContent {json.dumps(r['result']['structuredContent'], ensure_ascii=False)}" if "structuredContent" in r["result"] else ""
        return scrub(f"HTTP {r['http']} · " + " / ".join(parts) + extra)
    return scrub(f"HTTP {r['http']} · {r['raw'][:300]}")


def received(server: str) -> list[dict]:
    return httpx.get(f"{UPSTREAM[server]}/received", timeout=10).json()


def forget() -> None:
    for url in UPSTREAM.values():
        httpx.delete(f"{url}/received", timeout=10)


def until(fn, ok, limit: float = 90, step: float = 1) -> tuple[float, object]:
    t0 = time.monotonic()
    while True:
        res = fn()
        if ok(res) or time.monotonic() - t0 > limit:
            return round(time.monotonic() - t0, 1), res
        time.sleep(step)


# Stores -----------------------------------------------------------------------------------------
def ch(sql: str) -> list[dict]:
    e = env()
    r = httpx.post(CLICKHOUSE, params={"default_format": "JSONEachRow"}, content=sql, timeout=120,
                   auth=(e.get("CLICKHOUSE_USER", "clickhouse"), e.get("CLICKHOUSE_PASSWORD", "clickhouse")))
    if r.status_code != 200:
        raise RuntimeError(r.text[:400])
    return [json.loads(line) for line in r.text.splitlines() if line.strip()]


def docker(service: str, *cmd: str) -> str:
    return subprocess.run(["docker", "exec", f"{PROJECT}-{service}-1", *cmd], capture_output=True, text=True, check=True, errors="replace").stdout


def psql(sql: str) -> str:
    e = env()
    return docker("postgres", "psql", "-U", e.get("POSTGRES_USER", "postgres"), "-d", e.get("POSTGRES_DB", "postgres"), "-At", "-c", sql).strip()


def observation(r: dict, wait: float = 45) -> dict:
    """The observation of one call as events_full stores it; {} if none arrived in `wait` seconds."""
    if not r.get("observation_id"):
        return {}
    deadline = time.monotonic() + wait
    while time.monotonic() < deadline:
        rows = ch(f"""SELECT trace_id, name, type, level, status_message, input, output, user_id, metadata_names, metadata_values
                      FROM events_full FINAL WHERE span_id = '{r['observation_id']}' LIMIT 1""")
        if rows:
            row = rows[0]
            row["meta"] = {k.removeprefix("langfuse.gateway."): v for k, v in zip(row.pop("metadata_names"), row.pop("metadata_values"))}
            return row
        time.sleep(1)
    return {}


# Results ----------------------------------------------------------------------------------------
class Run:
    def __init__(self, step: str, title: str, screens: bool = True):
        self.step, self.title = step, title
        self.checks: list[dict] = []
        self.data: dict = {}
        self.rows: list[str] = []
        self.shot_no = 0
        self.ui = None
        for d in (RESULTS / "raw", RESULTS / "screens"):
            d.mkdir(parents=True, exist_ok=True)
        if screens and os.environ.get("SCREENS", "1") != "0":
            self.ui = subprocess.Popen(["node", str(LAB_DIR / "screens.mjs")], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
                                       env={**os.environ, "LAB_ACCOUNTS": json.dumps(accounts()), "LAB_WEB": WEB, "LAB_ORG": ORG})
            if not (ready := self.ui.stdout.readline().strip()):
                raise SystemExit("✗ screens.mjs did not start; set PLAYWRIGHT to playwright's index.mjs, or SCREENS=0")
            print("· browser:", ready)
        print(f"── {step} {title}")

    def note(self, who: str, action: str, message: str, image: str = "") -> None:
        """One row of the step table: time, account, action, exact message, image."""
        cell = lambda s: scrub(s).replace("|", "\\|").replace("\n", " ")
        link = " ".join(f"[{i}](screens/{i})" for i in image.split()) if image else ""
        self.rows.append(f"| {now():%H:%M:%S} | {who} | {cell(action)} | {cell(message)} | {link} |")
        print(f"  {who:7} {scrub(action)} → {scrub(message)[:260]}")

    def check(self, name: str, ok: bool, detail: str = "") -> None:
        self.checks.append({"check": name, "ok": bool(ok), "detail": scrub(detail)})
        print(f"  {'PASS' if ok else 'FAIL'} {name}" + (f" — {scrub(detail)[:240]}" if detail and not ok else ""))

    def browse(self, who: str, name: str, action: str, path: str | None = None, do: list | None = None, reload: bool = True,
               message: str = "", full: bool = False) -> str:
        """Open `path` as `who`, run the UI actions in `do`, take a screenshot, reload, take another. Returns the page text."""
        if not self.ui:
            return ""
        self.shot_no += 1
        base = f"{self.step}-{self.shot_no:02d}-{who}-{name}"
        cmd = {"as": who, "path": path, "do": do or [], "file": base, "reload": reload, "dir": str(RESULTS / "screens"), "full": full}
        self.ui.stdin.write(json.dumps(cmd) + "\n")
        self.ui.stdin.flush()
        reply = json.loads(self.ui.stdout.readline())
        for s in reply["shots"]:
            pixelate(RESULTS / "screens" / s["file"], s["boxes"])
        self.note(who, action, message or reply.get("said") or reply["url"], " ".join(s["file"] for s in reply["shots"]))
        if not reply["ok"]:
            self.check(f"UI: {who} {action}", False, reply["error"])
        return reply["text"]

    def finish(self) -> None:
        if self.ui:
            self.ui.stdin.close()
            self.ui.wait(timeout=60)
        failed = [c for c in self.checks if not c["ok"]]
        doc = {"step": self.step, "title": self.title, "finished": f"{now():%Y-%m-%d %H:%M:%S} UTC", "checks": self.checks, **self.data}
        (RESULTS / "raw" / f"{self.step}.json").write_text(scrub(json.dumps(doc, indent=2, ensure_ascii=False, default=str)) + "\n")
        (RUN_DIR / "steps").mkdir(exist_ok=True)  # run-all.sh joins them into results/steps.md
        (RUN_DIR / "steps" / f"{self.step}.md").write_text(
            f"## {self.step} {self.title}\n\n{now():%Y-%m-%d}, {len(self.checks) - len(failed)} of {len(self.checks)} checks passed.\n\n"
            "| UTC | account | action | message, as shown | image |\n|---|---|---|---|---|\n" + "\n".join(self.rows) + "\n")
        print(f"── {self.step}: {len(self.checks) - len(failed)} PASS, {len(failed)} FAIL")
        raise SystemExit(1 if failed else 0)


def pixelate(path: Path, boxes: list[list[float]]) -> None:
    """Email addresses and keys, found in the page by screens.mjs, become blocks of 7 pixels."""
    from PIL import Image

    img = Image.open(path).convert("RGB")
    for x, y, w, h in boxes:
        box = (max(0, int(x) - 1), max(0, int(y)), min(img.width, int(x + w) + 2), min(img.height, int(y + h) + 1))
        if box[2] - box[0] < 2 or box[3] - box[1] < 2:
            continue
        part = img.crop(box)
        small = part.resize((max(1, part.width // 7), max(1, part.height // 7)), Image.Resampling.BILINEAR)
        img.paste(small.resize(part.size, Image.Resampling.NEAREST), box)
    img.save(path, "WEBP", quality=72, method=6)
