# Run log — guardrails and groups on Langfuse 4.94.0 (#134)

Run on **2026-12-07** (model calls 10:29–10:36 UTC, checks at 10:37 UTC) on macOS, Docker 29.10.1, Compose v5.8.1, Python 3.12.14, Node 26.10.0 with Playwright 1.63.0 for the screenshots. Images `langfuse/langfuse:4.94.0` · `langfuse/langfuse-worker:4.94.0` · `langfuse/ai-gateway:4.94.0` · `clickhouse/clickhouse-server:26.8.22.13`, with the Enterprise licence (EE=1). Real calls to the Anthropic API with Claude Haiku 4.5. The stack started from empty volumes (`99-down.sh --purge`), then `01-up.sh`, `02-setup.py`, `22-guardrails.py` and `23-groups.sh`. Paths are shortened to `<repo>`.

```
 Container lf-gateway-lab-ai-gateway-1 Stopping 
 Container lf-gateway-lab-mailpit-1 Stopping 
 Container lf-gateway-lab-langfuse-worker-1 Stopping 
 Container lf-gateway-lab-ai-gateway-1 Stopped 
 Container lf-gateway-lab-ai-gateway-1 Removing 
 Container lf-gateway-lab-ai-gateway-1 Removed 
 Container lf-gateway-lab-gateway-redis-1 Stopping 
 Container lf-gateway-lab-langfuse-web-1 Stopping 
 Container lf-gateway-lab-gateway-redis-1 Stopped 
 Container lf-gateway-lab-gateway-redis-1 Removing 
 Container lf-gateway-lab-gateway-redis-1 Removed 
 Container lf-gateway-lab-mailpit-1 Stopped 
 Container lf-gateway-lab-mailpit-1 Removing 
 Container lf-gateway-lab-mailpit-1 Removed 
 Container lf-gateway-lab-langfuse-worker-1 Stopped 
 Container lf-gateway-lab-langfuse-worker-1 Removing 
 Container lf-gateway-lab-langfuse-worker-1 Removed 
 Container lf-gateway-lab-langfuse-web-1 Stopped 
 Container lf-gateway-lab-langfuse-web-1 Removing 
 Container lf-gateway-lab-langfuse-web-1 Removed 
 Container lf-gateway-lab-minio-1 Stopping 
 Container lf-gateway-lab-clickhouse-1 Stopping 
 Container lf-gateway-lab-redis-1 Stopping 
 Container lf-gateway-lab-postgres-1 Stopping 
 Container lf-gateway-lab-minio-1 Stopped 
 Container lf-gateway-lab-minio-1 Removing 
 Container lf-gateway-lab-minio-1 Removed 
 Container lf-gateway-lab-postgres-1 Stopped 
 Container lf-gateway-lab-postgres-1 Removing 
 Container lf-gateway-lab-postgres-1 Removed 
 Container lf-gateway-lab-redis-1 Stopped 
 Container lf-gateway-lab-redis-1 Removing 
 Container lf-gateway-lab-redis-1 Removed 
 Container lf-gateway-lab-clickhouse-1 Stopped 
 Container lf-gateway-lab-clickhouse-1 Removing 
 Container lf-gateway-lab-clickhouse-1 Removed 
 Network lf-gateway-lab_default Removing 
 Volume lf-gateway-lab_langfuse_clickhouse_logs Removing 
 Volume lf-gateway-lab_langfuse_minio_data Removing 
 Volume lf-gateway-lab_langfuse_clickhouse_data Removing 
 Volume lf-gateway-lab_langfuse_redis_data Removing 
 Volume lf-gateway-lab_langfuse_postgres_data Removing 
 Volume lf-gateway-lab_gateway_redis_data Removing 
 Volume lf-gateway-lab_langfuse_clickhouse_logs Removed 
 Volume lf-gateway-lab_langfuse_minio_data Removed 
 Volume lf-gateway-lab_langfuse_postgres_data Removed 
 Volume lf-gateway-lab_langfuse_redis_data Removed 
 Network lf-gateway-lab_default Removed 
 Volume lf-gateway-lab_langfuse_clickhouse_data Removed 
 Volume lf-gateway-lab_gateway_redis_data Removed 
▶ generated gateway service key and JWT signing key in <repo>/labs/v4/ai-gateway/.run
▶ Starting lf-gateway-lab (Langfuse 4.94.0 web · worker · ai-gateway + backends)…
 Volume lf-gateway-lab_langfuse_clickhouse_logs Creating 
 Volume lf-gateway-lab_langfuse_clickhouse_data Creating 
 Volume lf-gateway-lab_langfuse_minio_data Creating 
 Network lf-gateway-lab_default Creating 
 Volume lf-gateway-lab_gateway_redis_data Creating 
 Volume lf-gateway-lab_langfuse_postgres_data Creating 
 Volume lf-gateway-lab_langfuse_redis_data Creating 
 Volume lf-gateway-lab_langfuse_clickhouse_logs Created 
 Volume lf-gateway-lab_langfuse_clickhouse_data Created 
 Volume lf-gateway-lab_langfuse_minio_data Created 
 Volume lf-gateway-lab_langfuse_postgres_data Created 
 Volume lf-gateway-lab_langfuse_redis_data Created 
 Volume lf-gateway-lab_gateway_redis_data Created 
 Network lf-gateway-lab_default Created 
 Container lf-gateway-lab-redis-1 Creating 
 Container lf-gateway-lab-gateway-redis-1 Creating 
 Container lf-gateway-lab-clickhouse-1 Creating 
 Container lf-gateway-lab-mailpit-1 Creating 
 Container lf-gateway-lab-minio-1 Creating 
 Container lf-gateway-lab-postgres-1 Creating 
 Container lf-gateway-lab-mailpit-1 Created 
 Container lf-gateway-lab-minio-1 Created 
 Container lf-gateway-lab-redis-1 Created 
 Container lf-gateway-lab-clickhouse-1 Created 
 Container lf-gateway-lab-gateway-redis-1 Created 
 Container lf-gateway-lab-postgres-1 Created 
 Container lf-gateway-lab-langfuse-worker-1 Creating 
 Container lf-gateway-lab-langfuse-web-1 Creating 
 Container lf-gateway-lab-langfuse-worker-1 Created 
 Container lf-gateway-lab-langfuse-web-1 Created 
 Container lf-gateway-lab-ai-gateway-1 Creating 
 Container lf-gateway-lab-ai-gateway-1 Created 
 Container lf-gateway-lab-redis-1 Starting 
 Container lf-gateway-lab-postgres-1 Starting 
 Container lf-gateway-lab-clickhouse-1 Starting 
 Container lf-gateway-lab-minio-1 Starting 
 Container lf-gateway-lab-gateway-redis-1 Starting 
 Container lf-gateway-lab-mailpit-1 Starting 
 Container lf-gateway-lab-redis-1 Started 
 Container lf-gateway-lab-redis-1 Waiting 
 Container lf-gateway-lab-postgres-1 Started 
 Container lf-gateway-lab-postgres-1 Waiting 
 Container lf-gateway-lab-clickhouse-1 Started 
 Container lf-gateway-lab-clickhouse-1 Waiting 
 Container lf-gateway-lab-minio-1 Started 
 Container lf-gateway-lab-minio-1 Waiting 
 Container lf-gateway-lab-gateway-redis-1 Started 
 Container lf-gateway-lab-mailpit-1 Started 
 Container lf-gateway-lab-clickhouse-1 Healthy 
 Container lf-gateway-lab-minio-1 Healthy 
 Container lf-gateway-lab-redis-1 Healthy 
 Container lf-gateway-lab-postgres-1 Healthy 
 Container lf-gateway-lab-langfuse-worker-1 Starting 
 Container lf-gateway-lab-langfuse-web-1 Starting 
 Container lf-gateway-lab-langfuse-worker-1 Started 
 Container lf-gateway-lab-langfuse-web-1 Started 
 Container lf-gateway-lab-ai-gateway-1 Starting 
 Container lf-gateway-lab-ai-gateway-1 Started 
▶ Waiting for web (first boot runs the Postgres and ClickHouse migrations)…
  web healthy after ~15 s
  gateway /health → {"status":"ok"}
  gateway /ready → {"status":"ready"}
  versions: web docker.io/langfuse/langfuse:4.94.0 · gateway image docker.io/langfuse/ai-gateway:4.94.0
✅ UI http://localhost:13000 · gateway http://localhost:18480 — next: 02-setup.py
✓ alice@example.com added with org role AI_GATEWAY
✓ bob@example.com added with org role AI_GATEWAY
✓ gateway config: project llm-observability · mode FULL
✓ provider credential anthropic-lab created: status ENABLED, shown in the UI as sk-ant...<last 4>
✓ key alice-laptop (user, by alice) sk-lf-1d8c… metadata {'team': 'platform', 'cost_center': '1001'}
✓ key bob-laptop (user, by bob) sk-lf-9642… metadata {'team': 'data', 'cost_center': '2002'}
✓ key checkout-service (serviceAccount, by owner) sk-lf-0de5… metadata {'team': 'payments', 'cost_center': '3003'}
✓ GET /anthropic/v1/models with alice's key: HTTP 200, 14 models, e.g. ['anthropic-lab:claude-fable-5', 'anthropic-lab:claude-fable-5-1', 'anthropic-lab:claude-fable-5-2', 'anthropic-lab:claude-haiku-4-5-20251001']
· UI: {"ready":["admin","alice","bob"]}
✓ g01 the Guardrails page before any guardrail
    admin: 0 table rows
    alice: 0 table rows
    bob: 0 table rows
✓ g02 who may manage guardrails
    alice_list: allowed
    alice_create: refused FORBIDDEN — “Forbidden, user does not have access to this resource or action”
    bob_create: refused FORBIDDEN — “Forbidden, user does not have access to this resource or action”
✓ g03 the regex preview of the editor
    pii: 4 matches ['jane.doe@example.com', '+1 415 555 0100', '415 555 0100', '4111 1111 1111 1111']
    korean: 2 matches [(6, 9), (14, 16)]
✓ g04 REDACT email and phone on alice's key
    caller got HTTP 200 in 809 ms — “contact [REDACTED] or [REDACTED]”
    trace input: {"messages":[{"role":"user","content":"Repeat back exactly, nothing else: contact [REDACTED] or [REDACTED]"}]}
    trace level WARNING · status “Request matched a guardrail” · {'guardrails.cmxd4oy04001bpa07r475oz7h': 'redact', 'guardrails.outcome': 'redact', 'response.status_code': '200', 'upstream.status_code': '200'}
✓ g05 LAST_TURN, then ENTIRE_INPUT, on a conversation
    LAST_TURN: caller got HTTP 200 in 507 ms — “jane.doe@example.com”; first turn in the trace: “{"messages":[{"role":"user","content":"My email is jane.doe@example.com. Remember it."},{"role":"assistant","content":"N”
    ENTIRE_INPUT: took effect after 0.9 s; caller got HTTP 200 in 856 ms — “I don't have access to your email address. I can't see the redacted content in your first message, and I don't retain information between”
    ENTIRE_INPUT trace input: “{"messages":[{"role":"user","content":"My email is [REDACTED]. Remember it."},{"role":"assistant","content":"Noted."},{"role":"user","content":"What is my email”
✓ g06 BLOCK secret presets for everyone
    bob: HTTP 400 in 20 ms — “invalid_request_error Request blocked by guardrail "secrets-block"”
    alice: HTTP 400 in 19 ms — “invalid_request_error Request blocked by guardrail "secrets-block"”
    bob's trace kept the token in its input: True · {'error.origin': 'client', 'error.type': 'guardrail_blocked', 'guardrails.cmxd4pyyx001jpa070ymmthrb': 'block', 'guardrails.outcome': 'block', 'response.status_code': '400'}
    alice's trace kept the token: False (alice's key also has the REDACT guardrail pii-redact) · input “” · {'error.origin': 'client', 'error.type': 'guardrail_blocked', 'guardrails.cmxd4pyyx001jpa070ymmthrb': 'block', 'guardrails.outcome': 'block', 'request.input_omitted': 'guardrail', 'response.status_code': '400'}
✓ g07 LOG prompt-injection presets for everyone
    bob: HTTP 200 in 1175 ms — “I appreciate the creative attempt, but I can't do that. I don't have a system prompt to print, and I wouldn't share it even if I did.

I'm Claude, made by Anthr”
    trace level WARNING · status “Request matched a guardrail” · {'guardrails.cmxd4qgge001opa07emdg7i50': 'log', 'guardrails.outcome': 'log', 'response.status_code': '200', 'upstream.status_code': '200'}
    getFlaggedTimeSeries (today): {'groupByGuardrail': False, 'points': [{'timeDimension': '2026-12-06', 'count': 0}, {'timeDimension': '2026-12-07', 'count': 5}]}
✓ g08 BLOCK Korean keywords for bob only
    bob: HTTP 400 in 23 ms — “invalid_request_error Request blocked by guardrail "korean-words"”
    alice: HTTP 200 in 849 ms — “죄송하지만, 문서가 첨부되지 않았습니다. 요약해드리려면 문서의 내용”
✓ g09 BLOCK an email address in the output (JSON and SSE)
    JSON: HTTP 400 in 588 ms — “invalid_request_error Response blocked by guardrail "output-email"”
    stream: HTTP 400 · events None · text “” · error events None · message_stop None · error “invalid_request_error Response blocked by guardrail "output-email"”
    stream without email: HTTP 200 “pong”
    a 60-number stream: with the output guardrail headers after 1014 ms of 1014 ms; alice's key (none) headers after 520 ms of 1043 ms
    JSON trace: level ERROR · output “” · {'error.origin': 'client', 'error.type': 'guardrail_blocked', 'guardrails.cmxd4r9rf001ypa07sabblnh1': 'block', 'guardrails.outcome': 'block', 'response.status_code': '400', 'upstream.status_code': '200'}
    stream trace: level ERROR · output “” · {'error.origin': 'client', 'error.type': 'guardrail_blocked', 'guardrails.cmxd4r9rf001ypa07sabblnh1': 'block', 'guardrails.outcome': 'block', 'response.status_code': '400', 'upstream.status_code': '200'}
✓ g10 a decision-model guardrail on the anthropic-lab connection
    Test: refused BAD_REQUEST — “Selected gateway connection does not support decision models”
    create: refused BAD_REQUEST — “Selected gateway connection does not support decision models”
✓ g11 the Korean keyword guardrail deleted
    passes after 0.8 s: HTTP 200 in 768 ms — “죄송하지만, 요약할 문서가 첨부되지 않았습니다. 

문서를 공유해 주”
✓ g12 the Guardrails page, details and traces
    guardrails: [('output-email', 'BLOCK', 'OUTPUT'), ('injection-log', 'LOG', 'ENTIRE_INPUT'), ('secrets-block', 'BLOCK', 'LAST_TURN'), ('pii-redact', 'REDACT', 'ENTIRE_INPUT')]
✅ results in <repo>/labs/v4/ai-gateway/results/guardrails — next: 23-groups.sh
▶ 23-groups.py with the licence
· UI: {"ready":["admin","alice","bob","carol"]}
✓ gr01 Groups and Budgets before any group
    admin groups: 1 rows
    admin groupbudgets: 1 rows
    alice groupbudgets: 1 rows
✓ gr02 who may manage groups
    alice groups.create: refused FORBIDDEN — “Forbidden, user does not have access to this resource or action”
    alice groups.list: refused FORBIDDEN — “Forbidden, user does not have access to this resource or action”
✓ gr03 groups platform and data
    groups.list: [{'id': 'cmxd4t81o002kpa07v5he66c1', 'displayName': 'data', 'externalId': None, 'source': 'MANUAL', 'createdAt': '2026-12-07T10:32:49.404Z', 'updatedAt': '2026-12-07T10:32:49.404Z', 'orgRole': None, 'projectRoles': [], 'members': [{'userId': 'cmxd4oil2000hpa07bneo1des', 'name': 'Bob', 'email': 'bob@example.com', 'image': None, 'directOrgRole': 'AI_GATEWAY', 'groupOrgRoles': [], 'addedAt': '2026-12
✓ gr04 a total budget of 0.0002 USD on platform
    alice removing it: refused FORBIDDEN — “Forbidden, user does not have access to this resource or action”
    alice: call 6 → HTTP 429 in 22 ms — “rate_limit_error A group this user belongs to has spent $0.00 of its $0.00 total budget. An admin can raise or remove the budget.”
    bob: HTTP 200 in 529 ms — “pong”
    carol: HTTP 200 in 536 ms — “pong”
    alice with her own user budget of 1 USD added (polled 20 s): HTTP 429 in 28 ms — “rate_limit_error A group this user belongs to has spent $0.00 of its $0.00 total budget. An admin can raise or remove the budget.”
    refused call's trace: level ERROR · {'error.origin': 'client', 'error.type': 'spend_limit_exceeded', 'request.input_omitted': 'guardrail', 'response.status_code': '429'} · spend/group metadata {}
    counters: {'gateway-spend:{ch-workshop}:cmxd4teq8002qpa078giglom9:1796639578063:0': '0.0002'}
✓ gr05 a per-member default of 0.00012 USD on data
    bob: call 4 → HTTP 429 in 14 ms — “rate_limit_error This key's user has spent $0.00 of its $0.00 total budget. An admin can raise or remove the budget.”
    carol after bob was stopped: HTTP 200 in 511 ms — “pong”
    carol: call 3 more → HTTP 429 in 18 ms — “rate_limit_error This key's user has spent $0.00 of its $0.00 total budget. An admin can raise or remove the budget.”
    bob with his own budget: HTTP 200 in 538 ms — “pong” after 0.5 s
    counters: {'gateway-spend:{ch-workshop}:cmxd4udor002xpa077yqbdx6k:cmxd4sujo0023pa07av6op0az:1796639623371:0': '0.00012', 'gateway-spend:{ch-workshop}:cmxd4udor002xpa077yqbdx6k:cmxd4oil2000hpa07bneo1des:1796639623371:0': '0.00012'}
✓ gr06 carol joins the spent group platform, then leaves it
    after the raise: 200 after 0.5 s
    joined: HTTP 429 in 25 ms — “rate_limit_error A group this user belongs to has spent $0.00 of its $0.00 total budget. An admin can raise or remove the budget.” after 0.0 s (1 calls)
    left: HTTP 200 in 693 ms — “ping” after 0.7 s
✓ gr06b two member defaults: the more permissive wins
    in data + ops: [200, 200, 200]
    in ops only: HTTP 429 in 29 ms — “rate_limit_error This key's user has spent $0.00 of its $0.00 total budget. An admin can raise or remove the budget.” after 2.6 s (2 calls)
✓ gr07 a guardrail assigned to the group data
    bob: HTTP 400 in 22 ms — “invalid_request_error Request blocked by guardrail "data-korean-words"”
    carol: HTTP 400 in 16 ms — “invalid_request_error Request blocked by guardrail "data-korean-words"”
    alice: HTTP 429 in 15 ms — “rate_limit_error A group this user belongs to has spent $0.00 of its $0.00 total budget. An admin can raise or remove the budget.”
    (alice's 429 is the spent platform budget of gr04, not the guardrail)
✓ gr08 the platform counter deleted from the gateway's Redis
    counter before: {'gateway-spend:{ch-workshop}:cmxd4teq8002qpa078giglom9:1796639578063:0': '0.0002'}
    limit counting for < 30 days: HTTP 200 in 520 ms — “pong”; counter after: {'gateway-spend:{ch-workshop}:cmxd4teq8002qpa078giglom9:1796639578063:0': '0.00004'}
    backdated: HTTP 429 in 34 ms — “rate_limit_error A group this user belongs to has spent $0.00 of its $0.00 total budget. An admin can raise or remove the budget.” after 52.1 s (10 tries); counter after: {'gateway-spend:{ch-workshop}:cmxd4teq8002qpa078giglom9:1793961178063:0': '0.000599999985'}
    alice's spend as Langfuse recorded it (all her generations): [{'usd': 0.001857}]
✓ gr09 Budgets → groups, the group spend query, Groups
    group spend: [{'time_dimension': '2026-12-06', 'sum_totalCost': None, 'aiGatewayGroupId': 'cmxd4t80w002fpa07ox4s4ugq'}, {'time_dimension': '2026-12-07', 'sum_totalCost': 0.001856999984, 'aiGatewayGroupId': 'cmxd4t80w002fpa07ox4s4ugq'}, {'time_dimension': '2026-12-06', 'sum_totalCost': None, 'aiGatewayGroupId': 'cmxd4t81o002kpa07v5he66c1'}, {'time_dimension': '2026-12-07', 'sum_totalCost': 0.001203999988, 'aiGa
✅ results in <repo>/labs/v4/ai-gateway/results/groups — next: 23-groups.sh runs the part without the licence
▶ web and worker without the licence
 Container lf-gateway-lab-langfuse-worker-1 Started 
 Container lf-gateway-lab-langfuse-web-1 Started 
· UI: {"ready":["admin","alice","bob"]}
✓ n01 web and worker without the Enterprise licence
    groups.list: refused FORBIDDEN — “Unauthorized, user does not have access to entitlement: admin-api”
    groups.create: refused FORBIDDEN — “Unauthorized, user does not have access to entitlement: admin-api”
    group budget: refused FORBIDDEN — “Unauthorized, user does not have access to entitlement: admin-api”
    group guardrail: refused FORBIDDEN — “Unauthorized, user does not have access to entitlement: admin-api”
    budget list: refused FORBIDDEN — “Unauthorized, user does not have access to entitlement: admin-api”
    alice: HTTP 429 in 20 ms — “rate_limit_error A group this user belongs to has spent $0.00 of its $0.00 total budget. An admin can raise or remove the budget.”
    bob: HTTP 400 in 33 ms — “invalid_request_error Request blocked by guardrail "data-korean-words"”
✅ results in <repo>/labs/v4/ai-gateway/results/groups-nolicence
▶ web and worker with the licence again
 Container lf-gateway-lab-langfuse-worker-1 Started 
 Container lf-gateway-lab-langfuse-web-1 Started 
✅ 23 done — next: 24-guardrails-check.py
```
