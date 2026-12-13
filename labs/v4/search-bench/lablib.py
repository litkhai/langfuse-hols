"""lablib.py — shared code of the search-bench lab (#138).

One agent loop, six search setups ("arms"), every run traced to Langfuse:

  A0 closed-book      no search
  A1 exa-highlights   Exa /search type=auto, 5 results, contents.highlights
  A2 exa-text         Exa /search type=auto, 5 results, contents.text (4,000 chars)
  B1 brave-snippet    Brave Web Search, 5 results, title + description
  B2 brave-fetch      Brave Web Search, 5 results, each URL fetched + extracted (4,000 chars)
  C1 claude-web       Anthropic server tool web_search_20250305 (max_uses 3)
  C2 claude-web-dyn   Anthropic server tool web_search_20260318 (dynamic filtering, max_uses 3; v2, #140)

A1, A2, B1 and B2 expose the same client tool to the model, `search(query)`; only the
engine behind it changes. C1 and C2 are the vendor's own server-side tool.

Run settings come from the environment so v1 (#138) and v2 (#140) use the same code:
  SB_MODEL            answering model (v1 claude-haiku-4-5, v2 claude-haiku-5-5: C2 needs Claude 4.6+)
  SB_DATASET          Langfuse dataset (v1 search-bench-v1, v2 search-bench-v2)
  SB_MAX_TOKENS       per LLM call (v1 1024, v2 4096: Haiku 5.5 thinks by default)
  SB_BLOCKED_DOMAINS  comma list kept out of every engine's results (v2: benchmark mirrors)

Trace shape (one trace per question x arm x repetition):
  agent "search-bench"
  ├─ generation llm-turn-N   model claude-haiku-4-5, usage from the API → Langfuse prices it
  ├─ tool       search       query, results, engine request id / latency / vendor cost
  │  └─ generation search-fee   model exa-search-auto | brave-web-search | anthropic-web-search,
  │                             usage {requests, pages} → priced by 02-models.py definitions
  └─ tool       fetch        (B2 only) url, status, extracted chars; level ERROR on failure

The fee carrier is a generation because the probe (04-probe.py, 2026-12-13, Langfuse 4.56.0)
found that a `tool` observation stores neither usage_details nor cost_details (both arrive
empty in events_core), while a generation with the same model and usage is priced
(requests 0.007 + pages 5 x 0.001 = 0.012 USD) — see README "Where search cost lives".

Dependencies: _base/v4/requirements.txt (langfuse, anthropic) + requirements.txt here.
Keys in _base/.env: ANTHROPIC_API_KEY, EXA_API_KEY, BRAVE_SEARCH_API_KEY. Values never printed.
"""
from __future__ import annotations

import base64
import json
import os
import re
import time
import unicodedata
import urllib.parse
import urllib.request
from dataclasses import dataclass, field

HERE = os.path.dirname(os.path.abspath(__file__))
BASE_ENV = os.path.normpath(os.path.join(HERE, "..", "..", "..", "_base", ".env"))

MODEL = os.environ.get("SB_MODEL", "claude-haiku-4-5")
DATASET = os.environ.get("SB_DATASET", "search-bench-v1")
BLOCKED_DOMAINS = [d.strip() for d in os.environ.get("SB_BLOCKED_DOMAINS", "").split(",") if d.strip()]
JUDGE_MODEL = os.environ.get("SB_JUDGE_MODEL", "claude-sonnet-4-6")
MAX_SEARCHES = 3          # per question, all arms
N_RESULTS = 5             # per search, all arms
TEXT_CHARS = 4000         # per result, A2 and B2
MAX_TOKENS = int(os.environ.get("SB_MAX_TOKENS", "1024"))
FETCH_TIMEOUT = 10.0      # seconds per URL (B2)
HTTP_TIMEOUT = 30.0       # search APIs
USER_AGENT = "Mozilla/5.0 (compatible; search-bench-lab/1.0)"

