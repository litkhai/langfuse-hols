# MCP through the self-hosted Langfuse AI Gateway: one bundled endpoint, access policies, guardrails, traces

[English](#english) | [한국어](#한국어)

---

## English

**Verified end to end on 2026-12-25** with **Langfuse v4.105.0 web and worker / `langfuse/ai-gateway` 4.105.0 / CH 26.8.22.13** (Postgres 17.11, Redis 7.2.16), from empty volumes, Docker 29.10.2, Compose 5.8.1, Python 3.12.14, Node 26.10.0, Playwright 1.63.0: [run-all.sh](run-all.sh), 110 checks passed and 0 failed; with every guardrail set to LOG on purpose, 7 checks of step 05 fail. No model calls. The two MCP servers are local and made up ([upstream/server.py](upstream/server.py)). Output: [results/run.txt](results/run.txt), every step with its screenshots: [results/steps.md](results/steps.md). Issue [#148](https://github.com/litkhai/langfuse-hols/issues/148).

Agents call many MCP servers, each with its own address and credentials, and nobody sees who called what. The gateway puts the servers behind one endpoint, `/mcp/<name>`, and one gateway key per person or service. This lab checks what a platform team gets from that.

### The short answer

| Question | What the run showed |
|---|---|
| One endpoint for several servers | **Yes.** A virtual server lists the chosen tools as `<server>__<tool>`. A tool left out is refused and its server receives nothing. The bundle alone is not access control: the same tool stayed callable on the server's own endpoint until a policy closed it. |
| Tool access per person | **Yes.** `tools/list` shows only allowed tools and a refused call never reaches the server. Excludes for a source server work inside the bundle. A personal policy replaces the default; two personal policies add up, so one policy's exclude does not hold against the other. |
| Guardrails on tool calls | **Yes, on the listed fields.** REDACT, BLOCK and LOG work on arguments and on results, also in an SSE stream. BLOCK on results hides the answer, but the tool has already run. |
| Who called what | **Every `tools/call`, with its user,** refused ones included. Not recorded: `tools/list`, and calls to a server the policy closes completely (HTTP 403). |
| Are redacted values stored? | **Not found anywhere we searched:** ClickHouse, Postgres, MinIO, both Redis instances, container logs. LOG and calls without a guardrail are stored in clear. |
| What guardrails miss | Tool names, `_meta`, argument keys and numbers, images, links, server questions and the user's answers, as documented. **Also** `error.message` when the server answers with HTTP 400, tool descriptions, and a value split over two fields. |
| Licence | Everything above ran without one. The audit log needs the Enterprise licence; it records configuration changes, not tool calls. |

### What runs

```mermaid
flowchart LR
  a["alice, bob<br/>user keys"] -->|"/mcp/agent-tools"| gw
  n["nightly-agent<br/>service account key"] -->|"/mcp/catalog, /mcp/helpdesk"| gw
  gw["ai-gateway :15080<br/>policy, guardrails"] -->|"MCP 2026-07-28"| c["catalog<br/>5 tools"]
  gw -->|"MCP 2025-11-25"| h["helpdesk<br/>7 tools"]
  gw <-->|"key, policies, guardrails"| web["Langfuse web :15000"]
  gw -.->|"one observation per tools/call"| web
  web --> wk["worker"] --> ch["ClickHouse<br/>events_full"]
```

| File | Does |
|---|---|
| [docker-compose.yml](docker-compose.yml) · [lib.sh](lib.sh) | Overlay on `_base/docker-compose.yml` as project `lf-mcp-gateway-lab`: gateway, its Redis, two MCP servers. All host ports are 127.0.0.1:15000–15202 |
| [upstream/server.py](upstream/server.py) | The MCP servers. Answers depend only on the arguments; `GET /received` shows what arrived |
| [01-up.sh](01-up.sh) · [02-setup.py](02-setup.py) | Start; alice and bob with the role `AI_GATEWAY`, three gateway keys, recording mode `FULL` |
| [03-servers.py](03-servers.py) | Registers the servers and builds the bundle in the UI, then calls it |
| [04-policies.py](04-policies.py) | Access policies: allow, exclude, no `:`, source exclude, two users |
| [05-guardrails.py](05-guardrails.py) | Six guardrails, each with a control. `FAULT=1` sets them all to LOG |
| [06-traces.py](06-traces.py) | Observations, overview numbers, the search through every store |
| [07-gaps.py](07-gaps.py) | Fields that are not checked |
| [08-audit.sh](08-audit.sh) · [08-audit.py](08-audit.py) | Audit log without and with the licence |
| [lablib.py](lablib.py) · [screens.mjs](screens.mjs) | Shared helpers; the browser. Emails and keys in the images are pixelated |
| [run-all.sh](run-all.sh) · [99-down.sh](99-down.sh) | Everything from empty volumes; stop (`--purge` also deletes volumes and `.run/`) |

### Run

```bash
python3 -m venv .venv && .venv/bin/pip install httpx pillow
export PYTHON=$PWD/.venv/bin/python PLAYWRIGHT=<path of playwright's index.mjs>   # or SCREENS=0
export LF_ENV_FILE=<path>/_base/.env      # default: _base/.env of this clone; 08 needs LANGFUSE_EE_LICENSE_KEY in it
labs/v4/mcp-gateway/run-all.sh            # about 6 minutes; deletes this lab's volumes and results first
labs/v4/mcp-gateway/99-down.sh --purge
```

The steps also run one by one, in order. The UI is at http://localhost:15000.

**Servers on a private network.** Langfuse refuses to register an MCP server at a private address: `Invalid MCP server URL: Blocked IP address detected`. Self-hosted instances exempt hosts by name with `LANGFUSE_LLM_CONNECTION_WHITELISTED_HOST` (or `_WHITELISTED_IPS`, `_WHITELISTED_IP_SEGMENTS`), set on **web and gateway**. This lab lists its two hosts there. The same server under a name that is not listed was refused.

### 1. Two servers, one endpoint

[03-servers.py](03-servers.py). The bundle `agent-tools` takes 3 of 5 tools from `catalog` and 5 of 7 from `helpdesk`.

![The virtual server form with catalog and helpdesk](results/screens/03-04-owner-bundle-filled.webp)

| Call | Result |
|---|---|
| `tools/list` on `/mcp/agent-tools` | exactly the 8 chosen tools, as `catalog__get_item`, `helpdesk__search`, … |
| `catalog__get_item` | answers; the server received its own name, `get_item` |
| `helpdesk__delete_ticket` (left out) | `-32602 mcp_tool_not_found`, the server received nothing |
| `delete_ticket` on `/mcp/helpdesk` | **still works** under the Default policy (`*` for everyone), which Langfuse creates with the first server |
| `/mcp/no-such-server` | `404 mcp_server_not_found` |
| alice registers a server | `FORBIDDEN` |

**Protocol versions matter.** `catalog` speaks only MCP 2026-07-28, `helpdesk` only 2025-11-25.

- A 2026-07-28 client gets both through the bundle; the gateway translates for `helpdesk`.
- A 2025-11-25 client gets **only the helpdesk tools, with no word about the missing ones**. Calling `catalog__get_item` anyway gives `502 Upstream MCP server does not support MCP 2025-11-25`.
- A server's own endpoint does not translate: a 2026-07-28 client on `/mcp/helpdesk` gets the server's own `400`.

### 2. Access policies

[04-policies.py](04-policies.py). An entry is `server:tool`, `*` is a wildcard, `-` excludes.

![The policy form for alice: 7 of 20 tools allowed](results/screens/04-01-owner-policy-support-filled.webp)

| Who, entries | `tools/list` | Refused, and not received by a server |
|---|---|---|
| alice `agent-tools:*`, `-*:delete_*` | the bundle without `delete_item` | `catalog__delete_item`: `-32602 mcp_tool_not_allowed`; `/mcp/helpdesk`: `403 mcp_server_not_allowed` |
| bob, Default `*` | the whole bundle; `delete_item` works | – |
| bob `agent-tools:*`, `-helpdesk:*` | only `catalog__…` | `helpdesk__search` |
| bob `agent-tools:*`, `-helpdesk:search` | all but `helpdesk__search`; `catalog__search` works | – |
| bob `search` (no `:`) | `search` of both servers, in the bundle and on `/mcp/helpdesk` | `catalog__get_item` |

Entries that surprise:

- `-help*` has no `:`, so it looks for **tools** named `help*` and leaves the server `helpdesk` open. `-help*:*` closes it.
- `helpdesk:*` alone does not open `agent-tools` (403): the bundle needs an entry of its own.
- `agent-tools:helpdesk__*` matches nothing. Write the tool name without the prefix.
- bob with `*`, `-delete_*` cannot delete. Give him a second policy `catalog:*` and `delete_item` is back.
- The web page of the bundle shows alice all 8 tools, not the 7 she may call.

### 3. Guardrails

[05-guardrails.py](05-guardrails.py). They apply to alice; bob has none and sends the same call as a control.

![A guardrail that redacts PII in tool call arguments](results/screens/05-03-owner-guardrail-pii-arguments-filled.webp)

| Runs on | Action | Client gets | Server received |
|---|---|---|---|
| Arguments | REDACT email | the answer | `tickets of [REDACTED]`; the header `Mcp-Param-Query` is redacted too |
| Arguments | BLOCK GitHub token | `Request blocked by guardrail "no-tokens"` | nothing |
| Arguments | LOG keyword | the answer | the value in clear |
| Results | REDACT email | `[REDACTED]` in the text and in `structuredContent`, also in an SSE stream | the call |
| Results | REDACT, address used as an object key | `Response blocked by guardrail "pii-results"` | the call |
| Results | BLOCK GitHub token | `Response blocked by guardrail "no-tokens-out"` | **the call: the tool ran** |
| Results | LOG prompt injection | the injected instruction, unchanged | the call |

bob's calls went through in clear each time, and alice's calls without a match were unchanged. A blocked call is HTTP 200 with a JSON-RPC error `-32602`, `data.code` `guardrail_blocked`. The form starts with "Last turn", which is for model calls: choose "Tool call arguments" or "Tool call results".

### 4. What is recorded

[06-traces.py](06-traces.py), recording mode `FULL`.

![The trace of a redacted call](results/screens/06-05-owner-trace-arg-redact.webp)

| Call | Level | Status | Input | Output |
|---|---|---|---|---|
| no match | DEFAULT | – | clear | clear |
| REDACT | WARNING | `Request matched a guardrail` or `Response matched …` | with `[REDACTED]` | with `[REDACTED]` |
| BLOCK on arguments | ERROR | names the guardrail | empty | empty |
| BLOCK on results | ERROR | names the guardrail | clear | empty |
| LOG | WARNING | `… matched a guardrail` | **clear** | **clear** |
| refused by policy, or not in the bundle | ERROR | the refusal | empty | empty |

- **User:** the email of the key's owner, or the key's name for a service account. Key ID, key metadata, server and tool are in the metadata. A guardrail appears there by ID, not by name.
- **One trace with the agent:** a call with a `traceparent` header joins that trace.
- **Overview → MCP** counts the whole organization for the owner and only their own calls for alice and bob. It counts every WARNING as **"Cancelled"**, so redacted and logged calls look cancelled although they succeeded.
- **The "Calls" chart under MCP Gateway** shows alice and bob the total of the whole organization.
- alice cannot open the project that holds the traces.

![Overview, MCP tab: matched calls count as cancelled](results/screens/06-01-owner-overview-mcp.webp)

**The search.** Each case used a made-up value of its own. The 7 values that a guardrail redacted or blocked were in none of the stores. The 6 control values were in ClickHouse (`events_full`, `events_core`) and MinIO, so the search works there. Postgres, Redis and the logs held no control value either: for those, "not found" says only that such values do not get there.

**Audit log** ([08-audit.sh](08-audit.sh)). Without a licence, nine changes left no record. With it, all nine had one with its author: server, policy and guardrail by the owner, the gateway key by alice. Tool calls are not in it, and neither is alice's refused attempt to register a server. Postgres had the records at once, the page about 7 seconds later.

![Audit log with the Enterprise licence](results/screens/08-ee-01-owner-audit-logs.webp)

### 5. What guardrails do not check

[07-gaps.py](07-gaps.py): a guardrail that BLOCKs a word, and the word in each place. `ai-gateway/README.md` at 4.105.0 lists most of these.

| Field | Measured | Named in the README |
|---|---|---|
| tool name, `_meta`, keys in arguments, numbers in arguments | pass | yes |
| image data, resource link in a result | pass | yes |
| a question from the server, the user's answer | pass; a result that repeats the answer is blocked | yes |
| `error.message` with HTTP 200 | blocked | yes |
| **`error.message` with HTTP 400** | **passes** | no, the table says `error.message` is checked; the limitation is in [#22744](https://github.com/langfuse/langfuse/pull/22744): response guardrails run on 2xx responses only |
| tool descriptions in `tools/list` | pass | no |
| a value split over two arguments, or over two text parts | passes | no |
| arguments above 1 MiB | refused, `guardrail_input_too_large` | yes, as a setting |
| `tools/call` that asks for a task | refused; allowed if all response guardrails only log | yes |
| result compressed, or nested 40 levels | refused; allowed if all response guardrails only log | yes |
| **result of 17 MiB** | **`502 upstream_read_error` in every case, also without a guardrail** | differs: "blocked unless all response guardrails only log" |

A `_meta` value reaches the server but is not in the trace.

**Quoted, not tested:** `content[].resource.text` is checked; `tasks/get` and `tasks/result` are refused; a new MCP field stays unchecked until it is added. **Not tested because they need something this lab does not have:** the guardrails Amazon Bedrock, OpenAI Moderation and Lakera (a provider credential) and Decision model (a model provider connection); policies for groups (Enterprise entitlement `admin-api`); MCP servers with API keys or OAuth.

### Sources

- [langfuse/langfuse#22510](https://github.com/langfuse/langfuse/pull/22510) virtual servers · [#22744](https://github.com/langfuse/langfuse/pull/22744) guardrails on `tools/call` · [#22832](https://github.com/langfuse/langfuse/pull/22832) policy matching, in 4.104.0
- [ai-gateway/README.md at v4.105.0](https://github.com/langfuse/langfuse/blob/v4.105.0/ai-gateway/README.md)
- The gateway for model calls, keys and budgets: [labs/v4/ai-gateway](../ai-gateway/README.md)

---

## 한국어

**2026-12-25 처음부터 끝까지 검증**: **Langfuse v4.105.0 web·worker / `langfuse/ai-gateway` 4.105.0 / CH 26.8.22.13**(Postgres 17.11, Redis 7.2.16), 빈 볼륨에서 시작, Docker 29.10.2, Compose 5.8.1, Python 3.12.14, Node 26.10.0, Playwright 1.63.0. [run-all.sh](run-all.sh)에서 검사 110개 통과, 실패 0개. 일부러 모든 가드레일을 LOG로 바꾸면 05단계 검사 7개가 실패합니다. 모델 호출은 없습니다. MCP 서버 두 개는 로컬에서 띄운 가상의 서버입니다([upstream/server.py](upstream/server.py)). 출력은 [results/run.txt](results/run.txt), 단계별 기록과 화면은 [results/steps.md](results/steps.md)에 있습니다. 이슈 [#148](https://github.com/litkhai/langfuse-hols/issues/148).

에이전트가 쓰는 MCP 서버가 늘어나면 주소와 인증 정보가 제각각이 되고, 누가 무엇을 호출했는지도 알기 어렵습니다. 게이트웨이를 두면 서버들이 `/mcp/<name>` 엔드포인트 하나로 모이고, 사람이나 서비스마다 게이트웨이 키 하나만 쓰면 됩니다. 이 랩은 그때 플랫폼 팀이 실제로 무엇을 얻는지 확인합니다.

### 요약

| 질문 | 실행 결과 |
|---|---|
| 여러 서버를 엔드포인트 하나로 | **됩니다.** 가상 서버는 고른 도구만 `<서버>__<도구>` 이름으로 보여 줍니다. 뺀 도구를 호출하면 거부되고 원래 서버에는 아무것도 가지 않습니다. 다만 묶음만으로 접근이 막히지는 않습니다. 정책으로 닫기 전까지는 서버 자체 엔드포인트에서 같은 도구를 호출할 수 있었습니다. |
| 사람별 도구 접근 | **됩니다.** `tools/list`에는 허용된 도구만 나오고, 거부된 호출은 서버까지 가지 않습니다. 원본 서버에 건 제외 규칙은 묶음 안에서도 적용됩니다. 개인 정책이 있으면 기본 정책을 대신합니다. 개인 정책이 두 개면 허용 범위가 합쳐지므로, 한쪽에서 제외한 도구가 다른 쪽 때문에 다시 열릴 수 있습니다. |
| 도구 호출 가드레일 | **정해진 필드에서는 됩니다.** REDACT, BLOCK, LOG가 인자와 결과 모두에서 동작하고 SSE 스트림에서도 같습니다. 결과를 BLOCK하면 응답은 가려지지만 도구는 이미 실행된 뒤입니다. |
| 누가 무엇을 호출했나 | **모든 `tools/call`이 사용자와 함께 남습니다.** 거부된 호출도 포함됩니다. `tools/list`, 그리고 정책이 서버 전체를 막은 호출(HTTP 403)은 남지 않습니다. |
| 가린 값이 어딘가에 저장되나 | **찾아본 곳에는 없었습니다.** ClickHouse, Postgres, MinIO, Redis 두 개, 컨테이너 로그를 확인했습니다. LOG이거나 가드레일이 없는 호출은 원문 그대로 저장됩니다. |
| 가드레일이 놓치는 것 | 문서에 적힌 대로 도구 이름, `_meta`, 인자의 키와 숫자, 이미지, 링크, 서버의 질문과 사용자의 답. **여기에 더해** 서버가 HTTP 400으로 답할 때의 `error.message`, 도구 설명, 두 필드로 나뉜 값도 통과했습니다. |
| 라이선스 | 위 내용은 모두 라이선스 없이 실행했습니다. 감사 로그에는 Enterprise 라이선스가 필요하며, 설정 변경만 기록하고 도구 호출은 기록하지 않습니다. |

### 구성

```mermaid
flowchart LR
  a["alice, bob<br/>사용자 키"] -->|"/mcp/agent-tools"| gw
  n["nightly-agent<br/>서비스 계정 키"] -->|"/mcp/catalog, /mcp/helpdesk"| gw
  gw["ai-gateway :15080<br/>정책, 가드레일"] -->|"MCP 2026-07-28"| c["catalog<br/>도구 5개"]
  gw -->|"MCP 2025-11-25"| h["helpdesk<br/>도구 7개"]
  gw <-->|"키, 정책, 가드레일"| web["Langfuse web :15000"]
  gw -.->|"tools/call마다 observation 하나"| web
  web --> wk["worker"] --> ch["ClickHouse<br/>events_full"]
```

| 파일 | 하는 일 |
|---|---|
| [docker-compose.yml](docker-compose.yml) · [lib.sh](lib.sh) | `_base/docker-compose.yml` 위에 얹는 구성, 프로젝트 이름은 `lf-mcp-gateway-lab`. 게이트웨이와 전용 Redis, MCP 서버 두 개. 호스트 포트는 모두 127.0.0.1:15000–15202 |
| [upstream/server.py](upstream/server.py) | MCP 서버. 응답은 인자에 따라서만 정해지고, `GET /received`로 서버가 받은 내용을 볼 수 있습니다 |
| [01-up.sh](01-up.sh) · [02-setup.py](02-setup.py) | 시작. `AI_GATEWAY` 역할의 alice와 bob, 게이트웨이 키 세 개, 기록 모드 `FULL` |
| [03-servers.py](03-servers.py) | UI에서 서버를 등록하고 묶은 뒤 호출 |
| [04-policies.py](04-policies.py) | 접근 정책: 허용, 제외, `:` 없는 항목, 원본 서버 제외, 두 사용자 |
| [05-guardrails.py](05-guardrails.py) | 가드레일 여섯 개와 각각의 대조군. `FAULT=1`이면 모두 LOG로 바꿉니다 |
| [06-traces.py](06-traces.py) | observation, 개요 화면의 숫자, 모든 저장소 검색 |
| [07-gaps.py](07-gaps.py) | 검사하지 않는 필드 |
| [08-audit.sh](08-audit.sh) · [08-audit.py](08-audit.py) | 라이선스가 없을 때와 있을 때의 감사 로그 |
| [lablib.py](lablib.py) · [screens.mjs](screens.mjs) | 공용 함수와 브라우저. 이미지 속 이메일과 키는 모자이크 처리합니다 |
| [run-all.sh](run-all.sh) · [99-down.sh](99-down.sh) | 빈 볼륨에서 전체 실행, 중지(`--purge`는 볼륨과 `.run/`까지 삭제) |

### 실행

```bash
python3 -m venv .venv && .venv/bin/pip install httpx pillow
export PYTHON=$PWD/.venv/bin/python PLAYWRIGHT=<playwright index.mjs 경로>   # 또는 SCREENS=0
export LF_ENV_FILE=<경로>/_base/.env      # 기본값은 이 클론의 _base/.env. 08단계에는 LANGFUSE_EE_LICENSE_KEY가 필요합니다
labs/v4/mcp-gateway/run-all.sh            # 약 6분. 이 랩의 볼륨과 결과를 먼저 지웁니다
labs/v4/mcp-gateway/99-down.sh --purge
```

순서대로 한 단계씩 실행해도 됩니다. UI 주소는 http://localhost:15000 입니다.

**사설망의 MCP 서버.** Langfuse는 사설 주소의 MCP 서버를 등록해 주지 않습니다: `Invalid MCP server URL: Blocked IP address detected`. 셀프호스팅에서는 `LANGFUSE_LLM_CONNECTION_WHITELISTED_HOST`(또는 `_WHITELISTED_IPS`, `_WHITELISTED_IP_SEGMENTS`)로 예외를 둘 수 있고, **web과 게이트웨이 양쪽에** 설정해야 합니다. 이 랩은 서버 두 개의 호스트 이름을 여기에 적었습니다. 같은 서버라도 목록에 없는 이름으로 등록하면 거부됐습니다.

### 1. 서버 두 개, 엔드포인트 하나

[03-servers.py](03-servers.py). 묶음 `agent-tools`에는 `catalog`의 도구 5개 중 3개, `helpdesk`의 7개 중 5개를 넣었습니다.

![catalog와 helpdesk를 넣은 가상 서버 작성 화면](results/screens/03-04-owner-bundle-filled.webp)

| 호출 | 결과 |
|---|---|
| `/mcp/agent-tools`의 `tools/list` | 고른 도구 8개만, `catalog__get_item`, `helpdesk__search` 같은 이름으로 |
| `catalog__get_item` | 정상 응답. 서버는 원래 이름인 `get_item`으로 받았습니다 |
| `helpdesk__delete_ticket`(뺀 도구) | `-32602 mcp_tool_not_found`, 서버는 아무것도 받지 않음 |
| `/mcp/helpdesk`의 `delete_ticket` | Default 정책(모두에게 `*`)에서는 **그대로 실행됩니다**. 이 정책은 첫 서버를 등록할 때 Langfuse가 만듭니다 |
| `/mcp/no-such-server` | `404 mcp_server_not_found` |
| alice가 서버를 등록 | `FORBIDDEN` |

**프로토콜 버전을 확인해야 합니다.** `catalog`는 MCP 2026-07-28만, `helpdesk`는 2025-11-25만 지원합니다.

- 2026-07-28 클라이언트는 묶음에서 두 서버를 모두 씁니다. `helpdesk` 쪽은 게이트웨이가 변환합니다.
- 2025-11-25 클라이언트에는 **helpdesk 도구만 보이고, 빠진 도구가 있다는 안내는 없습니다**. 그래도 `catalog__get_item`을 호출하면 `502 Upstream MCP server does not support MCP 2025-11-25`가 돌아옵니다.
- 서버 자체 엔드포인트에서는 변환하지 않습니다. 2026-07-28 클라이언트가 `/mcp/helpdesk`를 호출하면 서버가 보낸 `400`을 그대로 받습니다.

### 2. 접근 정책

[04-policies.py](04-policies.py). 항목은 `서버:도구` 형식이고 `*`는 와일드카드, 앞에 붙은 `-`는 제외입니다.

![alice용 정책 작성 화면: 도구 20개 중 7개 허용](results/screens/04-01-owner-policy-support-filled.webp)

| 대상과 항목 | `tools/list` | 거부된 호출(서버에 도달하지 않음) |
|---|---|---|
| alice `agent-tools:*`, `-*:delete_*` | 묶음에서 `delete_item`만 빠짐 | `catalog__delete_item`: `-32602 mcp_tool_not_allowed`, `/mcp/helpdesk`: `403 mcp_server_not_allowed` |
| bob, Default `*` | 묶음 전체. `delete_item`도 실행됨 | – |
| bob `agent-tools:*`, `-helpdesk:*` | `catalog__…`만 | `helpdesk__search` |
| bob `agent-tools:*`, `-helpdesk:search` | `helpdesk__search`만 빠짐. `catalog__search`는 동작 | – |
| bob `search`(`:` 없음) | 묶음과 `/mcp/helpdesk` 모두에서 `search`만 | `catalog__get_item` |

헷갈리기 쉬운 항목:

- `-help*`에는 `:`가 없어서 이름이 `help*`인 **도구**를 찾습니다. 서버 `helpdesk`는 열려 있습니다. 서버를 막으려면 `-help*:*`로 씁니다.
- `helpdesk:*`만으로는 `agent-tools`가 열리지 않습니다(403). 묶음에도 따로 항목이 필요합니다.
- `agent-tools:helpdesk__*`는 어떤 도구와도 맞지 않습니다. 도구 이름은 접두사 없이 씁니다.
- bob에게 `*`, `-delete_*`를 주면 삭제할 수 없지만, 두 번째 정책 `catalog:*`를 더하면 `delete_item`이 다시 열립니다.
- 묶음의 웹 화면에는 alice가 호출할 수 있는 7개가 아니라 8개가 모두 보입니다.

### 3. 가드레일

[05-guardrails.py](05-guardrails.py). 가드레일은 alice에게 걸었고, bob은 가드레일 없이 같은 호출을 보내는 대조군입니다.

![도구 호출 인자의 개인정보를 가리는 가드레일](results/screens/05-03-owner-guardrail-pii-arguments-filled.webp)

| 검사 위치 | 동작 | 클라이언트가 받는 것 | 서버가 받은 것 |
|---|---|---|---|
| 인자 | 이메일 REDACT | 정상 응답 | `tickets of [REDACTED]`. `Mcp-Param-Query` 헤더도 함께 가려집니다 |
| 인자 | GitHub 토큰 BLOCK | `Request blocked by guardrail "no-tokens"` | 없음 |
| 인자 | 키워드 LOG | 정상 응답 | 원문 그대로 |
| 결과 | 이메일 REDACT | 텍스트와 `structuredContent` 모두 `[REDACTED]`. SSE 스트림도 같음 | 호출 |
| 결과 | REDACT인데 이메일이 객체의 키인 경우 | `Response blocked by guardrail "pii-results"` | 호출 |
| 결과 | GitHub 토큰 BLOCK | `Response blocked by guardrail "no-tokens-out"` | **호출. 도구는 이미 실행됨** |
| 결과 | 프롬프트 인젝션 LOG | 심어 둔 지시문이 그대로 도착 | 호출 |

bob의 호출은 매번 원문 그대로 통과했고, alice의 호출도 걸리는 값이 없으면 바뀌지 않았습니다. 차단된 호출은 HTTP 200에 JSON-RPC 오류 `-32602`, `data.code`는 `guardrail_blocked`입니다. 작성 화면의 기본값 "Last turn"은 모델 호출용이므로 "Tool call arguments"나 "Tool call results"로 바꿔야 합니다.

### 4. 무엇이 기록되나

[06-traces.py](06-traces.py), 기록 모드 `FULL`.

![이메일을 가린 호출의 트레이스](results/screens/06-05-owner-trace-arg-redact.webp)

| 호출 | 레벨 | 상태 메시지 | 입력 | 출력 |
|---|---|---|---|---|
| 걸린 값 없음 | DEFAULT | – | 원문 | 원문 |
| REDACT | WARNING | `Request matched a guardrail` 또는 `Response matched …` | `[REDACTED]` 포함 | `[REDACTED]` 포함 |
| 인자 BLOCK | ERROR | 가드레일 이름 | 비어 있음 | 비어 있음 |
| 결과 BLOCK | ERROR | 가드레일 이름 | 원문 | 비어 있음 |
| LOG | WARNING | `… matched a guardrail` | **원문** | **원문** |
| 정책으로 거부, 묶음에 없음 | ERROR | 거부 사유 | 비어 있음 | 비어 있음 |

- **사용자:** 키 소유자의 이메일이고, 서비스 계정이면 키 이름입니다. 키 ID, 키 메타데이터, 서버, 도구는 메타데이터에 남습니다. 가드레일은 이름이 아니라 ID로 적힙니다.
- **에이전트와 같은 트레이스:** `traceparent` 헤더를 보내면 도구 호출이 그 트레이스에 붙습니다.
- **Overview → MCP**는 소유자에게는 조직 전체를, alice와 bob에게는 본인 호출만 셉니다. WARNING은 모두 **"Cancelled"**로 세므로, 가리거나 기록만 한 호출도 성공했는데 취소된 것처럼 보입니다.
- **MCP Gateway의 "Calls" 차트**는 alice와 bob에게도 조직 전체 합계를 보여 줍니다.
- 트레이스가 쌓이는 프로젝트를 alice는 열 수 없습니다.

![Overview의 MCP 탭: 가드레일에 걸린 호출이 Cancelled로 집계됨](results/screens/06-01-owner-overview-mcp.webp)

**저장소 검색.** 사례마다 서로 다른 가상의 값을 썼습니다. 가드레일이 가리거나 막은 값 7개는 어느 저장소에도 없었습니다. 대조군 값 6개는 ClickHouse(`events_full`, `events_core`)와 MinIO에서 나왔으므로 그 두 곳의 검색은 유효합니다. Postgres, Redis, 로그에는 대조군 값도 없었습니다. 이쪽은 이런 값이 애초에 그곳까지 가지 않는다는 뜻으로만 읽어야 합니다.

**감사 로그**([08-audit.sh](08-audit.sh)). 라이선스가 없으면 변경 아홉 건에 기록이 하나도 없었습니다. 라이선스가 있으면 아홉 건 모두 변경한 사람과 함께 남았습니다. 서버, 정책, 가드레일은 소유자, 게이트웨이 키는 alice입니다. 도구 호출은 남지 않고, alice가 서버를 등록하려다 거부된 시도도 남지 않습니다. Postgres에는 바로 기록되고, 화면에는 약 7초 뒤에 나타났습니다.

![Enterprise 라이선스를 적용한 감사 로그](results/screens/08-ee-01-owner-audit-logs.webp)

### 5. 가드레일이 검사하지 않는 것

[07-gaps.py](07-gaps.py): 특정 단어를 BLOCK하는 가드레일을 걸고 그 단어를 위치마다 넣어 봤습니다. 대부분은 4.105.0의 `ai-gateway/README.md`에 적혀 있습니다.

| 필드 | 측정 결과 | README에 있는가 |
|---|---|---|
| 도구 이름, `_meta`, 인자의 키, 인자의 숫자 | 통과 | 예 |
| 결과의 이미지 데이터, 리소스 링크 | 통과 | 예 |
| 서버의 질문, 사용자의 답 | 통과. 그 답을 되풀이한 결과는 차단 | 예 |
| HTTP 200일 때의 `error.message` | 차단 | 예 |
| **HTTP 400일 때의 `error.message`** | **통과** | 아니오. 표에는 `error.message`를 검사한다고만 되어 있음. 응답 가드레일은 2xx 응답에만 실행된다는 제한은 [#22744](https://github.com/langfuse/langfuse/pull/22744)에 있음 |
| `tools/list`의 도구 설명 | 통과 | 아니오 |
| 인자 두 개나 텍스트 두 조각으로 나뉜 값 | 통과 | 아니오 |
| 1 MiB를 넘는 인자 | 거부, `guardrail_input_too_large` | 예(설정값) |
| 태스크를 요청하는 `tools/call` | 거부. 응답 가드레일이 모두 LOG면 허용 | 예 |
| 압축된 결과, 40단계로 중첩된 결과 | 거부. 응답 가드레일이 모두 LOG면 허용 | 예 |
| **17 MiB 결과** | **가드레일이 없어도 항상 `502 upstream_read_error`** | 다름: "blocked unless all response guardrails only log" |

`_meta` 값은 서버에는 전달되지만 트레이스에는 남지 않습니다.

**문서 인용, 시험하지 않음:** `content[].resource.text`는 검사한다, `tasks/get`과 `tasks/result`는 거부한다, 새로 생긴 MCP 필드는 목록에 추가되기 전까지 검사하지 않는다. **이 랩에 없는 것이 필요해 시험하지 않음:** Amazon Bedrock, OpenAI Moderation, Lakera 가드레일(제공업체 인증 정보), Decision model(모델 제공업체 연결), 그룹 단위 정책(Enterprise 권한 `admin-api`), API 키나 OAuth를 쓰는 MCP 서버.

### 출처

- [langfuse/langfuse#22510](https://github.com/langfuse/langfuse/pull/22510) 가상 서버 · [#22744](https://github.com/langfuse/langfuse/pull/22744) `tools/call` 가드레일 · [#22832](https://github.com/langfuse/langfuse/pull/22832) 정책 비교 방식, 4.104.0부터
- [ai-gateway/README.md, v4.105.0](https://github.com/langfuse/langfuse/blob/v4.105.0/ai-gateway/README.md)
- 모델 호출, 키, 예산은 [labs/v4/ai-gateway](../ai-gateway/README.md)에서 다룹니다
