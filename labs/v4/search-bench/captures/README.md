# search-bench — Langfuse captures (run `bench`)

[English](#english) | [한국어](#한국어)

Chromium 1440 × 900 (wide tables 2,000–2,400), light theme, UTC, full page; Langfuse 4.56.0 on the `_base` v4 stack. Representative question: **R-01** (closed-book wrong, every search arm right in repetition 1), picked by `10-captures.py`.

## English

### 01. Project home: Model costs lists the search fee models next to the LLM models.

![Project home: Model costs lists the search fee models next to the LLM models.](01-home.png)

`/project/llm-observability`

### 02. Built-in Cost Dashboard: search fees show up per model alongside token cost.

![Built-in Cost Dashboard: search fees show up per model alongside token cost.](02-cost-dashboard.png)

`/project/llm-observability/dashboards/cmawoi7yd00aqad07f3why08w`

### 03. Built-in Latency Dashboard.

![Built-in Latency Dashboard.](03-latency-dashboard.png)

`/project/llm-observability/dashboards/cmawk4ywj00jmad072jn7s0ru`

### 04. Fee model definitions registered by 02-models.py (price per request).

![Fee model definitions registered by 02-models.py (price per request).](04-model-definitions.png)

`/project/llm-observability/settings/models`

### 05. The dataset search-bench-v1 (60 items).

![The dataset search-bench-v1 (60 items).](05-datasets.png)

`/project/llm-observability/datasets?pageIndex=0&pageSize=50`

### 06. Dataset items: question, expected answer and aliases, sources.

![Dataset items: question, expected answer and aliases, sources.](06-dataset-items.png)

`/project/llm-observability/datasets/cmxlq227a000snu404xhko7os/items`

### 07. The dataset's Experiments tab: 12 runs (arm x repetition).

![The dataset's Experiments tab: 12 runs (arm x repetition).](07-dataset-experiments.png)

`/project/llm-observability/experiments`

### 08. Experiments: average latency, total cost and score averages per run.

![Experiments: average latency, total cost and score averages per run.](08-experiments.png)

`/project/llm-observability/experiments`

### 09. Experiment comparison: sb-bench-A1-r1 as baseline against C1, per item and summarised.

![Experiment comparison: sb-bench-A1-r1 as baseline against C1, per item and summarised.](09-experiment-A1-vs-C1.png)

`/project/llm-observability/experiments/results?baseline=b2e8fdc248f814bf&c=9663b303fc394bc2`

### 10. Experiment comparison: A1 baseline against C1, A2 and A0 on one screen.

![Experiment comparison: A1 baseline against C1, A2 and A0 on one screen.](10-experiment-compare-all.png)

`/project/llm-observability/experiments/results?baseline=b2e8fdc248f814bf&c=9663b303fc394bc2&c=e5e050f6ab24ccfc&c=4474b196b9aa09ae`

### 11. R-01 — A0 closed-book: one LLM turn.

![R-01 — A0 closed-book: one LLM turn.](11-trace-A0.png)

`/project/llm-observability/traces/200dedd0054167366ec6d9f93fce9437`

### 12. R-01 — A1 Exa highlights.

![R-01 — A1 Exa highlights.](12-trace-A1.png)

`/project/llm-observability/traces/bb894f601d0bd1bb4ac3a40014d0a419`

### 13. A1 search tool: query, results, engine latency and Exa's reported cost.

![A1 search tool: query, results, engine latency and Exa's reported cost.](13-trace-A1-search.png)

`/project/llm-observability/traces/bb894f601d0bd1bb4ac3a40014d0a419?observation=6f17d3cbc91bbba9`

### 14. A1 search-fee generation: requests = 1, priced by Langfuse at $0.007.

![A1 search-fee generation: requests = 1, priced by Langfuse at $0.007.](14-trace-A1-fee.png)

`/project/llm-observability/traces/bb894f601d0bd1bb4ac3a40014d0a419?observation=39f899d3dfd9b8dc`

### 15. A1 timeline: LLM turn, Exa search, LLM turn — a client tool costs one more LLM round trip.

![A1 timeline: LLM turn, Exa search, LLM turn — a client tool costs one more LLM round trip.](15-trace-A1-timeline.png)

`/project/llm-observability/traces/bb894f601d0bd1bb4ac3a40014d0a419?view=timeline`

### 16. R-01 — A2 Exa text.

![R-01 — A2 Exa text.](16-trace-A2.png)

`/project/llm-observability/traces/6f7352f8bb0f8d2e380732c6f6f1c285`

### 17. A2 second LLM turn: the page text raises input tokens.

![A2 second LLM turn: the page text raises input tokens.](17-trace-A2-llm.png)

`/project/llm-observability/traces/6f7352f8bb0f8d2e380732c6f6f1c285?observation=1fa65d65c9acb636`

### 18. R-01 — C1 Claude web search (server-side).

![R-01 — C1 Claude web search (server-side).](18-trace-C1.png)

`/project/llm-observability/traces/fa16e230bcd9ac0a711a9f44bf852c85`

### 19. C1 timeline: the searches finish inside one LLM call.

![C1 timeline: the searches finish inside one LLM call.](19-trace-C1-timeline.png)

`/project/llm-observability/traces/fa16e230bcd9ac0a711a9f44bf852c85?view=timeline`

### 20. C1 LLM turn: server-side search results are billed as input tokens.

![C1 LLM turn: server-side search results are billed as input tokens.](20-trace-C1-llm.png)

`/project/llm-observability/traces/fa16e230bcd9ac0a711a9f44bf852c85?observation=e2f1cb4d9f22116c`

### 21. C1 search-fee: web_search_requests x $0.01.

![C1 search-fee: web_search_requests x $0.01.](21-trace-C1-fee.png)

`/project/llm-observability/traces/fa16e230bcd9ac0a711a9f44bf852c85?observation=8733d3173ea59576`

### 22. Trace list, environment sdk-experiment (the measured run): arm, bucket and rep tags, cost, latency.

![Trace list, environment sdk-experiment (the measured run): arm, bucket and rep tags, cost, latency.](22-traces.png)

`/project/llm-observability/traces?filter=isRootObservation%3Bboolean%3B%3B%3D%3Btrue%2Cenvironment%3BstringOptions%3B%3Bany+of%3Bsdk-experiment`

### 23. Scores of the run.

![Scores of the run.](23-scores.png)

`/project/llm-observability/scores`

### 24. A judge trace, kept apart from the arm numbers.

![A judge trace, kept apart from the arm numbers.](24-judge-trace.png)

`/project/llm-observability/traces/bf491c7bd5839949bcab5c4e00022638`

## 한국어

### 01. 프로젝트 홈 대시보드. Model costs에 LLM 모델과 함께 검색 요금 모델(exa-search-auto, anthropic-web-search)이 나옵니다.

![프로젝트 홈 대시보드. Model costs에 LLM 모델과 함께 검색 요금 모델(exa-search-auto, anthropic-web-search)이 나옵니다.](01-home.png)

`/project/llm-observability`

### 02. 기본 제공 Cost Dashboard. 모델별 비용 추이에 검색 요금이 같이 잡힙니다.

![기본 제공 Cost Dashboard. 모델별 비용 추이에 검색 요금이 같이 잡힙니다.](02-cost-dashboard.png)

`/project/llm-observability/dashboards/cmawoi7yd00aqad07f3why08w`

### 03. 기본 제공 Latency Dashboard. generation별 지연 분포.

![기본 제공 Latency Dashboard. generation별 지연 분포.](03-latency-dashboard.png)

`/project/llm-observability/dashboards/cmawk4ywj00jmad072jn7s0ru`

### 04. 02-models.py가 등록한 검색 요금 모델 정의(요청당 가격).

![02-models.py가 등록한 검색 요금 모델 정의(요청당 가격).](04-model-definitions.png)

`/project/llm-observability/settings/models`

### 05. 데이터셋 search-bench-v1 (60문항).

![데이터셋 search-bench-v1 (60문항).](05-datasets.png)

`/project/llm-observability/datasets?pageIndex=0&pageSize=50`

### 06. 데이터셋 item: 질문(input), 정답·별칭(expected_output), 출처(metadata).

![데이터셋 item: 질문(input), 정답·별칭(expected_output), 출처(metadata).](06-dataset-items.png)

`/project/llm-observability/datasets/cmxlq227a000snu404xhko7os/items`

### 07. 데이터셋의 Experiments 탭: arm × 반복 12개 실행.

![데이터셋의 Experiments 탭: arm × 반복 12개 실행.](07-dataset-experiments.png)

`/project/llm-observability/experiments`

### 08. Experiments 화면: 실행별 평균 지연, 총비용, 점수 평균.

![Experiments 화면: 실행별 평균 지연, 총비용, 점수 평균.](08-experiments.png)

`/project/llm-observability/experiments`

### 09. 실험 비교: sb-bench-A1-r1(baseline) 대 C1. 문항별 점수와 요약(평균, 개선·악화 수).

![실험 비교: sb-bench-A1-r1(baseline) 대 C1. 문항별 점수와 요약(평균, 개선·악화 수).](09-experiment-A1-vs-C1.png)

`/project/llm-observability/experiments/results?baseline=b2e8fdc248f814bf&c=9663b303fc394bc2`

### 10. 실험 비교: A1 baseline 대 C1, A2, A0를 한 화면에.

![실험 비교: A1 baseline 대 C1, A2, A0를 한 화면에.](10-experiment-compare-all.png)

`/project/llm-observability/experiments/results?baseline=b2e8fdc248f814bf&c=9663b303fc394bc2&c=e5e050f6ab24ccfc&c=4474b196b9aa09ae`

### 11. R-01 — A0 검색 없음: LLM 1턴, 검색 없음.

![R-01 — A0 검색 없음: LLM 1턴, 검색 없음.](11-trace-A0.png)

`/project/llm-observability/traces/200dedd0054167366ec6d9f93fce9437`

### 12. R-01 — A1 Exa highlights: LLM 턴, search tool, search-fee.

![R-01 — A1 Exa highlights: LLM 턴, search tool, search-fee.](12-trace-A1.png)

`/project/llm-observability/traces/bb894f601d0bd1bb4ac3a40014d0a419`

### 13. A1의 search tool observation: 질의, 결과(highlights), engine_ms·vendor_cost_usd 메타데이터.

![A1의 search tool observation: 질의, 결과(highlights), engine_ms·vendor_cost_usd 메타데이터.](13-trace-A1-search.png)

`/project/llm-observability/traces/bb894f601d0bd1bb4ac3a40014d0a419?observation=6f17d3cbc91bbba9`

### 14. A1의 search-fee generation: usage requests=1 → Langfuse가 $0.007로 계산.

![A1의 search-fee generation: usage requests=1 → Langfuse가 $0.007로 계산.](14-trace-A1-fee.png)

`/project/llm-observability/traces/bb894f601d0bd1bb4ac3a40014d0a419?observation=39f899d3dfd9b8dc`

### 15. A1 Timeline: LLM 턴 → Exa 검색 → LLM 턴. 클라이언트 tool이라 LLM을 한 번 더 부릅니다.

![A1 Timeline: LLM 턴 → Exa 검색 → LLM 턴. 클라이언트 tool이라 LLM을 한 번 더 부릅니다.](15-trace-A1-timeline.png)

`/project/llm-observability/traces/bb894f601d0bd1bb4ac3a40014d0a419?view=timeline`

### 16. R-01 — A2 Exa 본문(4,000자).

![R-01 — A2 Exa 본문(4,000자).](16-trace-A2.png)

`/project/llm-observability/traces/6f7352f8bb0f8d2e380732c6f6f1c285`

### 17. A2의 두 번째 LLM 턴: 본문이 들어가 입력 토큰이 커집니다.

![A2의 두 번째 LLM 턴: 본문이 들어가 입력 토큰이 커집니다.](17-trace-A2-llm.png)

`/project/llm-observability/traces/6f7352f8bb0f8d2e380732c6f6f1c285?observation=1fa65d65c9acb636`

### 18. R-01 — C1 Claude 웹 검색: 검색이 LLM 호출 안에서 일어납니다.

![R-01 — C1 Claude 웹 검색: 검색이 LLM 호출 안에서 일어납니다.](18-trace-C1.png)

`/project/llm-observability/traces/fa16e230bcd9ac0a711a9f44bf852c85`

### 19. C1 Timeline: 검색이 LLM 호출 한 번 안에서 끝납니다.

![C1 Timeline: 검색이 LLM 호출 한 번 안에서 끝납니다.](19-trace-C1-timeline.png)

`/project/llm-observability/traces/fa16e230bcd9ac0a711a9f44bf852c85?view=timeline`

### 20. C1의 LLM 턴: 서버 쪽 검색 결과가 입력 토큰으로 과금됩니다.

![C1의 LLM 턴: 서버 쪽 검색 결과가 입력 토큰으로 과금됩니다.](20-trace-C1-llm.png)

`/project/llm-observability/traces/fa16e230bcd9ac0a711a9f44bf852c85?observation=e2f1cb4d9f22116c`

### 21. C1의 search-fee: web_search_requests 수 × $0.01.

![C1의 search-fee: web_search_requests 수 × $0.01.](21-trace-C1-fee.png)

`/project/llm-observability/traces/fa16e230bcd9ac0a711a9f44bf852c85?observation=8733d3173ea59576`

### 22. Tracing 목록(환경 sdk-experiment = 본 실행): arm·bucket·rep 태그, 비용, 지연.

![Tracing 목록(환경 sdk-experiment = 본 실행): arm·bucket·rep 태그, 비용, 지연.](22-traces.png)

`/project/llm-observability/traces?filter=isRootObservation%3Bboolean%3B%3B%3D%3Btrue%2Cenvironment%3BstringOptions%3B%3Bany+of%3Bsdk-experiment`

### 23. Scores: correct, judge_correct, citation_valid, grounded.

![Scores: correct, judge_correct, citation_valid, grounded.](23-scores.png)

`/project/llm-observability/scores`

### 24. 채점 trace(search-bench-judge): 채점 비용은 arm 수치와 분리됩니다.

![채점 trace(search-bench-judge): 채점 비용은 arm 수치와 분리됩니다.](24-judge-trace.png)

`/project/llm-observability/traces/bf491c7bd5839949bcab5c4e00022638`