ARMS = {
    "A0": "closed-book",
    "A1": "exa-highlights",
    "A2": "exa-text",
    "B1": "brave-snippet",
    "B2": "brave-fetch",
    "C1": "claude-web",
    "C2": "claude-web-dynamic",
}
CLAUDE_WEB_TOOL = {"C1": "web_search_20250305", "C2": "web_search_20260318"}
# Arms of the measured run (2026-12-13): no Brave key, so B1/B2 stay in the code but are not
# run; C1 is the general-web-search baseline (README "Why no B arms").
DEFAULT_ARMS = ["A0", "A1", "A2", "C1"]
ENGINE_KEY = {"A1": "EXA_API_KEY", "A2": "EXA_API_KEY", "B1": "BRAVE_SEARCH_API_KEY",
              "B2": "BRAVE_SEARCH_API_KEY"}

# Fee models registered by 02-models.py. Prices: public pricing pages, read 2026-12-13
# (README "Sources"). usage key -> USD per unit.
FEE_MODELS = {
    # Exa /search auto: $7 / 1k requests (up to 10 results). The pricing page lists contents at
    # $1 / 1k pages, but /search with 5 results + highlights or text reported costDollars.total
    # 0.007 ({"search": {"neural": 0.007}}) in the probe (2026-12-13), so pages are counted, not priced.
    "exa-search-auto": {"requests": 0.007},
    # Brave Search plan: $5.00 per 1,000 requests
    "brave-web-search": {"requests": 0.005},
    # Anthropic web search: $10 per 1,000 searches (result tokens are billed as input tokens)
    "anthropic-web-search": {"requests": 0.010},
}

SYSTEM = (
    "You answer factual questions. Use the search tool to find evidence on the web; you may "
    f"search at most {MAX_SEARCHES} times. Be concise. Always end with exactly two lines:\n"
    "ANSWER: <short answer>\n"
    "SOURCES: <comma-separated URLs you used, or none>"
)
SYSTEM_CLOSED = (
    "You answer factual questions from your own knowledge; no tools are available. Be concise. "
    "Always end with exactly two lines:\nANSWER: <short answer>\nSOURCES: none"
)
SEARCH_TOOL = {
    "name": "search",
    "description": "Search the web. Returns up to 5 results with title, url and content.",
    "input_schema": {
        "type": "object",
        "properties": {"query": {"type": "string", "description": "search query"}},
        "required": ["query"],
    },
}


# ── environment and clients ─────────────────────────────────────────────────
def load_env(path: str = BASE_ENV) -> None:
    if not os.path.exists(path):
        return
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, val = line.partition("=")
            val = val.split(" #", 1)[0].strip().strip('"').strip("'")
            os.environ.setdefault(key.strip(), val)


def langfuse():
    load_env()
    from langfuse import Langfuse, get_client

    Langfuse(base_url=os.environ.get("LANGFUSE_HOST", "http://localhost:3000"),
             public_key=os.environ["LANGFUSE_PUBLIC_KEY"],
             secret_key=os.environ["LANGFUSE_SECRET_KEY"])
    lf = get_client()
    if not lf.auth_check():
        raise SystemExit("Langfuse auth failed: is the stack up (_base/bin/up.sh v4)?")
    return lf


