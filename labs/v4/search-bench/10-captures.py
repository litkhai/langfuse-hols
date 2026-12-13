#!/usr/bin/env python3
"""10-captures.py — Langfuse screenshots of the measured run, with a step log.

Picks a representative question (closed-book wrong, every search arm right, repetition 1), then
shoots the views a reader needs to follow the comparison in Langfuse itself:
home and cost dashboards, the fee model definitions, the dataset and its experiments, one
experiment, one trace per arm and the observations that carry latency, tokens and search fees,
the scores and a judge trace. Runs 10-captures.mjs (Chromium 1440 x 900, light, UTC) and writes
captures/<nn>-<name>.png plus captures/README.md (Korean and English captions, the page URL and
the numbers the page showed).

  python 10-captures.py --run-id bench
  python 10-captures.py --run-id v2 --variant v2     # v2 (#140): A1, B1, C1, C2 -> captures/v2/
  PLAYWRIGHT=/path/to/node_modules/playwright/index.mjs python 10-captures.py --run-id bench
"""
import argparse
import json
import os
import subprocess
import tempfile
from collections import defaultdict

from lablib import HERE, ch, load_env, lf_api

PID = os.environ.get("LANGFUSE_INIT_PROJECT_ID", "llm-observability")
CAP = os.path.join(HERE, "captures")


def pick_question_v2(run_id: str) -> str:
    """v2: a SimpleQA question every arm answered right in repetition 1, preferring one where
    C2 ran at least one search from code execution (dynamic filtering) in that repetition."""
    runs = [json.loads(l) for l in open(os.path.join(HERE, "results", "raw", f"{run_id}.jsonl"))]
    scores = {json.loads(l)["trace_id"]: json.loads(l).get("judge_correct")
              for l in open(os.path.join(HERE, "results", "raw", f"{run_id}.scores.jsonl"))}
    by = defaultdict(dict)
    tid = {}
    for r in runs:
        if r["rep"] == 1 and not r.get("fatal"):
            by[r["qid"]][r["arm"]] = scores.get(r["trace_id"])
            tid[(r["qid"], r["arm"])] = r["trace_id"]
    ok = [q for q in sorted(by) if q.startswith("S-") and all(by[q].get(x) == 1 for x in ("A1", "B1", "C1", "C2"))]
    dyn = {r["trace_id"] for r in ch(
        "SELECT DISTINCT trace_id FROM events_core WHERE name = 'search' AND has(tags, 'arm:C2') "
        f"AND has(tags, 'run:{run_id}') AND metadata_values[indexOf(metadata_names, 'caller')] LIKE 'code_execution%'")}
    for q in ok:
        if tid.get((q, "C2")) in dyn:
            return q
    return ok[0] if ok else sorted(by)[0]


def pick_question(run_id: str) -> str:
    runs = [json.loads(l) for l in open(os.path.join(HERE, "results", "raw", f"{run_id}.jsonl"))]
    scores = {}
    sp = os.path.join(HERE, "results", "raw", f"{run_id}.scores.jsonl")
    for l in open(sp):
        s = json.loads(l)
        scores[s["trace_id"]] = s.get("judge_correct")
    by = defaultdict(dict)
    for r in runs:
        if r["rep"] == 1 and not r.get("fatal"):
            by[r["qid"]][r["arm"]] = scores.get(r["trace_id"])
    for qid in sorted(by, key=lambda q: ("RKMF".index(q[0]), q)):
        a = by[qid]
        if a.get("A0") == 0 and all(a.get(x) == 1 for x in ("A1", "A2", "C1")):
            return qid
    return sorted(by)[0]


def trace_of(run_id: str, qid: str, arm: str) -> str:
    for l in open(os.path.join(HERE, "results", "raw", f"{run_id}.jsonl")):
        r = json.loads(l)
        if r["qid"] == qid and r["arm"] == arm and r["rep"] == 1:
            return r["trace_id"]
    raise SystemExit(f"no trace for {qid} {arm}")


