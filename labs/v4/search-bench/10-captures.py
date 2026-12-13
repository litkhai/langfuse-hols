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
    a = ap.parse_args()
    load_env()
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


if __name__ == "__main__":
    main()
