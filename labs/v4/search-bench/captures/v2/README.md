# search-bench v2 — Langfuse captures (run `v2`)

[English](#english) | [한국어](#한국어)

Chromium 1440 × 900 (wide tables 2,000–2,400), light theme, UTC, full page; Langfuse 4.56.0. Representative question: **S-003** (SimpleQA; every arm right in repetition 1, C2 searched from code execution), picked by `10-captures.py --variant v2`.

## English

### 01. Project home: Model costs lists claude-haiku-5-5 and the three search fee models.

![Project home: Model costs lists claude-haiku-5-5 and the three search fee models.](01-home.png)

`/project/llm-observability`

### 02. Cost Dashboard: cost per model; in v2 search fees outweigh token cost.

![Cost Dashboard: cost per model; in v2 search fees outweigh token cost.](02-cost-dashboard.png)

`/project/llm-observability/dashboards/cmawoi7yd00aqad07f3why08w`

### 03. Latency Dashboard: latency per generation (LLM turns and search-fee).

![Latency Dashboard: latency per generation (LLM turns and search-fee).](03-latency-dashboard.png)

`/project/llm-observability/dashboards/cmawk4ywj00jmad072jn7s0ru`

### 04. Fee model definitions: exa $0.007, brave $0.005, anthropic $0.01 per request.

![Fee model definitions: exa $0.007, brave $0.005, anthropic $0.01 per request.](04-model-definitions.png)

`/project/llm-observability/settings/models`

### 05. Dataset search-bench-v2: the 60 v1 questions + 300 SimpleQA.

![Dataset search-bench-v2: the 60 v1 questions + 300 SimpleQA.](05-datasets.png)

`/project/llm-observability/datasets?pageIndex=0&pageSize=50`

### 06. v2 dataset items: SimpleQA questions are bucket S, with source row and topic in metadata.

![v2 dataset items: SimpleQA questions are bucket S, with source row and topic in metadata.](06-dataset-items.png)

`/project/llm-observability/datasets/cmxltnja901o3nu40txg7o28p/items`

### 07. Experiments: the 8 v2 runs (4 arms x 2 repetitions) with latency, cost and scores.

![Experiments: the 8 v2 runs (4 arms x 2 repetitions) with latency, cost and scores.](07-experiments.png)

`/project/llm-observability/experiments`

### 08. Experiment comparison: A1 (Exa) baseline against B1 (Brave), C1 and C2.

![Experiment comparison: A1 (Exa) baseline against B1 (Brave), C1 and C2.](08-experiment-compare.png)

`/project/llm-observability/experiments/results?baseline=16d1199393f128e9&c=e1ec30cc96172d84&c=860ba9d413fc207c&c=a9369cc67765aaa4`

### 09. Engine only: A1 (Exa) against B1 (Brave), same loop, prompt and result count.

![Engine only: A1 (Exa) against B1 (Brave), same loop, prompt and result count.](09-experiment-A1-vs-B1.png)

`/project/llm-observability/experiments/results?baseline=16d1199393f128e9&c=e1ec30cc96172d84`

### 10. Integration pattern: B1 (client tool) against C1 (server tool).

![Integration pattern: B1 (client tool) against C1 (server tool).](10-experiment-B1-vs-C1.png)

`/project/llm-observability/experiments/results?baseline=e1ec30cc96172d84&c=860ba9d413fc207c`

### 11. Tool version: C1 (web_search_20250305) against C2 (web_search_20260318).

![Tool version: C1 (web_search_20250305) against C2 (web_search_20260318).](11-experiment-C1-vs-C2.png)

`/project/llm-observability/experiments/results?baseline=860ba9d413fc207c&c=a9369cc67765aaa4`

### 12. Dataset item sb2-S-003: the runs of this question (arm x repetition).

![Dataset item sb2-S-003: the runs of this question (arm x repetition).](12-dataset-item.png)

`/project/llm-observability/datasets/cmxltnja901o3nu40txg7o28p/items/sb2-S-003`

### 13. S-003 — A1 Exa highlights: LLM turn, search tool, search-fee, LLM turn.

![S-003 — A1 Exa highlights: LLM turn, search tool, search-fee, LLM turn.](13-trace-A1.png)

`/project/llm-observability/traces/9a0cfdc1c3d75ce389209471a26cfe5c`

### 14. A1 search tool: Exa highlights, engine latency, vendor cost.

![A1 search tool: Exa highlights, engine latency, vendor cost.](14-trace-A1-search.png)

`/project/llm-observability/traces/9a0cfdc1c3d75ce389209471a26cfe5c?observation=422ac8313635184f`

### 15. A1 search-fee generation: requests = 1 -> $0.007.

![A1 search-fee generation: requests = 1 -> $0.007.](15-trace-A1-fee.png)

`/project/llm-observability/traces/9a0cfdc1c3d75ce389209471a26cfe5c?observation=937a3cca13290825`

### 16. A1 second LLM turn: the answer is written after the results enter the input.

![A1 second LLM turn: the answer is written after the results enter the input.](16-trace-A1-llm2.png)

`/project/llm-observability/traces/9a0cfdc1c3d75ce389209471a26cfe5c?observation=60d22f73fb85653c`

### 17. S-003 — A1 Exa: LLM turn, Exa search, LLM turn.

![S-003 — A1 Exa: LLM turn, Exa search, LLM turn.](17-trace-A1-timeline.png)

`/project/llm-observability/traces/9a0cfdc1c3d75ce389209471a26cfe5c?view=timeline`

### 18. S-003 — B1 Brave: the same client-tool loop as A1, only the engine differs.

![S-003 — B1 Brave: the same client-tool loop as A1, only the engine differs.](18-trace-B1.png)

`/project/llm-observability/traces/00d035f17cd1af15eb37f55bc4d4671c`

### 19. B1 search tool: five Brave results (title and description), engine latency.

![B1 search tool: five Brave results (title and description), engine latency.](19-trace-B1-search.png)

`/project/llm-observability/traces/00d035f17cd1af15eb37f55bc4d4671c?observation=d5f2fbb6e750e50a`

### 20. B1 search-fee generation: requests = 1 -> $0.005.

![B1 search-fee generation: requests = 1 -> $0.005.](20-trace-B1-fee.png)

`/project/llm-observability/traces/00d035f17cd1af15eb37f55bc4d4671c?observation=c7d970c643f4b6dd`

### 21. B1 timeline: the same shape as A1 (a search between two LLM turns).

![B1 timeline: the same shape as A1 (a search between two LLM turns).](21-trace-B1-timeline.png)

`/project/llm-observability/traces/00d035f17cd1af15eb37f55bc4d4671c?view=timeline`

### 22. S-003 — C1: one LLM turn holds the search; the search tool span is a record.

![S-003 — C1: one LLM turn holds the search; the search tool span is a record.](22-trace-C1.png)

`/project/llm-observability/traces/6bfa1ca7adfedf33eb14525b8d550c02`

### 23. C1 search tool: results the server returned (title, URL), tool_version.

![C1 search tool: results the server returned (title, URL), tool_version.](23-trace-C1-search.png)

`/project/llm-observability/traces/6bfa1ca7adfedf33eb14525b8d550c02?observation=2284d6aa34e76c83`

### 24. C1 LLM turn: server-side results are billed as input tokens.

![C1 LLM turn: server-side results are billed as input tokens.](24-trace-C1-llm.png)

`/project/llm-observability/traces/6bfa1ca7adfedf33eb14525b8d550c02?observation=230ab672c8295bb6`

### 25. C1 search-fee: web_search_requests x $0.01.

![C1 search-fee: web_search_requests x $0.01.](25-trace-C1-fee.png)

`/project/llm-observability/traces/6bfa1ca7adfedf33eb14525b8d550c02?observation=ca5a53d669e1b20c`

### 26. S-003 — C1 web_search_20250305: the search runs inside one LLM call.

![S-003 — C1 web_search_20250305: the search runs inside one LLM call.](26-trace-C1-timeline.png)

`/project/llm-observability/traces/6bfa1ca7adfedf33eb14525b8d550c02?view=timeline`

### 27. S-003 — C2 web_search_20260318: search_callers (direct, code execution) and code_execution_runs in the root metadata.

![S-003 — C2 web_search_20260318: search_callers (direct, code execution) and code_execution_runs in the root metadata.](27-trace-C2.png)

`/project/llm-observability/traces/b2f2c4e08589a08258b1f6cd697f95f6`

### 28. C2 LLM turn: input tokens (results still enter the input with dynamic filtering).

![C2 LLM turn: input tokens (results still enter the input with dynamic filtering).](28-trace-C2-llm.png)

`/project/llm-observability/traces/b2f2c4e08589a08258b1f6cd697f95f6?observation=bb4509b63ca321d9`

### 29. C2 search called from code execution: metadata caller = code_execution_20260120.

![C2 search called from code execution: metadata caller = code_execution_20260120.](29-trace-C2-search-code.png)

`/project/llm-observability/traces/b2f2c4e08589a08258b1f6cd697f95f6?observation=ad34c53065aa99e5`

### 30. C2 search-fee: searches x $0.01 (no extra charge for code execution).

![C2 search-fee: searches x $0.01 (no extra charge for code execution).](30-trace-C2-fee.png)

`/project/llm-observability/traces/b2f2c4e08589a08258b1f6cd697f95f6?observation=0b5af73758926c21`

### 31. C2 timeline.

![C2 timeline.](31-trace-C2-timeline.png)

`/project/llm-observability/traces/b2f2c4e08589a08258b1f6cd697f95f6?view=timeline`

### 32. F-08 — a C2 trace where one search failed with invalid_tool_input (it still answered).

![F-08 — a C2 trace where one search failed with invalid_tool_input (it still answered).](32-trace-C2-error.png)

`/project/llm-observability/traces/8c891a7742978cd2f65e5ba0353c8743`

### 33. Trace list filtered to the arm:B1 tag.

![Trace list filtered to the arm:B1 tag.](33-traces-arm-B1.png)

`/project/llm-observability/traces?filter=isRootObservation%3Bboolean%3B%3B%3D%3Btrue%2Cenvironment%3BstringOptions%3B%3Bany+of%3Bsdk-experiment%2CtraceTags%3BarrayOptions%3B%3Bany+of%3Barm%253AB1`

### 34. Trace list filtered to the arm:C2 tag.

![Trace list filtered to the arm:C2 tag.](34-traces-arm-C2.png)

`/project/llm-observability/traces?filter=isRootObservation%3Bboolean%3B%3B%3D%3Btrue%2Cenvironment%3BstringOptions%3B%3Bany+of%3Bsdk-experiment%2CtraceTags%3BarrayOptions%3B%3Bany+of%3Barm%253AC2`

### 35. Trace list filtered to bucket:S (SimpleQA).

![Trace list filtered to bucket:S (SimpleQA).](35-traces-bucket-S.png)

`/project/llm-observability/traces?filter=isRootObservation%3Bboolean%3B%3B%3D%3Btrue%2Cenvironment%3BstringOptions%3B%3Bany+of%3Bsdk-experiment%2CtraceTags%3BarrayOptions%3B%3Bany+of%3Bbucket%253AS`

### 36. Trace list (sdk-experiment): arm, bucket, rep tags, cost, latency.

![Trace list (sdk-experiment): arm, bucket, rep tags, cost, latency.](36-traces.png)

`/project/llm-observability/traces?filter=isRootObservation%3Bboolean%3B%3B%3D%3Btrue%2Cenvironment%3BstringOptions%3B%3Bany+of%3Bsdk-experiment`

### 37. Scores.

![Scores.](37-scores.png)

`/project/llm-observability/scores`

### 38. A judge trace (search-bench-judge).

![A judge trace (search-bench-judge).](38-judge-trace.png)

`/project/llm-observability/traces/6e97f9cc5670f0a58dbf5d9649537c11`

## 한국어

### 01. 프로젝트 홈. Model costs에 claude-haiku-5-5와 검색 요금 모델 세 개(exa, brave, anthropic)가 나옵니다.

![프로젝트 홈. Model costs에 claude-haiku-5-5와 검색 요금 모델 세 개(exa, brave, anthropic)가 나옵니다.](01-home.png)

`/project/llm-observability`

### 02. Cost Dashboard: 모델별 비용. v2에서는 검색 요금이 토큰 비용보다 큽니다.

![Cost Dashboard: 모델별 비용. v2에서는 검색 요금이 토큰 비용보다 큽니다.](02-cost-dashboard.png)

`/project/llm-observability/dashboards/cmawoi7yd00aqad07f3why08w`

### 03. Latency Dashboard: generation별 지연 분포(LLM 턴과 search-fee).

![Latency Dashboard: generation별 지연 분포(LLM 턴과 search-fee).](03-latency-dashboard.png)

`/project/llm-observability/dashboards/cmawk4ywj00jmad072jn7s0ru`

### 04. 검색 요금 모델 정의: exa $0.007, brave $0.005, anthropic $0.01 (요청당).

![검색 요금 모델 정의: exa $0.007, brave $0.005, anthropic $0.01 (요청당).](04-model-definitions.png)

`/project/llm-observability/settings/models`

### 05. 데이터셋 search-bench-v2: v1 60문항 + SimpleQA 300문항.

![데이터셋 search-bench-v2: v1 60문항 + SimpleQA 300문항.](05-datasets.png)

`/project/llm-observability/datasets?pageIndex=0&pageSize=50`

### 06. v2 데이터셋 item: SimpleQA 문항은 bucket S, metadata에 원본 행 번호와 주제.

![v2 데이터셋 item: SimpleQA 문항은 bucket S, metadata에 원본 행 번호와 주제.](06-dataset-items.png)

`/project/llm-observability/datasets/cmxltnja901o3nu40txg7o28p/items`

### 07. Experiments: v2 실행 8개(arm 4 × 반복 2)의 평균 지연, 총비용, 점수.

![Experiments: v2 실행 8개(arm 4 × 반복 2)의 평균 지연, 총비용, 점수.](07-experiments.png)

`/project/llm-observability/experiments`

### 08. 실험 비교: A1(Exa) baseline 대 B1(Brave), C1, C2.

![실험 비교: A1(Exa) baseline 대 B1(Brave), C1, C2.](08-experiment-compare.png)

`/project/llm-observability/experiments/results?baseline=16d1199393f128e9&c=e1ec30cc96172d84&c=860ba9d413fc207c&c=a9369cc67765aaa4`

### 09. 엔진만 다른 비교: A1(Exa) 대 B1(Brave). 루프·프롬프트·결과 수가 같습니다.

![엔진만 다른 비교: A1(Exa) 대 B1(Brave). 루프·프롬프트·결과 수가 같습니다.](09-experiment-A1-vs-B1.png)

`/project/llm-observability/experiments/results?baseline=16d1199393f128e9&c=e1ec30cc96172d84`

### 10. 통합 방식 비교: B1(클라이언트 도구) 대 C1(서버 도구).

![통합 방식 비교: B1(클라이언트 도구) 대 C1(서버 도구).](10-experiment-B1-vs-C1.png)

`/project/llm-observability/experiments/results?baseline=e1ec30cc96172d84&c=860ba9d413fc207c`

### 11. 도구 버전 비교: C1(web_search_20250305) 대 C2(web_search_20260318).

![도구 버전 비교: C1(web_search_20250305) 대 C2(web_search_20260318).](11-experiment-C1-vs-C2.png)

`/project/llm-observability/experiments/results?baseline=860ba9d413fc207c&c=a9369cc67765aaa4`

### 12. 데이터셋 item sb2-S-003: 이 문항의 실행 기록(arm × 반복).

![데이터셋 item sb2-S-003: 이 문항의 실행 기록(arm × 반복).](12-dataset-item.png)

`/project/llm-observability/datasets/cmxltnja901o3nu40txg7o28p/items/sb2-S-003`

### 13. S-003 — A1 Exa highlights: LLM 턴, search tool, search-fee, LLM 턴.

![S-003 — A1 Exa highlights: LLM 턴, search tool, search-fee, LLM 턴.](13-trace-A1.png)

`/project/llm-observability/traces/9a0cfdc1c3d75ce389209471a26cfe5c`

### 14. A1의 search tool: Exa highlights 결과, engine_ms, vendor_cost_usd.

![A1의 search tool: Exa highlights 결과, engine_ms, vendor_cost_usd.](14-trace-A1-search.png)

`/project/llm-observability/traces/9a0cfdc1c3d75ce389209471a26cfe5c?observation=422ac8313635184f`

### 15. A1의 search-fee generation: requests=1 → $0.007.

![A1의 search-fee generation: requests=1 → $0.007.](15-trace-A1-fee.png)

`/project/llm-observability/traces/9a0cfdc1c3d75ce389209471a26cfe5c?observation=937a3cca13290825`

### 16. A1의 두 번째 LLM 턴: 검색 결과가 입력에 들어간 뒤 답을 씁니다.

![A1의 두 번째 LLM 턴: 검색 결과가 입력에 들어간 뒤 답을 씁니다.](16-trace-A1-llm2.png)

`/project/llm-observability/traces/9a0cfdc1c3d75ce389209471a26cfe5c?observation=60d22f73fb85653c`

### 17. S-003 — A1 Exa: LLM 턴, Exa 검색, LLM 턴.

![S-003 — A1 Exa: LLM 턴, Exa 검색, LLM 턴.](17-trace-A1-timeline.png)

`/project/llm-observability/traces/9a0cfdc1c3d75ce389209471a26cfe5c?view=timeline`

### 18. S-003 — B1 Brave: A1과 같은 클라이언트 도구 루프, 엔진만 Brave.

![S-003 — B1 Brave: A1과 같은 클라이언트 도구 루프, 엔진만 Brave.](18-trace-B1.png)

`/project/llm-observability/traces/00d035f17cd1af15eb37f55bc4d4671c`

### 19. B1의 search tool: Brave 결과 5개(제목과 설명), engine_ms.

![B1의 search tool: Brave 결과 5개(제목과 설명), engine_ms.](19-trace-B1-search.png)

`/project/llm-observability/traces/00d035f17cd1af15eb37f55bc4d4671c?observation=d5f2fbb6e750e50a`

### 20. B1의 search-fee generation: requests=1 → $0.005.

![B1의 search-fee generation: requests=1 → $0.005.](20-trace-B1-fee.png)

`/project/llm-observability/traces/00d035f17cd1af15eb37f55bc4d4671c?observation=c7d970c643f4b6dd`

### 21. B1 Timeline: A1과 같은 모양(LLM 턴 2번 사이에 검색).

![B1 Timeline: A1과 같은 모양(LLM 턴 2번 사이에 검색).](21-trace-B1-timeline.png)

`/project/llm-observability/traces/00d035f17cd1af15eb37f55bc4d4671c?view=timeline`

### 22. S-003 — C1: LLM 턴 하나에 검색이 들어 있고 search tool은 기록용입니다.

![S-003 — C1: LLM 턴 하나에 검색이 들어 있고 search tool은 기록용입니다.](22-trace-C1.png)

`/project/llm-observability/traces/6bfa1ca7adfedf33eb14525b8d550c02`

### 23. C1의 search tool: 서버가 돌려준 결과(제목·URL), tool_version.

![C1의 search tool: 서버가 돌려준 결과(제목·URL), tool_version.](23-trace-C1-search.png)

`/project/llm-observability/traces/6bfa1ca7adfedf33eb14525b8d550c02?observation=2284d6aa34e76c83`

### 24. C1의 LLM 턴: 서버 검색 결과가 입력 토큰으로 잡힙니다.

![C1의 LLM 턴: 서버 검색 결과가 입력 토큰으로 잡힙니다.](24-trace-C1-llm.png)

`/project/llm-observability/traces/6bfa1ca7adfedf33eb14525b8d550c02?observation=230ab672c8295bb6`

### 25. C1의 search-fee: web_search_requests × $0.01.

![C1의 search-fee: web_search_requests × $0.01.](25-trace-C1-fee.png)

`/project/llm-observability/traces/6bfa1ca7adfedf33eb14525b8d550c02?observation=ca5a53d669e1b20c`

### 26. S-003 — C1 web_search_20250305: LLM 호출 한 번 안에서 검색.

![S-003 — C1 web_search_20250305: LLM 호출 한 번 안에서 검색.](26-trace-C1-timeline.png)

`/project/llm-observability/traces/6bfa1ca7adfedf33eb14525b8d550c02?view=timeline`

### 27. S-003 — C2 web_search_20260318: root 메타데이터의 search_callers(직접·코드 실행)와 code_execution_runs.

![S-003 — C2 web_search_20260318: root 메타데이터의 search_callers(직접·코드 실행)와 code_execution_runs.](27-trace-C2.png)

`/project/llm-observability/traces/b2f2c4e08589a08258b1f6cd697f95f6`

### 28. C2의 LLM 턴: 입력 토큰(동적 필터링이 있어도 결과가 입력으로 들어감).

![C2의 LLM 턴: 입력 토큰(동적 필터링이 있어도 결과가 입력으로 들어감).](28-trace-C2-llm.png)

`/project/llm-observability/traces/b2f2c4e08589a08258b1f6cd697f95f6?observation=bb4509b63ca321d9`

### 29. C2에서 코드 실행이 부른 검색: metadata caller = code_execution_20260120.

![C2에서 코드 실행이 부른 검색: metadata caller = code_execution_20260120.](29-trace-C2-search-code.png)

`/project/llm-observability/traces/b2f2c4e08589a08258b1f6cd697f95f6?observation=ad34c53065aa99e5`

### 30. C2의 search-fee: 검색 횟수 × $0.01 (코드 실행은 추가 요금 없음).

![C2의 search-fee: 검색 횟수 × $0.01 (코드 실행은 추가 요금 없음).](30-trace-C2-fee.png)

`/project/llm-observability/traces/b2f2c4e08589a08258b1f6cd697f95f6?observation=0b5af73758926c21`

### 31. C2 Timeline.

![C2 Timeline.](31-trace-C2-timeline.png)

`/project/llm-observability/traces/b2f2c4e08589a08258b1f6cd697f95f6?view=timeline`

### 32. F-08 — C2에서 검색 하나가 invalid_tool_input으로 실패한 trace(답은 냈음).

![F-08 — C2에서 검색 하나가 invalid_tool_input으로 실패한 trace(답은 냈음).](32-trace-C2-error.png)

`/project/llm-observability/traces/8c891a7742978cd2f65e5ba0353c8743`

### 33. Tracing 목록을 arm:B1 태그로 거른 화면.

![Tracing 목록을 arm:B1 태그로 거른 화면.](33-traces-arm-B1.png)

`/project/llm-observability/traces?filter=isRootObservation%3Bboolean%3B%3B%3D%3Btrue%2Cenvironment%3BstringOptions%3B%3Bany+of%3Bsdk-experiment%2CtraceTags%3BarrayOptions%3B%3Bany+of%3Barm%253AB1`

### 34. Tracing 목록을 arm:C2 태그로 거른 화면.

![Tracing 목록을 arm:C2 태그로 거른 화면.](34-traces-arm-C2.png)

`/project/llm-observability/traces?filter=isRootObservation%3Bboolean%3B%3B%3D%3Btrue%2Cenvironment%3BstringOptions%3B%3Bany+of%3Bsdk-experiment%2CtraceTags%3BarrayOptions%3B%3Bany+of%3Barm%253AC2`

### 35. Tracing 목록을 bucket:S(SimpleQA) 태그로 거른 화면.

![Tracing 목록을 bucket:S(SimpleQA) 태그로 거른 화면.](35-traces-bucket-S.png)

`/project/llm-observability/traces?filter=isRootObservation%3Bboolean%3B%3B%3D%3Btrue%2Cenvironment%3BstringOptions%3B%3Bany+of%3Bsdk-experiment%2CtraceTags%3BarrayOptions%3B%3Bany+of%3Bbucket%253AS`

### 36. Tracing 목록(sdk-experiment): arm·bucket·rep 태그, 비용, 지연.

![Tracing 목록(sdk-experiment): arm·bucket·rep 태그, 비용, 지연.](36-traces.png)

`/project/llm-observability/traces?filter=isRootObservation%3Bboolean%3B%3B%3D%3Btrue%2Cenvironment%3BstringOptions%3B%3Bany+of%3Bsdk-experiment`

### 37. Scores: correct, judge_correct, citation_valid, grounded.

![Scores: correct, judge_correct, citation_valid, grounded.](37-scores.png)

`/project/llm-observability/scores`

### 38. 채점 trace(search-bench-judge).

![채점 trace(search-bench-judge).](38-judge-trace.png)

`/project/llm-observability/traces/6e97f9cc5670f0a58dbf5d9649537c11`

## Vendor dashboards

Captured in the Exa and Brave consoles after the run (2026-12-13, about 14:00 UTC), Chrome 1398 x 732; workspace and account names are covered. 실행 뒤 Exa·Brave 콘솔에서 캡처했고 계정 이름은 가렸습니다.

### exa-1-usage-volume

Exa Usage (volume): 1,269 requests at capture time; Exa notes usage can lag by a few hours.

Exa Usage (Volume): 캡처 시점 1,269건. Exa 안내대로 집계가 몇 시간 늦습니다.

![Exa Usage (volume): 1,269 requests at capture time; Exa notes usage can lag by a few hours.](vendor/exa-1-usage-volume.png)

### exa-2-usage-spend

Exa Usage (spend): $8.88, with the same lag.

Exa Usage (Spend): $8.88, 같은 지연.

![Exa Usage (spend): $8.88, with the same lag.](vendor/exa-2-usage-spend.png)

### exa-3-request-history

Exa Request History: $0.0070 per request, auto, 5 results, duration.

Exa Request History: 요청마다 $0.0070, auto, 결과 5건, 걸린 시간.

![Exa Request History: $0.0070 per request, auto, 5 results, duration.](vendor/exa-3-request-history.png)

### exa-4-billing

Exa Billing: free tier and remaining balance.

Exa Billing: 무료 등급, 남은 잔액.

![Exa Billing: free tier and remaining balance.](vendor/exa-4-billing.png)

### exa-5-auto-price

Exa price card (Auto): $7 per 1,000 requests, +$1 beyond 10 results.

Exa 가격표(Auto): 1,000회당 $7, 결과 10건 초과분 $1.

![Exa price card (Auto): $7 per 1,000 requests, +$1 beyond 10 results.](vendor/exa-5-auto-price.png)

### brave-1-home

Brave dashboard: 808 requests, $4.04 this month (Langfuse's 807 plus one untraced key check).

Brave 대시보드: 이번 달 808건, $4.04 (Langfuse 807건 + trace 없는 키 확인 1건).

![Brave dashboard: 808 requests, $4.04 this month (Langfuse's 807 plus one untraced key check).](vendor/brave-1-home.png)

### brave-2-usage-analytics

Brave usage analytics: all requests on 2026-12-13.

Brave Usage analytics: 2026-12-13 하루에 몰린 요청.

![Brave usage analytics: all requests on 2026-12-13.](vendor/brave-2-usage-analytics.png)

### brave-3-usage-by-plan

Brave usage by plan: $4.04 of the $5 monthly credit.

Brave Usage by plan: 월 $5 크레딧 중 $4.04 사용.

![Brave usage by plan: $4.04 of the $5 monthly credit.](vendor/brave-3-usage-by-plan.png)

### brave-4-credits

Brave credits balance: $0.96 left.

Brave Credits balance: 남은 크레딧 $0.96.

![Brave credits balance: $0.96 left.](vendor/brave-4-credits.png)