def obs(trace_id: str, name: str) -> str:
    rows = ch(f"SELECT span_id FROM events_core FINAL WHERE trace_id = '{trace_id}' AND name = '{name}' "
              "ORDER BY start_time LIMIT 1")
    return rows[0]["span_id"] if rows else ""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", default="bench")
    ap.add_argument("--variant", choices=["v1", "v2"], default="v1")
    a = ap.parse_args()
    load_env()
    if a.variant == "v2":
        return main_v2(a.run_id)
    qid = pick_question(a.run_id)
    t = {arm: trace_of(a.run_id, qid, arm) for arm in ("A0", "A1", "A2", "C1")}
    ds = lf_api("GET", "/api/public/datasets/search-bench-v1")["id"]
    judge = ch("SELECT trace_id FROM events_core FINAL WHERE trace_name = 'search-bench-judge' "
               f"AND metadata_values[indexOf(metadata_names, 'graded_trace')] = '{t['A1']}' LIMIT 1")
    tr = lambda tid, o=None: f"/project/{PID}/traces/{tid}" + (f"?observation={o}" if o else "")  # noqa: E731
    run1 = f"sb-{a.run_id}-A1-r1"
    exp = {r["arm"]: r["id"] for r in ch(
        "SELECT splitByChar('-', experiment_name)[3] AS arm, any(experiment_id) AS id FROM events_core "
        f"WHERE has(tags, 'run:{a.run_id}') AND experiment_name LIKE 'sb-{a.run_id}-%-r1' GROUP BY arm")}
    cmp = lambda base, others: (f"/project/{PID}/experiments/results?baseline={base}"  # noqa: E731
                                + "".join(f"&c={o}" for o in others))

    S = [
        ("home", f"/project/{PID}", [], "프로젝트 홈 대시보드. Model costs에 LLM 모델과 함께 검색 요금 모델(exa-search-auto, anthropic-web-search)이 나옵니다.",
         "Project home: Model costs lists the search fee models next to the LLM models."),
        ("cost-dashboard", f"/project/{PID}/dashboards", ["Langfuse Cost Dashboard"], "기본 제공 Cost Dashboard. 모델별 비용 추이에 검색 요금이 같이 잡힙니다.",
         "Built-in Cost Dashboard: search fees show up per model alongside token cost."),
        ("latency-dashboard", f"/project/{PID}/dashboards", ["Langfuse Latency Dashboard"], "기본 제공 Latency Dashboard. generation별 지연 분포.",
         "Built-in Latency Dashboard."),
        ("model-definitions", f"/project/{PID}/settings/models", [], "02-models.py가 등록한 검색 요금 모델 정의(요청당 가격).",
         "Fee model definitions registered by 02-models.py (price per request)."),
        ("datasets", f"/project/{PID}/datasets", [], "데이터셋 search-bench-v1 (60문항).", "The dataset search-bench-v1 (60 items)."),
        ("dataset-items", f"/project/{PID}/datasets/{ds}/items", [], "데이터셋 item: 질문(input), 정답·별칭(expected_output), 출처(metadata).",
         "Dataset items: question, expected answer and aliases, sources."),
        ("dataset-experiments", f"/project/{PID}/datasets/{ds}", ["Experiments"], "데이터셋의 Experiments 탭: arm × 반복 12개 실행.",
         "The dataset's Experiments tab: 12 runs (arm x repetition)."),
        ("experiments", f"/project/{PID}/experiments", [], "Experiments 화면: 실행별 평균 지연, 총비용, 점수 평균.",
         "Experiments: average latency, total cost and score averages per run."),
        ("experiment-A1-vs-C1", cmp(exp["A1"], [exp["C1"]]), [], f"실험 비교: {run1}(baseline) 대 C1. 문항별 점수와 요약(평균, 개선·악화 수).",
         f"Experiment comparison: {run1} as baseline against C1, per item and summarised."),
        ("experiment-compare-all", cmp(exp["A1"], [exp["C1"], exp["A2"], exp["A0"]]), [], "실험 비교: A1 baseline 대 C1, A2, A0를 한 화면에.",
         "Experiment comparison: A1 baseline against C1, A2 and A0 on one screen."),
        ("trace-A0", tr(t["A0"]), [], f"{qid} — A0 검색 없음: LLM 1턴, 검색 없음.", f"{qid} — A0 closed-book: one LLM turn."),
        ("trace-A1", tr(t["A1"]), [], f"{qid} — A1 Exa highlights: LLM 턴, search tool, search-fee.", f"{qid} — A1 Exa highlights."),
        ("trace-A1-search", tr(t["A1"], obs(t["A1"], "search")), [], "A1의 search tool observation: 질의, 결과(highlights), engine_ms·vendor_cost_usd 메타데이터.",
         "A1 search tool: query, results, engine latency and Exa's reported cost."),
        ("trace-A1-fee", tr(t["A1"], obs(t["A1"], "search-fee")), [], "A1의 search-fee generation: usage requests=1 → Langfuse가 $0.007로 계산.",
         "A1 search-fee generation: requests = 1, priced by Langfuse at $0.007."),
        ("trace-A1-timeline", tr(t["A1"]), ["Timeline"], "A1 Timeline: LLM 턴 → Exa 검색 → LLM 턴. 클라이언트 tool이라 LLM을 한 번 더 부릅니다.",
         "A1 timeline: LLM turn, Exa search, LLM turn — a client tool costs one more LLM round trip."),
        ("trace-A2", tr(t["A2"]), [], f"{qid} — A2 Exa 본문(4,000자).", f"{qid} — A2 Exa text."),
        ("trace-A2-llm", tr(t["A2"], obs(t["A2"], "llm-turn-2")), [], "A2의 두 번째 LLM 턴: 본문이 들어가 입력 토큰이 커집니다.",
         "A2 second LLM turn: the page text raises input tokens."),
        ("trace-C1", tr(t["C1"]), [], f"{qid} — C1 Claude 웹 검색: 검색이 LLM 호출 안에서 일어납니다.", f"{qid} — C1 Claude web search (server-side)."),
        ("trace-C1-timeline", tr(t["C1"]), ["Timeline"], "C1 Timeline: 검색이 LLM 호출 한 번 안에서 끝납니다.",
         "C1 timeline: the searches finish inside one LLM call."),
        ("trace-C1-llm", tr(t["C1"], obs(t["C1"], "llm-turn-1")), [], "C1의 LLM 턴: 서버 쪽 검색 결과가 입력 토큰으로 과금됩니다.",
         "C1 LLM turn: server-side search results are billed as input tokens."),
        ("trace-C1-fee", tr(t["C1"], obs(t["C1"], "search-fee")), [], "C1의 search-fee: web_search_requests 수 × $0.01.",
         "C1 search-fee: web_search_requests x $0.01."),
        ("traces", f"/project/{PID}/traces?filter=isRootObservation%3Bboolean%3B%3B%3D%3Btrue%2C"
                   "environment%3BstringOptions%3B%3Bany+of%3Bsdk-experiment", [],
         "Tracing 목록(환경 sdk-experiment = 본 실행): arm·bucket·rep 태그, 비용, 지연.",
         "Trace list, environment sdk-experiment (the measured run): arm, bucket and rep tags, cost, latency."),
        ("scores", f"/project/{PID}/scores", [], "Scores: correct, judge_correct, citation_valid, grounded.", "Scores of the run."),
    ]
    if judge:
        S.append(("judge-trace", tr(judge[0]["trace_id"]), [], "채점 trace(search-bench-judge): 채점 비용은 arm 수치와 분리됩니다.",
                  "A judge trace, kept apart from the arm numbers."))

    wide = {"experiments": 2200, "dataset-experiments": 2200, "experiment-compare-all": 2400, "traces": 2000,
            "scores": 2000}
    shots = [{"name": f"{i:02d}-{n}", "path": p, "click": c, "full": True, "wait": 2500,
              "width": wide.get(n, 1440)} for i, (n, p, c, _, _) in enumerate(S, 1)]
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
        json.dump(shots, fh)
        spec = fh.name
    env = {**os.environ, "CAPTURE_DIR": CAP + "/"}
    out = subprocess.run(["node", os.path.join(HERE, "10-captures.mjs"), spec], env=env,
                         capture_output=True, text=True, check=False)
    recs = {}
    for line in out.stdout.splitlines():
        try:
            r = json.loads(line)
            recs[r["name"]] = r
        except json.JSONDecodeError:
            pass
    if out.returncode:
        print(out.stderr[-2000:])

    L = [f"# search-bench — Langfuse captures (run `{a.run_id}`)\n",
         "[English](#english) | [한국어](#한국어)\n",
         f"Chromium 1440 × 900 (wide tables 2,000–2,400), light theme, UTC, full page; Langfuse 4.56.0 on the `_base` v4 stack. "
         f"Representative question: **{qid}** (closed-book wrong, every search arm right in repetition 1), "
         "picked by `10-captures.py`.\n"]
    for lang in ("English", "한국어"):
        L.append(f"## {lang}\n")
        for i, (n, _, _, ko, en) in enumerate(S, 1):
            name = f"{i:02d}-{n}"
            r = recs.get(name, {})
            cap = en if lang == "English" else ko
            L.append(f"### {i:02d}. {cap}\n")
            if r.get("error"):
                L.append(f"Not captured: `{r['error'][:160]}`\n")
                continue
            L.append(f"![{cap.replace('[', '').replace(']', '')}]({name}.png)\n")
            L.append(f"`{r.get('url', '')}`\n")
    with open(os.path.join(CAP, "README.md"), "w") as fh:
        fh.write("\n".join(L))
    ok = sum(1 for r in recs.values() if not r.get("error"))
    print(f"{ok}/{len(S)} captured -> captures/  (question {qid})")
    for r in recs.values():
        if r.get("error"):
            print("  failed:", r["name"], r["error"][:160])


