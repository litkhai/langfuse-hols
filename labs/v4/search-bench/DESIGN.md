# Design — `labs/v4/search-bench/`: Exa vs 일반 웹 검색, Langfuse로 속도·정확도·비용 비교

> 상태: **설계 승인 (2026-12-13), 구현 중 — #138**. 실행 결과의 권위 있는 기록은 README와 `results/`입니다. 이 문서는 설계 근거로 남깁니다. 구현하면서 바뀐 점은 `(구현)` 표시로 적었습니다.
> 스택: 공유 [`_base/`](https://github.com/litkhai/langfuse-hols/tree/main/_base) v4 트랙, 로컬 Docker. Langfuse 4.56.0 / Python SDK 4.17.0 / ClickHouse 26.8.22.13 (`_base/v4/versions.env`, `_base/v4/requirements.txt` 기준, 2026-12-13). 운영 중인 sais Langfuse는 쓰지 않습니다.
> 가격·API 형태 출처: 2026-12-13에 공개 페이지에서 확인했습니다(§11). 실행 직전에 한 번 더 확인하고, 다르면 이 문서를 고칩니다.

---

## 1. 질문과 판정 규칙

**랩이 답할 질문:** 같은 에이전트 워크로드(같은 모델, 같은 프롬프트, 같은 질문, 같은 검색 횟수 상한)를 검색 엔진만 바꿔서 돌렸을 때, Exa가 일반 웹 검색보다 **속도·정확도·비용 세 가지 모두에서** 우월한가?

**판정 규칙 (실행 전에 고정):**

| 지표 | "Exa가 우월"의 조건 | 검정 |
|---|---|---|
| 정확도 | 질문별 정답 여부(paired)에서 Exa가 유의하게 높음 | McNemar, p < 0.05 |
| 속도 | 질문별 end-to-end 지연(반복 평균)이 유의하게 낮음 | Wilcoxon signed-rank, p < 0.05 |
| 비용 | 질문당 총비용과 **정답 1건당 비용**이 모두 유의하게 낮음 | Wilcoxon signed-rank (질문당), 부트스트랩 CI (정답당) |
| 신뢰성 (보조) | 실패율(429·타임아웃·fetch 실패)이 높지 않음 | 비율 비교, 판정에는 쓰지 않고 보고만 |

- 세 지표 모두 조건을 만족해야 **"전부 우월"**입니다. 하나라도 유의하지 않으면 **"트레이드오프"**로 쓰고, 어느 지표에서 얼마나 차이 나는지 표와 Pareto 그림(비용 × 정확도)으로 보여 줍니다.
- (구현, 2026-12-13) Brave 키를 쓸 수 없어 B1·B2는 실행하지 않습니다(코드는 남김). 측정 구성은 **A0 · A1 · A2 · C1**이고, 일반 웹 검색 기준선은 **C1**입니다. 브라우저로 구글을 자동 검색하는 방식은 봇 차단·약관·측정 공정성 때문에 쓰지 않습니다.
- (설계 당시) 비교 기준선은 두 개입니다. **B2 (Brave 검색 + 페이지 fetch)**는 직접 만드는 일반 검색 파이프라인이고, **C1 (Claude 내장 web search)**는 모델 벤더의 기본 검색입니다. Exa 쪽 대표 arm은 **A1**입니다.

## 2. 비교 대상 (arms)

모든 arm은 같은 모델, 같은 시스템 프롬프트, 질문당 **검색 최대 3회**, 결과 **5건**을 씁니다.

| Arm | 검색 엔진·방식 | 모델에 들어가는 내용 | 의도 |
|---|---|---|---|
| **A0** closed-book | 검색 없음 | 질문만 | 정확도 하한, 비용 하한. 검색이 실제로 무엇을 더하는지 확인 |
| **A1** exa-highlights | Exa `/search`, `type: auto`, `numResults: 5`, `contents.highlights` | 결과별 highlights | **Exa 대표 arm.** 짧은 근거로 토큰 절감을 노리는 방식 |
| **A2** exa-text | Exa `/search`, `type: auto`, `numResults: 5`, `contents.text.maxCharacters: 4000` | 결과별 본문 최대 4,000자 | B2와 같은 양의 본문을 줬을 때 비교 |
| **B1** brave-snippet | Brave Web Search, `count: 5` | 제목·URL·스니펫 | 가장 싼 일반 검색 |
| **B2** brave-fetch | Brave Web Search + 상위 5개 URL 직접 fetch + 본문 추출 → 최대 4,000자 | 결과별 본문 최대 4,000자 | **일반 검색 대표 arm.** 실제 서비스에서 흔한 "검색 + 크롤링" 파이프라인 |
| **C1** claude-web-search | Anthropic 서버 도구 `web_search` (`max_uses: 3`) | 벤더가 넣는 검색 결과 | 벤더 내장 검색 기준선 |

- A1·A2·B1·B2는 **같은 tool 스키마**를 모델에 노출합니다: `search(query) → [{title, url, content}]`. 뒤의 엔진만 바뀌므로 모델 입장에서 인터페이스가 같습니다.
- C1은 서버 도구라 인터페이스가 다릅니다. 표에는 "벤더 기본값" 기준선으로 따로 표시합니다.
- B2 본문 추출기는 한 가지로 고정하고(예: `trafilatura`, 버전 고정), 추출 실패도 결과의 일부로 기록합니다. 추출기 선택이 B2 결과에 영향을 준다는 점은 §9에 적습니다.
- 범위 밖 (원하면 추가 arm으로 확장): Exa `/answer`, Exa `deep`, Brave Answers, Google/Bing 계열, OpenAI 검색.

## 3. 워크로드: 질문 세트

`search-bench-v1` Langfuse dataset 하나에 **60문항**을 넣습니다. 모두 직접 작성하고, 출처 URL과 확인 날짜를 붙입니다. 공개 벤치마크를 그대로 복사하지 않으므로 라이선스 문제가 없습니다.

| Bucket | 문항 수 | 내용 | 정답 형태 | 노리는 차이 |
|---|---|---|---|---|
| **F** factual | 15 | 한 페이지에서 확인되는 사실 (영어) | 짧은 답 + 별칭 목록 | 기본 검색 품질 |
| **M** multi-hop | 15 | 두 출처를 합쳐야 나오는 답 (영어) | 짧은 답 / 숫자(허용 오차) | 검색 재시도, 질의 재작성 |
| **R** recent | 15 | 모델 학습 이후(2026년) 공개된 사실. 공식 릴리스 노트·changelog 기반 (예: 오픈소스 DB·관측 도구의 버전·날짜·기능) | 짧은 답, `as_of` 날짜 | closed-book이 틀릴 수밖에 없는 문항. 신선도·인덱스 반영 속도 |
| **K** korean | 15 | 한국어 질문, 한국어 공개 출처 (공공기관 발표, 국내 기술 블로그 등) | 짧은 답 + 별칭 | 한국어 웹 커버리지 |
| *(선택, 구현 안 함)* **D** discovery | 10 | "X를 다룬 자료 3개를 찾아라" 형태 | 정답 없음. 관련성·URL 유효성으로 채점 | Exa가 내세우는 의미 검색. **메인 정확도 집계에는 넣지 않음** |

Dataset item 형식:

```json
{
  "input":    {"question": "...", "lang": "en|ko", "bucket": "F|M|R|K|D"},
  "expected_output": {"answer": "...", "aliases": ["..."], "numeric_tolerance": null},
  "metadata": {"qid": "R-07", "source_url": "https://...", "as_of": "2026-12-13"}
}
```

- 고객사·고객 시스템 관련 질문은 넣지 않습니다(공개 레포).
- 정답이 바뀔 수 있는 R·K 문항은 실행 당일 `source_url`을 다시 열어 확인하고, 바뀌었으면 문항을 고칩니다.

## 4. 에이전트 루프 (모든 arm 공통)

```
system: 웹 검색 도구로 근거를 찾아 답하라. 검색은 최대 3회.
        마지막 줄 형식: ANSWER: <답>   SOURCES: <url1>, <url2>
loop (최대 4 LLM 턴):
  LLM 호출 → tool_use 있으면 search 실행 → 결과를 tool_result로 붙임 → 다음 턴
  검색 3회를 넘기면 tool 결과 대신 "검색 한도 초과, 지금 답하라" 반환
```

- 모델: `claude-haiku-4-5` (레포의 v4 랩이 쓰는 모델이고, Langfuse 기본 가격표에 있음: 입력 $1/M, 출력 $5/M, Langfuse 4.56.0 가격표 2026-12-13). `max_tokens` 1024 고정. (구현) `anthropic` 1.12.1의 `Messages.create`에는 `temperature` 인자가 없어 API 기본 샘플링을 씁니다 — 반복 3회가 그 흔들림을 평균합니다.
- 선택 확장: 더 큰 모델 하나로 A1·B2·C1만 다시 돌려, 모델 크기에 따라 결론이 바뀌는지 확인.
- 반복: 문항당 **3회** (검색 결과와 모델 출력의 흔들림을 평균).
- 실행 순서: 문항마다 6개 arm을 **무작위 순서로 번갈아** 실행합니다. 시간대에 따른 API 지연 변화가 한 arm에 몰리지 않게 하기 위해서입니다. 동시 실행은 2개.
- 첫 5문항은 워밍업으로 한 번 돌리고 버립니다(연결·캐시 준비). 실행 위치(서울, 로컬 MacBook)와 네트워크를 결과에 적습니다.

## 5. Langfuse 계측 설계

### 5.1 Trace 구조 (문항 × arm × 반복 = trace 1개)

```
trace  name=search-bench  (root, as_type=agent)
│  tags:     lab:search-bench, arm:A1, bucket:R, rep:2
│  metadata: qid, engine, engine_params, git_sha, run_id
├─ generation  llm-turn-1     model=claude-haiku-4-5   usage in/out → Langfuse가 비용 계산
├─ tool        search         input=query  output=결과 요약(url, 길이)
│     metadata: engine_request_id, engine_latency_ms, exa queue ms, result_count,
│               content_chars, vendor_cost_usd (Exa costDollars.total)
│  └─ generation search-fee   model=exa-search-auto   usage {requests:1, pages:5}   ← 비용 운반용 (§5.3)
├─ tool        fetch × 5      (B2만) url, http_status, bytes, extracted_chars, ms, level=ERROR on failure
├─ generation  llm-turn-2 …
└─ generation  llm-final      output = ANSWER/SOURCES
scores: correct, judge_correct, citation_valid, grounded, (human_correct)
```

- 실험 실행은 SDK의 `dataset.run_experiment()`를 씁니다(`labs/v4/langfuse-eval/04-experiments.py`와 같은 방식). run 이름은 `search-bench-<arm>-<YYYYMMDD>`이고 arm마다 dataset run이 하나씩 생깁니다. Langfuse UI의 dataset run 비교 화면에서 같은 문항을 arm별로 나란히 볼 수 있습니다.
- C1은 검색이 서버 쪽에서 일어나므로 tool observation을 직접 만들 수 없습니다. 응답의 `server_tool_use` 블록과 `usage.server_tool_use.web_search_requests`를 읽어 tool observation을 사후에 기록합니다. 지연 시간은 LLM 호출 시간에 포함됩니다(분리 불가, §9).

### 5.2 지표별 출처

| 지표 | Langfuse에서 어디 | 계산 |
|---|---|---|
| end-to-end 지연 | trace duration (root observation) | 문항별 3회 평균 → p50 / p95 |
| 검색 지연 | `tool:search` observation duration | 검색 1회당 p50 / p95, 문항당 합 |
| fetch 지연 (B2) | `tool:fetch` observation duration | 문항당 합 |
| LLM 지연 | generation duration 합 | 문항당 합 |
| LLM 비용 | generation `cost_details` (Langfuse 가격표로 계산) | 문항당 합 |
| 검색 비용 | `search-fee` generation `cost_details` (§5.3) | 문항당 합 |
| 검색이 늘린 입력 토큰 | generation `usage_details.input` − A0 같은 문항의 값 | 문항당 |
| 정확도 | score `correct` (code) / `judge_correct` (LLM) | arm별 비율 + Wilson 95% CI |
| 근거 품질 | score `citation_valid`, `grounded` | arm별 비율 |
| 실패율 | `level = 'ERROR'` observation 수 | arm별 비율 |

### 5.3 검색 비용을 Langfuse에 넣는 방법 (실행 첫 단계에서 확정)

Langfuse 문서에는 서로 다른 두 문장이 있습니다(2026-12-13 확인). 하나는 `usage_details` / `cost_details`를 어떤 observation 타입에도 넣을 수 있다고 하고, 다른 하나(Troubleshooting)는 generation과 embedding만 비용을 추적한다고 합니다. 그래서 **probe 단계(04)에서 실제 서버로 확인하고** 방법을 고릅니다.

(구현) **probe 결과 (2026-12-13, Langfuse 4.56.0):** `tool` observation은 보낸 `usage_details`·`cost_details`를 둘 다 저장하지 않습니다(`events_core`에 빈 맵). 같은 model·usage를 `generation`에 보내면 가격이 계산됩니다(requests 0.007 + pages 5 × 0.001 = 0.012 USD). 그래서 1안으로 확정했습니다.

1. **우선안 (채택): Langfuse 커스텀 모델 가격.** Langfuse에 검색 "모델"을 등록합니다: `exa-search-auto` (요청당), `exa-contents` (페이지당, content type별), `brave-web-search` (요청당), `anthropic-web-search` (검색당). 그다음 검색마다 작은 `generation` observation(`search-fee`)에 `usage_details {requests, pages}`만 넣어 Langfuse가 비용을 계산하게 합니다. 가격을 바꾸면 이후 수집분에만 반영된다는 점(문서 기준)을 기록합니다.
2. **probe에서 `tool` observation에 `cost_details`가 집계되면:** 별도 generation 없이 tool observation에 직접 넣습니다. trace 구조가 더 깔끔해집니다.
3. **교차 확인:** Exa는 응답에 `costDollars.total`을 돌려줍니다(문서상 "추정값이며 청구서가 아님"). 이 값을 metadata `vendor_cost_usd`로 남겨, Langfuse가 계산한 비용과 차이를 보고합니다. Anthropic은 `web_search_requests` 횟수로 같은 확인을 합니다. 실행 전후 각 대시보드의 크레딧 잔액도 비교합니다.

### 5.4 평가 (scores)

| Score | 종류 | 방법 | 적용 bucket |
|---|---|---|---|
| `correct` | code evaluator | `ANSWER:` 추출 → 정규화 후 정답·별칭 일치, 숫자는 허용 오차 | F, M, R, K |
| `judge_correct` | LLM-as-judge (구현: `claude-sonnet-4-6`) | 질문·정답·답변만 보여 줌(arm 정보는 숨김). 0 / 0.5 / 1 | F, M, R, K (code가 못 잡는 표현 차이 보정) |
| `citation_valid` | code evaluator | SOURCES의 URL이 200을 돌려주고, 정답 문자열이 페이지 본문에 있는지 | 전체 |
| `grounded` | LLM-as-judge | 답이 그 trace에서 받은 검색 결과로 뒷받침되는지 | A1–C1 |
| `relevance` | LLM-as-judge | discovery 결과 3개의 관련성 0–2 | D만 |
| `human_correct` | annotation queue | 무작위 10% 표본을 사람이 채점 → judge와 일치율 보고 | 표본 |

- 메인 정확도는 `correct`와 `judge_correct`가 갈리면 `human_correct`, 없으면 `judge_correct`를 씁니다. 규칙을 실행 전에 고정합니다.
- judge 모델은 답변 모델과 같은 계열(Claude)입니다. 편향을 줄이려고 arm 정보를 숨기고, 짧은 답 문항은 code evaluator를 우선 쓰며, 사람 표본과의 일치율을 함께 보고합니다.

### 5.5 Langfuse에서 "탐지"하는 화면

- **Dataset run 비교 화면:** 같은 문항에서 arm별 답·비용·지연·점수를 나란히 봅니다. A1은 맞고 B2는 틀린 문항을 골라 원인(검색 결과 품질인지, 추출 실패인지)을 trace로 따라갑니다.
- **커스텀 대시보드:** tag `arm:*` 기준으로 문항당 비용, p95 지연, `correct` 평균, ERROR 수를 위젯으로 만듭니다. 대시보드를 API로 만들 수 있는지는 구현 때 확인하고, 안 되면 UI에서 만든 뒤 화면을 캡처합니다.
- **Trace 필터:** `level = ERROR`(fetch 403, 타임아웃, 429), 입력 토큰이 큰 trace 상위 10개로 비용 이상치를 찾습니다.
- 각 화면은 `captures/`에 스크린샷으로 남깁니다.

## 6. 분석 (ClickHouse SQL + 통계)

Langfuse v4는 observation을 ClickHouse `events_core`에, 점수를 `scores`에 저장합니다. 최종 표는 Langfuse UI가 아니라 ClickHouse에서 바로 뽑습니다(UI 숫자와 일치하는지도 확인합니다).

```sql
-- arm별 요약 (개념 스케치; 컬럼은 구현 때 events_core 스키마로 확인)
WITH t AS (
  SELECT trace_id,
         anyIf(arrayFirst(x -> startsWith(x,'arm:'), tags), parent_span_id = '') AS arm,
         maxIf(dateDiff('millisecond', start_time, end_time), parent_span_id = '') AS e2e_ms,
         sumIf(cost_details['total'], type = 'GENERATION' AND name != 'search-fee') AS llm_usd,
         sumIf(cost_details['total'], name = 'search-fee') AS search_usd,
         sumIf(usage_details['input'], type = 'GENERATION') AS in_tok,
         countIf(level = 'ERROR') AS errors
  FROM events_core FINAL
  WHERE has(tags, 'lab:search-bench') AND is_deleted = 0
  GROUP BY trace_id
)
SELECT arm, count() AS runs,
       quantile(0.5)(e2e_ms) AS p50_ms, quantile(0.95)(e2e_ms) AS p95_ms,
       avg(llm_usd + search_usd) AS usd_per_q, avg(search_usd) AS search_usd_per_q,
       avg(in_tok) AS in_tok_per_q, avg(errors > 0) AS fail_rate
FROM t GROUP BY arm ORDER BY arm;
```

- 정확도와 정답당 비용은 `scores` 테이블을 trace_id로 붙여 계산합니다.
- `08-stats.py`: 문항별 평균을 만든 뒤 A1 대 B2, A1 대 C1의 paired 검정(McNemar, Wilcoxon), 정답당 비용 부트스트랩 CI(1만 회), bucket별 분해, Pareto 그림을 만들고 판정 규칙(§1)을 그대로 적용해 `results/summary.md`를 씁니다.

### 결과 표 (실행 후 이 형태로 채움)

| Arm | 정확도 (95% CI) | p50 / p95 지연 | 문항당 비용 | 그중 검색 비용 | 정답당 비용 | 입력 토큰/문항 | 실패율 |
|---|---|---|---|---|---|---|---|
| A0 closed-book | | | | 0 | | | |
| A1 exa-highlights | | | | | | | |
| A2 exa-text | | | | | | | |
| B1 brave-snippet | | | | | | | |
| B2 brave-fetch | | | | | | | |
| C1 claude-web-search | | | | | | | |

그 아래에 bucket별(F/M/R/K) 정확도 표와 판정 한 줄이 붙습니다. 예: "A1은 B2 대비 정확도 +x pt (p=…), 지연 −y% (p=…), 정답당 비용 −z% (CI …) → 전부 우월 / 트레이드오프". 모든 수치에는 날짜와 조건(모델, 엔진 파라미터, 문항 수, 반복 수, 실행 위치)이 붙습니다.

## 7. 랩 파일 구성 (레포 관례에 맞춤)

```
labs/v4/search-bench/
├── README.md              # 이중 언어 (## English / ## 한국어), 검증 결과는 여기가 권위
├── DESIGN.md              # 이 문서
├── lab.yaml               # web: false (공개 여부는 나중에 결정)
├── questions.jsonl        # 60(+10) 문항, 출처·as_of 포함
├── lablib.py              # .env 로더, Langfuse 클라이언트, 엔진 어댑터(exa/brave/fetch), 에이전트 루프
├── 01-up.sh               # _base/bin/up.sh v4 + check.sh v4
├── 02-models.py           # 검색 엔진 커스텀 가격 등록 (공개 models API, 서버 OpenAPI로 형태 확인)
├── 03-dataset.py          # search-bench-v1 dataset 생성 (멱등)
├── 04-probe.py            # arm별 1회 실행 → 비용이 trace에 잡히는 방식 확정(§5.3), 응답 필드 기록
├── 05-run.py              # --arms A0,A1,... --reps 3 --concurrency 2, 무작위 교차 실행
├── 06-evaluate.py         # correct / citation_valid (code) + judge_correct / grounded (LLM)
├── 07-annotate.py         # 10% 표본을 annotation queue에 넣기 — (구현) 만들지 않음: 사람 채점 없이 judge를 코드 채점과 대조(98.3% 일치)
├── 08-compare.sql         # §6의 요약 쿼리들
├── 09-stats.py            # paired 검정, 부트스트랩, Pareto 그림 → results/summary.md
├── 10-captures.mjs        # Langfuse 화면 캡처 (dataset run 비교, 대시보드, trace)
├── 99-cleanup.py          # 이 랩의 dataset·trace·모델 정의 삭제 (스택은 유지)
├── results/               # summary.md, raw.csv, pareto.png
└── captures/
```

- 키: `EXA_API_KEY`, `BRAVE_SEARCH_API_KEY`를 git-ignore된 `_base/.env`에 추가합니다(`ANTHROPIC_API_KEY`는 이미 있는 자리). 값은 출력하지 않습니다.
- 키가 없으면 해당 arm은 건너뛰고 README에 "실행 안 함"으로 적습니다. 오프라인 모드는 두지 않습니다(이 랩은 실제 API 측정이 핵심).

## 8. 비용 견적 (추정)

**가정:** 60문항 × 3반복 = arm당 180 trace. 문항당 평균 검색 2회 → arm당 검색 360회.

| 항목 | 계산 | 추정 비용 |
|---|---|---|
| A1 Exa auto + highlights | 360 × $0.007 + 1,800 페이지 × $0.001 | 약 $4.3 |
| A2 Exa auto + text | 같은 방식 | 약 $4.3 |
| B1 Brave | 360 × $0.005 | 약 $1.8 |
| B2 Brave (+ fetch는 무료) | 360 × $0.005 | 약 $1.8 |
| C1 Claude web search | 360 × $0.010 | 약 $3.6 |
| (구현) 4개 arm 재견적 | A0 ≈ $0.1, A1 ≈ $5, A2 ≈ $7, C1 ≈ $5 (스모크 문항당 $0.028), 채점 ≈ $5 | **약 $22 (추정)** |
| LLM 토큰 (답변 + judge) | arm별 입력 토큰 1M–5M 가정, 총 약 18M 입력 + 소량 출력 | 약 $20–30 (모델 단가는 실행 전 Langfuse 가격표로 확정) |
| **합계** | | **약 $35–50 (추정)** |

- Exa Starter는 가입 시 $10 크레딧과 매월 $10 리셋, Brave는 플랜 페이지 기준 월 $5 무료 크레딧입니다(2026-12-13 공개 페이지. Brave 랜딩 페이지에는 "$20"으로 적혀 있어 서로 다름). A1+A2 ≈ $8.6, B1+B2 ≈ $3.6이라 무료 크레딧 안에 들어갈 가능성이 있지만, 확정은 아닙니다.
- 실행 전에 04-probe 결과로 문항당 실제 토큰을 보고 견적을 다시 내서 승인받습니다. 승인 전에는 05-run을 돌리지 않습니다.
- Cloud 서비스나 AWS 리소스는 쓰지 않습니다.

## 9. 결과를 흔드는 요인과 대응

| 요인 | 영향 | 대응 |
|---|---|---|
| B2 본문 추출기 품질 | B2 정확도·토큰이 추출기에 좌우됨 | 추출기 하나로 고정, 버전 기록, 추출 실패율 보고 |
| 차단·페이월 (403, JS 렌더링) | B2 fetch 실패 → 정확도 하락 | fetch 실패를 ERROR observation으로 남겨 실패율로 보고 |
| Exa 캐시 | 반복 실행 지연이 짧아질 수 있음 | 워밍업 버림, `/contents` 응답의 `statuses.source`(cached/crawled) 기록 가능하면 기록 |
| C1 지연 분리 불가 | 검색 시간이 LLM 시간에 섞임 | end-to-end만 비교, 분해 표에서는 "분리 불가"로 표시 |
| C1 인터페이스 차이 | 같은 tool 스키마가 아님 | 벤더 기본값 기준선으로 분리 표기 |
| 같은 계열 judge | 채점 편향 | arm 숨김, code evaluator 우선, 사람 10% 표본 일치율 |
| 시간대별 API 지연 | 특정 arm에 불리 | 문항마다 arm 순서 무작위 교차 |
| 지역 (서울 → 미국 API) | 절대 지연값이 지역에 좌우 | 실행 위치 명시, 상대 비교 위주로 해석 |
| 문항 수 60 | 작은 차이는 유의하지 않을 수 있음 | CI와 p값을 그대로 보고. "유의하지 않음"도 결과로 씀 |
| 정답 변동 (R, K) | 정답이 실행 중 바뀜 | 실행 당일 출처 재확인, `as_of` 기록 |

## 10. 완료 조건

- 6개 arm × 60문항 × 3반복이 끝났고, 실패한 run은 원인과 함께 표에 남았다.
- §6 결과 표와 bucket별 표, 판정 한 줄이 `results/summary.md`와 README에 들어갔다. 수치마다 날짜·조건이 붙었다.
- Langfuse가 계산한 비용과 벤더가 보고한 비용(Exa `costDollars`, Anthropic 검색 횟수)의 차이가 보고됐다.
- 화면 캡처(dataset run 비교, 대시보드, 대표 trace 2개)가 `captures/`에 있다.
- 99-cleanup으로 이 랩의 dataset·trace·모델 정의를 지웠고, 남긴 것이 있으면 적었다.
- README의 "Verified on" 줄은 실제로 끝까지 돌린 버전만 적는다.

## 11. 출처 (2026-12-13 확인)

- Exa: https://exa.ai/pricing, https://docs.exa.ai/reference/search, https://docs.exa.ai/reference/get-contents — `POST /search`, `x-api-key`, `type` (auto/lite/deep 등), `numResults` (최대 100), `contents.text/highlights/summary`, 응답 `costDollars`, `requestId`. `/search` auto는 10건까지 $7/1k 요청, contents는 content type별 $1/1k 페이지.
- Brave: https://api-dashboard.search.brave.com/app/plans — Search $5.00/1k 요청, 50 rps, 월 무료 크레딧. 헤더 `X-Subscription-Token`.
- Anthropic web search: https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool — $10/1k 검색 + 검색 결과는 입력 토큰으로 과금, `usage.server_tool_use.web_search_requests`, `max_uses`.
- Langfuse 비용: https://langfuse.com/docs/observability/features/token-and-cost-tracking — 수집된 비용이 추론 비용보다 우선. 비-generation 타입의 비용 집계는 문서 내 서술이 엇갈려 probe로 확인(§5.3).

## 12. 결정이 필요한 것

1. arm 6개 그대로 갈지 (줄이면 A1 · B2 · C1 + A0 네 개가 최소 구성)
2. 질문 세트 구성 (60문항 F/M/R/K + 선택 D 10문항, 한국어 bucket 포함)
3. 반복 3회, 모델 `claude-haiku-4-5`
4. 예산 약 $35–50 (추정, probe 후 재견적)
5. 키: `EXA_API_KEY`, `BRAVE_SEARCH_API_KEY` 발급과 보관 위치

## 13. v2 (#140) — 설계 보완 (2026-12-13, 실행 전 확정)

v1 결과를 다시 읽고 찾은 약점과 v2에서 바꾼 것입니다. 결과는 [REPORT.md](REPORT.md)에 있습니다.

| v1의 약점 | v2 변경 |
|---|---|
| 기준선 C1이 엔진과 통합 방식(클라이언트 도구 대 서버 도구)을 동시에 바꿈 | B1 Brave를 A1과 같은 클라이언트 루프로 실행. A1 대 B1 = 엔진만 다름. 클라이언트 arm 두 개(A1, B1)를 C1과 비교해 통합 방식의 영향을 가늠(B1 대 C1은 엔진도 다름) |
| 질문을 Claude 웹 검색을 쓰는 Claude 에이전트가 작성 → 선택 편향, 천장 효과 | SimpleQA(OpenAI simple-evals, MIT) 300문항 추가, 시드 140, sha256 확인 다운로드 |
| 갈린 문항 3 대 1, 검출력 부족 | 360문항 × 2회. "차이 없음"이 아니라 "차이를 검출하지 못함"으로 표기 |
| C1이 `web_search_20250305`만 | C2 `web_search_20260318`(dynamic filtering) 추가 |
| 비용 결론이 토큰 가격에 의존 | 모든 arm을 `claude-haiku-5-5`로 통일(dynamic filtering은 4.6 이상 필요), v1과 비용 구성 비교 |

추가 규칙:

- 벤치마크 정답 유출 방지: 모든 arm에서 `huggingface.co`, `kaggle.com`, `openaipublic.blob.core.windows.net` 차단
  (Exa `excludeDomains`, Brave는 10건 받아 거른 뒤 5건, C1/C2 `blocked_domains`). 실행 뒤 근거에서 벤치마크 이름·미러를 검색.
- 판정 규칙: 문항 단위 정답 = 2회 평균 `judge_correct` > 0.5 (`09-stats.py --majority mean`), 점수 평균에 대한 Wilcoxon을 함께 보고.
- 설정은 `v2.env`(`SB_MODEL`, `SB_DATASET`, `SB_MAX_TOKENS` 4096, `SB_BLOCKED_DOMAINS`). haiku-5-5의 thinking이 짧은 `max_tokens`를
  다 쓰지 않도록 grounded 채점은 `claude-haiku-4-5`로 유지(`SB_GROUNDED_MODEL`).
- 견적(추정): 스모크 실행 기준 arm 약 $33 + 채점 약 $10. 실제: arm $29.88 + 채점 $5.07.