def lf_api(method: str, path: str, body: dict | None = None) -> dict:
    """Langfuse public REST API (Basic auth) for endpoints the SDK does not wrap."""
    load_env()
    host = os.environ.get("LANGFUSE_HOST", "http://localhost:3000").rstrip("/")
    tok = base64.b64encode(
        f"{os.environ['LANGFUSE_PUBLIC_KEY']}:{os.environ['LANGFUSE_SECRET_KEY']}".encode()).decode()
    req = urllib.request.Request(host + path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": f"Basic {tok}",
                                          "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = resp.read()
    return json.loads(raw) if raw else {}


def ch(sql: str) -> list[dict]:
    """Query the stack's ClickHouse over HTTP (JSONEachRow)."""
    load_env()
    user = os.environ.get("CLICKHOUSE_USER") or "clickhouse"
    pw = os.environ.get("CLICKHOUSE_PASSWORD") or "clickhouse"
    url = "http://localhost:8123/?" + urllib.parse.urlencode({"default_format": "JSONEachRow"})
    req = urllib.request.Request(url, data=sql.encode(), method="POST", headers={
        "Authorization": "Basic " + base64.b64encode(f"{user}:{pw}".encode()).decode()})
    with urllib.request.urlopen(req, timeout=120) as resp:
        return [json.loads(l) for l in resp.read().decode().splitlines() if l.strip()]


_anthropic = None


def anthropic_client():
    global _anthropic
    if _anthropic is None:
        load_env()
        import anthropic
        _anthropic = anthropic.Anthropic(max_retries=4)
    return _anthropic


def have_keys(arm: str) -> bool:
    load_env()
    need = ["ANTHROPIC_API_KEY"] + ([ENGINE_KEY[arm]] if arm in ENGINE_KEY else [])
    return all(os.environ.get(k) for k in need)


# ── search engines ───────────────────────────────────────────────────────────
@dataclass
class SearchResult:
    results: list[dict]                       # [{title, url, content}]
    engine_ms: float                          # wall time of the engine call(s)
    meta: dict = field(default_factory=dict)  # request id, vendor cost, queue ms ...
    fee_model: str = ""
    fee_usage: dict = field(default_factory=dict)
    error: str | None = None
    fetches: list[dict] = field(default_factory=list)  # B2: per-URL fetch records


def _with_retry(send):
    """Retry HTTP 429 and 5xx up to 3 times (1.5 s, 3 s, 6 s); other errors raise at once."""
    import httpx
    for attempt in range(4):
        r = send()
        if r.status_code != 429 and r.status_code < 500 or attempt == 3:
            r.raise_for_status()
            return r
        time.sleep(1.5 * 2 ** attempt)


def _blocked(url: str) -> bool:
    host = urllib.parse.urlparse(url).netloc.lower().split(":")[0]
    return any(host == d or host.endswith("." + d) for d in BLOCKED_DOMAINS)


def _post_json(url: str, body: dict, headers: dict) -> tuple[dict, dict]:
    import httpx
    r = _with_retry(lambda: httpx.post(url, json=body, headers=headers, timeout=HTTP_TIMEOUT))
    return r.json(), dict(r.headers)


def exa_search(query: str, mode: str) -> SearchResult:
    """mode 'highlights' (A1) or 'text' (A2). API shape: docs.exa.ai/reference/search (2026-12-13)."""
    contents = ({"highlights": True} if mode == "highlights"
                else {"text": {"maxCharacters": TEXT_CHARS}})
    body = {"query": query, "type": "auto", "numResults": N_RESULTS, "contents": contents}
    if BLOCKED_DOMAINS:
        body["excludeDomains"] = BLOCKED_DOMAINS
    t0 = time.perf_counter()
    try:
        data, hdr = _post_json("https://api.exa.ai/search", body,
                               {"x-api-key": os.environ["EXA_API_KEY"]})
    except Exception as e:  # noqa: BLE001 — recorded as a failed search
        return SearchResult([], (time.perf_counter() - t0) * 1000, error=_err(e),
                            fee_model="exa-search-auto", fee_usage={"requests": 1})
    ms = (time.perf_counter() - t0) * 1000
    out = []
    for r in data.get("results", []):
        content = (" … ".join(r.get("highlights") or []) if mode == "highlights"
                   else (r.get("text") or ""))
        out.append({"title": r.get("title") or "", "url": r.get("url") or "", "content": content})
    pages = sum(1 for r in out if r["content"])
    return SearchResult(out, ms, meta={
        "request_id": data.get("requestId"), "vendor_cost_usd": (data.get("costDollars") or {}).get("total"),
        "vendor_cost": data.get("costDollars"), "search_time_ms": data.get("searchTime"),
        "queue_ms": hdr.get("x-exa-queue-ms"), "resolved_type": data.get("resolvedSearchType")},
        fee_model="exa-search-auto", fee_usage={"requests": 1, "pages": pages})


def brave_search(query: str) -> SearchResult:
    """Brave Web Search. Endpoint and header: brave.com/search/api (2026-12-13)."""
    import httpx
    t0 = time.perf_counter()
    try:
        # Brave has no exclude-domains parameter: with a block list, ask for 10 and keep the
        # first 5 allowed (still one billed request).
        count = N_RESULTS * 2 if BLOCKED_DOMAINS else N_RESULTS
        r = _with_retry(lambda: httpx.get(
            "https://api.search.brave.com/res/v1/web/search", params={"q": query, "count": count},
            headers={"X-Subscription-Token": os.environ["BRAVE_SEARCH_API_KEY"],
                     "Accept": "application/json"}, timeout=HTTP_TIMEOUT))
        data = r.json()
    except Exception as e:  # noqa: BLE001
        return SearchResult([], (time.perf_counter() - t0) * 1000, error=_err(e),
                            fee_model="brave-web-search", fee_usage={"requests": 1})
    ms = (time.perf_counter() - t0) * 1000
    out = [{"title": _strip_tags(w.get("title", "")), "url": w.get("url", ""),
            "content": _strip_tags(w.get("description", ""))}
           for w in ((data.get("web") or {}).get("results") or []) if not _blocked(w.get("url", ""))]
    out = out[:N_RESULTS]
    return SearchResult(out, ms, meta={"query_altered": (data.get("query") or {}).get("altered")},
                        fee_model="brave-web-search", fee_usage={"requests": 1})


def fetch_extract(url: str) -> dict:
    """B2: download one page and extract its main text with trafilatura, cut to TEXT_CHARS."""
    import httpx
    import trafilatura
    t0 = time.perf_counter()
    rec = {"url": url, "status": None, "bytes": 0, "chars": 0, "ms": 0.0, "error": None, "text": ""}
    try:
        r = httpx.get(url, headers={"User-Agent": USER_AGENT}, timeout=FETCH_TIMEOUT,
                      follow_redirects=True)
        rec["status"], rec["bytes"] = r.status_code, len(r.content)
        if r.status_code >= 400:
            rec["error"] = f"HTTP {r.status_code}"
        else:
            text = trafilatura.extract(r.text, include_comments=False, include_tables=True) or ""
            rec["text"] = text[:TEXT_CHARS]
            rec["chars"] = len(rec["text"])
            if not text:
                rec["error"] = "no text extracted"
    except Exception as e:  # noqa: BLE001
        rec["error"] = _err(e)
    rec["ms"] = (time.perf_counter() - t0) * 1000
    return rec


def run_search(arm: str, query: str) -> SearchResult:
    if arm == "A1":
        return exa_search(query, "highlights")
    if arm == "A2":
        return exa_search(query, "text")
    if arm == "B1":
        return brave_search(query)
    if arm == "B2":
        res = brave_search(query)
        if res.error:
            return res
        from concurrent.futures import ThreadPoolExecutor
        t0 = time.perf_counter()
        with ThreadPoolExecutor(max_workers=N_RESULTS) as ex:
            recs = list(ex.map(fetch_extract, [r["url"] for r in res.results]))
        for r, rec in zip(res.results, recs):
            # a failed fetch falls back to the search snippet, as a real pipeline would
            if rec["text"]:
                r["content"] = rec["text"]
        res.fetches = recs
        res.meta["fetch_wall_ms"] = (time.perf_counter() - t0) * 1000
        return res
    raise ValueError(arm)


# ── fee carrier ──────────────────────────────────────────────────────────────
def record_fee(parent, fee_model: str, usage: dict) -> None:
    """A small generation that Langfuse prices from the 02-models.py definition."""
    if not usage:
        return
    with parent.start_as_current_observation(name="search-fee", as_type="generation",
                                             model=fee_model, usage_details=usage) as g:
        g.update(output={"usage": usage})


# ── the agent loop ───────────────────────────────────────────────────────────
@dataclass
class RunResult:
    answer_text: str
    answer: str
    sources: list[str]
    searches: int
    llm_turns: int
    evidence: list[dict]      # what the model saw: [{url, content}] (for the grounded judge)
    errors: list[str]


def parse_answer(text: str) -> tuple[str, list[str]]:
    ans = ""
    m = re.findall(r"ANSWER:\s*(.+)", text)
    if m:
        ans = m[-1].strip()
    srcs: list[str] = []
    m = re.findall(r"SOURCES:\s*(.+)", text)
    if m:
        srcs = re.findall(r"https?://[^\s,;<>\)\]]+", m[-1])
    return ans, srcs


def _usage(u) -> dict:
    d = {"input": u.input_tokens, "output": u.output_tokens}
    if getattr(u, "cache_read_input_tokens", None):
        d["cache_read_input_tokens"] = u.cache_read_input_tokens
    if getattr(u, "cache_creation_input_tokens", None):
        d["cache_creation_input_tokens"] = u.cache_creation_input_tokens
    return d


def _llm(parent, turn: int, **kw):
    """One Messages API call as a Langfuse generation (input kept compact on purpose)."""
    client = anthropic_client()
    with parent.start_as_current_observation(
            name=f"llm-turn-{turn}", as_type="generation", model=kw["model"],
            input={"turn": turn, "messages": len(kw["messages"])},
            model_parameters={"max_tokens": kw["max_tokens"]}) as gen:
        try:
            # anthropic 1.12.1 Messages.create has no temperature parameter: API default sampling
            resp = client.messages.create(**kw)
        except Exception as e:  # noqa: BLE001
            gen.update(level="ERROR", status_message=_err(e))
            raise
        text = "".join(b.text for b in resp.content if b.type == "text")
        gen.update(output=text or [b.type for b in resp.content], usage_details=_usage(resp.usage),
                   metadata={"stop_reason": resp.stop_reason, "response_model": resp.model})
        return resp


def run_agent(arm: str, question: str, parent) -> RunResult:
    """Answer one question with one arm, emitting observations under `parent`."""
    if arm == "A0":
        resp = _llm(parent, 1, model=MODEL, max_tokens=MAX_TOKENS, system=SYSTEM_CLOSED,
                    messages=[{"role": "user", "content": question}])
        text = "".join(b.text for b in resp.content if b.type == "text")
        a, s = parse_answer(text)
        return RunResult(text, a, s, 0, 1, [], [])
    if arm in CLAUDE_WEB_TOOL:
        return _run_claude_web(question, parent, CLAUDE_WEB_TOOL[arm])
    return _run_client_tool(arm, question, parent)


def _run_client_tool(arm: str, question: str, parent) -> RunResult:
    messages: list = [{"role": "user", "content": question}]
    searches, turns, evidence, errors = 0, 0, [], []
    text = ""
    for turn in range(1, MAX_SEARCHES + 3):
        exhausted = searches >= MAX_SEARCHES
        kw = dict(model=MODEL, max_tokens=MAX_TOKENS, system=SYSTEM, tools=[SEARCH_TOOL],
                  messages=messages)
        if exhausted:
            kw["tool_choice"] = {"type": "none"}
        resp = _llm(parent, turn, **kw)
        turns += 1
        text = "".join(b.text for b in resp.content if b.type == "text")
        messages.append({"role": "assistant", "content": resp.content})
        uses = [b for b in resp.content if b.type == "tool_use"]
        if resp.stop_reason != "tool_use" or not uses:
            break
        results = []
        for b in uses:
            q = (b.input or {}).get("query", "")
            if searches >= MAX_SEARCHES:
                results.append({"type": "tool_result", "tool_use_id": b.id,
                                "content": "Search limit reached. Answer now with what you have."})
                continue
            searches += 1
            payload = _traced_search(arm, q, parent, evidence, errors)
            results.append({"type": "tool_result", "tool_use_id": b.id, "content": payload})
        messages.append({"role": "user", "content": results})
    a, s = parse_answer(text)
    return RunResult(text, a, s, searches, turns, evidence, errors)


def _traced_search(arm: str, query: str, parent, evidence: list, errors: list) -> str:
    with parent.start_as_current_observation(name="search", as_type="tool",
                                             input={"query": query, "engine": ARMS[arm]}) as tool:
        res = run_search(arm, query)
        for rec in res.fetches:
            with tool.start_as_current_observation(
                    name="fetch", as_type="tool", input={"url": rec["url"]},
                    level="ERROR" if rec["error"] else None,
                    status_message=rec["error"]) as f:
                f.update(output={"status": rec["status"], "bytes": rec["bytes"],
                                 "chars": rec["chars"]},
                         metadata={"fetch_ms": round(rec["ms"], 1)})
        meta = {**res.meta, "engine_ms": round(res.engine_ms, 1), "result_count": len(res.results),
                "content_chars": sum(len(r["content"]) for r in res.results)}
        if res.fetches:
            meta["fetch_failures"] = sum(1 for r in res.fetches if r["error"])
        tool.update(output=res.results, metadata=meta,
                    level="ERROR" if res.error else None, status_message=res.error)
        record_fee(tool, res.fee_model, res.fee_usage)
    if res.error:
        errors.append(f"search: {res.error}")
        return json.dumps({"error": "search failed", "detail": res.error})
    evidence.extend({"url": r["url"], "content": r["content"]} for r in res.results)
    return json.dumps(res.results, ensure_ascii=False)


def _run_claude_web(question: str, parent, version: str = "web_search_20250305") -> RunResult:
    """C1/C2: the server-side web_search tool. Searches happen inside the API call, so their
    latency is part of the LLM turn; they are recorded as tool observations afterwards.
    C2 (web_search_20260318) may call search from code execution (dynamic filtering): each
    search records its caller, and the root metadata counts direct and code-execution calls."""
    tool_def = {"type": version, "name": "web_search", "max_uses": MAX_SEARCHES}
    if BLOCKED_DOMAINS:
        tool_def["blocked_domains"] = BLOCKED_DOMAINS
    engine = "claude-web" if version == "web_search_20250305" else "claude-web-dynamic"
    messages: list = [{"role": "user", "content": question}]
    searches, turns, evidence, errors, text_parts = 0, 0, [], [], []
    callers = {"direct": 0, "code_execution": 0}
    code_runs = 0
    for turn in range(1, 6):
        resp = _llm(parent, turn, model=MODEL, max_tokens=MAX_TOKENS, system=SYSTEM,
                    tools=[tool_def], messages=messages)
        turns += 1
        n = 0
        if resp.usage.server_tool_use:
            n = resp.usage.server_tool_use.web_search_requests or 0
        searches += n
        results = {b.tool_use_id: b for b in resp.content if b.type == "web_search_tool_result"}
        for b in resp.content:
            if b.type == "code_execution_tool_result" or b.type == "bash_code_execution_tool_result":
                code_runs += 1
            if b.type != "server_tool_use" or b.name != "web_search":
                continue
            caller = getattr(getattr(b, "caller", None), "type", None) or "direct"
            callers["direct" if caller == "direct" else "code_execution"] += 1
            q = (b.input or {}).get("query", "")
            r = results.get(b.id)
            rows, err = [], None
            if r is not None and isinstance(r.content, list):
                rows = [{"title": x.title, "url": x.url, "page_age": getattr(x, "page_age", None)}
                        for x in r.content]
            elif r is not None:
                err = getattr(r.content, "error_code", "error")
            with parent.start_as_current_observation(
                    name="search", as_type="tool", input={"query": q, "engine": engine},
                    level="ERROR" if err else None, status_message=err) as tool:
                tool.update(output=rows, metadata={"result_count": len(rows), "server_side": True,
                                                   "caller": caller, "tool_version": version})
                if err:
                    errors.append(f"search: {err}")
        if n:  # billed searches of this turn (usage.server_tool_use.web_search_requests)
            record_fee(parent, "anthropic-web-search", {"requests": n})
        for b in resp.content:
            if b.type == "text":
                text_parts.append(b.text)
                for c in (getattr(b, "citations", None) or []):
                    evidence.append({"url": getattr(c, "url", ""),
                                     "content": getattr(c, "cited_text", "")})
        messages.append({"role": "assistant", "content": resp.content})
        if resp.stop_reason != "pause_turn":
            break
    parent.update(metadata={"search_callers": callers, "code_execution_runs": code_runs,
                            "tool_version": version})
    text = "".join(text_parts)
    a, s = parse_answer(text)
    return RunResult(text, a, s, searches, turns, evidence, errors)


# ── scoring helpers ──────────────────────────────────────────────────────────
def norm(s: str) -> str:
    s = unicodedata.normalize("NFKC", s or "").lower()
    s = re.sub(r"[\s\-_.,:;'\"“”‘’()\[\]{}!?/\\]+", "", s)
    return s


def numbers(s: str) -> list[float]:
    return [float(x.replace(",", "")) for x in re.findall(r"-?\d[\d,]*\.?\d*", s or "")
            if x.replace(",", "").replace(".", "").replace("-", "")]


def code_correct(answer: str, expected: dict) -> int:
    """1 if the ANSWER line matches the expected answer or an alias (numeric: within tolerance)."""
    if not answer:
        return 0
    tol = expected.get("numeric_tolerance")
    if tol is not None:
        target = numbers(str(expected["answer"]))
        if target:
            return int(any(abs(n - target[0]) <= float(tol) for n in numbers(answer)))
    a = norm(answer)
    cands = [expected["answer"]] + list(expected.get("aliases") or [])
    return int(any(norm(c) and norm(c) in a for c in cands))


def _strip_tags(s: str) -> str:
    return re.sub(r"<[^>]+>", "", s or "")


def _err(e: Exception) -> str:
    msg = str(e)
    # never echo request headers or URLs with keys; httpx errors carry the URL only
    return f"{type(e).__name__}: {msg[:200]}"