def main_v2(run_id: str) -> None:
    cap = os.path.join(CAP, "v2")
    os.makedirs(cap, exist_ok=True)
    qid = pick_question_v2(run_id)
    t = {arm: trace_of(run_id, qid, arm) for arm in ("A1", "B1", "C1", "C2")}
    ds = lf_api("GET", "/api/public/datasets/search-bench-v2")["id"]
    judge = ch("SELECT trace_id FROM events_core FINAL WHERE trace_name = 'search-bench-judge' "
               f"AND metadata_values[indexOf(metadata_names, 'graded_trace')] = '{t['B1']}' LIMIT 1")
    tr = lambda tid, o=None: f"/project/{PID}/traces/{tid}" + (f"?observation={o}" if o else "")  # noqa: E731
    exp = {r["arm"]: r["id"] for r in ch(
        "SELECT splitByChar('-', experiment_name)[3] AS arm, any(experiment_id) AS id FROM events_core "
        f"WHERE has(tags, 'run:{run_id}') AND experiment_name LIKE 'sb-{run_id}-%-r1' GROUP BY arm")}
    cmp = lambda base, others: (f"/project/{PID}/experiments/results?baseline={base}"  # noqa: E731
                                + "".join(f"&c={o}" for o in others))
    dyn_search = ch(f"SELECT span_id FROM events_core FINAL WHERE trace_id = '{t['C2']}' AND name = 'search' "
                    "AND metadata_values[indexOf(metadata_names, 'caller')] LIKE 'code_execution%' "
                    "ORDER BY start_time LIMIT 1")
    err_c2 = next((json.loads(l) for l in open(os.path.join(HERE, "results", "raw", f"{run_id}.jsonl"))
                   if '"arm": "C2"' in l and "invalid_tool_input" in l), None)
    item = f"sb2-{qid}"
    tagf = lambda tag: (f"/project/{PID}/traces?filter=isRootObservation%3Bboolean%3B%3B%3D%3Btrue%2C"  # noqa: E731
                        "environment%3BstringOptions%3B%3Bany+of%3Bsdk-experiment%2C"
                        f"traceTags%3BarrayOptions%3B%3Bany+of%3B{tag.replace(':', '%253A')}")
    S = [
        ("home", f"/project/{PID}", [], "프로젝트 홈. Model costs에 claude-haiku-5-5와 검색 요금 모델 세 개(exa, brave, anthropic)가 나옵니다.",
         "Project home: Model costs lists claude-haiku-5-5 and the three search fee models."),
        ("cost-dashboard", f"/project/{PID}/dashboards", ["Langfuse Cost Dashboard"], "Cost Dashboard: 모델별 비용. v2에서는 검색 요금이 토큰 비용보다 큽니다.",
         "Cost Dashboard: cost per model; in v2 search fees outweigh token cost."),
        ("latency-dashboard", f"/project/{PID}/dashboards", ["Langfuse Latency Dashboard"], "Latency Dashboard: generation별 지연 분포(LLM 턴과 search-fee).",
         "Latency Dashboard: latency per generation (LLM turns and search-fee)."),
        ("model-definitions", f"/project/{PID}/settings/models", [], "검색 요금 모델 정의: exa $0.007, brave $0.005, anthropic $0.01 (요청당).",
         "Fee model definitions: exa $0.007, brave $0.005, anthropic $0.01 per request."),
        ("datasets", f"/project/{PID}/datasets", [], "데이터셋 search-bench-v2: v1 60문항 + SimpleQA 300문항.", "Dataset search-bench-v2: the 60 v1 questions + 300 SimpleQA."),
        ("dataset-items", f"/project/{PID}/datasets/{ds}/items", [], "v2 데이터셋 item: SimpleQA 문항은 bucket S, metadata에 원본 행 번호와 주제.",
         "v2 dataset items: SimpleQA questions are bucket S, with source row and topic in metadata."),
        ("experiments", f"/project/{PID}/experiments", [], "Experiments: v2 실행 8개(arm 4 × 반복 2)의 평균 지연, 총비용, 점수.",
         "Experiments: the 8 v2 runs (4 arms x 2 repetitions) with latency, cost and scores."),
        ("experiment-compare", cmp(exp["A1"], [exp["B1"], exp["C1"], exp["C2"]]), [], "실험 비교: A1(Exa) baseline 대 B1(Brave), C1, C2.",
         "Experiment comparison: A1 (Exa) baseline against B1 (Brave), C1 and C2."),
        ("experiment-A1-vs-B1", cmp(exp["A1"], [exp["B1"]]), [], "엔진만 다른 비교: A1(Exa) 대 B1(Brave). 루프·프롬프트·결과 수가 같습니다.",
         "Engine only: A1 (Exa) against B1 (Brave), same loop, prompt and result count."),
        ("experiment-B1-vs-C1", cmp(exp["B1"], [exp["C1"]]), [], "통합 방식 비교: B1(클라이언트 도구) 대 C1(서버 도구).",
         "Integration pattern: B1 (client tool) against C1 (server tool)."),
        ("experiment-C1-vs-C2", cmp(exp["C1"], [exp["C2"]]), [], "도구 버전 비교: C1(web_search_20250305) 대 C2(web_search_20260318).",
         "Tool version: C1 (web_search_20250305) against C2 (web_search_20260318)."),
        ("dataset-item", f"/project/{PID}/datasets/{ds}/items/{item}", [], f"데이터셋 item {item}: 이 문항의 실행 기록(arm × 반복).",
         f"Dataset item {item}: the runs of this question (arm x repetition)."),
        ("trace-A1", tr(t["A1"]), [], f"{qid} — A1 Exa highlights: LLM 턴, search tool, search-fee, LLM 턴.",
         f"{qid} — A1 Exa highlights: LLM turn, search tool, search-fee, LLM turn."),
        ("trace-A1-search", tr(t["A1"], obs(t["A1"], "search")), [], "A1의 search tool: Exa highlights 결과, engine_ms, vendor_cost_usd.",
         "A1 search tool: Exa highlights, engine latency, vendor cost."),
        ("trace-A1-fee", tr(t["A1"], obs(t["A1"], "search-fee")), [], "A1의 search-fee generation: requests=1 → $0.007.",
         "A1 search-fee generation: requests = 1 -> $0.007."),
        ("trace-A1-llm2", tr(t["A1"], obs(t["A1"], "llm-turn-2")), [], "A1의 두 번째 LLM 턴: 검색 결과가 입력에 들어간 뒤 답을 씁니다.",
         "A1 second LLM turn: the answer is written after the results enter the input."),
        ("trace-A1-timeline", tr(t["A1"]), ["Timeline"], f"{qid} — A1 Exa: LLM 턴, Exa 검색, LLM 턴.", f"{qid} — A1 Exa: LLM turn, Exa search, LLM turn."),
        ("trace-B1", tr(t["B1"]), [], f"{qid} — B1 Brave: A1과 같은 클라이언트 도구 루프, 엔진만 Brave.",
         f"{qid} — B1 Brave: the same client-tool loop as A1, only the engine differs."),
        ("trace-B1-search", tr(t["B1"], obs(t["B1"], "search")), [], "B1의 search tool: Brave 결과 5개(제목과 설명), engine_ms.",
         "B1 search tool: five Brave results (title and description), engine latency."),
        ("trace-B1-fee", tr(t["B1"], obs(t["B1"], "search-fee")), [], "B1의 search-fee generation: requests=1 → $0.005.",
         "B1 search-fee generation: requests = 1 -> $0.005."),
        ("trace-B1-timeline", tr(t["B1"]), ["Timeline"], "B1 Timeline: A1과 같은 모양(LLM 턴 2번 사이에 검색).",
         "B1 timeline: the same shape as A1 (a search between two LLM turns)."),
        ("trace-C1", tr(t["C1"]), [], f"{qid} — C1: LLM 턴 하나에 검색이 들어 있고 search tool은 기록용입니다.",
         f"{qid} — C1: one LLM turn holds the search; the search tool span is a record."),
        ("trace-C1-search", tr(t["C1"], obs(t["C1"], "search")), [], "C1의 search tool: 서버가 돌려준 결과(제목·URL), tool_version.",
         "C1 search tool: results the server returned (title, URL), tool_version."),
        ("trace-C1-llm", tr(t["C1"], obs(t["C1"], "llm-turn-1")), [], "C1의 LLM 턴: 서버 검색 결과가 입력 토큰으로 잡힙니다.",
         "C1 LLM turn: server-side results are billed as input tokens."),
        ("trace-C1-fee", tr(t["C1"], obs(t["C1"], "search-fee")), [], "C1의 search-fee: web_search_requests × $0.01.",
         "C1 search-fee: web_search_requests x $0.01."),
        ("trace-C1-timeline", tr(t["C1"]), ["Timeline"], f"{qid} — C1 web_search_20250305: LLM 호출 한 번 안에서 검색.",
         f"{qid} — C1 web_search_20250305: the search runs inside one LLM call."),
        ("trace-C2", tr(t["C2"]), [], f"{qid} — C2 web_search_20260318: root 메타데이터의 search_callers(직접·코드 실행)와 code_execution_runs.",
         f"{qid} — C2 web_search_20260318: search_callers (direct, code execution) and code_execution_runs in the root metadata."),
        ("trace-C2-llm", tr(t["C2"], obs(t["C2"], "llm-turn-1")), [], "C2의 LLM 턴: 입력 토큰(동적 필터링이 있어도 결과가 입력으로 들어감).",
         "C2 LLM turn: input tokens (results still enter the input with dynamic filtering)."),
    ]
    if dyn_search:
        S.append(("trace-C2-search-code", tr(t["C2"], dyn_search[0]["span_id"]), [], "C2에서 코드 실행이 부른 검색: metadata caller = code_execution_20260120.",
                  "C2 search called from code execution: metadata caller = code_execution_20260120."))
    S += [
        ("trace-C2-fee", tr(t["C2"], obs(t["C2"], "search-fee")), [], "C2의 search-fee: 검색 횟수 × $0.01 (코드 실행은 추가 요금 없음).",
         "C2 search-fee: searches x $0.01 (no extra charge for code execution)."),
        ("trace-C2-timeline", tr(t["C2"]), ["Timeline"], "C2 Timeline.", "C2 timeline."),
    ]
    if err_c2:
        S.append(("trace-C2-error", tr(err_c2["trace_id"]), [], f"{err_c2['qid']} — C2에서 검색 하나가 invalid_tool_input으로 실패한 trace(답은 냈음).",
                  f"{err_c2['qid']} — a C2 trace where one search failed with invalid_tool_input (it still answered)."))
    S += [
        ("traces-arm-B1", tagf("arm:B1"), [], "Tracing 목록을 arm:B1 태그로 거른 화면.", "Trace list filtered to the arm:B1 tag."),
        ("traces-arm-C2", tagf("arm:C2"), [], "Tracing 목록을 arm:C2 태그로 거른 화면.", "Trace list filtered to the arm:C2 tag."),
        ("traces-bucket-S", tagf("bucket:S"), [], "Tracing 목록을 bucket:S(SimpleQA) 태그로 거른 화면.", "Trace list filtered to bucket:S (SimpleQA)."),
        ("traces", f"/project/{PID}/traces?filter=isRootObservation%3Bboolean%3B%3B%3D%3Btrue%2C"
                   "environment%3BstringOptions%3B%3Bany+of%3Bsdk-experiment", [],
         "Tracing 목록(sdk-experiment): arm·bucket·rep 태그, 비용, 지연.", "Trace list (sdk-experiment): arm, bucket, rep tags, cost, latency."),
        ("scores", f"/project/{PID}/scores", [], "Scores: correct, judge_correct, citation_valid, grounded.", "Scores."),
    ]
    if judge:
        S.append(("judge-trace", tr(judge[0]["trace_id"]), [], "채점 trace(search-bench-judge).", "A judge trace (search-bench-judge)."))
    wide = {"experiments": 2200, "experiment-compare": 2400, "traces": 2000, "scores": 2000,
            "traces-arm-B1": 2000, "traces-arm-C2": 2000, "traces-bucket-S": 2000}
    shots = [{"name": f"{i:02d}-{n}", "path": p, "click": c, "full": True, "wait": 2500,
              "width": wide.get(n, 1440)} for i, (n, p, c, _, _) in enumerate(S, 1)]
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
        json.dump(shots, fh)
        spec = fh.name
    out = subprocess.run(["node", os.path.join(HERE, "10-captures.mjs"), spec],
                         env={**os.environ, "CAPTURE_DIR": cap + "/"}, capture_output=True, text=True, check=False)
    recs = {}
    for line in out.stdout.splitlines():
        try:
            r = json.loads(line)
            recs[r["name"]] = r
        except json.JSONDecodeError:
            pass
    if out.returncode:
        print(out.stderr[-2000:])
    L = [f"# search-bench v2 — Langfuse captures (run `{run_id}`)\n", "[English](#english) | [한국어](#한국어)\n",
         "Chromium 1440 × 900 (wide tables 2,000–2,400), light theme, UTC, full page; Langfuse 4.56.0. "
         f"Representative question: **{qid}** (SimpleQA; every arm right in repetition 1"
         + (", C2 searched from code execution" if dyn_search else "") + "), picked by `10-captures.py --variant v2`.\n"]
    for lang in ("English", "한국어"):
        L.append(f"## {lang}\n")
        for i, (n, _, _, ko, en) in enumerate(S, 1):
            name = f"{i:02d}-{n}"
            r = recs.get(name, {})
            capt = en if lang == "English" else ko
            L.append(f"### {i:02d}. {capt}\n")
            if r.get("error"):
                L.append(f"Not captured: `{r['error'][:160]}`\n")
                continue
            L.append(f"![{capt.replace('[', '').replace(']', '')}]({name}.png)\n")
            L.append(f"`{r.get('url', '')}`\n")
    # vendor consoles: captured by hand after the run (account names hidden), kept in captures/v2/vendor/
    vendor = [
        ("exa-1-usage-volume", "Exa Usage (Volume): 캡처 시점 1,269건. Exa 안내대로 집계가 몇 시간 늦습니다.",
         "Exa Usage (volume): 1,269 requests at capture time; Exa notes usage can lag by a few hours."),
        ("exa-2-usage-spend", "Exa Usage (Spend): $8.88, 같은 지연.", "Exa Usage (spend): $8.88, with the same lag."),
        ("exa-3-request-history", "Exa Request History: 요청마다 $0.0070, auto, 결과 5건, 걸린 시간.",
         "Exa Request History: $0.0070 per request, auto, 5 results, duration."),
        ("exa-4-billing", "Exa Billing: 무료 등급, 남은 잔액.", "Exa Billing: free tier and remaining balance."),
        ("exa-5-auto-price", "Exa 가격표(Auto): 1,000회당 $7, 결과 10건 초과분 $1.", "Exa price card (Auto): $7 per 1,000 requests, +$1 beyond 10 results."),
        ("brave-1-home", "Brave 대시보드: 이번 달 808건, $4.04 (Langfuse 807건 + trace 없는 키 확인 1건).",
         "Brave dashboard: 808 requests, $4.04 this month (Langfuse's 807 plus one untraced key check)."),
        ("brave-2-usage-analytics", "Brave Usage analytics: 2026-12-13 하루에 몰린 요청.", "Brave usage analytics: all requests on 2026-12-13."),
        ("brave-3-usage-by-plan", "Brave Usage by plan: 월 $5 크레딧 중 $4.04 사용.", "Brave usage by plan: $4.04 of the $5 monthly credit."),
        ("brave-4-credits", "Brave Credits balance: 남은 크레딧 $0.96.", "Brave credits balance: $0.96 left."),
    ]
    vend = [v for v in vendor if os.path.exists(os.path.join(cap, "vendor", v[0] + ".png"))]
    if vend:
        L.append("## Vendor dashboards\n")
        L.append("Captured in the Exa and Brave consoles after the run (2026-12-13, about 14:00 UTC), Chrome 1398 x 732; "
                 "workspace and account names are covered. 실행 뒤 Exa·Brave 콘솔에서 캡처했고 계정 이름은 가렸습니다.\n")
        for n, ko, en in vend:
            L.append(f"### {n}\n\n{en}\n\n{ko}\n\n![{en}](vendor/{n}.png)\n")
    with open(os.path.join(cap, "README.md"), "w") as fh:
        fh.write("\n".join(L))
    ok = sum(1 for r in recs.values() if not r.get("error"))
    print(f"{ok}/{len(S)} captured -> captures/v2/  (question {qid})")
    for r in recs.values():
        if r.get("error"):
            print("  failed:", r["name"], r["error"][:160])


if __name__ == "__main__":
    main()
