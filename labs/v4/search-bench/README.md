# search-bench — Exa vs general web search, measured in Langfuse

[English](#english) | [한국어](#한국어)

## English

> **Langfuse v4 track.** Stack pins in [`_base/v4/versions.env`](../../../_base/v4/versions.env).
> **Verified on Langfuse v4.56.0 / SDK 4.17.0 / CH 26.8.22.13** (anthropic 1.12.1), 2026-12-13: probe, the full run
> (720 traces), evaluation, statistics and captures ran end to end. Issue [#138](https://github.com/litkhai/langfuse-hols/issues/138).

One agent workload, the same model, prompt and question set, run with different search engines behind it. Langfuse
records every run as a trace, prices both the LLM tokens and the search fees, and lines the engines up in its
Experiments view. The question: **is Exa better than general web search on speed, accuracy and cost — all three?**

### v2 (#140): four engines, 360 questions, a cheaper model

> **Verified on the same stack**, 2026-12-13: run `v2`, 2,880 traces, 0 failed; grading, statistics, 38 Langfuse screens
> and the Exa / Brave dashboards. Full write-up with every table: **[REPORT.md](REPORT.md)**.

v2 fixes the weaknesses of v1 (below): Brave (B1) on the same client loop as Exa, so the engine can be isolated and two
client-tool engines can be set against the server tool; 300 SimpleQA questions next to the 60 written for v1; 2 repetitions; Claude's newer web search tool
(C2, `web_search_20260318`, dynamic filtering); every arm on `claude-haiku-5-5`.

| Arm | Accuracy (95% CI) | Cost / question | Cost / correct | p50 / p95 latency | Search fee share |
|---|---|---|---|---|---|
| **A1** Exa highlights | **0.978** (0.964–0.986) | $0.00777 | $0.00795 | 3.4 s / 5.4 s | 92% |
| **B1** Brave snippets | 0.948 (0.929–0.962) | **$0.00600** | **$0.00633** | **3.2 s** / 7.0 s | 93% |
| **C1** web search 20250305 | 0.973 (0.958–0.982) | $0.01203 | $0.01236 | 3.6 s / 5.7 s | 84% |
| **C2** web search 20260318 | 0.901 (0.877–0.920) | $0.01571 | $0.01744 | 4.9 s / 9.1 s | 81% |

- **Engine (A1 vs B1, same loop):** Exa more accurate (+0.042, McNemar p = 0.0015); Brave cheaper (Exa 1.26× per correct
  answer) and 0.23 s faster. Brave's misses are long-tail numbers and dates its snippets do not carry.
- **Exa vs web search 20250305:** no accuracy difference detected (6 vs 4 discordant, p = 0.75); Exa 0.16 s faster and
  36% cheaper per correct answer.
- **Client vs server tool (B1 vs C1, engines differ too):** the client tool was 0.38 s faster and half the cost per correct answer, less accurate (p = 0.007).
- **Tool version (C2 vs C1):** worse on all three here: −0.122 accuracy, +1.16 s, 1.41× cost; dynamic filtering ran in 26%
  of runs, 34% of runs had a rejected empty-query call, input tokens went up (25,234 vs 15,669 per question).
- **Model price moves the cost:** at $0.10 per million input tokens the per-search fee is 81–93% of the bill (v1 on
  haiku-4-5: 44–60%), so price per 1,000 searches decides it.
- **Checks:** Exa's own `costDollars` $5.166 = Langfuse $5.166; Brave dashboard 808 requests / $4.04 vs Langfuse 807 /
  $4.035 (one untraced key check). A SimpleQA mirror reached Exa results on 2 questions; dropping them changes nothing.

v1, the first run, follows. Its "same accuracy" wording is corrected: the test could not detect a difference that size.

### v1 (#138)

**v1 answer (2026-12-13, conditions below): not all three.** Between Exa with highlights (A1) and Claude's built-in web
search (C1) no accuracy difference was detected — 0.981 vs 0.953, only 3 vs 1 discordant questions, too few to detect a gap
of this size — and A1 cost **44% less per correct answer**
(ratio 0.56, 95% CI 0.50–0.62, significant), but it was **0.26 s slower per question** (median of per-question
differences, p = 0.021). The cost gap comes mostly from tokens: C1 put 13,891 input tokens per question into the model,
A1 4,870. The latency gap comes from the agent loop: a client-side search tool needs a second LLM call (2.11 turns per
question), the server-side tool finishes in one.

### Contents

1. [What runs](#what-runs) · 2. [Results](#results) · 3. [Where the numbers come from](#where-the-numbers-come-from) ·
4. [Where search cost lives in Langfuse](#where-search-cost-lives-in-langfuse) · 5. [Langfuse screens](#langfuse-screens) ·
6. [Run it](#run-it) · 7. [What was not checked](#what-was-not-checked) · 8. [Files](#files) · 9. [Sources](#sources)

### What runs

| Arm | Search | What the model sees | Role |
|---|---|---|---|
| **A0** closed-book | none | the question | floor for accuracy and cost |
| **A1** exa-highlights | Exa `/search`, `type: auto`, 5 results, `contents.highlights` | highlights per result | **the Exa arm** |
| **A2** exa-text | Exa `/search`, `type: auto`, 5 results, `contents.text.maxCharacters: 4000` | up to 4,000 characters per result | Exa with full text |
| **C1** claude-web | Anthropic server tool `web_search_20250305`, `max_uses: 3` | what the vendor injects | **the general web search baseline** |

- Same for every arm: `claude-haiku-4-5`, `max_tokens` 1024, at most 3 searches per question, the same system prompt
  (answer ends with `ANSWER:` and `SOURCES:` lines). `anthropic` 1.12.1 has no `temperature` argument, so sampling is the
  API default; three repetitions average it out.
- A1 and A2 give the model one client tool, `search(query)`; C1 is the vendor's server-side tool.
- The design also had **B1/B2 (Brave Web Search, snippets / + page fetch)**. v1 did not run them (no Brave key at the
  time); **v2 runs B1**. Automating a browser against Google was ruled out (bot detection and CAPTCHAs, the terms of
  service, and browser rendering time would distort the latency comparison).
- **Workload:** the Langfuse dataset `search-bench-v1`, 60 hand-written questions with sources, 15 per bucket —
  **F** single-hop long-tail facts, **M** two-hop, **R** facts published in 2026 (after the model's training), **K** Korean
  questions on Korean sources. 9 of the 2026 answers were verified a second time by an independent search
  ([`questions.jsonl`](questions.jsonl)).
- **Run:** 60 questions × 4 arms × 3 repetitions = **720 traces**, 2026-12-13 11:11–11:24 UTC, from a laptop in Seoul,
  3 in parallel, arm order shuffled per question (seed 138). A warm-up of 5 questions ran first and is excluded.
  **0 runs failed.**
- **Scoring:** `correct` (code: answer or alias, numbers within tolerance), `judge_correct` (`claude-sonnet-4-6`, sees the
  question, the reference and the answer, not the arm; 0 / 0.5 / 1), `citation_valid` (cited URLs load and contain the
  answer), `grounded` (`claude-haiku-4-5`: is the answer supported by what that run retrieved). Accuracy below is mean
  `judge_correct`; code and judge agree on 708 of 720 runs (98.3%).

### Results

Run `bench`, 2026-12-13, 180 runs per arm ([`results/summary-bench.md`](results/summary-bench.md), per-trace rows in
[`results/runs-bench.csv`](results/runs-bench.csv)).

| Arm | Accuracy (95% CI) | p50 / p95 latency | Cost / question | of which search fee | Cost / correct answer | Input tokens / question | Searches / question |
|---|---|---|---|---|---|---|---|
| A0 closed-book | 0.397 (0.329–0.470) | 1.1 s / 2.2 s | $0.00050 | $0 | $0.00126 | 71 | 0 |
| **A1 exa-highlights** | **0.981** (0.948–0.993) | 3.3 s / 6.3 s | **$0.01521** | $0.00918 | **$0.01551** | 4,870 | 1.31 |
| A2 exa-text | 0.972 (0.937–0.988) | 3.9 s / 6.7 s | $0.02122 | $0.00906 | $0.02183 | 10,911 | 1.29 |
| **C1 claude-web** | 0.953 (0.911–0.975) | 3.2 s / 4.9 s | $0.02661 | $0.01161 | $0.02793 | 13,891 | 1.16 |

Accuracy by bucket:

| Arm | F single-hop | M two-hop | R 2026 facts | K Korean |
|---|---|---|---|---|
| A0 | 0.51 | 0.56 | 0.00 | 0.52 |
| A1 | 1.00 | 0.94 | 1.00 | 0.98 |
| A2 | 0.91 | 0.98 | 1.00 | 1.00 |
| C1 | 0.91 | 0.91 | 1.00 | 0.99 |

Paired tests, A1 against each baseline (per question; verdict rule fixed in [DESIGN.md](DESIGN.md) §1 before the run):

| A1 vs | Accuracy (majority of 3) | Latency, per-question difference | Cost / question | Cost per correct answer | Verdict |
|---|---|---|---|---|---|
| **C1** | +0.033 (3 vs 1 discordant), McNemar p = 0.625 | **+0.26 s** (A1 slower), Wilcoxon p = 0.021 | −$0.0114, Wilcoxon p = 4.9e-11 | ratio **0.56** (0.50–0.62) | **trade-off: better on cost only** |
| A0 | +0.583 (35 vs 0), p = 5.8e-11 | +2.23 s, p = 1.6e-11 | +$0.0115, p = 1.6e-11 | ratio 12.3 (8.5–16.8) | search buys accuracy at a price |

![Cost per question against accuracy, four arms](results/pareto-bench.png)

What explains it:

- **Cost.** Search fees are close: $7 per 1,000 Exa searches against $10 per 1,000 Claude web searches, and A1 searched a
  little more often (1.31 vs 1.16 per question). The tokens are not: Claude's web search puts its result pages into the
  input (13,891 tokens per question); Exa highlights are short (4,219 characters per search on average, 4,870 input
  tokens per question). Of A1's $0.0152 per question, $0.0092 is the search fee; of C1's $0.0266, $0.0116 is the fee
  and the rest is mostly input tokens.
- **Full text does not pay.** A2 (Exa text, 14,292 characters per search) doubled the input tokens and cost 41% more
  per correct answer than A1, with no accuracy gain.
- **Latency.** The Exa call itself is fast — 637 ms on average from Seoul (p95 1,751 ms), of which Exa reported 439 ms
  server time. The difference is the loop: with a client tool the model has to be called again after the search
  (A1: 2.11 LLM turns per question, LLM time 2.95 s), while C1 does the search inside one call (1.00 turn, 3.31 s).
- **2026 facts need search.** Closed-book answered none of the 15 R questions; every search arm answered all of them.
- **Where search arms missed**, most misses sit on questions whose sources disagree: Susten Pass elevation (2,260 m in the
  reference, 2,224 m on other pages), the number of Semmering viaducts (15 surviving vs 16), the year tardigrades were
  named (1776 vs 1777) and the birthplace of the first Paris–Roubaix winner. Without these 4 questions accuracy is
  A1 0.994, A2 1.000, C1 0.979 — still no A1–C1 accuracy difference detected (1 vs 0 discordant).
- **Evidence quality** is similar: `grounded` A1 0.917, A2 0.867, C1 0.906; `citation_valid` 0.73–0.77 for all three
  (many cited pages answer the question in a different format than the reference string, so this is a lower bound).

### Where the numbers come from

- **Latency** = the root observation's duration (the whole agent run, measured around the loop). LLM time = sum of the
  `llm-turn-N` generations; search time = the `search` tool observations.
- **Cost** = Langfuse's `total_cost` of the `llm-turn-N` generations (built-in `claude-haiku-4-5` price in Langfuse
  4.56.0: $1 / M input, $5 / M output) plus the `search-fee` generations (prices from [02-models.py](02-models.py)).
- **Check against the vendor.** Exa returns its own cost in every response (`costDollars.total`, kept in the search tool's
  metadata). Summed over the run: A1 $1.652 reported by Exa = $1.652 priced by Langfuse; A2 $1.631 = $1.631.
  C1's fee is `usage.server_tool_use.web_search_requests` × $0.01 (209 billed searches, $2.09).
- **What the whole lab spent** (Langfuse-priced, 2026-12-13): the 720-trace run $11.44, its scoring $2.42; with the probes,
  the smoke test and a stopped first attempt the project total was $15.31 (screen 01).
- All tables come from Langfuse's ClickHouse tables (`events_core`, `scores`) through [08-compare.sql](08-compare.sql) and
  [09-stats.py](09-stats.py), so every number can be followed back to observations in the UI.

### Where search cost lives in Langfuse

The probe ([04-probe.py](04-probe.py), Langfuse 4.56.0) sent the same usage three ways and read `events_core` back:

| Observation | Sent | Stored |
|---|---|---|
| `tool` + `cost_details {total: 0.123}` | ingested cost | `usage_details {}`, `cost_details {}` — dropped |
| `tool` + model `exa-search-auto` + usage `{requests: 1, pages: 5}` | model + usage | both dropped |
| `generation` + the same model and usage | model + usage | priced: `{requests: 0.007, pages: 0.005, total: 0.012}` |

So each search gets a small `search-fee` **generation** whose model is a custom model definition (Exa $0.007 per
request, Claude web search $0.01 per search). The first definition also priced Exa's contents at $1 / 1,000 pages, as on
the pricing page; Exa's own `costDollars` for `/search` with 5 results and highlights or text was $0.007 with no
contents line, so pages are now counted but not priced. Langfuse applies a new price only to observations ingested
after the change.

Two more things the run turned up about Langfuse v4:

- **Experiments in events-only mode are built from observation attributes.** Creating dataset run items through the
  public API is not enough: the Experiments views stayed empty until the experiment attributes were propagated to the
  observations, the way `run_experiment()` does it ([05-run.py](05-run.py) `experiment_attrs`). `run_experiment()` itself
  could not be used because it runs one experiment at a time and the arms had to be interleaved.
- **Some public endpoints are off in that mode** — `GET /api/public/datasets/{name}/runs` and `GET /api/public/traces/{id}`
  return 404 with a pointer to the v4 docs, so this lab reads ClickHouse instead.

### Langfuse screens

All 24 screens with captions: [captures/README.md](captures/README.md) (Chromium, light theme, UTC, full page). Three of them:

The experiment comparison: A1 as baseline against C1, A2 and A0, per question with score deltas.

![Experiment comparison, A1 baseline against C1, A2 and A0](captures/10-experiment-compare-all.png)

A1 (Exa) on a 2026 question: LLM turn, search tool, search fee, second LLM turn.

![A1 trace timeline, two LLM turns around the Exa search](captures/15-trace-A1-timeline.png)

C1 on the same question: the search runs inside a single LLM call.

![C1 trace timeline, one LLM call with the server-side search](captures/19-trace-C1-timeline.png)

### Run it

Prerequisites: the shared stack, Python 3.10+, `ANTHROPIC_API_KEY` and `EXA_API_KEY` in `_base/.env`
(`BRAVE_SEARCH_API_KEY` only for B1/B2). Expect about $15 at the prices above for the full run with scoring.

```bash
cd labs/v4/search-bench
./01-up.sh                                     # stack + packages, reports which keys are set
python 02-models.py                            # fee model definitions (idempotent)
python 03-dataset.py                           # dataset search-bench-v1 (idempotent)
python 04-probe.py                             # where cost lands (no spend); --arms A0,A1,A2,C1 = one real question each
python 05-run.py --run-id warmup --limit 5 --reps 1
python 05-run.py --run-id bench --reps 3 --concurrency 3      # 720 traces, ~13 min
python 06-evaluate.py --run-id bench --concurrency 6          # scores into Langfuse, ~5 min
python 09-stats.py --run-id bench                             # results/summary-bench.md, runs-bench.csv, pareto-bench.png
PLAYWRIGHT=/path/to/playwright/index.mjs python 10-captures.py --run-id bench   # captures/
python 99-cleanup.py                           # traces, dataset runs, fee models
```

v2 (#140, ~$35 with grading; details in [REPORT.md](REPORT.md#14-reproduce)):

```bash
set -a; . ./v2.env; set +a                     # claude-haiku-5-5, dataset search-bench-v2, max_tokens 4096, blocked domains
python 02-models.py && python 03b-dataset-v2.py   # fee models incl. Brave; v1's 60 + SimpleQA 300
python 05-run.py --run-id v2 --arms A1,B1,C1,C2 --reps 2 --concurrency 4 --seed 140   # 2,880 traces, ~55 min
python 06-evaluate.py --run-id v2 --concurrency 8
python 09-stats.py --run-id v2 --exa A1 --baselines B1,C1,C2 --majority mean
python 11-report.py --run-id v2                # results/report-v2.md + figures
PLAYWRIGHT=/path/to/playwright/index.mjs python 10-captures.py --run-id v2 --variant v2   # captures/v2/
```

`05-run.py` resumes an interrupted run with the same `--run-id`. `results/raw/` (git-ignored) keeps the page text each
run retrieved, for the `grounded` judge.

### What was not checked

- **Brave with page fetch (B2) and any self-built search + crawl pipeline** — not run; v2 ran Brave snippets (B1) only.
  More v2 limits in [REPORT.md §13](REPORT.md#13-what-was-not-checked).
- **Human grading.** No human sample; the judge was checked against the code evaluator only (98.3% agreement).
- **One model, one day, one place.** `claude-haiku-4-5`, 2026-12-13, from Seoul. A larger model may search differently;
  absolute latency depends on the distance to each API.
- **Other Exa modes** (`deep`, `/answer`, `/contents` for crawling) and `web_search_20260209` — not run
  (v2 ran `web_search_20260318`).
- **Cost on the bill.** Fees are from public price pages and Exa's per-response cost, read 2026-12-13; the Exa runs fit
  the free credits, so no invoice was compared.
- **C1's search latency** cannot be separated from its LLM call; C1's `grounded` score uses the cited text the API
  returns, not full pages.

### Files

| File | What it does |
|---|---|
| [DESIGN.md](DESIGN.md) | design and verdict rule written before the run (Korean), with implementation notes |
| [lablib.py](lablib.py) | engines, the agent loop, Langfuse observations, fee carrier, scoring helpers |
| `01-up.sh` … `10-captures.py`, `99-cleanup.py` | the steps above |
| [08-compare.sql](08-compare.sql) | the per-arm table straight from ClickHouse |
| [questions.jsonl](questions.jsonl) | 60 questions, answers, aliases, sources, dates |
| [REPORT.md](REPORT.md) | v2 full report (English and Korean) |
| [03b-dataset-v2.py](03b-dataset-v2.py), [simpleqa-sample.json](simpleqa-sample.json), [v2.env](v2.env) | v2 dataset (v1's 60 + SimpleQA 300, sha256-checked download, seeded sample) and v2 settings |
| [11-report.py](11-report.py) | v2 breakdown: cost parts, latency, buckets, topics, repeatability, C2 behaviour, leaks |
| [captures/v2/](captures/v2/README.md) | 38 Langfuse screens of v2 and 9 Exa / Brave dashboard screens |
| [results/](results/) | summary, per-trace CSV, cost × accuracy figure |
| [captures/](captures/) | 24 Langfuse screens and their captions |

### Sources

Read 2026-12-13: [Exa pricing](https://exa.ai/pricing), [Exa search API](https://docs.exa.ai/reference/search),
[Anthropic web search tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool),
[Brave Search API plans](https://api-dashboard.search.brave.com/app/plans),
[Langfuse token and cost tracking](https://langfuse.com/docs/observability/features/token-and-cost-tracking).

## 한국어

> **Langfuse v4 트랙.** 스택 버전은 [`_base/v4/versions.env`](../../../_base/v4/versions.env)에 고정되어 있습니다.
> **검증: Langfuse v4.56.0 / SDK 4.17.0 / CH 26.8.22.13** (anthropic 1.12.1), 2026-12-13. probe, 본 실행(trace 720개), 채점,
> 통계, 화면 캡처를 끝까지 돌렸습니다. 이슈 [#138](https://github.com/litkhai/langfuse-hols/issues/138).

같은 에이전트 워크로드를 같은 모델, 같은 프롬프트, 같은 질문으로 돌리고 뒤의 검색 엔진만 바꿨습니다. Langfuse는 실행마다
trace를 남기고, LLM 토큰과 검색 요금에 모두 가격을 매기고, Experiments 화면에서 엔진별 결과를 나란히 보여 줍니다. 질문은
하나입니다. **Exa가 일반 웹 검색보다 속도, 정확도, 비용 세 가지 모두에서 나은가?**

### v2 (#140): 엔진 넷, 질문 360개, 더 싼 모델

> **같은 스택에서 검증**, 2026-12-13: 실행 `v2`, trace 2,880개, 실패 0건. 채점, 통계, Langfuse 화면 38장, Exa·Brave 대시보드까지
> 확인했습니다. 표를 모두 담은 전체 보고서: **[REPORT.md](REPORT.md#한국어)**.

v2는 아래 v1의 약점을 고친 실행입니다. Brave(B1)를 Exa와 같은 클라이언트 루프에 붙여 엔진만 다른 비교를 만들고 클라이언트 도구 두 개를 서버 도구와 견줄 수 있게 했고,
v1용으로 쓴 60문항 옆에 SimpleQA 300문항을 더했고, 2회 반복했고, Claude의 새 웹 검색 도구(C2, `web_search_20260318`, dynamic
filtering)를 넣었고, 모든 arm을 `claude-haiku-5-5`로 돌렸습니다.

| Arm | 정확도(95% CI) | 문항당 비용 | 정답당 비용 | 지연 p50 / p95 | 검색 요금 비중 |
|---|---|---|---|---|---|
| **A1** Exa highlights | **0.978**(0.964–0.986) | $0.00777 | $0.00795 | 3.4 s / 5.4 s | 92% |
| **B1** Brave 스니펫 | 0.948(0.929–0.962) | **$0.00600** | **$0.00633** | **3.2 s** / 7.0 s | 93% |
| **C1** 웹 검색 20250305 | 0.973(0.958–0.982) | $0.01203 | $0.01236 | 3.6 s / 5.7 s | 84% |
| **C2** 웹 검색 20260318 | 0.901(0.877–0.920) | $0.01571 | $0.01744 | 4.9 s / 9.1 s | 81% |

- **엔진(A1 대 B1, 같은 루프):** 정확도는 Exa가 높았고(+0.042, McNemar p = 0.0015), Brave가 더 싸고(Exa의 정답당 비용 1.26배)
  0.23초 빨랐습니다. Brave가 놓친 문항은 스니펫에 잘 안 나오는 롱테일 숫자와 날짜였습니다.
- **Exa 대 웹 검색 20250305:** 정확도 차이는 검출하지 못했습니다(갈린 문항 6 대 4, p = 0.75). Exa가 0.16초 빠르고 정답당 비용이
  36% 낮았습니다.
- **클라이언트 대 서버 도구(B1 대 C1, 엔진도 다름):** 클라이언트 도구가 0.38초 빠르고 정답당 비용이 절반이었지만 정확도는 낮았습니다(p = 0.007).
- **도구 버전(C2 대 C1):** 이 워크로드에서는 세 가지 모두 나빴습니다. 정확도 −0.122, 지연 +1.16초, 비용 1.41배. dynamic filtering은
  실행의 26%에서만 돌았고, 34%에는 빈 질의로 거절된 호출이 있었으며, 입력 토큰은 오히려 늘었습니다(문항당 25,234 대 15,669).
- **모델 가격이 비용 구성을 바꿉니다:** 입력 100만 토큰당 $0.10이면 검색 1회 요금이 비용의 81–93%입니다(v1의 haiku-4-5에서는
  44–60%). 그래서 1,000회당 검색 요금이 비용을 정합니다.
- **점검:** Exa가 응답마다 돌려준 `costDollars` 합계 $5.166 = Langfuse $5.166. Brave 대시보드 808건 / $4.04 대 Langfuse 807건 /
  $4.035(trace 없는 키 확인 1건). SimpleQA 미러 페이지가 2문항에서 Exa 결과에 섞였고, 두 문항을 빼도 결론은 같습니다.

아래는 첫 실행인 v1입니다. v1의 "정확도가 같았다"는 표현은 고쳤습니다. 그 크기의 차이는 검출할 수 없는 설계였습니다.

### v1 (#138)

**v1의 답 (2026-12-13, 아래 조건 기준): 셋 다는 아닙니다.** Exa highlights(A1)와 Claude 내장 웹 검색(C1) 사이의 정확도 차이는
검출하지 못했습니다(0.981 대 0.953. 갈린 문항이 3 대 1뿐이라 이 크기의 차이는 검출할 수 없음). A1은 **정답 1건당 비용이 44% 낮았습니다**(비율 0.56, 95% CI 0.50–0.62, 유의). 하지만 **문항당 0.26초
느렸습니다**(문항별 차이의 중앙값, p = 0.021). 비용 차이는 대부분 토큰에서 나옵니다. C1은 문항당 입력 토큰이 13,891개였고
A1은 4,870개였습니다. 지연 차이는 에이전트 루프에서 나옵니다. 클라이언트 쪽 검색 tool은 검색 뒤에 LLM을 한 번 더
불러야 하고(문항당 2.11턴), 서버 쪽 tool은 호출 한 번으로 끝납니다.

### 무엇을 돌렸나

| Arm | 검색 | 모델이 보는 내용 | 역할 |
|---|---|---|---|
| **A0** 검색 없음 | 없음 | 질문만 | 정확도·비용 하한 |
| **A1** exa-highlights | Exa `/search`, `type: auto`, 결과 5건, `contents.highlights` | 결과별 highlights | **Exa 대표** |
| **A2** exa-text | Exa `/search`, `type: auto`, 결과 5건, `contents.text.maxCharacters: 4000` | 결과별 본문 최대 4,000자 | Exa 본문 |
| **C1** claude-web | Anthropic 서버 도구 `web_search_20250305`, `max_uses: 3` | 벤더가 넣어 주는 검색 결과 | **일반 웹 검색 기준선** |

- 모든 arm이 같습니다: `claude-haiku-4-5`, `max_tokens` 1024, 문항당 검색 최대 3회, 같은 시스템 프롬프트(답 마지막에
  `ANSWER:`·`SOURCES:` 줄). `anthropic` 1.12.1에는 `temperature` 인자가 없어 API 기본 샘플링을 썼고, 3회 반복으로 평균을 냈습니다.
- A1·A2는 모델에 클라이언트 tool `search(query)` 하나를 주고, C1은 벤더의 서버 쪽 tool을 씁니다.
- 설계에는 **B1/B2(Brave Web Search, 스니펫 / + 페이지 fetch)**도 있었습니다. v1에서는 Brave 키가 없어 돌리지 않았고, **v2에서 B1을 돌렸습니다**.
  브라우저로 구글을 자동 검색하는 방식은 쓰지 않았습니다(봇 차단·CAPTCHA, 이용약관, 브라우저 렌더링 시간이 지연 비교를 흐림).
- **워크로드:** Langfuse 데이터셋 `search-bench-v1`. 출처가 붙은 직접 작성 문항 60개, bucket당 15개입니다 — **F** 한 페이지로 확인되는
  롱테일 사실, **M** 두 출처를 합쳐야 하는 문항, **R** 2026년에 공개된 사실(모델 학습 이후), **K** 한국어 출처의 한국어 질문.
  2026년 정답 9개는 별도 검색으로 한 번 더 확인했습니다([`questions.jsonl`](questions.jsonl)).
- **실행:** 60문항 × 4 arm × 3회 = **trace 720개**, 2026-12-13 11:11–11:24 UTC, 서울의 노트북에서 동시 3개, 문항마다 arm 순서를
  섞었습니다(seed 138). 워밍업 5문항은 먼저 돌리고 집계에서 뺐습니다. **실패한 실행은 0건입니다.**
- **채점:** `correct`(코드: 정답이나 별칭과 일치, 숫자는 허용 오차), `judge_correct`(`claude-sonnet-4-6`, 질문·정답·답만 보고 arm은
  모름, 0 / 0.5 / 1), `citation_valid`(인용 URL이 열리고 정답이 들어 있는지), `grounded`(`claude-haiku-4-5`: 그 실행이 받은 검색
  결과로 답이 뒷받침되는지). 아래 정확도는 `judge_correct` 평균이고, 코드 채점과 judge는 720건 중 708건(98.3%)에서 일치했습니다.

### 결과

실행 `bench`, 2026-12-13, arm당 180회([`results/summary-bench.md`](results/summary-bench.md), trace별 행은
[`results/runs-bench.csv`](results/runs-bench.csv)).

| Arm | 정확도 (95% CI) | p50 / p95 지연 | 문항당 비용 | 그중 검색 요금 | 정답 1건당 비용 | 문항당 입력 토큰 | 문항당 검색 |
|---|---|---|---|---|---|---|---|
| A0 검색 없음 | 0.397 (0.329–0.470) | 1.1초 / 2.2초 | $0.00050 | $0 | $0.00126 | 71 | 0 |
| **A1 exa-highlights** | **0.981** (0.948–0.993) | 3.3초 / 6.3초 | **$0.01521** | $0.00918 | **$0.01551** | 4,870 | 1.31 |
| A2 exa-text | 0.972 (0.937–0.988) | 3.9초 / 6.7초 | $0.02122 | $0.00906 | $0.02183 | 10,911 | 1.29 |
| **C1 claude-web** | 0.953 (0.911–0.975) | 3.2초 / 4.9초 | $0.02661 | $0.01161 | $0.02793 | 13,891 | 1.16 |

bucket별 정확도:

| Arm | F 단일 사실 | M 두 단계 | R 2026년 사실 | K 한국어 |
|---|---|---|---|---|
| A0 | 0.51 | 0.56 | 0.00 | 0.52 |
| A1 | 1.00 | 0.94 | 1.00 | 0.98 |
| A2 | 0.91 | 0.98 | 1.00 | 1.00 |
| C1 | 0.91 | 0.91 | 1.00 | 0.99 |

A1과 각 기준선의 대응 비교(문항 단위, 판정 규칙은 실행 전에 [DESIGN.md](DESIGN.md) §1에 고정):

| A1 대 | 정확도 (3회 중 다수) | 지연, 문항별 차이 | 문항당 비용 | 정답 1건당 비용 | 판정 |
|---|---|---|---|---|---|
| **C1** | +0.033 (불일치 3 대 1), McNemar p = 0.625 | **+0.26초** (A1이 느림), Wilcoxon p = 0.021 | −$0.0114, Wilcoxon p = 4.9e-11 | 비율 **0.56** (0.50–0.62) | **트레이드오프: 비용만 우세** |
| A0 | +0.583 (35 대 0), p = 5.8e-11 | +2.23초, p = 1.6e-11 | +$0.0115, p = 1.6e-11 | 비율 12.3 (8.5–16.8) | 검색은 비용을 내고 정확도를 삽니다 |

![네 arm의 문항당 비용과 정확도](results/pareto-bench.png)

왜 이렇게 나왔나:

- **비용.** 검색 요금 자체는 비슷합니다. Exa는 1,000회에 $7, Claude 웹 검색은 1,000회에 $10이고, A1이 검색을 조금 더 자주
  했습니다(문항당 1.31회 대 1.16회). 차이는 토큰에서 납니다. Claude 웹 검색은 결과 페이지를 입력으로 넣어서 문항당 입력이
  13,891토큰이었고, Exa highlights는 짧아서(검색 1회 평균 4,219자) 문항당 4,870토큰이었습니다. A1의 문항당 $0.0152 중 $0.0092가
  검색 요금이고, C1의 $0.0266 중 $0.0116이 검색 요금이며 나머지는 대부분 입력 토큰입니다.
- **본문 전체는 값을 못 합니다.** A2(Exa 본문, 검색 1회 14,292자)는 입력 토큰이 두 배가 됐고, 정확도는 그대로인데 정답 1건당
  비용이 A1보다 41% 높았습니다.
- **지연.** Exa 호출 자체는 빠릅니다. 서울에서 평균 637ms(p95 1,751ms)였고, 그중 Exa가 보고한 서버 시간은 439ms입니다. 차이는
  루프에서 납니다. 클라이언트 tool은 검색 뒤에 모델을 한 번 더 불러야 하고(A1 문항당 LLM 2.11턴, LLM 시간 2.95초), C1은 호출
  한 번 안에서 검색까지 끝냅니다(1.00턴, 3.31초).
- **2026년 사실은 검색 없이는 못 맞힙니다.** 검색 없는 A0는 R 문항 15개를 하나도 못 맞혔고, 검색 arm은 모두 다 맞혔습니다.
- **검색 arm이 틀린 문항**은 대부분 출처끼리 값이 다른 문항이었습니다. 수스텐 고개 고도(정답 2,260m, 다른 페이지 2,224m),
  제머링 철도 고가교 수(남은 것 15개 대 16개), 완보동물 이름이 붙은 해(1776 대 1777), 첫 파리–루베 우승자의 출생지입니다.
  이 4문항을 빼면 정확도는 A1 0.994, A2 1.000, C1 0.979이고, A1과 C1의 정확도 차이는 여전히 검출되지 않습니다(불일치 1 대 0).
- **근거 품질**은 비슷합니다. `grounded`는 A1 0.917, A2 0.867, C1 0.906이고, `citation_valid`는 세 arm 모두 0.73–0.77입니다.
  인용한 페이지가 정답을 다른 표기로 적은 경우가 많아서, 이 값은 하한으로 봐야 합니다.

### 숫자의 출처

- **지연** = 루트 observation의 길이(에이전트 실행 전체). LLM 시간은 `llm-turn-N` generation의 합, 검색 시간은 `search` tool
  observation의 합입니다.
- **비용** = `llm-turn-N` generation의 Langfuse `total_cost`(Langfuse 4.56.0 기본 가격표의 `claude-haiku-4-5`: 입력 $1/M, 출력 $5/M)
  더하기 `search-fee` generation(가격은 [02-models.py](02-models.py)).
- **벤더 값과 대조.** Exa는 응답마다 자기 비용(`costDollars.total`)을 돌려주고, 이 값을 search tool의 metadata에 남겼습니다.
  실행 전체 합계: A1은 Exa 보고 $1.652 = Langfuse 계산 $1.652, A2는 $1.631 = $1.631. C1 요금은
  `usage.server_tool_use.web_search_requests` × $0.01입니다(과금 검색 209회, $2.09).
- **랩 전체가 쓴 비용**(Langfuse 계산, 2026-12-13): trace 720개 실행 $11.44, 그 채점 $2.42. probe, 스모크 테스트, 중간에 멈춘 첫 시도까지
  합친 프로젝트 합계는 $15.31입니다(화면 01).
- 표는 모두 Langfuse의 ClickHouse 테이블(`events_core`, `scores`)에서 [08-compare.sql](08-compare.sql)과 [09-stats.py](09-stats.py)로 뽑았습니다.
  그래서 숫자 하나하나를 UI의 observation까지 따라갈 수 있습니다.

### Langfuse에서 검색 비용을 어디에 두나

probe([04-probe.py](04-probe.py), Langfuse 4.56.0)는 같은 usage를 세 가지 방식으로 보내고 `events_core`를 다시 읽었습니다.

| Observation | 보낸 것 | 저장된 것 |
|---|---|---|
| `tool` + `cost_details {total: 0.123}` | 비용 직접 전달 | `usage_details {}`, `cost_details {}` — 버려짐 |
| `tool` + 모델 `exa-search-auto` + usage `{requests: 1, pages: 5}` | 모델 + usage | 둘 다 버려짐 |
| `generation` + 같은 모델과 usage | 모델 + usage | 가격 계산됨: `{requests: 0.007, pages: 0.005, total: 0.012}` |

그래서 검색마다 작은 `search-fee` **generation**을 붙이고, 모델은 커스텀 모델 정의로 둡니다(Exa 요청당 $0.007, Claude 웹 검색 1회당
$0.01). 처음 정의에는 가격 페이지대로 Exa contents를 1,000페이지당 $1로 넣었습니다. 그런데 결과 5건에 highlights나 text를 붙인
`/search`의 `costDollars`는 contents 항목 없이 $0.007이었습니다. 그래서 지금은 페이지 수를 기록만 하고 가격은 매기지 않습니다.
Langfuse는 바뀐 가격을 그 뒤에 들어온 observation에만 적용합니다.

실행하면서 확인한 Langfuse v4의 동작이 두 가지 더 있습니다.

- **events-only 모드의 Experiments는 observation 속성으로 만들어집니다.** 공개 API로 dataset run item을 만드는 것만으로는 부족했고,
  `run_experiment()`처럼 experiment 속성을 observation에 전파한 뒤에야 Experiments 화면에 나타났습니다([05-run.py](05-run.py)
  `experiment_attrs`). `run_experiment()`를 그대로 쓰지 못한 이유는, 실험을 하나씩 돌리는 함수라 arm을 섞어 돌릴 수 없기 때문입니다.
- **이 모드에서는 일부 공개 API가 꺼져 있습니다.** `GET /api/public/datasets/{name}/runs`와 `GET /api/public/traces/{id}`는 v4 문서를
  가리키는 404를 돌려줍니다. 그래서 이 랩은 ClickHouse를 직접 읽습니다.

### Langfuse 화면

24장 전체와 설명: [captures/README.md](captures/README.md) (Chromium, 라이트 테마, UTC, 전체 페이지). 그중 세 장입니다.

실험 비교 화면: A1을 baseline으로 C1, A2, A0를 문항별 점수 차이와 함께 봅니다.

![실험 비교, A1 baseline 대 C1, A2, A0](captures/10-experiment-compare-all.png)

2026년 문항의 A1(Exa) trace: LLM 턴, search tool, 검색 요금, 두 번째 LLM 턴.

![A1 trace의 Timeline, Exa 검색 앞뒤의 LLM 두 턴](captures/15-trace-A1-timeline.png)

같은 문항의 C1: 검색이 LLM 호출 한 번 안에서 끝납니다.

![C1 trace의 Timeline, 서버 쪽 검색을 포함한 LLM 호출 한 번](captures/19-trace-C1-timeline.png)

### 실행 방법

준비: 공유 스택, Python 3.10+, `_base/.env`의 `ANTHROPIC_API_KEY`와 `EXA_API_KEY`(`BRAVE_SEARCH_API_KEY`는 B1/B2에만 필요).
위 가격 기준으로 채점까지 전체 실행에 약 $15가 듭니다(v2는 약 $35). 명령은 v1·v2 모두 [English](#run-it) 절과 같습니다.

`05-run.py`는 같은 `--run-id`로 다시 실행하면 중단된 곳부터 이어 갑니다. `results/raw/`(git-ignore)에는 `grounded` 채점용으로
실행마다 받은 페이지 본문이 남습니다.

### 확인하지 않은 것

- **페이지를 가져오는 Brave(B2)와 직접 만든 검색 + 크롤링 파이프라인** — 돌리지 않았습니다. v2는 Brave 스니펫(B1)만 돌렸습니다.
  v2의 다른 한계는 [REPORT.md 13절](REPORT.md#13-확인하지-않은-것)에 있습니다.
- **사람 채점.** 사람 표본은 없습니다. judge는 코드 채점과만 대조했습니다(98.3% 일치).
- **모델 하나, 하루, 한 장소.** `claude-haiku-4-5`, 2026-12-13, 서울. 큰 모델은 검색 방식이 다를 수 있고, 절대 지연은 각 API까지의
  거리에 좌우됩니다.
- **Exa의 다른 모드**(`deep`, `/answer`, 크롤링용 `/contents`)와 `web_search_20260209` — 돌리지 않았습니다(v2는 `web_search_20260318`을 돌림).
- **청구서 기준 비용.** 요금은 2026-12-13의 공개 가격표와 Exa 응답별 비용입니다. Exa 실행이 무료 크레딧 안에서 끝나 청구서와는 대조하지 않았습니다.
- **C1의 검색 지연**은 LLM 호출과 분리할 수 없고, C1의 `grounded`는 전체 페이지가 아니라 API가 돌려준 인용문으로 채점했습니다.

### 파일

[English](#files) 절의 표와 같습니다. 설계 문서 [DESIGN.md](DESIGN.md)는 한국어로 썼습니다.

### 출처

2026-12-13 확인: [Exa 가격](https://exa.ai/pricing), [Exa search API](https://docs.exa.ai/reference/search),
[Anthropic web search tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool),
[Brave Search API 요금제](https://api-dashboard.search.brave.com/app/plans),
[Langfuse 토큰·비용 추적](https://langfuse.com/docs/observability/features/token-and-cost-tracking).
