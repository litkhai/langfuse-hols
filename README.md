# Langfuse on ClickHouse Hands-on Labs

[English](#english) | [한국어](#한국어)

## English

Self-hosting Langfuse on ClickHouse (OSS and Enterprise tracks) and Langfuse's evaluation loop, with every result read back from Langfuse's ClickHouse tables.

> This repository was split out of [litkhai/clickhouse-hols](https://github.com/litkhai/clickhouse-hols) on the `pre-split-2026-10` tag, with history. The last version of these labs in the original repository: https://github.com/litkhai/clickhouse-hols/tree/pre-split-2026-10

### 🧪 Labs (`labs/`)

Each lab comes in two tracks, one per Langfuse major version. Pick the one your deployment
runs. **v4 is the current track**; Langfuse v3 gets security patches only until 2027-01-31.

| Lab | Langfuse v4 | Langfuse v3 | What it covers |
|-----|---|---|----------------|
| langfuse-ee | [labs/v4/langfuse-ee](labs/v4/langfuse-ee/) | [labs/v3/langfuse-ee](labs/v3/langfuse-ee/) | Self-hosting Langfuse on ClickHouse (OSS + Enterprise) |
| langfuse-eval | [labs/v4/langfuse-eval](labs/v4/langfuse-eval/) | [labs/v3/langfuse-eval](labs/v3/langfuse-eval/) | Langfuse prompts, datasets, experiments and evals |
| langfuse-k8s | [labs/v4/langfuse-k8s](labs/v4/langfuse-k8s/) | — | Helm values for AKS, EKS and GKE with room to spare (chart 2.2.1, ClickHouse 1 shard × 3 replicas), and the install from a private, authenticated registry (AKS + ACR pattern), verified on kind |
| langfuse-aks | [labs/v4/langfuse-aks](labs/v4/langfuse-aks/) | — | Langfuse on a private AKS cluster with Azure Database for PostgreSQL, Azure Managed Redis and Blob over private endpoints, every image delivered as files into ACR (chart 2.3.2), verified on Azure with screenshots |
| kong-gateway-otel | [labs/v4/kong-gateway-otel](labs/v4/kong-gateway-otel/) | — | Kong Gateway (OSS 3.9.4) → Langfuse over OTLP: a model gateway and an agent gateway feeding one trace, generations from `ai-proxy` via a Lua bridge, header → user/session mapping |
| langfuse-ops-checks | [labs/v4/langfuse-ops-checks](labs/v4/langfuse-ops-checks/) | — | Operations checks: what sets the blob-storage call rate, a reusable OTLP load generator and sizing ratios, collection loss when a component dies (and re-processing from blob storage), one ClickHouse database per instance, the audit log on the latest v4, events exports written by ClickHouse on 4.101.0 (3–5× faster on 1M rows) |
| ai-gateway | [labs/v4/ai-gateway](labs/v4/ai-gateway/) | — | Langfuse AI Gateway (beta, 4.75.0) next to self-hosted Langfuse, real Anthropic calls: per-person and service account keys, cost per user, key and model, allowlist, expiry, revocation, audit log (EE), Claude Code; compared with LiteLLM Proxy 1.108.0 on the same scenarios (spend cap, rate limit, fallback, trace shape) and with LiteLLM in front of it; on the Helm chart with TLS and two replicas; spend budgets per key, user and organization, alerts and reset on 4.88.0; 01–15 again on 4.88.0 with weekly and monthly windows and a Redis Cluster |
| claude-code-tracing | [labs/v4/claude-code-tracing](labs/v4/claude-code-tracing/) | — | Claude Code sessions into self-hosted Langfuse with the published Stop hook, a repository allowlist and client-side masking (`masked`, `prompts`, `none`, `full`), real `claude -p` runs: no secret-shaped value or home path in ClickHouse or the raw event files, tokens and cost per repository in SQL |
| langfuse-ch-fts | [labs/v4/langfuse-ch-fts](labs/v4/langfuse-ch-fts/) | — | Full-text search over Langfuse prompts and responses in Korean: what Langfuse's own `splitByNonAlpha` text index on `events_full` misses (a word with its particle; `\uXXXX`-escaped JSON from the Python SDK), tokenizers compared on real indexes, a decoded copy kept by an MV, `LIKE` / `hasToken` / `ngrams(2)` / `asciiCJK` on 1.99 M rows |
| langfuse-mcp | [labs/v4/langfuse-mcp](labs/v4/langfuse-mcp/) | — | Asking Claude Code about Langfuse traces through MCP: the ClickHouse MCP server (`mcp-clickhouse` 0.7.0) on Langfuse's ClickHouse with a read-only user (grants, column revoke, settings profile, negative checks) and Langfuse's own MCP server (86 tools, a Viewer key only with `API_AUTH_MIGRATION=enforce`); Korean traces with planted slow, failing and costly cases, the generated SQL and graded answers, which server fits which question |
| langfuse-ch-vector | [labs/v4/langfuse-ch-vector](labs/v4/langfuse-ch-vector/) | — | Similar-case search over Langfuse traces: questions and answers from `events_full` embedded locally with a Korean model (KURE-v1, MIT), stored incrementally as `Array(Float32)` in ClickHouse; the past traces closest to a failing one, k-means topics written back as a Langfuse score; exact scan vs HNSW index up to 100,000 vectors (latency, recall@10, quantization, filters) |
| langfuse-ch-mv | [labs/v4/langfuse-ch-mv](labs/v4/langfuse-ch-mv/) | — | Incremental materialized views on `events_full`: hourly rollups per service and tag (AggregatingMergeTree), a copy of flagged traces, a backfill without gap or double count; raw vs views on 6M rows; what an exporter retry, a trace delete and a Langfuse migration (4.56.0 → 4.83.0, and RENAME/DROP/type changes on copies) do to the views |
| langfuse-ch-dashboard | [labs/v4/langfuse-ch-dashboard](labs/v4/langfuse-ch-dashboard/) | — | SQL dashboards on Langfuse's ClickHouse tables in Grafana OSS (provisioned as code): KST days, model cost per team in KRW, failure rate and judge score per prompt version, slowest and costliest traces linking back to Langfuse; query cost per panel at 3.66 M traces and the fix for the two heaviest |
| search-bench | [labs/v4/search-bench](labs/v4/search-bench/) | — | One agent workload with different search engines behind it, compared in Langfuse on speed, accuracy and cost: Exa `/search` (highlights, text) against Claude's built-in web search and closed-book, 60 questions × 3 repetitions; search fees priced as custom model definitions, dataset experiments compared side by side, tables from ClickHouse |
| audit-log-export | [labs/v4/audit-log-export](labs/v4/audit-log-export/) | — | Organization audit logs exported to blob storage on a schedule (4.105.0, Enterprise): set-up through the public API and the UI, which reads are recorded and which are not, four export windows compared with `audit_logs`, late and repeated rows, and a load into ClickHouse by manifest with one row per event |
| mcp-gateway | [labs/v4/mcp-gateway](labs/v4/mcp-gateway/) | — | MCP through the self-hosted Langfuse AI Gateway (4.105.0): two servers behind one endpoint, tool access per user, guardrails on tool-call arguments and results (REDACT, BLOCK, LOG), what traces and the audit log (EE) record, whether redacted values are stored, and the fields guardrails do not check. Local mock servers, no model calls |

All of them run on the shared stack in [`_base/`](_base/). The track is the first argument of
its scripts (`_base/bin/up.sh v4`), and its pins are in `_base/<track>/versions.env`.
`ai-gateway` uses the same compose file as its own project (`lf-gateway-lab`, other ports), because
the gateway needs Langfuse 4.75.0 and the v4 pin is older. `audit-log-export`
(`lf-audit-export-lab`) and `mcp-gateway` (`lf-mcp-gateway-lab`) do the same with 4.105.0.

To run the ClickHouse SQL of v4 `langfuse-ee` 03–04 and `langfuse-eval` 07 without bringing
Langfuse up, use [usecase/langfuse-on-clickhouse](https://github.com/litkhai/clickhouse-hols/tree/main/usecase/langfuse-on-clickhouse) in clickhouse-hols. It is a
snapshot of a v4 run's ClickHouse tables (Langfuse 4.52.0, ClickHouse 26.8.18.2) in one
plain ClickHouse container.

### ⬆️ Upgrade labs (`labs/upgrade/`)

Labs that move a deployment from one version to the next. They run on a local kind cluster, not on `_base/`.

| Lab | What it covers |
|---|---|
| [langfuse-helm-v3-to-v4](labs/upgrade/langfuse-helm-v3-to-v4/) | Helm chart v1 → v2 (bundled stores, sibling release under live traffic), then Langfuse v3 → v4 through `legacy`, `dual`, a rollback rehearsal, the backfill and `events_only` |
| [langfuse-v3-to-v4-side-by-side](labs/upgrade/langfuse-v3-to-v4-side-by-side/) | Langfuse v3 → v4 without an in-place upgrade: external stores, ClickHouse upgraded in place, a second release (chart v2) on its own ClickHouse database of the same cluster, data copied by scripts, Postgres placement compared, cutover with a delta copy and a rollback rehearsal |

### 📖 Reading (`reading/`)

Background pages, not labs: nothing in them is run.

| Page | What it covers |
|---|---|
| [Langfuse behind an Azure API Management AI gateway](reading/azure-apim-gateway.md) | Getting traces into Langfuse when every model call goes through APIM; Entra ID; where ClickHouse runs on Azure |

### 🔗 Related repositories

| Repository | What it is |
|---|---|
| [litkhai/clickhouse-hols](https://github.com/litkhai/clickhouse-hols) | Core ClickHouse hands-on labs |
| [litkhai/llmops-in-a-box](https://github.com/litkhai/llmops-in-a-box) | LLMOps stack in a box |

### ✅ Repository checks

Current state and what still needs a re-run: [STATUS.md](STATUS.md).

```bash
git config core.hooksPath .githooks
python3 .github/scripts/check_links.py
./.github/scripts/check_syntax.sh
python3 tools/labs_json.py --check
./.github/scripts/check_compose.sh   # merges every compose overlay set of each track; needs docker compose
./.github/scripts/check_sql.sh       # parses each track's .sql files in that track's ClickHouse image; needs docker
```

`docs/labs.json` lists the labs whose `lab.yaml` sets `web: true`, for the notes site, which
fetches it from `main`. Keys and categories: [`tools/lab.schema.md`](tools/lab.schema.md).
After changing a `lab.yaml`, run `python3 tools/labs_json.py` and commit the file.

### 📝 License

[MIT](LICENSE). Labs install ClickHouse and other software at run time under their own licences.

---

## 한국어

ClickHouse 위에서 Langfuse를 자체 호스팅(OSS·Enterprise 트랙)하고 Langfuse 평가 루프를 돌린 뒤, 모든 결과를 Langfuse의 ClickHouse 테이블에서 직접 확인하는 실습입니다.

> 이 저장소는 [litkhai/clickhouse-hols](https://github.com/litkhai/clickhouse-hols)의 `pre-split-2026-10` 태그 시점에서 히스토리와 함께 분리했습니다. 원래 저장소에 있던 마지막 버전: https://github.com/litkhai/clickhouse-hols/tree/pre-split-2026-10

### 🧪 실습 (`labs/`)

실습마다 Langfuse 메이저 버전별로 트랙이 두 개 있습니다. 운영 중인 버전에 맞는 트랙을
고르세요. **현재 트랙은 v4**이고, Langfuse v3 보안 패치는 2027-01-31까지만 나옵니다.

| 실습 | Langfuse v4 | Langfuse v3 | 내용 |
|-----|---|---|----------------|
| langfuse-ee | [labs/v4/langfuse-ee](labs/v4/langfuse-ee/) | [labs/v3/langfuse-ee](labs/v3/langfuse-ee/) | ClickHouse 기반 Langfuse 자체 호스팅 (OSS + Enterprise) |
| langfuse-eval | [labs/v4/langfuse-eval](labs/v4/langfuse-eval/) | [labs/v3/langfuse-eval](labs/v3/langfuse-eval/) | Langfuse 프롬프트·데이터셋·실험·평가 |
| langfuse-k8s | [labs/v4/langfuse-k8s](labs/v4/langfuse-k8s/) | — | 여유 있게 잡은 AKS·EKS·GKE용 Helm values(차트 2.2.1, ClickHouse 1 shard × 3 replica)와 인증이 필요한 사설 레지스트리에서의 설치(AKS + ACR 방식), kind에서 검증 |
| langfuse-aks | [labs/v4/langfuse-aks](labs/v4/langfuse-aks/) | — | 사설 AKS 클러스터에서 Azure Database for PostgreSQL·Azure Managed Redis·Blob을 private endpoint로 쓰고 이미지는 모두 파일로 ACR에 반입한 Langfuse 설치(차트 2.3.2), Azure에서 화면과 함께 검증 |
| kong-gateway-otel | [labs/v4/kong-gateway-otel](labs/v4/kong-gateway-otel/) | — | Kong Gateway(OSS 3.9.4) → OTLP로 Langfuse: 모델 게이트웨이와 에이전트 게이트웨이가 trace 하나로, Lua bridge로 `ai-proxy`의 generation, 헤더 → user/session 매핑 |
| langfuse-ops-checks | [labs/v4/langfuse-ops-checks](labs/v4/langfuse-ops-checks/) | — | 운영 점검: blob storage 호출 빈도를 정하는 것, 재사용 가능한 OTLP 부하 생성기와 사이징 비율, 구성 요소 장애 시 수집 손실(과 blob storage에서 재처리), 인스턴스마다 ClickHouse DB 하나, 최신 v4의 감사 로그, 4.101.0에서 ClickHouse가 쓰는 events 내보내기(100만 건에서 3–5배 빠름) |
| ai-gateway | [labs/v4/ai-gateway](labs/v4/ai-gateway/) | — | 셀프호스팅 Langfuse 옆의 Langfuse AI Gateway(베타, 4.75.0), 실제 Anthropic 호출: 개인별·서비스 계정 키, 사용자·키·모델별 비용, 허용 목록, 만료, 폐기, 감사 로그(EE), Claude Code. 같은 시나리오로 LiteLLM Proxy 1.108.0과 비교(예산 상한, rate limit, fallback, trace 모양)하고 LiteLLM 앞단 연결까지. Helm 차트, TLS, replica 2개. 4.88.0의 키·사용자·조직 지출 예산, 알림, 초기화. 4.88.0에서 01–15 재실행, 주·월 단위 예산 창과 Redis Cluster |
| claude-code-tracing | [labs/v4/claude-code-tracing](labs/v4/claude-code-tracing/) | — | 공개된 Stop hook으로 Claude Code 세션을 셀프호스팅 Langfuse에, 저장소 허용 목록과 클라이언트 마스킹(`masked`, `prompts`, `none`, `full`), 실제 `claude -p` 실행: ClickHouse에도 원본 이벤트 파일에도 비밀값 모양의 값과 홈 경로가 없음, 저장소별 토큰과 비용 SQL |
| langfuse-ch-fts | [labs/v4/langfuse-ch-fts](labs/v4/langfuse-ch-fts/) | — | Langfuse 프롬프트·응답의 한국어 전문 검색: `events_full`에 Langfuse가 거는 `splitByNonAlpha` text 색인이 놓치는 것(조사가 붙은 단어, Python SDK의 `\uXXXX` 이스케이프 JSON), 실제 색인으로 비교한 토크나이저, MV로 채우는 디코딩한 복사 테이블, 199만 행에서 `LIKE` / `hasToken` / `ngrams(2)` / `asciiCJK` |
| langfuse-mcp | [labs/v4/langfuse-mcp](labs/v4/langfuse-mcp/) | — | MCP로 Claude Code에게 Langfuse trace 묻기: Langfuse의 ClickHouse에 읽기 전용 사용자(권한, 컬럼 회수, 설정 프로필, 부정 검사)로 붙인 ClickHouse MCP 서버(`mcp-clickhouse` 0.7.0)와 Langfuse 자체 MCP 서버(도구 86개, Viewer 키는 `API_AUTH_MIGRATION=enforce`일 때만). 느린·실패하는·비싼 사례를 심은 한국어 trace, 생성된 SQL과 채점한 답, 질문별로 맞는 서버 |
| langfuse-ch-vector | [labs/v4/langfuse-ch-vector](labs/v4/langfuse-ch-vector/) | — | Langfuse trace로 비슷한 사례 찾기: `events_full`의 질문과 답을 한국어 모델(KURE-v1, MIT)로 로컬에서 임베딩해 ClickHouse에 `Array(Float32)`로 증분 저장, 실패한 trace와 가장 가까운 과거 trace, k-means 주제를 Langfuse 점수로 되돌리기, 벡터 10만 개까지 전수 비교와 HNSW 인덱스(지연, recall@10, 양자화, 필터) |
| langfuse-ch-mv | [labs/v4/langfuse-ch-mv](labs/v4/langfuse-ch-mv/) | — | `events_full` 위의 증분 materialized view: 서비스·태그별 시간 단위 롤업(AggregatingMergeTree), 검토 대상 trace 복사본, 빈틈·중복 없는 백필, 600만 행에서 원본 대비, 내보내기 재시도·trace 삭제·Langfuse 마이그레이션(4.56.0 → 4.83.0, 사본에서 RENAME·DROP·타입 변경)이 MV에 하는 일 |
| langfuse-ch-dashboard | [labs/v4/langfuse-ch-dashboard](labs/v4/langfuse-ch-dashboard/) | — | Langfuse의 ClickHouse 테이블 위에 Grafana OSS로 만든 SQL 대시보드(코드로 프로비저닝): KST 일 단위, 팀별 원화 모델 비용, 프롬프트 버전별 실패율과 judge 점수, Langfuse로 연결되는 느린·비싼 trace. trace 366만 개에서 패널별 쿼리 비용과 가장 무거운 두 패널의 해결 |
| search-bench | [labs/v4/search-bench](labs/v4/search-bench/) | — | 같은 에이전트 워크로드를 검색 엔진만 바꿔 Langfuse에서 속도·정확도·비용 비교: Exa `/search`(highlights, 본문) 대 Claude 내장 웹 검색과 검색 없음, 60문항 × 3회. 검색 요금은 커스텀 모델 가격으로, 데이터셋 실험은 나란히 비교, 표는 ClickHouse에서 |
| audit-log-export | [labs/v4/audit-log-export](labs/v4/audit-log-export/) | — | 조직 감사 로그를 blob storage로 예약 내보내기(4.105.0, Enterprise): 공개 API와 UI로 설정, 기록되는 조회와 기록되지 않는 조회, 내보내기 구간 네 개를 `audit_logs`와 비교, 늦게 들어온 행과 중복, 매니페스트 기준으로 ClickHouse에 이벤트당 한 행으로 적재 |
| mcp-gateway | [labs/v4/mcp-gateway](labs/v4/mcp-gateway/) | — | 셀프호스팅 Langfuse AI Gateway(4.105.0)로 쓰는 MCP: 서버 두 개를 엔드포인트 하나로 묶기, 사용자별 도구 접근 정책, 도구 호출 인자와 결과의 가드레일(REDACT·BLOCK·LOG), 트레이스와 감사 로그(EE)에 남는 것, 가린 값의 저장 여부, 가드레일이 검사하지 않는 필드. 로컬 모의 서버 사용, 모델 호출 없음 |

모든 실습이 [`_base/`](_base/)의 공유 스택 위에서 실행됩니다. 트랙은 스크립트의 첫 번째
인자(`_base/bin/up.sh v4`)이고, 트랙별 버전 고정은 `_base/<track>/versions.env`에 있습니다.
`ai-gateway`는 같은 compose 파일을 별도 프로젝트(`lf-gateway-lab`, 다른 포트)로 씁니다.
게이트웨이에는 Langfuse 4.75.0이 필요한데 v4 고정 버전이 그보다 오래됐기 때문입니다.
`audit-log-export`(`lf-audit-export-lab`)와 `mcp-gateway`(`lf-mcp-gateway-lab`)도 같은 방식으로 4.105.0을 씁니다.

Langfuse를 띄우지 않고 v4 `langfuse-ee` 03–04와 `langfuse-eval` 07의 ClickHouse SQL을
돌리려면 clickhouse-hols의 [usecase/langfuse-on-clickhouse](https://github.com/litkhai/clickhouse-hols/tree/main/usecase/langfuse-on-clickhouse)를 쓰세요. v4 실행의
ClickHouse 테이블 스냅샷(Langfuse 4.52.0, ClickHouse 26.8.18.2)을 일반 ClickHouse 컨테이너
하나에 올린 실습입니다.

### ⬆️ 업그레이드 실습 (`labs/upgrade/`)

배포를 한 버전에서 다음 버전으로 옮기는 실습입니다. `_base/`가 아니라 로컬 kind 클러스터에서 실행합니다.

| 실습 | 내용 |
|---|---|
| [langfuse-helm-v3-to-v4](labs/upgrade/langfuse-helm-v3-to-v4/) | Helm chart v1 → v2(내장 저장소, 트래픽을 받는 중에 sibling release로 이전), 이어서 Langfuse v3 → v4를 `legacy`, `dual`, 롤백 리허설, backfill, `events_only` 순서로 |
| [langfuse-v3-to-v4-side-by-side](labs/upgrade/langfuse-v3-to-v4-side-by-side/) | in-place 업그레이드 없이 Langfuse v3 → v4: 외부 저장소, ClickHouse는 그 자리에서 업그레이드, 같은 클러스터의 별도 ClickHouse 데이터베이스에 두 번째 release(chart v2), 스크립트로 데이터 복사, Postgres 배치 방식 비교, 델타 복사와 롤백 리허설을 포함한 전환 |

### 📖 읽기 자료 (`reading/`)

실습이 아닌 배경 문서입니다. 실행하는 내용은 없습니다.

| 페이지 | 내용 |
|---|---|
| [Azure API Management AI 게이트웨이 뒤의 Langfuse](reading/azure-apim-gateway.md) | 모든 모델 호출이 APIM을 거칠 때 Langfuse로 트레이스를 넣는 방법, Entra ID, Azure에서 ClickHouse 운영 위치 |

### 🔗 관련 저장소

| 저장소 | 설명 |
|---|---|
| [litkhai/clickhouse-hols](https://github.com/litkhai/clickhouse-hols) | ClickHouse 핵심 실습 |
| [litkhai/llmops-in-a-box](https://github.com/litkhai/llmops-in-a-box) | LLMOps 스택 올인원 |

### ✅ 저장소 검사

현재 상태와 재실행이 필요한 항목: [STATUS.md](STATUS.md).

```bash
git config core.hooksPath .githooks
python3 .github/scripts/check_links.py
./.github/scripts/check_syntax.sh
python3 tools/labs_json.py --check
./.github/scripts/check_compose.sh   # 트랙마다 compose 오버레이 조합을 모두 병합; docker compose 필요
./.github/scripts/check_sql.sh       # 트랙마다 그 트랙의 ClickHouse 이미지로 .sql 파일을 파싱; docker 필요
```

`docs/labs.json`에는 `lab.yaml`에 `web: true`가 있는 실습만 담기며, 노트 사이트가 `main`에서
가져갑니다. 키와 분류는 [`tools/lab.schema.md`](tools/lab.schema.md). `lab.yaml`을 바꾼 뒤
`python3 tools/labs_json.py`를 실행하고 그 파일을 커밋하세요.

### 📝 라이선스

[MIT](LICENSE). 실습이 실행 시점에 설치하는 소프트웨어는 각자의 라이선스를 따릅니다.
