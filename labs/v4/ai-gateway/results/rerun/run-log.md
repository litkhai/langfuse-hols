# Run log — steps 01–15 again on Langfuse 4.88.0, budget windows, Redis Cluster (#128)

Run on **2026-11-29** (22:16–22:51 UTC, the rollover step after Monday 00:00 UTC) on macOS, Docker 29.9.3, Compose v5.7.0, Python 3.12.14 (`.venv-v4`: langfuse 4.17.0, anthropic 1.12.1, httpx 0.28.1), Claude Code 2.1.330, Node 26.10.0 with Playwright 1.63.0 for the screenshots, kind 0.33.0.
Images: `langfuse/langfuse:4.88.0` · `langfuse/langfuse-worker:4.88.0` · `langfuse/ai-gateway:4.88.0` · `clickhouse/clickhouse-server:26.8.22.13` · `postgres:17.11` · `redis:7.2.16` (BullMQ, `gateway-redis` and the three cluster nodes) · `axllent/mailpit:v1.33.1` · `ghcr.io/berriai/litellm:v1.108.0`; on kind the langfuse chart 2.3.0 with `langfuse.image.tag: 4.88.0` (`docker.langfuse.com/langfuse/*:4.88.0`, Valkey 8.0, SeaweedFS 4.23).
Real calls to the Anthropic API with Claude Haiku 4.5 (`claude-haiku-4-5-20251001`). The stack started from empty volumes (the 2026-11-29 budgets run had been purged).

Two tries of 09 stopped before its controls finished and are kept below as they ran: the first at `createConnection` for a credential with a rejected key (4.88.0 refuses it with `400`; 09 now records that), the second at a LiteLLM key alias left by the first try (09 now adds the run ID to its aliases). Their 10 was stopped by hand. The first try of 20 stopped on a wrong field name in 20-redis-cluster.py, the second on looking up the counter by key ID instead of limit ID; both left the gateway back on `gateway-redis`. Key IDs and masked keys below are from local lab instances (ports on 127.0.0.1 only); secret keys are never printed.


## 01–05 (the fault run first)

```text
$ 01-up.sh
▶ generated gateway service key and JWT signing key in labs/v4/ai-gateway/.run
▶ Starting lf-gateway-lab (Langfuse 4.88.0 web · worker · ai-gateway + backends)…
 Volume lf-gateway-lab_gateway_redis_data Creating 
 Volume lf-gateway-lab_gateway_redis_data Creating 
 Volume lf-gateway-lab_langfuse_postgres_data Creating 
 Volume lf-gateway-lab_langfuse_postgres_data Creating 
 Network lf-gateway-lab_default Creating 
 Network lf-gateway-lab_default Creating 
 Volume lf-gateway-lab_langfuse_clickhouse_logs Creating 
 Volume lf-gateway-lab_langfuse_clickhouse_logs Creating 
 Volume lf-gateway-lab_langfuse_minio_data Creating 
 Volume lf-gateway-lab_langfuse_minio_data Creating 
 Volume lf-gateway-lab_langfuse_redis_data Creating 
 Volume lf-gateway-lab_langfuse_redis_data Creating 
 Volume lf-gateway-lab_langfuse_clickhouse_data Creating 
 Volume lf-gateway-lab_langfuse_clickhouse_data Creating 
 Volume lf-gateway-lab_langfuse_redis_data Created 
 Volume lf-gateway-lab_langfuse_redis_data Created 
 Volume lf-gateway-lab_langfuse_clickhouse_data Created 
 Volume lf-gateway-lab_langfuse_clickhouse_data Created 
 Volume lf-gateway-lab_langfuse_clickhouse_logs Created 
 Volume lf-gateway-lab_langfuse_clickhouse_logs Created 
 Volume lf-gateway-lab_gateway_redis_data Created 
 Volume lf-gateway-lab_gateway_redis_data Created 
 Volume lf-gateway-lab_langfuse_postgres_data Created 
 Volume lf-gateway-lab_langfuse_postgres_data Created 
 Volume lf-gateway-lab_langfuse_minio_data Created 
 Volume lf-gateway-lab_langfuse_minio_data Created 
 Network lf-gateway-lab_default Created 
 Network lf-gateway-lab_default Created 
 Container lf-gateway-lab-redis-1 Creating 
 Container lf-gateway-lab-gateway-redis-1 Creating 
 Container lf-gateway-lab-clickhouse-1 Creating 
 Container lf-gateway-lab-postgres-1 Creating 
 Container lf-gateway-lab-minio-1 Creating 
 Container lf-gateway-lab-mailpit-1 Creating 
 Container lf-gateway-lab-gateway-redis-1 Created 
 Container lf-gateway-lab-mailpit-1 Created 
 Container lf-gateway-lab-redis-1 Created 
 Container lf-gateway-lab-clickhouse-1 Created 
 Container lf-gateway-lab-minio-1 Created 
 Container lf-gateway-lab-postgres-1 Created 
 Container lf-gateway-lab-langfuse-worker-1 Creating 
 Container lf-gateway-lab-langfuse-web-1 Creating 
 Container lf-gateway-lab-langfuse-worker-1 Created 
 Container lf-gateway-lab-langfuse-web-1 Created 
 Container lf-gateway-lab-ai-gateway-1 Creating 
 Container lf-gateway-lab-ai-gateway-1 Created 
 Container lf-gateway-lab-redis-1 Starting 
 Container lf-gateway-lab-mailpit-1 Starting 
 Container lf-gateway-lab-gateway-redis-1 Starting 
 Container lf-gateway-lab-minio-1 Starting 
 Container lf-gateway-lab-postgres-1 Starting 
 Container lf-gateway-lab-clickhouse-1 Starting 
 Container lf-gateway-lab-redis-1 Started 
 Container lf-gateway-lab-redis-1 Waiting 
 Container lf-gateway-lab-mailpit-1 Started 
 Container lf-gateway-lab-gateway-redis-1 Started 
 Container lf-gateway-lab-minio-1 Started 
 Container lf-gateway-lab-minio-1 Waiting 
 Container lf-gateway-lab-postgres-1 Started 
 Container lf-gateway-lab-postgres-1 Waiting 
 Container lf-gateway-lab-clickhouse-1 Started 
 Container lf-gateway-lab-clickhouse-1 Waiting 
 Container lf-gateway-lab-redis-1 Healthy 
 Container lf-gateway-lab-postgres-1 Healthy 
 Container lf-gateway-lab-minio-1 Healthy 
 Container lf-gateway-lab-clickhouse-1 Healthy 
 Container lf-gateway-lab-langfuse-worker-1 Starting 
 Container lf-gateway-lab-langfuse-web-1 Starting 
 Container lf-gateway-lab-langfuse-worker-1 Started 
 Container lf-gateway-lab-langfuse-web-1 Started 
 Container lf-gateway-lab-ai-gateway-1 Starting 
 Container lf-gateway-lab-ai-gateway-1 Started 
▶ Waiting for web (first boot runs the Postgres and ClickHouse migrations)…
  web healthy after ~18 s
  gateway /health → {"status":"ok"}
  gateway /ready → {"status":"ready"}
  versions: web docker.io/langfuse/langfuse:4.88.0 · gateway image docker.io/langfuse/ai-gateway:4.88.0
✅ UI http://localhost:13000 · gateway http://localhost:18480 — next: 02-setup.py
exit 0
$ .venv-v4/bin/python -u 02-setup.py
✓ alice@example.com added with org role AI_GATEWAY
✓ bob@example.com added with org role AI_GATEWAY
✓ gateway config: project llm-observability · mode FULL
✓ provider credential anthropic-lab created: status ENABLED, shown in the UI as sk-ant...<last 4>
✓ key alice-laptop (user, by alice) sk-lf-6fc1… metadata {'team': 'platform', 'cost_center': '1001'}
✓ key bob-laptop (user, by bob) sk-lf-36ab… metadata {'team': 'data', 'cost_center': '2002'}
✓ key checkout-service (serviceAccount, by owner) sk-lf-bc81… metadata {'team': 'payments', 'cost_center': '3003'}
✓ GET /anthropic/v1/models with alice's key: HTTP 200, 15 models, e.g. ['anthropic-lab:claude-fable-5', 'anthropic-lab:claude-fable-5-1', 'anthropic-lab:claude-fable-5-2', 'anthropic-lab:claude-haiku-4-5-20251001']
exit 0
$ env FAULT=1 SKIP_CLAUDE_CODE=1 .venv-v4/bin/python -u 03-calls.py
✓ s1-sdk-basic         HTTP 200 claude-haiku-4-5-20251001 {'input': 15, 'output': 5} trace 9643f6ba6d119eb178120c7a47e3956b 'pong'
✓ s2-sdk-stream        HTTP 200 claude-haiku-4-5-20251001 {'input': 15, 'output': 5} trace 740f2fb66dde1d5224d7d1b9e4e0e662 'pong'
✓ s3-user-key-override HTTP 200 claude-haiku-4-5-20251001 {'input': 15, 'output': 5} trace 7018fd984d0c9f5474e759052801f4ba 'pong'
✓ s4-service-end-user  HTTP 200 claude-haiku-4-5-20251001 {'input': 15, 'output': 5} trace 919fd5537c1582cf8204b35aba123d43 'pong'
✓ s5-service-default   HTTP 200 claude-haiku-4-5-20251001 {'input': 15, 'output': 5} trace dbeb091d309305640ca27ff9efe0f59a 'pong'
✓ s6-sdk-traceparent   HTTP 200 claude-haiku-4-5-20251001 {'input': 15, 'output': 5} trace 07e2b870c28ec9beb9c670195f84fbc0 'pong'
· s7-claude-code skipped
→ run d8dc58ec (FAULT) recorded in .run/state.json — next: 04-controls.py, then 05-check.py
exit 0
$ .venv-v4/bin/python -u 04-controls.py
A allowlist   listed ['anthropic-lab:claude-haiku-4-5-20251001'] · dated 200 · alias 403 · prefixed 200 · other 403 · after reset 200
B expiry      before 200 · 401 reached True 0.1 s after expiresAt (1 calls)
C revocation  before [200, 200] · 401 reached True 0.0 s after revoke (1 calls)
D role change before 200 · VIEWER → 403 after 0.0 s · key rows left 1 · back to AI_GATEWAY: old key 200 · new key 200
E USAGE mode  HTTP 200 trace 2ddcdde12f69b994671727e34bd0b886 (mode back to FULL)
· AI Gateway role → createConnection: {'allowed': False, 'status': 403, 'code': 'FORBIDDEN'}
→ recorded in .run/state.json — next: 05-check.py
exit 0
$ .venv-v4/bin/python -u 05-check.py
── run d8dc58ec (FAULT) · Langfuse 4.88.0
PASS  s1 Anthropic SDK through the gateway answers like Anthropic  — HTTP 200, 'pong', provider header anthropic, Anthropic request-id req_011ChXzaLS38pFxKPVH4Xw72
PASS  s1 response header langfuse-trace-id points at a stored generation  — trace 9643f6ba6d119eb178120c7a47e3956b
PASS  s1 generation: API format as name, the provider's dated model  — anthropic.messages · claude-haiku-4-5-20251001 (requested claude-haiku-4-5)
PASS  s1 usage and cost recorded  — usage {'cache_read_input_tokens': 0, 'input_tokens': 15, 'output_tokens': 5, 'input_cache_creation_5m': 0, 'input_cache_creation_1h': 0, 'total': 20} · cost total 4e-05 USD
PASS  s1 FULL mode stores input and output  — input {"messages":[{"role":"user","content":"Reply with exactly one word: po…
PASS  s1 user key → trace user is the key owner  — user alice@example.com · source api_key_owner
PASS  s1 key name and key metadata on the generation  — key alice-laptop · team platform · cost_center 1001
PASS  s2 streamed call: output and time to first token recorded  — start 2026-11-29 22:17:11.420000 · first token 2026-11-29 22:17:11.719000
PASS  s3 user key ignores langfuse-user-id: mallory@example.com  — user bob@example.com
FAIL  s4 service account key + langfuse-user-id → end user  — user checkout-service · source api_key_name
PASS  s4 session, environment, tags and trace name from headers  — checkout-d8dc58ec · production · ['checkout', 'beta'] · checkout-summary
PASS  s4 request metadata next to the key's own metadata  — order A-1001 · region kr · cost_center 3003
PASS  s5 service account key without headers → key name as user  — user checkout-service
FAIL  s6 gateway reuses the app's trace ID from traceparent  — gateway 07e2b870c28ec9beb9c670195f84fbc0 · app 3a54500ea24bd9c4b9e6882c44d9b6f4
FAIL  s6 generation is a child of the app's span  — parent  · app span 09b66596897d6362
PASS  s6 the app's own span is in the same trace  — {'name': 'checkout-request', 'service_name': 'checkout-app'}
INFO  s7 Claude Code not run (SKIP_CLAUDE_CODE=1 or no claude on PATH)
FAIL  cost per user, key and model from events_full (one GROUP BY)  — 5 groups
        alice@example.com      alice-laptop     platform  claude-haiku-4-5-20251001      6 calls  0.000132 USD
        checkout-service       checkout-service payments  claude-haiku-4-5-20251001      3 calls  0.000120 USD
        bob@example.com        bob-laptop       data      claude-haiku-4-5-20251001      4 calls  0.000079 USD
        bob@example.com        bob-temp         data      claude-haiku-4-5-20251001      2 calls  0.000026 USD
        alice@example.com      alice-short      platform  claude-haiku-4-5-20251001      1 calls  0.000013 USD
PASS  provider key is stored encrypted in Postgres (gateway_ai_connections)  — UI shows sk-ant...<last 4> · stored value 270 chars
PASS  gateway keys are not stored in plain text (pg_dump of api_keys)  — 41 lines searched
PASS  gateway container has no provider key in its environment  — 9 variables
PASS  allowlist: the model list shows only the allowed model  — ['anthropic-lab:claude-haiku-4-5-20251001']
PASS  allowlist: allowed dated ID passes, with and without prefix  — 200 / 200
PASS  allowlist: another model is refused before the provider  — HTTP 403 permission_error Model is not allowed for this provider connection
INFO  allowlist: the alias of the allowed model (claude-haiku-4-5)  — HTTP 403 permission_error Model is not allowed for this provider connection
PASS  allowlist reset to all models: alias works again  — HTTP 200
PASS  expiry: key works, then 401 within 10 s of expiresAt  — 401 after 0.1 s, 1 calls
PASS  revocation: the first call after revoke gets 401  — 401 after 0.0 s on call 1
PASS  role change to VIEWER: the user key is refused on the next call  — 403 after 0.0 s on call 1: permission_error Gateway access forbidden
PASS  role change to VIEWER keeps the user's gateway key row  — api_keys rows left: 1
PASS  role back to AI_GATEWAY: the old key works again, a new key works  — old 200 · new 200
PASS  USAGE mode: usage and cost without input or output  — input '' · output '' · cost 1.3e-05
PASS  AI Gateway role cannot add a provider credential  — HTTP 403 FORBIDDEN
INFO  audit log entries for gateway keys (OSS, no licence)  — Postgres audit_logs 0 · ClickHouse audit_logs 0
PASS  v2 observations API returns the s1 generation  — HTTP 200 · [('GENERATION', 'anthropic.messages', '33f5b3a543a1c8d4')]
── 28 PASS · 4 FAIL · 3 INFO
exit 1
$ .venv-v4/bin/python -u 03-calls.py
✓ s1-sdk-basic         HTTP 200 claude-haiku-4-5-20251001 {'input': 15, 'output': 5} trace 8b2f086924bc6ff568d00ef6495b7f1e 'pong'
✓ s2-sdk-stream        HTTP 200 claude-haiku-4-5-20251001 {'input': 15, 'output': 5} trace 8f82c1594235b9598555a42dba7d0168 'pong'
✓ s3-user-key-override HTTP 200 claude-haiku-4-5-20251001 {'input': 15, 'output': 5} trace d8166049ec4dade4594158ac7691fc30 'pong'
✓ s4-service-end-user  HTTP 200 claude-haiku-4-5-20251001 {'input': 15, 'output': 5} trace 60446285da3f6d9c40be84fd602dfb33 'pong'
✓ s5-service-default   HTTP 200 claude-haiku-4-5-20251001 {'input': 15, 'output': 5} trace 20c6c2739591fdf26bd5de2a2c5b8303 'pong'
✓ s6-sdk-traceparent   HTTP 200 claude-haiku-4-5-20251001 {'input': 15, 'output': 5} trace 5682960b9b6eef52fb25a2a5d4c639ff 'pong'
✓ s7-claude-code      exit 0 (2.1.330 (Claude Code)) 'hello gateway'
→ run 16313357 recorded in .run/state.json — next: 04-controls.py, then 05-check.py
exit 0
$ .venv-v4/bin/python -u 05-check.py
── run 16313357 · Langfuse 4.88.0
PASS  s1 Anthropic SDK through the gateway answers like Anthropic  — HTTP 200, 'pong', provider header anthropic, Anthropic request-id req_011ChXzidVgPxZg9yQJH4eYH
PASS  s1 response header langfuse-trace-id points at a stored generation  — trace 8b2f086924bc6ff568d00ef6495b7f1e
PASS  s1 generation: API format as name, the provider's dated model  — anthropic.messages · claude-haiku-4-5-20251001 (requested claude-haiku-4-5)
PASS  s1 usage and cost recorded  — usage {'cache_read_input_tokens': 0, 'input_tokens': 15, 'output_tokens': 5, 'input_cache_creation_5m': 0, 'input_cache_creation_1h': 0, 'total': 20} · cost total 4e-05 USD
PASS  s1 FULL mode stores input and output  — input {"messages":[{"role":"user","content":"Reply with exactly one word: po…
PASS  s1 user key → trace user is the key owner  — user alice@example.com · source api_key_owner
PASS  s1 key name and key metadata on the generation  — key alice-laptop · team platform · cost_center 1001
PASS  s2 streamed call: output and time to first token recorded  — start 2026-11-29 22:19:03.967000 · first token 2026-11-29 22:19:04.260000
PASS  s3 user key ignores langfuse-user-id: mallory@example.com  — user bob@example.com
PASS  s4 service account key + langfuse-user-id → end user  — user end-user-42 · source client
PASS  s4 session, environment, tags and trace name from headers  — checkout-16313357 · production · ['checkout', 'beta'] · checkout-summary
PASS  s4 request metadata next to the key's own metadata  — order A-1001 · region kr · cost_center 3003
PASS  s5 service account key without headers → key name as user  — user checkout-service
PASS  s6 gateway reuses the app's trace ID from traceparent  — gateway 5682960b9b6eef52fb25a2a5d4c639ff · app 5682960b9b6eef52fb25a2a5d4c639ff
PASS  s6 generation is a child of the app's span  — parent 777640d2631e8e05 · app span 777640d2631e8e05
PASS  s6 the app's own span is in the same trace  — {'name': 'checkout-request', 'service_name': 'checkout-app'}
PASS  s7 claude -p through the gateway  — 2.1.330 (Claude Code) · exit 0 · 'hello gateway'
PASS  s7 Claude Code calls: session claude-code:<id>, agent.name claude-code, user = key owner  — 1 generations · 1 traces · 1 session · models ['claude-haiku-4-5-20251001'] · input tokens [10] · claude-cli/2.1.330 (external, sdk-cli)
PASS  cost per user, key and model from events_full (one GROUP BY)  — 7 groups
        alice@example.com      alice-laptop     platform  claude-haiku-4-5-20251001      9 calls  0.028117 USD
        checkout-service       checkout-service payments  claude-haiku-4-5-20251001      4 calls  0.000160 USD
        bob@example.com        bob-laptop       data      claude-haiku-4-5-20251001      5 calls  0.000119 USD
                               checkout-service payments  claude-haiku-4-5-20251001      1 calls  0.000040 USD
        end-user-42            checkout-service payments  claude-haiku-4-5-20251001      1 calls  0.000040 USD
        bob@example.com        bob-temp         data      claude-haiku-4-5-20251001      2 calls  0.000026 USD
        alice@example.com      alice-short      platform  claude-haiku-4-5-20251001      1 calls  0.000013 USD
PASS  provider key is stored encrypted in Postgres (gateway_ai_connections)  — UI shows sk-ant...<last 4> · stored value 270 chars
PASS  gateway keys are not stored in plain text (pg_dump of api_keys)  — 41 lines searched
PASS  gateway container has no provider key in its environment  — 9 variables
PASS  allowlist: the model list shows only the allowed model  — ['anthropic-lab:claude-haiku-4-5-20251001']
PASS  allowlist: allowed dated ID passes, with and without prefix  — 200 / 200
PASS  allowlist: another model is refused before the provider  — HTTP 403 permission_error Model is not allowed for this provider connection
INFO  allowlist: the alias of the allowed model (claude-haiku-4-5)  — HTTP 403 permission_error Model is not allowed for this provider connection
PASS  allowlist reset to all models: alias works again  — HTTP 200
PASS  expiry: key works, then 401 within 10 s of expiresAt  — 401 after 0.1 s, 1 calls
PASS  revocation: the first call after revoke gets 401  — 401 after 0.0 s on call 1
PASS  role change to VIEWER: the user key is refused on the next call  — 403 after 0.0 s on call 1: permission_error Gateway access forbidden
PASS  role change to VIEWER keeps the user's gateway key row  — api_keys rows left: 1
PASS  role back to AI_GATEWAY: the old key works again, a new key works  — old 200 · new 200
PASS  USAGE mode: usage and cost without input or output  — input '' · output '' · cost 1.3e-05
PASS  AI Gateway role cannot add a provider credential  — HTTP 403 FORBIDDEN
INFO  audit log entries for gateway keys (OSS, no licence)  — Postgres audit_logs 0 · ClickHouse audit_logs 0
PASS  v2 observations API returns the s1 generation  — HTTP 200 · [('GENERATION', 'anthropic.messages', '1cadb4299cbb9320')]
── 34 PASS · 0 FAIL · 2 INFO
exit 0
```

## 19 weekly and monthly windows

```text
$ 19-windows.py
· UI: {"ready":["admin","alice","bob"]}
win-weekly   WEEKLY  [200, 200, 429] · counter window ['2026-11-23T00:00:00+00:00'] TTL [6426] (expected start 2026-11-23, TTL ≈ 6426 s) · rate_limit_error This API key has spent $0.00 of its $0.00 weekly budget. The budget resets at 2026-11-30T00:00:00Z.
win-monthly  MONTHLY [200, 200, 429] · counter [('2026-11-01T00:00:00+00:00', 92811)] (expected start 2026-11-01, TTL ≈ 92810 s) · rate_limit_error This API key has spent $0.00 of its $0.00 monthly budget. The budget resets at 2026-12-01T00:00:00Z.
w3 switch    WEEKLY → MONTHLY: limit id kept False · counting_started_at 2026-11-29T22:22:49.524 → 2026-11-29T22:23:15.036 · calls [200, 200, 429] · counters [('2026-11-01T00:00:00+00:00', '0.00008')]
win-week-roll WEEKLY  [200, 200, 429] · counter window ['2026-11-23T00:00:00+00:00'] TTL [6326] (expected start 2026-11-23, TTL ≈ 6326 s) · rate_limit_error This API key has spent $0.00 of its $0.00 weekly budget. The budget resets at 2026-11-30T00:00:00Z.
→ results/rerun/19-windows.json
exit 0
```

## 20 Redis Cluster: two stopped tries then the run of record

```text
$ 20-redis-cluster.sh
▶ three Redis Cluster nodes (7.2.16)
>>> Performing hash slots allocation on 3 nodes...
   slots:[0-5460] (5461 slots) master
   slots:[5461-10922] (5462 slots) master
   slots:[10923-16383] (5461 slots) master
   slots:[0-5460] (5461 slots) master
  cluster_state: ok · cluster_slots_assigned:16384 cluster_known_nodes:3 
▶ negative: the node list without LANGFUSE_AI_GATEWAY_REDIS_CLUSTER_ENABLED
 Container lf-gw-rc-negative Creating 
 Container lf-gw-rc-negative Created 
  exited exit 1 · gateway startup or shutdown failed: LANGFUSE_AI_GATEWAY_REDIS_URL lists several nodes; set LANGFUSE_AI_GATEWAY_REDIS_CLUSTER_ENABLED=true
▶ gateway on the cluster
  /ready → {"status":"ready"} · REDIS_CLUSTER_ENABLED=1
Traceback (most recent call last):
  File "labs/v4/ai-gateway/20-redis-cluster.py", line 123, in <module>
    seq.append(call(k["secret"]))
                    ~^^^^^^^^^^
KeyError: 'secret'
▶ gateway back on its single gateway-redis; cluster nodes removed
  /ready → {"status":"ready"}
exit 1
$ 20-redis-cluster.sh
▶ three Redis Cluster nodes (7.2.16)
>>> Performing hash slots allocation on 3 nodes...
   slots:[0-5460] (5461 slots) master
   slots:[5461-10922] (5462 slots) master
   slots:[10923-16383] (5461 slots) master
   slots:[0-5460] (5461 slots) master
  cluster_state: ok · cluster_slots_assigned:16384 cluster_known_nodes:3 
▶ negative: the node list without LANGFUSE_AI_GATEWAY_REDIS_CLUSTER_ENABLED
 Container lf-gw-rc-negative Creating 
 Container lf-gw-rc-negative Created 
  exited exit 1 · gateway startup or shutdown failed: LANGFUSE_AI_GATEWAY_REDIS_URL lists several nodes; set LANGFUSE_AI_GATEWAY_REDIS_CLUSTER_ENABLED=true
▶ gateway on the cluster
  /ready → {"status":"ready"} · REDIS_CLUSTER_ENABLED=1
Traceback (most recent call last):
  File "labs/v4/ai-gateway/20-redis-cluster.py", line 128, in <module>
    holder = next(n for n, ks in placed.items() if any(k["id"] in x for x in ks))
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
StopIteration
▶ gateway back on its single gateway-redis; cluster nodes removed
  /ready → {"status":"ready"}
exit 1
$ 20-redis-cluster.sh
▶ three Redis Cluster nodes (7.2.16)
>>> Performing hash slots allocation on 3 nodes...
   slots:[0-5460] (5461 slots) master
   slots:[5461-10922] (5462 slots) master
   slots:[10923-16383] (5461 slots) master
   slots:[0-5460] (5461 slots) master
  cluster_state: ok · cluster_slots_assigned:16384 cluster_known_nodes:3 
▶ negative: the node list without LANGFUSE_AI_GATEWAY_REDIS_CLUSTER_ENABLED
 Container lf-gw-rc-negative Creating 
 Container lf-gw-rc-negative Created 
  exited exit 1 · gateway startup or shutdown failed: LANGFUSE_AI_GATEWAY_REDIS_URL lists several nodes; set LANGFUSE_AI_GATEWAY_REDIS_CLUSTER_ENABLED=true
▶ gateway on the cluster
  /ready → {"status":"ready"} · REDIS_CLUSTER_ENABLED=1
   calls [200, 200, 429] · limit cmx2f0jm1000gpb0727u0gn1j · keys per node {'gw-redis-c1': 2, 'gw-redis-c2': 0, 'gw-redis-c3': 0}
r1 budget      [200, 200, 429] rate_limit_error This API key has spent $0.00 of its $0.00 total budget. An admin can rais · counter on gw-redis-c1, slot 5438 (slot of the org tag: 5438) · gateway-spend keys per node {'gw-redis-c1': 2, 'gw-redis-c2': 0, 'gw-redis-c3': 0}
r2 holder down gw-redis-c1 stopped · rc-key → [503] (0.6 s) overloaded_error Gateway temporarily unavailable · alice-laptop (no budget) → 200
r3 other down  gw-redis-c1 back → rc-key [429] · gw-redis-c2 stopped → rc-key [429, 429, 429]
r4 back        rc-key → 429 · counter 0.00008 USD on gw-redis-c1 · ['cluster_state:ok']
→ results/rerun/20-redis-cluster.json
▶ gateway back on its single gateway-redis; cluster nodes removed
  /ready → {"status":"ready"}
exit 0
```

## 06 audit log

```text
$ bash 06-ee-audit.sh
▶ OSS mode: create and revoke a key
  oss: key cmx2eq9yv0028qp07g90294di · audit records Postgres [] · ClickHouse []
▶ restarting web and worker with the EE overlay
▶ EE mode: create and revoke a key
  ee: key cmx2er2oj0007pe07cdlrriao · audit records Postgres [create,delete] · ClickHouse [create,delete]
▶ back to OSS mode
PASS  OSS (no licence): no audit records for a created and revoked gateway key
PASS  EE licence: create and delete are recorded — Postgres [create,delete] · ClickHouse [create,delete]
exit 0
```

## 07–08 LiteLLM

```text
$ bash 07-litellm-up.sh
▶ generated LiteLLM master key and salt key in labs/v4/ai-gateway/.run
▶ Starting LiteLLM v1.108.0 and its Postgres…
 Image ghcr.io/berriai/litellm:v1.108.0 Pulling 
 f284fb807cae Pulling fs layer 0B
 68ffc26cc254 Pulling fs layer 0B
 d878899917f8 Pulling fs layer 0B
 1bf8e0735489 Pulling fs layer 0B
 ae8fef825b8f Pulling fs layer 0B
 6991dd3ea3c7 Pulling fs layer 0B
 e1f92f48f5be Pulling fs layer 0B
 303b8a16e2aa Pulling fs layer 0B
 048e20eb5a4b Pulling fs layer 0B
 52da8dcee8e9 Pulling fs layer 0B
 052001954dd8 Pulling fs layer 0B
 1ea8871faba4 Pulling fs layer 0B
 0a4dca41f536 Pulling fs layer 0B
 3cda8c498b84 Pulling fs layer 0B
 0e023ac9b70b Pulling fs layer 0B
 82af903fb170 Pulling fs layer 0B
 2aadfbef5b9c Pulling fs layer 0B
 67a7e615a546 Pulling fs layer 0B
 485c9b31c5a7 Pulling fs layer 0B
 09b712853bf1 Pulling fs layer 0B
 9ba53aabcb21 Pulling fs layer 0B
 9be4cc378b9c Pulling fs layer 0B
 5d31da5b5595 Pulling fs layer 0B
 ee2b70e801d7 Pulling fs layer 0B
 44136fa355b3 Already exists 0B
 d878899917f8 Downloading 1.049MB
 f284fb807cae Download complete 0B
 d878899917f8 Downloading 2.097MB
 d878899917f8 Download complete 0B
 d878899917f8 Pull complete 0B
 67a7e615a546 Downloading 1.049MB
 67a7e615a546 Downloading 1.049MB
 68ffc26cc254 Download complete 0B
 67a7e615a546 Downloading 1.049MB
 ae8fef825b8f Download complete 0B
 67a7e615a546 Downloading 1.049MB
 0a4dca41f536 Download complete 0B
 67a7e615a546 Downloading 1.049MB
 67a7e615a546 Downloading 2.097MB
 6991dd3ea3c7 Download complete 0B
 67a7e615a546 Downloading 2.097MB
 e1f92f48f5be Downloading 1.049MB
 67a7e615a546 Downloading 2.097MB
 e1f92f48f5be Downloading 1.049MB
 67a7e615a546 Downloading 2.097MB
 e1f92f48f5be Download complete 0B
 67a7e615a546 Downloading 2.097MB
 67a7e615a546 Downloading 2.097MB
 1bf8e0735489 Downloading 1.049MB
 67a7e615a546 Downloading 3.146MB
 1bf8e0735489 Downloading 1.049MB
 1bf8e0735489 Downloading 2.097MB
 67a7e615a546 Downloading 3.146MB
 048e20eb5a4b Download complete 0B
 67a7e615a546 Downloading 3.146MB
 1bf8e0735489 Download complete 0B
 ae8fef825b8f Pull complete 0B
 6991dd3ea3c7 Pull complete 0B
 1bf8e0735489 Pull complete 0B
 052001954dd8 Download complete 0B
 67a7e615a546 Downloading 3.146MB
 68ffc26cc254 Pull complete 0B
 67a7e615a546 Downloading 3.146MB
 67a7e615a546 Downloading 3.146MB
 303b8a16e2aa Download complete 0B
 1ea8871faba4 Downloading 1.049MB
 67a7e615a546 Downloading 4.194MB
 67a7e615a546 Downloading 4.194MB
 1ea8871faba4 Downloading 1.049MB
 1ea8871faba4 Downloading 2.097MB
 67a7e615a546 Downloading 4.194MB
 67a7e615a546 Downloading 5.243MB
 3cda8c498b84 Download complete 0B
 1ea8871faba4 Downloading 2.097MB
 1ea8871faba4 Downloading 2.097MB
 67a7e615a546 Downloading 5.243MB
 1ea8871faba4 Downloading 3.146MB
 67a7e615a546 Downloading 5.243MB
 1ea8871faba4 Downloading 3.146MB
 67a7e615a546 Downloading 5.243MB
 1ea8871faba4 Downloading 3.146MB
 67a7e615a546 Downloading 5.243MB
 67a7e615a546 Downloading 6.291MB
 1ea8871faba4 Downloading 4.194MB
 0e023ac9b70b Download complete 0B
 1ea8871faba4 Downloading 4.194MB
 67a7e615a546 Downloading 6.291MB
 1ea8871faba4 Downloading 4.194MB
 67a7e615a546 Downloading 6.291MB
 67a7e615a546 Downloading 7.34MB
 52da8dcee8e9 Download complete 0B
 1ea8871faba4 Downloading 5.243MB
 0a4dca41f536 Pull complete 0B
 303b8a16e2aa Pull complete 0B
 52da8dcee8e9 Pull complete 0B
 67a7e615a546 Downloading 7.34MB
 1ea8871faba4 Downloading 5.243MB
 1ea8871faba4 Downloading 5.243MB
 82af903fb170 Download complete 0B
 67a7e615a546 Downloading 7.34MB
 1ea8871faba4 Downloading 5.243MB
 67a7e615a546 Downloading 7.34MB
 1ea8871faba4 Downloading 6.291MB
 67a7e615a546 Downloading 7.34MB
 1ea8871faba4 Downloading 6.291MB
 67a7e615a546 Downloading 8.389MB
 1ea8871faba4 Downloading 6.291MB
 67a7e615a546 Downloading 8.389MB
 67a7e615a546 Downloading 8.389MB
 1ea8871faba4 Downloading 7.34MB
 1ea8871faba4 Downloading 7.34MB
 67a7e615a546 Downloading 9.437MB
 67a7e615a546 Downloading 9.437MB
 1ea8871faba4 Downloading 7.34MB
 1ea8871faba4 Downloading 7.34MB
 67a7e615a546 Downloading 9.437MB
 1ea8871faba4 Downloading 8.389MB
 67a7e615a546 Downloading 9.437MB
 485c9b31c5a7 Downloading 1.049MB
 67a7e615a546 Downloading 10.49MB
 485c9b31c5a7 Downloading 1.049MB
 1ea8871faba4 Downloading 8.389MB
 1ea8871faba4 Downloading 8.389MB
 67a7e615a546 Downloading 10.49MB
 485c9b31c5a7 Downloading 1.049MB
 1ea8871faba4 Downloading 8.389MB
 67a7e615a546 Downloading 10.49MB
 485c9b31c5a7 Downloading 1.049MB
 1ea8871faba4 Downloading 8.389MB
 67a7e615a546 Downloading 10.49MB
 485c9b31c5a7 Downloading 1.049MB
 67a7e615a546 Downloading 11.53MB
 485c9b31c5a7 Downloading 1.049MB
 1ea8871faba4 Downloading 8.389MB
 1ea8871faba4 Downloading 9.437MB
 67a7e615a546 Downloading 11.53MB
 485c9b31c5a7 Downloading 1.049MB
 1ea8871faba4 Downloading 9.437MB
 67a7e615a546 Downloading 11.53MB
 485c9b31c5a7 Downloading 2.097MB
 67a7e615a546 Downloading 12.58MB
 485c9b31c5a7 Downloading 2.097MB
 1ea8871faba4 Downloading 9.437MB
 67a7e615a546 Downloading 12.58MB
 485c9b31c5a7 Downloading 2.097MB
 1ea8871faba4 Downloading 9.437MB
 67a7e615a546 Downloading 12.58MB
 485c9b31c5a7 Downloading 2.097MB
 1ea8871faba4 Downloading 9.437MB
 1ea8871faba4 Downloading 10.49MB
 67a7e615a546 Downloading 12.58MB
 485c9b31c5a7 Downloading 2.097MB
 67a7e615a546 Downloading 13.63MB
 485c9b31c5a7 Downloading 3.146MB
 1ea8871faba4 Downloading 10.49MB
 1ea8871faba4 Downloading 10.49MB
 67a7e615a546 Downloading 13.63MB
 485c9b31c5a7 Downloading 3.146MB
 67a7e615a546 Downloading 13.63MB
 485c9b31c5a7 Downloading 3.146MB
 1ea8871faba4 Downloading 10.49MB
 1ea8871faba4 Downloading 10.49MB
 67a7e615a546 Downloading 13.63MB
 485c9b31c5a7 Downloading 3.146MB
 1ea8871faba4 Downloading 10.49MB
 67a7e615a546 Downloading 13.63MB
 485c9b31c5a7 Downloading 3.146MB
 67a7e615a546 Downloading 14.68MB
 485c9b31c5a7 Downloading 4.194MB
 1ea8871faba4 Downloading 11.53MB
 485c9b31c5a7 Downloading 4.194MB
 1ea8871faba4 Downloading 11.53MB
 67a7e615a546 Downloading 14.68MB
 67a7e615a546 Downloading 14.68MB
 485c9b31c5a7 Downloading 4.194MB
 1ea8871faba4 Downloading 11.53MB
 67a7e615a546 Downloading 14.68MB
 485c9b31c5a7 Downloading 4.194MB
 1ea8871faba4 Downloading 11.53MB
 1ea8871faba4 Downloading 11.53MB
 67a7e615a546 Downloading 15.73MB
 485c9b31c5a7 Downloading 4.194MB
 67a7e615a546 Downloading 15.73MB
 485c9b31c5a7 Downloading 5.243MB
 1ea8871faba4 Downloading 12.58MB
 67a7e615a546 Downloading 15.73MB
 485c9b31c5a7 Downloading 5.243MB
 1ea8871faba4 Downloading 12.58MB
 1ea8871faba4 Downloading 12.58MB
 67a7e615a546 Downloading 15.73MB
 485c9b31c5a7 Downloading 5.243MB
 1ea8871faba4 Downloading 12.58MB
 67a7e615a546 Downloading 15.73MB
 485c9b31c5a7 Downloading 5.243MB
 1ea8871faba4 Downloading 12.58MB
 67a7e615a546 Downloading 16.78MB
 485c9b31c5a7 Downloading 5.243MB
 1ea8871faba4 Downloading 13.63MB
 67a7e615a546 Downloading 16.78MB
 485c9b31c5a7 Downloading 6.291MB
 1ea8871faba4 Downloading 13.63MB
 67a7e615a546 Downloading 16.78MB
 485c9b31c5a7 Downloading 6.291MB
 67a7e615a546 Downloading 16.78MB
 485c9b31c5a7 Downloading 6.291MB
 1ea8871faba4 Downloading 13.63MB
 67a7e615a546 Downloading 17.83MB
 485c9b31c5a7 Downloading 6.291MB
 1ea8871faba4 Downloading 13.63MB
 67a7e615a546 Downloading 17.83MB
 485c9b31c5a7 Downloading 6.291MB
 1ea8871faba4 Downloading 13.63MB
 67a7e615a546 Downloading 17.83MB
 485c9b31c5a7 Downloading 7.34MB
 1ea8871faba4 Downloading 14.68MB
 67a7e615a546 Downloading 17.83MB
 485c9b31c5a7 Downloading 7.34MB
 1ea8871faba4 Downloading 14.68MB
 67a7e615a546 Downloading 18.87MB
 485c9b31c5a7 Downloading 7.34MB
 1ea8871faba4 Downloading 14.68MB
 1ea8871faba4 Downloading 14.68MB
 67a7e615a546 Downloading 18.87MB
 485c9b31c5a7 Downloading 7.34MB
 67a7e615a546 Downloading 18.87MB
 485c9b31c5a7 Downloading 7.34MB
 1ea8871faba4 Downloading 14.68MB
 1ea8871faba4 Downloading 14.68MB
 67a7e615a546 Downloading 18.87MB
 485c9b31c5a7 Downloading 8.389MB
 67a7e615a546 Downloading 18.87MB
 485c9b31c5a7 Downloading 8.389MB
 1ea8871faba4 Downloading 15.73MB
 67a7e615a546 Downloading 19.92MB
 485c9b31c5a7 Downloading 8.389MB
 1ea8871faba4 Downloading 15.73MB
 67a7e615a546 Downloading 19.92MB
 485c9b31c5a7 Downloading 8.389MB
 1ea8871faba4 Downloading 15.73MB
 485c9b31c5a7 Downloading 8.389MB
 1ea8871faba4 Downloading 15.73MB
 67a7e615a546 Downloading 19.92MB
 67a7e615a546 Downloading 19.92MB
 485c9b31c5a7 Downloading 9.437MB
 1ea8871faba4 Downloading 15.73MB
 67a7e615a546 Downloading 20.97MB
 485c9b31c5a7 Downloading 9.437MB
 1ea8871faba4 Downloading 16.78MB
 67a7e615a546 Downloading 20.97MB
 485c9b31c5a7 Downloading 9.437MB
 1ea8871faba4 Downloading 16.78MB
 67a7e615a546 Downloading 20.97MB
 485c9b31c5a7 Downloading 9.437MB
 1ea8871faba4 Downloading 16.78MB
 67a7e615a546 Downloading 22.02MB
 485c9b31c5a7 Downloading 9.437MB
 1ea8871faba4 Downloading 16.78MB
 1ea8871faba4 Downloading 16.78MB
 67a7e615a546 Downloading 22.02MB
 485c9b31c5a7 Downloading 10.49MB
 485c9b31c5a7 Downloading 10.49MB
 1ea8871faba4 Downloading 16.78MB
 67a7e615a546 Downloading 22.02MB
 1ea8871faba4 Downloading 17.83MB
 67a7e615a546 Downloading 22.02MB
 485c9b31c5a7 Downloading 10.49MB
 1ea8871faba4 Downloading 17.83MB
 67a7e615a546 Downloading 23.07MB
 485c9b31c5a7 Downloading 10.49MB
 1ea8871faba4 Downloading 17.83MB
 67a7e615a546 Downloading 23.07MB
 485c9b31c5a7 Downloading 10.49MB
 485c9b31c5a7 Downloading 10.49MB
 1ea8871faba4 Downloading 17.83MB
 67a7e615a546 Downloading 23.07MB
 67a7e615a546 Downloading 23.07MB
 485c9b31c5a7 Downloading 11.53MB
 1ea8871faba4 Downloading 17.83MB
 1ea8871faba4 Downloading 18.87MB
 67a7e615a546 Downloading 23.07MB
 485c9b31c5a7 Downloading 11.53MB
 1ea8871faba4 Downloading 18.87MB
 67a7e615a546 Downloading 24.12MB
 485c9b31c5a7 Downloading 11.53MB
 1ea8871faba4 Downloading 18.87MB
 67a7e615a546 Downloading 24.12MB
 485c9b31c5a7 Downloading 11.53MB
 1ea8871faba4 Downloading 18.87MB
 67a7e615a546 Downloading 24.12MB
 485c9b31c5a7 Downloading 11.53MB
 1ea8871faba4 Downloading 18.87MB
 67a7e615a546 Downloading 24.12MB
 485c9b31c5a7 Downloading 12.58MB
 1ea8871faba4 Downloading 18.87MB
 67a7e615a546 Downloading 25.17MB
 485c9b31c5a7 Downloading 12.58MB
 1ea8871faba4 Downloading 19.92MB
 67a7e615a546 Downloading 25.17MB
 485c9b31c5a7 Downloading 12.58MB
 1ea8871faba4 Downloading 19.92MB
 67a7e615a546 Downloading 25.17MB
 485c9b31c5a7 Downloading 12.58MB
 67a7e615a546 Downloading 25.17MB
 485c9b31c5a7 Downloading 13.63MB
 1ea8871faba4 Downloading 19.92MB
 67a7e615a546 Downloading 26.21MB
 485c9b31c5a7 Downloading 13.63MB
 1ea8871faba4 Downloading 19.92MB
 67a7e615a546 Downloading 26.21MB
 485c9b31c5a7 Downloading 13.63MB
 1ea8871faba4 Downloading 19.92MB
 67a7e615a546 Downloading 26.21MB
 485c9b31c5a7 Downloading 13.63MB
 1ea8871faba4 Downloading 19.92MB
 1ea8871faba4 Downloading 20.97MB
 67a7e615a546 Downloading 26.21MB
 485c9b31c5a7 Downloading 13.63MB
 67a7e615a546 Downloading 26.21MB
 485c9b31c5a7 Downloading 13.63MB
 1ea8871faba4 Downloading 20.97MB
 67a7e615a546 Downloading 26.21MB
 485c9b31c5a7 Downloading 13.63MB
 1ea8871faba4 Downloading 20.97MB
 67a7e615a546 Downloading 27.26MB
 485c9b31c5a7 Downloading 13.63MB
 1ea8871faba4 Downloading 20.97MB
 67a7e615a546 Downloading 27.26MB
 485c9b31c5a7 Downloading 14.68MB
 1ea8871faba4 Downloading 20.97MB
 67a7e615a546 Downloading 27.26MB
 485c9b31c5a7 Downloading 14.68MB
 1ea8871faba4 Downloading 20.97MB
 67a7e615a546 Downloading 27.26MB
 485c9b31c5a7 Downloading 14.68MB
 1ea8871faba4 Downloading 20.97MB
 1ea8871faba4 Downloading 20.97MB
 67a7e615a546 Downloading 27.26MB
 485c9b31c5a7 Downloading 14.68MB
 1ea8871faba4 Downloading 20.97MB
 67a7e615a546 Downloading 27.26MB
 485c9b31c5a7 Downloading 14.68MB
 1ea8871faba4 Downloading 22.02MB
 67a7e615a546 Downloading 28.31MB
 485c9b31c5a7 Downloading 14.68MB
 1ea8871faba4 Downloading 22.02MB
 67a7e615a546 Downloading 28.31MB
 485c9b31c5a7 Download complete 0B
 1ea8871faba4 Downloading 22.02MB
 67a7e615a546 Downloading 28.31MB
 67a7e615a546 Downloading 29.36MB
 1ea8871faba4 Downloading 22.02MB
 67a7e615a546 Downloading 29.36MB
 1ea8871faba4 Downloading 23.07MB
 67a7e615a546 Downloading 30.41MB
 1ea8871faba4 Downloading 23.07MB
 67a7e615a546 Downloading 30.41MB
 1ea8871faba4 Downloading 23.07MB
 1ea8871faba4 Downloading 24.12MB
 67a7e615a546 Downloading 30.41MB
 67a7e615a546 Downloading 30.41MB
 ee2b70e801d7 Downloading 1.049MB
 1ea8871faba4 Downloading 24.12MB
 67a7e615a546 Downloading 30.41MB
 ee2b70e801d7 Downloading 1.049MB
 1ea8871faba4 Downloading 24.12MB
 1ea8871faba4 Downloading 24.12MB
 67a7e615a546 Downloading 31.46MB
 ee2b70e801d7 Downloading 1.049MB
 ee2b70e801d7 Downloading 1.049MB
 1ea8871faba4 Downloading 24.12MB
 67a7e615a546 Downloading 31.46MB
 67a7e615a546 Downloading 32.51MB
 ee2b70e801d7 Downloading 1.049MB
 1ea8871faba4 Downloading 25.17MB
 ee2b70e801d7 Downloading 2.097MB
 1ea8871faba4 Downloading 25.17MB
 67a7e615a546 Downloading 32.51MB
 67a7e615a546 Downloading 32.51MB
 ee2b70e801d7 Downloading 2.097MB
 1ea8871faba4 Downloading 25.17MB
 1ea8871faba4 Downloading 25.17MB
 67a7e615a546 Downloading 32.51MB
 ee2b70e801d7 Downloading 2.097MB
 67a7e615a546 Downloading 32.51MB
 ee2b70e801d7 Downloading 2.097MB
 1ea8871faba4 Downloading 25.17MB
 1ea8871faba4 Downloading 25.17MB
 67a7e615a546 Downloading 33.55MB
 ee2b70e801d7 Downloading 2.097MB
 67a7e615a546 Downloading 33.55MB
 ee2b70e801d7 Downloading 2.097MB
 1ea8871faba4 Downloading 26.21MB
 67a7e615a546 Downloading 33.55MB
 ee2b70e801d7 Downloading 2.097MB
 1ea8871faba4 Downloading 26.21MB
 67a7e615a546 Downloading 33.55MB
 ee2b70e801d7 Downloading 3.146MB
 1ea8871faba4 Downloading 26.21MB
 67a7e615a546 Downloading 34.6MB
 ee2b70e801d7 Download complete 0B
 1ea8871faba4 Downloading 26.21MB
 1ea8871faba4 Downloading 26.21MB
 67a7e615a546 Downloading 34.6MB
 67a7e615a546 Downloading 34.6MB
 1ea8871faba4 Downloading 27.26MB
 09b712853bf1 Download complete 0B
 67a7e615a546 Downloading 35.65MB
 1ea8871faba4 Downloading 27.26MB
 67a7e615a546 Downloading 35.65MB
 1ea8871faba4 Downloading 28.31MB
 1ea8871faba4 Downloading 28.31MB
 67a7e615a546 Downloading 35.65MB
 1ea8871faba4 Downloading 28.31MB
 67a7e615a546 Downloading 36.7MB
 67a7e615a546 Downloading 36.7MB
 1ea8871faba4 Downloading 28.31MB
 67a7e615a546 Downloading 36.7MB
 1ea8871faba4 Downloading 28.31MB
 1ea8871faba4 Downloading 28.31MB
 67a7e615a546 Downloading 37.75MB
 67a7e615a546 Downloading 37.75MB
 1ea8871faba4 Downloading 29.36MB
 1ea8871faba4 Downloading 29.36MB
 67a7e615a546 Downloading 37.75MB
 9be4cc378b9c Downloading 1.049MB
 1ea8871faba4 Downloading 29.36MB
 67a7e615a546 Downloading 37.75MB
 9be4cc378b9c Downloading 1.049MB
 67a7e615a546 Downloading 37.75MB
 9be4cc378b9c Downloading 1.049MB
 1ea8871faba4 Downloading 29.36MB
 67a7e615a546 Downloading 38.8MB
 9be4cc378b9c Downloading 1.049MB
 1ea8871faba4 Downloading 30.41MB
 67a7e615a546 Downloading 38.8MB
 9be4cc378b9c Downloading 1.049MB
 1ea8871faba4 Downloading 30.41MB
 67a7e615a546 Downloading 38.8MB
 9be4cc378b9c Downloading 1.049MB
 1ea8871faba4 Downloading 30.41MB
 1ea8871faba4 Downloading 30.41MB
 67a7e615a546 Downloading 38.8MB
 9be4cc378b9c Downloading 2.097MB
 1ea8871faba4 Downloading 30.41MB
 67a7e615a546 Downloading 39.85MB
 9be4cc378b9c Downloading 2.097MB
 9be4cc378b9c Downloading 2.097MB
 1ea8871faba4 Downloading 31.46MB
 67a7e615a546 Downloading 39.85MB
 1ea8871faba4 Downloading 31.46MB
 67a7e615a546 Downloading 39.85MB
 9be4cc378b9c Downloading 2.097MB
 67a7e615a546 Downloading 39.85MB
 9be4cc378b9c Downloading 2.097MB
 1ea8871faba4 Downloading 31.46MB
 67a7e615a546 Downloading 40.89MB
 9be4cc378b9c Downloading 2.097MB
 1ea8871faba4 Downloading 31.46MB
 67a7e615a546 Downloading 40.89MB
 9be4cc378b9c Downloading 2.097MB
 1ea8871faba4 Downloading 31.46MB
 67a7e615a546 Downloading 40.89MB
 9be4cc378b9c Downloading 2.097MB
 1ea8871faba4 Downloading 32.51MB
 67a7e615a546 Downloading 41.94MB
 9be4cc378b9c Downloading 3.146MB
 1ea8871faba4 Downloading 32.51MB
 67a7e615a546 Downloading 41.94MB
 9be4cc378b9c Downloading 3.146MB
 1ea8871faba4 Downloading 32.51MB
 67a7e615a546 Downloading 41.94MB
 9be4cc378b9c Downloading 3.146MB
 1ea8871faba4 Downloading 32.51MB
 1ea8871faba4 Downloading 32.51MB
 67a7e615a546 Downloading 42.99MB
 9be4cc378b9c Downloading 3.146MB
 1ea8871faba4 Downloading 33.55MB
 67a7e615a546 Downloading 42.99MB
 9be4cc378b9c Downloading 3.146MB
 67a7e615a546 Downloading 42.99MB
 9be4cc378b9c Downloading 3.146MB
 1ea8871faba4 Downloading 33.55MB
 1ea8871faba4 Downloading 33.55MB
 67a7e615a546 Downloading 42.99MB
 9be4cc378b9c Downloading 3.146MB
 67a7e615a546 Downloading 44.04MB
 9be4cc378b9c Downloading 4.194MB
 1ea8871faba4 Downloading 33.55MB
 67a7e615a546 Downloading 44.04MB
 9be4cc378b9c Downloading 4.194MB
 1ea8871faba4 Downloading 33.55MB
 67a7e615a546 Downloading 44.04MB
 9be4cc378b9c Downloading 4.194MB
 1ea8871faba4 Downloading 34.6MB
 67a7e615a546 Downloading 44.04MB
 9be4cc378b9c Downloading 4.194MB
 1ea8871faba4 Downloading 34.6MB
 1ea8871faba4 Downloading 34.6MB
 67a7e615a546 Downloading 45.09MB
 9be4cc378b9c Downloading 4.194MB
 67a7e615a546 Downloading 45.09MB
 9be4cc378b9c Downloading 4.194MB
 1ea8871faba4 Downloading 34.6MB
 1ea8871faba4 Downloading 34.6MB
 67a7e615a546 Downloading 45.09MB
 9be4cc378b9c Downloading 4.194MB
 1ea8871faba4 Downloading 34.6MB
 67a7e615a546 Downloading 45.09MB
 9be4cc378b9c Downloading 5.243MB
 67a7e615a546 Downloading 46.14MB
 9be4cc378b9c Downloading 5.243MB
 1ea8871faba4 Downloading 35.65MB
 67a7e615a546 Downloading 46.14MB
 9be4cc378b9c Downloading 5.243MB
 1ea8871faba4 Downloading 35.65MB
 67a7e615a546 Downloading 46.14MB
 9be4cc378b9c Downloading 5.243MB
 1ea8871faba4 Downloading 35.65MB
 9be4cc378b9c Downloading 6.291MB
 1ea8871faba4 Downloading 35.65MB
 67a7e615a546 Downloading 46.14MB
 67a7e615a546 Downloading 47.19MB
 9be4cc378b9c Downloading 6.291MB
 1ea8871faba4 Downloading 35.65MB
 67a7e615a546 Downloading 47.19MB
 9be4cc378b9c Downloading 6.291MB
 1ea8871faba4 Downloading 35.65MB
 67a7e615a546 Downloading 47.19MB
 9be4cc378b9c Downloading 6.291MB
 1ea8871faba4 Downloading 36.7MB
 67a7e615a546 Downloading 47.19MB
 9be4cc378b9c Downloading 6.291MB
 1ea8871faba4 Downloading 36.7MB
 67a7e615a546 Downloading 47.19MB
 9be4cc378b9c Downloading 7.34MB
 1ea8871faba4 Downloading 36.7MB
 67a7e615a546 Downloading 48.23MB
 9be4cc378b9c Downloading 7.34MB
 1ea8871faba4 Downloading 36.7MB
 67a7e615a546 Downloading 48.23MB
 9be4cc378b9c Downloading 7.34MB
 1ea8871faba4 Downloading 36.7MB
 1ea8871faba4 Downloading 36.7MB
 67a7e615a546 Downloading 48.23MB
 9be4cc378b9c Downloading 7.34MB
 67a7e615a546 Downloading 48.23MB
 9be4cc378b9c Downloading 7.34MB
 1ea8871faba4 Downloading 37.75MB
 1ea8871faba4 Downloading 37.75MB
 67a7e615a546 Downloading 49.28MB
 9be4cc378b9c Downloading 8.389MB
 67a7e615a546 Downloading 49.28MB
 9be4cc378b9c Downloading 8.389MB
 1ea8871faba4 Downloading 37.75MB
 67a7e615a546 Downloading 49.28MB
 9be4cc378b9c Downloading 8.389MB
 1ea8871faba4 Downloading 37.75MB
 67a7e615a546 Downloading 49.28MB
 9be4cc378b9c Downloading 8.389MB
 1ea8871faba4 Downloading 37.75MB
 1ea8871faba4 Downloading 38.8MB
 67a7e615a546 Downloading 50.33MB
 9be4cc378b9c Downloading 8.389MB
 67a7e615a546 Downloading 50.33MB
 9be4cc378b9c Downloading 9.437MB
 1ea8871faba4 Downloading 38.8MB
 67a7e615a546 Downloading 50.33MB
 9be4cc378b9c Downloading 9.437MB
 1ea8871faba4 Downloading 38.8MB
 67a7e615a546 Downloading 50.33MB
 9be4cc378b9c Downloading 9.437MB
 1ea8871faba4 Downloading 38.8MB
 1ea8871faba4 Downloading 38.8MB
 67a7e615a546 Downloading 51.38MB
 9be4cc378b9c Downloading 9.437MB
 67a7e615a546 Downloading 51.38MB
 9be4cc378b9c Downloading 9.437MB
 1ea8871faba4 Downloading 38.8MB
 67a7e615a546 Downloading 51.38MB
 9be4cc378b9c Downloading 10.49MB
 1ea8871faba4 Downloading 39.85MB
 67a7e615a546 Downloading 52.43MB
 9be4cc378b9c Downloading 10.49MB
 1ea8871faba4 Downloading 39.85MB
 67a7e615a546 Downloading 52.43MB
 9be4cc378b9c Downloading 10.49MB
 1ea8871faba4 Downloading 39.85MB
 1ea8871faba4 Downloading 39.85MB
 67a7e615a546 Downloading 52.43MB
 9be4cc378b9c Downloading 10.49MB
 67a7e615a546 Downloading 52.43MB
 9be4cc378b9c Downloading 10.49MB
 1ea8871faba4 Downloading 39.85MB
 67a7e615a546 Downloading 53.48MB
 9be4cc378b9c Downloading 10.49MB
 1ea8871faba4 Downloading 39.85MB
 1ea8871faba4 Downloading 40.89MB
 67a7e615a546 Downloading 53.48MB
 9be4cc378b9c Downloading 10.49MB
 1ea8871faba4 Downloading 40.89MB
 67a7e615a546 Downloading 53.48MB
 9be4cc378b9c Downloading 11.53MB
 67a7e615a546 Downloading 53.48MB
 9be4cc378b9c Downloading 11.53MB
 1ea8871faba4 Downloading 40.89MB
 1ea8871faba4 Downloading 40.89MB
 67a7e615a546 Downloading 54.53MB
 9be4cc378b9c Downloading 11.53MB
 1ea8871faba4 Downloading 40.89MB
 67a7e615a546 Downloading 54.53MB
 9be4cc378b9c Downloading 11.53MB
 1ea8871faba4 Downloading 41.94MB
 67a7e615a546 Downloading 54.53MB
 9be4cc378b9c Downloading 11.53MB
 67a7e615a546 Downloading 55.57MB
 9be4cc378b9c Downloading 12.58MB
 1ea8871faba4 Downloading 41.94MB
 1ea8871faba4 Downloading 41.94MB
 67a7e615a546 Downloading 55.57MB
 9be4cc378b9c Downloading 12.58MB
 67a7e615a546 Downloading 55.57MB
 9be4cc378b9c Downloading 12.58MB
 1ea8871faba4 Downloading 41.94MB
 67a7e615a546 Downloading 55.57MB
 9be4cc378b9c Downloading 12.58MB
 1ea8871faba4 Downloading 41.94MB
 1ea8871faba4 Downloading 41.94MB
 67a7e615a546 Downloading 55.57MB
 9be4cc378b9c Downloading 12.58MB
 1ea8871faba4 Downloading 42.99MB
 67a7e615a546 Downloading 56.62MB
 9be4cc378b9c Downloading 12.58MB
 1ea8871faba4 Downloading 42.99MB
 67a7e615a546 Downloading 56.62MB
 9be4cc378b9c Downloading 13.63MB
 67a7e615a546 Downloading 56.62MB
 9be4cc378b9c Downloading 13.63MB
 1ea8871faba4 Downloading 42.99MB
 67a7e615a546 Downloading 56.62MB
 9be4cc378b9c Downloading 13.63MB
 1ea8871faba4 Downloading 42.99MB
 67a7e615a546 Downloading 57.67MB
 9be4cc378b9c Downloading 13.63MB
 1ea8871faba4 Downloading 42.99MB
 67a7e615a546 Downloading 57.67MB
 9be4cc378b9c Downloading 14.68MB
 1ea8871faba4 Downloading 44.04MB
 1ea8871faba4 Downloading 44.04MB
 67a7e615a546 Downloading 57.67MB
 9be4cc378b9c Downloading 14.68MB
 67a7e615a546 Downloading 57.67MB
 9be4cc378b9c Downloading 14.68MB
 1ea8871faba4 Downloading 44.04MB
 67a7e615a546 Downloading 57.67MB
 9be4cc378b9c Downloading 14.68MB
 1ea8871faba4 Downloading 44.04MB
 67a7e615a546 Downloading 58.72MB
 9be4cc378b9c Downloading 15.73MB
 1ea8871faba4 Downloading 44.04MB
 1ea8871faba4 Downloading 45.09MB
 67a7e615a546 Downloading 58.72MB
 9be4cc378b9c Downloading 15.73MB
 1ea8871faba4 Downloading 45.09MB
 67a7e615a546 Downloading 58.72MB
 9be4cc378b9c Downloading 15.73MB
 67a7e615a546 Downloading 58.72MB
 9be4cc378b9c Downloading 15.73MB
 1ea8871faba4 Downloading 45.09MB
 1ea8871faba4 Downloading 45.09MB
 67a7e615a546 Downloading 58.72MB
 9be4cc378b9c Downloading 15.73MB
 1ea8871faba4 Downloading 45.09MB
 67a7e615a546 Downloading 59.77MB
 9be4cc378b9c Downloading 15.73MB
 1ea8871faba4 Downloading 46.14MB
 67a7e615a546 Downloading 59.77MB
 9be4cc378b9c Downloading 16.78MB
 9be4cc378b9c Downloading 16.78MB
 1ea8871faba4 Downloading 46.14MB
 67a7e615a546 Downloading 59.77MB
 67a7e615a546 Downloading 60.82MB
 9be4cc378b9c Downloading 16.78MB
 1ea8871faba4 Downloading 46.14MB
 67a7e615a546 Downloading 60.82MB
 9be4cc378b9c Downloading 16.78MB
 1ea8871faba4 Downloading 46.14MB
 1ea8871faba4 Downloading 46.14MB
 67a7e615a546 Downloading 60.82MB
 9be4cc378b9c Downloading 16.78MB
 67a7e615a546 Downloading 60.82MB
 9be4cc378b9c Downloading 16.78MB
 1ea8871faba4 Downloading 46.14MB
 1ea8871faba4 Downloading 46.14MB
 67a7e615a546 Downloading 60.82MB
 9be4cc378b9c Downloading 17.83MB
 67a7e615a546 Downloading 60.82MB
 9be4cc378b9c Downloading 17.83MB
 1ea8871faba4 Downloading 46.14MB
 67a7e615a546 Downloading 61.87MB
 9be4cc378b9c Downloading 17.83MB
 1ea8871faba4 Downloading 47.19MB
 1ea8871faba4 Downloading 47.19MB
 67a7e615a546 Downloading 61.87MB
 9be4cc378b9c Downloading 17.83MB
 1ea8871faba4 Downloading 47.19MB
 67a7e615a546 Downloading 61.87MB
 9be4cc378b9c Downloading 18.87MB
 67a7e615a546 Downloading 62.91MB
 9be4cc378b9c Downloading 18.87MB
 1ea8871faba4 Downloading 47.19MB
 67a7e615a546 Downloading 62.91MB
 9be4cc378b9c Downloading 18.87MB
 1ea8871faba4 Downloading 48.23MB
 1ea8871faba4 Downloading 48.23MB
 67a7e615a546 Downloading 62.91MB
 9be4cc378b9c Downloading 18.87MB
 67a7e615a546 Downloading 62.91MB
 9be4cc378b9c Downloading 18.87MB
 1ea8871faba4 Downloading 48.23MB
 67a7e615a546 Downloading 62.91MB
 9be4cc378b9c Downloading 19.92MB
 1ea8871faba4 Downloading 48.23MB
 67a7e615a546 Downloading 63.96MB
 9be4cc378b9c Downloading 19.92MB
 1ea8871faba4 Downloading 48.23MB
 1ea8871faba4 Downloading 49.28MB
 67a7e615a546 Downloading 63.96MB
 9be4cc378b9c Downloading 19.92MB
 1ea8871faba4 Downloading 49.28MB
 67a7e615a546 Downloading 63.96MB
 9be4cc378b9c Downloading 19.92MB
 67a7e615a546 Downloading 63.96MB
 9be4cc378b9c Downloading 19.92MB
 1ea8871faba4 Downloading 49.28MB
 67a7e615a546 Downloading 65.01MB
 9be4cc378b9c Downloading 20.97MB
 1ea8871faba4 Downloading 49.28MB
 67a7e615a546 Downloading 65.01MB
 9be4cc378b9c Downloading 20.97MB
 1ea8871faba4 Downloading 49.28MB
 67a7e615a546 Downloading 65.01MB
 9be4cc378b9c Downloading 20.97MB
 1ea8871faba4 Downloading 50.33MB
 67a7e615a546 Downloading 66.06MB
 9be4cc378b9c Downloading 20.97MB
 1ea8871faba4 Downloading 50.33MB
 67a7e615a546 Downloading 66.06MB
 9be4cc378b9c Downloading 20.97MB
 1ea8871faba4 Downloading 50.33MB
 67a7e615a546 Downloading 66.06MB
 9be4cc378b9c Downloading 20.97MB
 1ea8871faba4 Downloading 50.33MB
 67a7e615a546 Downloading 66.06MB
 9be4cc378b9c Downloading 20.97MB
 1ea8871faba4 Downloading 50.33MB
 67a7e615a546 Downloading 66.06MB
 9be4cc378b9c Downloading 20.97MB
 1ea8871faba4 Downloading 50.33MB
 1ea8871faba4 Downloading 51.38MB
 67a7e615a546 Downloading 67.11MB
 9be4cc378b9c Downloading 22.02MB
 67a7e615a546 Downloading 67.11MB
 9be4cc378b9c Downloading 22.02MB
 1ea8871faba4 Downloading 51.38MB
 67a7e615a546 Downloading 68.16MB
 9be4cc378b9c Downloading 22.02MB
 1ea8871faba4 Downloading 51.38MB
 1ea8871faba4 Downloading 51.38MB
 67a7e615a546 Downloading 68.16MB
 9be4cc378b9c Downloading 22.02MB
 1ea8871faba4 Downloading 51.38MB
 67a7e615a546 Downloading 68.16MB
 9be4cc378b9c Downloading 22.02MB
 67a7e615a546 Downloading 68.16MB
 9be4cc378b9c Downloading 23.07MB
 1ea8871faba4 Downloading 52.43MB
 1ea8871faba4 Downloading 52.43MB
 67a7e615a546 Downloading 69.21MB
 9be4cc378b9c Downloading 23.07MB
 1ea8871faba4 Downloading 52.43MB
 67a7e615a546 Downloading 69.21MB
 9be4cc378b9c Downloading 23.07MB
 67a7e615a546 Downloading 69.21MB
 9be4cc378b9c Downloading 23.07MB
 1ea8871faba4 Downloading 52.43MB
 1ea8871faba4 Downloading 52.43MB
 67a7e615a546 Downloading 70.25MB
 9be4cc378b9c Downloading 23.07MB
 67a7e615a546 Downloading 70.25MB
 9be4cc378b9c Downloading 23.07MB
 1ea8871faba4 Downloading 52.43MB
 67a7e615a546 Downloading 70.25MB
 9be4cc378b9c Downloading 24.12MB
 1ea8871faba4 Downloading 53.48MB
 1ea8871faba4 Downloading 53.48MB
 67a7e615a546 Downloading 70.25MB
 9be4cc378b9c Downloading 24.12MB
 67a7e615a546 Downloading 70.25MB
 9be4cc378b9c Downloading 24.12MB
 1ea8871faba4 Downloading 53.48MB
 67a7e615a546 Downloading 71.3MB
 9be4cc378b9c Downloading 24.12MB
 1ea8871faba4 Downloading 53.48MB
 9be4cc378b9c Downloading 24.12MB
 1ea8871faba4 Downloading 53.48MB
 67a7e615a546 Downloading 71.3MB
 9be4cc378b9c Downloading 24.12MB
 1ea8871faba4 Downloading 53.48MB
 67a7e615a546 Downloading 71.3MB
 9be4cc378b9c Downloading 25.17MB
 1ea8871faba4 Downloading 54.53MB
 67a7e615a546 Downloading 72.35MB
 67a7e615a546 Downloading 72.35MB
 9be4cc378b9c Downloading 25.17MB
 1ea8871faba4 Downloading 54.53MB
 67a7e615a546 Downloading 72.35MB
 9be4cc378b9c Downloading 25.17MB
 1ea8871faba4 Downloading 54.53MB
 67a7e615a546 Downloading 72.35MB
 9be4cc378b9c Downloading 25.17MB
 1ea8871faba4 Downloading 54.53MB
 1ea8871faba4 Downloading 54.53MB
 67a7e615a546 Downloading 72.35MB
 9be4cc378b9c Downloading 25.17MB
 67a7e615a546 Downloading 72.35MB
 9be4cc378b9c Downloading 25.17MB
 1ea8871faba4 Downloading 54.53MB
 1ea8871faba4 Downloading 55.57MB
 67a7e615a546 Downloading 73.4MB
 9be4cc378b9c Downloading 26.21MB
 1ea8871faba4 Downloading 55.57MB
 67a7e615a546 Downloading 73.4MB
 9be4cc378b9c Downloading 26.21MB
 1ea8871faba4 Downloading 55.57MB
 67a7e615a546 Downloading 73.4MB
 9be4cc378b9c Downloading 26.21MB
 1ea8871faba4 Downloading 55.57MB
 67a7e615a546 Downloading 74.45MB
 9be4cc378b9c Downloading 26.21MB
 1ea8871faba4 Downloading 56.62MB
 67a7e615a546 Downloading 74.45MB
 9be4cc378b9c Downloading 26.21MB
 1ea8871faba4 Downloading 56.62MB
 67a7e615a546 Downloading 74.45MB
 9be4cc378b9c Downloading 27.26MB
 1ea8871faba4 Downloading 56.62MB
 67a7e615a546 Downloading 74.45MB
 9be4cc378b9c Downloading 27.26MB
 1ea8871faba4 Downloading 56.62MB
 67a7e615a546 Downloading 74.45MB
 9be4cc378b9c Downloading 27.26MB
 67a7e615a546 Downloading 75.5MB
 9be4cc378b9c Downloading 27.26MB
 1ea8871faba4 Downloading 56.62MB
 9be4cc378b9c Downloading 27.26MB
 1ea8871faba4 Downloading 57.67MB
 67a7e615a546 Downloading 75.5MB
 1ea8871faba4 Downloading 57.67MB
 67a7e615a546 Downloading 75.5MB
 9be4cc378b9c Downloading 28.31MB
 67a7e615a546 Downloading 75.5MB
 9be4cc378b9c Downloading 28.31MB
 1ea8871faba4 Downloading 57.67MB
 67a7e615a546 Downloading 75.5MB
 9be4cc378b9c Downloading 28.31MB
 1ea8871faba4 Downloading 57.67MB
 1ea8871faba4 Downloading 58.72MB
 67a7e615a546 Downloading 76.55MB
 9be4cc378b9c Downloading 28.31MB
 1ea8871faba4 Downloading 58.72MB
 67a7e615a546 Downloading 76.55MB
 9be4cc378b9c Downloading 28.31MB
 1ea8871faba4 Downloading 58.72MB
 67a7e615a546 Downloading 76.55MB
 9be4cc378b9c Downloading 29.36MB
 67a7e615a546 Downloading 76.55MB
 9be4cc378b9c Downloading 29.36MB
 1ea8871faba4 Downloading 58.72MB
 67a7e615a546 Downloading 76.55MB
 9be4cc378b9c Downloading 29.36MB
 1ea8871faba4 Downloading 58.72MB
 1ea8871faba4 Downloading 59.77MB
 67a7e615a546 Downloading 77.59MB
 9be4cc378b9c Downloading 29.36MB
 9be4cc378b9c Downloading 30.41MB
 1ea8871faba4 Downloading 59.77MB
 67a7e615a546 Downloading 77.59MB
 67a7e615a546 Downloading 77.59MB
 9be4cc378b9c Downloading 30.41MB
 1ea8871faba4 Downloading 59.77MB
 67a7e615a546 Downloading 77.59MB
 9be4cc378b9c Downloading 30.41MB
 1ea8871faba4 Downloading 59.77MB
 1ea8871faba4 Downloading 59.77MB
 67a7e615a546 Downloading 78.64MB
 9be4cc378b9c Downloading 30.41MB
 1ea8871faba4 Downloading 60.82MB
 67a7e615a546 Downloading 78.64MB
 9be4cc378b9c Downloading 30.41MB
 67a7e615a546 Downloading 78.64MB
 9be4cc378b9c Downloading 31.46MB
 1ea8871faba4 Downloading 60.82MB
 67a7e615a546 Downloading 78.64MB
 9be4cc378b9c Downloading 31.46MB
 1ea8871faba4 Downloading 60.82MB
 67a7e615a546 Downloading 78.64MB
 9be4cc378b9c Downloading 31.46MB
 1ea8871faba4 Downloading 60.82MB
 1ea8871faba4 Downloading 60.82MB
 67a7e615a546 Downloading 78.64MB
 9be4cc378b9c Downloading 31.46MB
 1ea8871faba4 Downloading 60.82MB
 67a7e615a546 Downloading 79.69MB
 9be4cc378b9c Downloading 32.51MB
 67a7e615a546 Downloading 79.69MB
 9be4cc378b9c Downloading 32.51MB
 1ea8871faba4 Downloading 61.87MB
 9be4cc378b9c Downloading 32.51MB
 1ea8871faba4 Downloading 61.87MB
 67a7e615a546 Downloading 79.69MB
 9be4cc378b9c Downloading 32.51MB
 1ea8871faba4 Downloading 61.87MB
 67a7e615a546 Downloading 80.74MB
 67a7e615a546 Downloading 80.74MB
 9be4cc378b9c Downloading 32.51MB
 1ea8871faba4 Downloading 61.87MB
 67a7e615a546 Downloading 80.74MB
 9be4cc378b9c Downloading 33.55MB
 1ea8871faba4 Downloading 62.91MB
 1ea8871faba4 Downloading 62.91MB
 67a7e615a546 Downloading 81.79MB
 9be4cc378b9c Downloading 33.55MB
 67a7e615a546 Downloading 81.79MB
 9be4cc378b9c Downloading 33.55MB
 1ea8871faba4 Downloading 62.91MB
 1ea8871faba4 Downloading 62.91MB
 67a7e615a546 Downloading 81.79MB
 9be4cc378b9c Downloading 33.55MB
 1ea8871faba4 Downloading 62.91MB
 67a7e615a546 Downloading 81.79MB
 9be4cc378b9c Downloading 33.55MB
 67a7e615a546 Downloading 82.84MB
 9be4cc378b9c Downloading 33.55MB
 1ea8871faba4 Downloading 62.91MB
 67a7e615a546 Downloading 82.84MB
 9be4cc378b9c Downloading 34.6MB
 1ea8871faba4 Downloading 62.91MB
 67a7e615a546 Downloading 82.84MB
 9be4cc378b9c Downloading 34.6MB
 1ea8871faba4 Downloading 63.96MB
 67a7e615a546 Downloading 82.84MB
 9be4cc378b9c Downloading 34.6MB
 1ea8871faba4 Downloading 63.96MB
 1ea8871faba4 Downloading 63.96MB
 67a7e615a546 Downloading 83.89MB
 9be4cc378b9c Downloading 34.6MB
 9be4cc378b9c Downloading 35.65MB
 1ea8871faba4 Downloading 63.96MB
 67a7e615a546 Downloading 83.89MB
 67a7e615a546 Downloading 83.89MB
 9be4cc378b9c Downloading 35.65MB
 1ea8871faba4 Downloading 63.96MB
 67a7e615a546 Downloading 83.89MB
 9be4cc378b9c Downloading 35.65MB
 1ea8871faba4 Downloading 63.96MB
 1ea8871faba4 Downloading 63.96MB
 67a7e615a546 Downloading 83.89MB
 9be4cc378b9c Downloading 35.65MB
 1ea8871faba4 Downloading 63.96MB
 67a7e615a546 Downloading 83.89MB
 9be4cc378b9c Downloading 35.65MB
 1ea8871faba4 Downloading 63.96MB
 67a7e615a546 Downloading 83.89MB
 9be4cc378b9c Downloading 35.65MB
 67a7e615a546 Downloading 83.89MB
 9be4cc378b9c Downloading 35.65MB
 1ea8871faba4 Downloading 63.96MB
 67a7e615a546 Downloading 83.89MB
 9be4cc378b9c Downloading 35.65MB
 1ea8871faba4 Downloading 63.96MB
 9be4cc378b9c Downloading 35.65MB
 1ea8871faba4 Downloading 63.96MB
 67a7e615a546 Downloading 83.89MB
 1ea8871faba4 Downloading 63.96MB
 67a7e615a546 Downloading 83.89MB
 9be4cc378b9c Downloading 35.65MB
 1ea8871faba4 Downloading 63.96MB
 67a7e615a546 Downloading 83.89MB
 9be4cc378b9c Downloading 35.65MB
 67a7e615a546 Downloading 83.89MB
 9be4cc378b9c Downloading 35.65MB
 1ea8871faba4 Downloading 63.96MB
 67a7e615a546 Downloading 83.89MB
 9be4cc378b9c Downloading 35.65MB
 1ea8871faba4 Downloading 63.96MB
 67a7e615a546 Downloading 83.89MB
 9be4cc378b9c Downloading 35.65MB
 1ea8871faba4 Downloading 63.96MB
 1ea8871faba4 Downloading 63.96MB
 67a7e615a546 Downloading 83.89MB
 9be4cc378b9c Downloading 35.65MB
 9be4cc378b9c Downloading 35.65MB
 1ea8871faba4 Downloading 65.01MB
 67a7e615a546 Downloading 83.89MB
 1ea8871faba4 Downloading 65.01MB
 67a7e615a546 Downloading 83.89MB
 9be4cc378b9c Downloading 35.65MB
 67a7e615a546 Downloading 84.93MB
 9be4cc378b9c Downloading 35.65MB
 1ea8871faba4 Downloading 65.01MB
 1ea8871faba4 Downloading 65.01MB
 67a7e615a546 Downloading 84.93MB
 9be4cc378b9c Downloading 36.7MB
 67a7e615a546 Downloading 84.93MB
 9be4cc378b9c Downloading 36.7MB
 1ea8871faba4 Downloading 66.06MB
 1ea8871faba4 Downloading 66.06MB
 67a7e615a546 Downloading 84.93MB
 9be4cc378b9c Downloading 36.7MB
 1ea8871faba4 Downloading 66.06MB
 67a7e615a546 Downloading 85.98MB
 9be4cc378b9c Downloading 37.75MB
 1ea8871faba4 Downloading 67.11MB
 67a7e615a546 Downloading 85.98MB
 9be4cc378b9c Downloading 37.75MB
 67a7e615a546 Downloading 85.98MB
 9be4cc378b9c Downloading 37.75MB
 1ea8871faba4 Downloading 67.11MB
 1ea8871faba4 Downloading 67.11MB
 67a7e615a546 Downloading 85.98MB
 9be4cc378b9c Downloading 37.75MB
 67a7e615a546 Downloading 85.98MB
 9be4cc378b9c Downloading 37.75MB
 1ea8871faba4 Downloading 67.11MB
 67a7e615a546 Downloading 87.03MB
 9be4cc378b9c Downloading 38.8MB
 1ea8871faba4 Downloading 67.11MB
 67a7e615a546 Downloading 87.03MB
 9be4cc378b9c Downloading 38.8MB
 1ea8871faba4 Downloading 67.11MB
 67a7e615a546 Downloading 87.03MB
 9be4cc378b9c Downloading 38.8MB
 1ea8871faba4 Downloading 68.16MB
 67a7e615a546 Downloading 87.03MB
 9be4cc378b9c Downloading 39.85MB
 1ea8871faba4 Downloading 68.16MB
 1ea8871faba4 Downloading 68.16MB
 67a7e615a546 Downloading 88.08MB
 9be4cc378b9c Downloading 39.85MB
 67a7e615a546 Downloading 88.08MB
 9be4cc378b9c Downloading 39.85MB
 1ea8871faba4 Downloading 68.16MB
 67a7e615a546 Downloading 88.08MB
 9be4cc378b9c Downloading 39.85MB
 1ea8871faba4 Downloading 68.16MB
 9be4cc378b9c Downloading 39.85MB
 1ea8871faba4 Downloading 68.16MB
 67a7e615a546 Downloading 88.08MB
 67a7e615a546 Downloading 88.08MB
 9be4cc378b9c Downloading 39.85MB
 1ea8871faba4 Downloading 69.21MB
 67a7e615a546 Downloading 89.13MB
 9be4cc378b9c Downloading 40.89MB
 1ea8871faba4 Downloading 69.21MB
 1ea8871faba4 Downloading 69.21MB
 67a7e615a546 Downloading 89.13MB
 9be4cc378b9c Downloading 40.89MB
 67a7e615a546 Downloading 89.13MB
 9be4cc378b9c Downloading 40.89MB
 1ea8871faba4 Downloading 69.21MB
 1ea8871faba4 Downloading 70.25MB
 67a7e615a546 Downloading 89.13MB
 9be4cc378b9c Downloading 40.89MB
 67a7e615a546 Downloading 90.18MB
 9be4cc378b9c Downloading 40.89MB
 1ea8871faba4 Downloading 70.25MB
 9be4cc378b9c Downloading 41.94MB
 1ea8871faba4 Downloading 70.25MB
 67a7e615a546 Downloading 90.18MB
 67a7e615a546 Downloading 90.18MB
 9be4cc378b9c Downloading 41.94MB
 1ea8871faba4 Downloading 70.25MB
 67a7e615a546 Downloading 90.18MB
 9be4cc378b9c Downloading 41.94MB
 1ea8871faba4 Downloading 70.25MB
 67a7e615a546 Downloading 91.23MB
 9be4cc378b9c Downloading 41.94MB
 1ea8871faba4 Downloading 71.3MB
 67a7e615a546 Downloading 91.23MB
 9be4cc378b9c Downloading 41.94MB
 1ea8871faba4 Downloading 71.3MB
 67a7e615a546 Downloading 91.23MB
 9be4cc378b9c Downloading 41.94MB
 1ea8871faba4 Downloading 71.3MB
 67a7e615a546 Downloading 91.23MB
 9be4cc378b9c Downloading 42.99MB
 1ea8871faba4 Downloading 71.83MB
 1ea8871faba4 Download complete 0B
 67a7e615a546 Downloading 91.23MB
 9be4cc378b9c Downloading 42.99MB
 2aadfbef5b9c Download complete 0B
 67a7e615a546 Downloading 92.27MB
 9be4cc378b9c Downloading 42.99MB
 9be4cc378b9c Downloading 42.99MB
 67a7e615a546 Downloading 92.27MB
 67a7e615a546 Downloading 92.27MB
 9be4cc378b9c Downloading 44.04MB
 67a7e615a546 Downloading 93.32MB
 9be4cc378b9c Downloading 44.04MB
 67a7e615a546 Downloading 93.32MB
 9be4cc378b9c Downloading 44.04MB
 67a7e615a546 Downloading 93.32MB
 9be4cc378b9c Downloading 44.04MB
 9be4cc378b9c Downloading 45.09MB
 67a7e615a546 Downloading 94.37MB
 67a7e615a546 Downloading 94.37MB
 9be4cc378b9c Downloading 45.09MB
 67a7e615a546 Downloading 94.37MB
 9be4cc378b9c Downloading 45.09MB
 9ba53aabcb21 Downloading 1.049MB
 67a7e615a546 Downloading 94.37MB
 9be4cc378b9c Downloading 45.09MB
 9ba53aabcb21 Downloading 1.049MB
 67a7e615a546 Downloading 94.37MB
 9be4cc378b9c Downloading 46.14MB
 9ba53aabcb21 Downloading 1.049MB
 67a7e615a546 Downloading 95.42MB
 9be4cc378b9c Downloading 46.14MB
 9ba53aabcb21 Downloading 1.049MB
 67a7e615a546 Downloading 95.42MB
 9be4cc378b9c Downloading 46.14MB
 9ba53aabcb21 Downloading 1.049MB
 67a7e615a546 Downloading 95.42MB
 9be4cc378b9c Downloading 46.14MB
 9ba53aabcb21 Downloading 2.097MB
 67a7e615a546 Downloading 95.42MB
 9be4cc378b9c Downloading 46.14MB
 9ba53aabcb21 Downloading 2.097MB
 67a7e615a546 Downloading 95.42MB
 9be4cc378b9c Downloading 47.19MB
 9ba53aabcb21 Downloading 2.097MB
 67a7e615a546 Downloading 96.47MB
 9be4cc378b9c Downloading 47.19MB
 67a7e615a546 Downloading 96.47MB
 9be4cc378b9c Downloading 47.19MB
 9ba53aabcb21 Downloading 2.097MB
 9be4cc378b9c Downloading 47.19MB
 9ba53aabcb21 Downloading 2.097MB
 67a7e615a546 Downloading 96.47MB
 9ba53aabcb21 Downloading 3.146MB
 67a7e615a546 Downloading 96.47MB
 9be4cc378b9c Downloading 47.19MB
 9ba53aabcb21 Downloading 3.146MB
 67a7e615a546 Downloading 96.47MB
 9be4cc378b9c Downloading 48.23MB
 9ba53aabcb21 Downloading 3.146MB
 67a7e615a546 Downloading 97.52MB
 9be4cc378b9c Downloading 48.23MB
 9ba53aabcb21 Downloading 3.146MB
 67a7e615a546 Downloading 97.52MB
 9be4cc378b9c Downloading 48.23MB
 67a7e615a546 Downloading 97.52MB
 9be4cc378b9c Downloading 48.23MB
 9ba53aabcb21 Downloading 3.146MB
 9ba53aabcb21 Downloading 4.194MB
 67a7e615a546 Downloading 97.52MB
 9be4cc378b9c Downloading 48.23MB
 67a7e615a546 Downloading 97.52MB
 9be4cc378b9c Downloading 48.23MB
 9ba53aabcb21 Download complete 0B
 67a7e615a546 Downloading 98.57MB
 9be4cc378b9c Downloading 49.28MB
 67a7e615a546 Downloading 98.57MB
 9be4cc378b9c Downloading 49.28MB
 67a7e615a546 Downloading 98.57MB
 9be4cc378b9c Downloading 49.28MB
 5d31da5b5595 Download complete 0B
 f284fb807cae Pull complete 0B
 048e20eb5a4b Pull complete 0B
 052001954dd8 Pull complete 0B
 1ea8871faba4 Extracting 1B
 5d31da5b5595 Pull complete 0B
 67a7e615a546 Downloading 98.57MB
 9be4cc378b9c Downloading 49.28MB
 1ea8871faba4 Extracting 1B
 67a7e615a546 Downloading 98.57MB
 9be4cc378b9c Downloading 49.28MB
 1ea8871faba4 Extracting 1B
 1cc15fa45fbd Download complete 0B
 67a7e615a546 Downloading 98.57MB
 9be4cc378b9c Downloading 49.28MB
 1ea8871faba4 Extracting 1B
 67a7e615a546 Downloading 98.57MB
 9be4cc378b9c Downloading 49.28MB
 1ea8871faba4 Extracting 1B
 9be4cc378b9c Downloading 49.28MB
 67a7e615a546 Downloading 99.61MB
 1ea8871faba4 Extracting 1B
 67a7e615a546 Downloading 99.61MB
 9be4cc378b9c Downloading 50.33MB
 1ea8871faba4 Extracting 1B
 67a7e615a546 Downloading 99.61MB
 9be4cc378b9c Downloading 50.33MB
 1ea8871faba4 Extracting 1B
 67a7e615a546 Downloading 100.7MB
 9be4cc378b9c Downloading 50.33MB
 1ea8871faba4 Extracting 1B
 67a7e615a546 Downloading 100.7MB
 9be4cc378b9c Downloading 50.33MB
 1ea8871faba4 Extracting 1B
 67a7e615a546 Downloading 101.7MB
 9be4cc378b9c Downloading 51.38MB
 1ea8871faba4 Extracting 1B
 67a7e615a546 Downloading 101.7MB
 9be4cc378b9c Downloading 51.38MB
 1ea8871faba4 Extracting 2B
 67a7e615a546 Downloading 101.7MB
 9be4cc378b9c Downloading 52.43MB
 1ea8871faba4 Extracting 2B
 67a7e615a546 Downloading 102.8MB
 9be4cc378b9c Downloading 52.43MB
 1ea8871faba4 Extracting 2B
 67a7e615a546 Downloading 102.8MB
 9be4cc378b9c Downloading 52.43MB
 1ea8871faba4 Extracting 2B
 67a7e615a546 Downloading 103.8MB
 9be4cc378b9c Downloading 53.48MB
 1ea8871faba4 Extracting 2B
 67a7e615a546 Downloading 103.8MB
 9be4cc378b9c Downloading 53.48MB
 1ea8871faba4 Extracting 2B
 67a7e615a546 Downloading 103.8MB
 9be4cc378b9c Downloading 53.48MB
 1ea8871faba4 Extracting 2B
 67a7e615a546 Downloading 104.9MB
 9be4cc378b9c Downloading 53.48MB
 3cda8c498b84 Extracting 1B
 1ea8871faba4 Pull complete 0B
 2aadfbef5b9c Pull complete 0B
 67a7e615a546 Downloading 104.9MB
 9be4cc378b9c Downloading 54.53MB
 3cda8c498b84 Pull complete 0B
 67a7e615a546 Downloading 105.9MB
 9be4cc378b9c Downloading 54.53MB
 67a7e615a546 Downloading 105.9MB
 9be4cc378b9c Downloading 54.53MB
 67a7e615a546 Downloading 105.9MB
 9be4cc378b9c Downloading 54.53MB
 67a7e615a546 Downloading 107MB
 9be4cc378b9c Downloading 55.57MB
 67a7e615a546 Downloading 107MB
 9be4cc378b9c Downloading 55.57MB
 9be4cc378b9c Downloading 55.57MB
 67a7e615a546 Downloading 107MB
 67a7e615a546 Downloading 108MB
 9be4cc378b9c Downloading 55.57MB
 67a7e615a546 Downloading 108MB
 9be4cc378b9c Downloading 56.62MB
 67a7e615a546 Downloading 108MB
 9be4cc378b9c Downloading 56.62MB
 67a7e615a546 Downloading 109.1MB
 9be4cc378b9c Downloading 56.62MB
 67a7e615a546 Downloading 109.1MB
 9be4cc378b9c Downloading 56.62MB
 67a7e615a546 Downloading 109.1MB
 9be4cc378b9c Downloading 57.67MB
 67a7e615a546 Downloading 110.1MB
 9be4cc378b9c Downloading 57.67MB
 67a7e615a546 Downloading 110.1MB
 9be4cc378b9c Downloading 57.67MB
 67a7e615a546 Downloading 110.1MB
 9be4cc378b9c Downloading 57.67MB
 67a7e615a546 Downloading 110.1MB
 9be4cc378b9c Downloading 57.67MB
 67a7e615a546 Downloading 110.1MB
 9be4cc378b9c Downloading 57.67MB
 67a7e615a546 Downloading 110.1MB
 9be4cc378b9c Downloading 57.67MB
 9be4cc378b9c Downloading 57.67MB
 67a7e615a546 Downloading 110.1MB
 67a7e615a546 Downloading 110.1MB
 9be4cc378b9c Downloading 57.67MB
 67a7e615a546 Downloading 110.1MB
 9be4cc378b9c Downloading 57.67MB
 67a7e615a546 Downloading 110.1MB
 9be4cc378b9c Downloading 57.67MB
 67a7e615a546 Downloading 110.1MB
 9be4cc378b9c Downloading 57.67MB
 67a7e615a546 Downloading 110.1MB
 9be4cc378b9c Downloading 57.67MB
 67a7e615a546 Downloading 110.1MB
 9be4cc378b9c Downloading 57.67MB
 67a7e615a546 Downloading 110.1MB
 9be4cc378b9c Downloading 57.67MB
 67a7e615a546 Downloading 110.1MB
 9be4cc378b9c Downloading 57.67MB
 67a7e615a546 Downloading 111.1MB
 9be4cc378b9c Downloading 58.72MB
 67a7e615a546 Downloading 111.1MB
 9be4cc378b9c Downloading 58.72MB
 67a7e615a546 Downloading 112.2MB
 9be4cc378b9c Downloading 59.77MB
 67a7e615a546 Downloading 113.2MB
 9be4cc378b9c Downloading 59.77MB
 9be4cc378b9c Downloading 59.77MB
 67a7e615a546 Downloading 113.2MB
 67a7e615a546 Downloading 114.3MB
 9be4cc378b9c Downloading 59.77MB
 67a7e615a546 Downloading 114.3MB
 9be4cc378b9c Downloading 60.82MB
 67a7e615a546 Downloading 115.3MB
 9be4cc378b9c Downloading 60.82MB
 67a7e615a546 Downloading 115.3MB
 9be4cc378b9c Downloading 60.82MB
 67a7e615a546 Downloading 115.3MB
 9be4cc378b9c Downloading 60.82MB
 67a7e615a546 Downloading 116.4MB
 9be4cc378b9c Downloading 60.82MB
 67a7e615a546 Downloading 116.4MB
 9be4cc378b9c Downloading 61.87MB
 9be4cc378b9c Downloading 61.87MB
 67a7e615a546 Downloading 117.4MB
 67a7e615a546 Downloading 117.4MB
 9be4cc378b9c Downloading 61.87MB
 67a7e615a546 Downloading 117.4MB
 9be4cc378b9c Downloading 61.87MB
 67a7e615a546 Downloading 118.5MB
 9be4cc378b9c Downloading 61.87MB
 67a7e615a546 Downloading 118.5MB
 9be4cc378b9c Downloading 62.91MB
 67a7e615a546 Downloading 119.5MB
 9be4cc378b9c Downloading 62.91MB
 67a7e615a546 Downloading 119.5MB
 9be4cc378b9c Downloading 62.91MB
 9be4cc378b9c Downloading 62.91MB
 67a7e615a546 Downloading 119.5MB
 67a7e615a546 Downloading 120.6MB
 9be4cc378b9c Downloading 63.96MB
 67a7e615a546 Downloading 120.6MB
 9be4cc378b9c Downloading 63.96MB
 67a7e615a546 Downloading 120.6MB
 9be4cc378b9c Downloading 63.96MB
 67a7e615a546 Downloading 120.6MB
 9be4cc378b9c Downloading 63.96MB
 67a7e615a546 Downloading 121.6MB
 9be4cc378b9c Downloading 63.96MB
 67a7e615a546 Downloading 121.6MB
 9be4cc378b9c Downloading 65.01MB
 67a7e615a546 Downloading 121.6MB
 9be4cc378b9c Downloading 65.01MB
 67a7e615a546 Downloading 122.7MB
 9be4cc378b9c Downloading 65.01MB
 67a7e615a546 Downloading 122.7MB
 9be4cc378b9c Downloading 66.06MB
 67a7e615a546 Downloading 123.7MB
 9be4cc378b9c Downloading 66.06MB
 67a7e615a546 Downloading 123.7MB
 9be4cc378b9c Downloading 66.06MB
 67a7e615a546 Downloading 123.7MB
 9be4cc378b9c Downloading 67.11MB
 67a7e615a546 Downloading 124.8MB
 9be4cc378b9c Downloading 67.11MB
 67a7e615a546 Downloading 124.8MB
 9be4cc378b9c Downloading 67.11MB
 67a7e615a546 Downloading 125.8MB
 9be4cc378b9c Downloading 67.11MB
 67a7e615a546 Downloading 125.8MB
 9be4cc378b9c Downloading 68.16MB
 67a7e615a546 Downloading 125.8MB
 9be4cc378b9c Downloading 68.16MB
 67a7e615a546 Downloading 125.8MB
 9be4cc378b9c Downloading 68.16MB
 67a7e615a546 Downloading 126.9MB
 9be4cc378b9c Downloading 68.16MB
 67a7e615a546 Downloading 126.9MB
 9be4cc378b9c Downloading 69.21MB
 67a7e615a546 Downloading 126.9MB
 9be4cc378b9c Downloading 69.21MB
 67a7e615a546 Downloading 127.9MB
 9be4cc378b9c Downloading 69.21MB
 67a7e615a546 Downloading 127.9MB
 9be4cc378b9c Downloading 70.25MB
 67a7e615a546 Downloading 127.9MB
 9be4cc378b9c Downloading 70.25MB
 67a7e615a546 Downloading 129MB
 9be4cc378b9c Downloading 70.25MB
 67a7e615a546 Downloading 129MB
 9be4cc378b9c Downloading 71.3MB
 67a7e615a546 Downloading 129MB
 9be4cc378b9c Downloading 71.3MB
 67a7e615a546 Downloading 130MB
 9be4cc378b9c Downloading 71.3MB
 67a7e615a546 Downloading 130MB
 9be4cc378b9c Downloading 71.3MB
 67a7e615a546 Downloading 130MB
 9be4cc378b9c Downloading 72.35MB
 67a7e615a546 Downloading 131.1MB
 9be4cc378b9c Downloading 72.35MB
 67a7e615a546 Downloading 131.1MB
 9be4cc378b9c Downloading 72.35MB
 67a7e615a546 Downloading 132.1MB
 9be4cc378b9c Downloading 73.4MB
 67a7e615a546 Downloading 132.1MB
 9be4cc378b9c Downloading 73.4MB
 67a7e615a546 Downloading 132.1MB
 9be4cc378b9c Downloading 73.4MB
 67a7e615a546 Downloading 133.2MB
 9be4cc378b9c Downloading 73.4MB
 67a7e615a546 Downloading 133.2MB
 9be4cc378b9c Downloading 74.45MB
 67a7e615a546 Downloading 133.2MB
 9be4cc378b9c Downloading 74.45MB
 9be4cc378b9c Downloading 74.45MB
 67a7e615a546 Downloading 134.2MB
 9be4cc378b9c Downloading 74.45MB
 67a7e615a546 Downloading 134.2MB
 67a7e615a546 Downloading 134.2MB
 9be4cc378b9c Downloading 75.5MB
 67a7e615a546 Downloading 135.3MB
 9be4cc378b9c Downloading 75.5MB
 67a7e615a546 Downloading 135.3MB
 9be4cc378b9c Downloading 75.5MB
 67a7e615a546 Downloading 135.3MB
 9be4cc378b9c Downloading 75.5MB
 67a7e615a546 Downloading 136.3MB
 9be4cc378b9c Downloading 76.55MB
 67a7e615a546 Downloading 136.3MB
 9be4cc378b9c Downloading 76.55MB
 67a7e615a546 Downloading 136.3MB
 9be4cc378b9c Downloading 76.55MB
 67a7e615a546 Downloading 136.3MB
 9be4cc378b9c Downloading 76.55MB
 67a7e615a546 Downloading 137.4MB
 9be4cc378b9c Downloading 76.55MB
 67a7e615a546 Downloading 137.4MB
 9be4cc378b9c Downloading 77.59MB
 67a7e615a546 Downloading 138.4MB
 9be4cc378b9c Downloading 77.59MB
 67a7e615a546 Downloading 138.4MB
 9be4cc378b9c Downloading 78.64MB
 67a7e615a546 Downloading 139.5MB
 9be4cc378b9c Downloading 78.64MB
 67a7e615a546 Downloading 139.5MB
 9be4cc378b9c Downloading 78.64MB
 67a7e615a546 Downloading 139.5MB
 9be4cc378b9c Downloading 78.64MB
 67a7e615a546 Downloading 139.5MB
 9be4cc378b9c Downloading 78.64MB
 67a7e615a546 Downloading 140.5MB
 9be4cc378b9c Downloading 79.69MB
 9be4cc378b9c Downloading 79.69MB
 67a7e615a546 Downloading 140.5MB
 67a7e615a546 Downloading 141.6MB
 9be4cc378b9c Downloading 79.69MB
 67a7e615a546 Downloading 141.6MB
 9be4cc378b9c Downloading 79.69MB
 67a7e615a546 Downloading 141.6MB
 9be4cc378b9c Downloading 80.74MB
 67a7e615a546 Downloading 142.6MB
 9be4cc378b9c Downloading 80.74MB
 67a7e615a546 Downloading 142.6MB
 9be4cc378b9c Downloading 80.74MB
 67a7e615a546 Downloading 143.7MB
 9be4cc378b9c Downloading 81.79MB
 67a7e615a546 Downloading 143.7MB
 9be4cc378b9c Downloading 81.79MB
 67a7e615a546 Downloading 143.7MB
 9be4cc378b9c Downloading 81.79MB
 9be4cc378b9c Downloading 81.79MB
 67a7e615a546 Downloading 144.7MB
 67a7e615a546 Downloading 144.7MB
 9be4cc378b9c Downloading 82.84MB
 67a7e615a546 Downloading 144.7MB
 9be4cc378b9c Downloading 82.84MB
 67a7e615a546 Downloading 145.8MB
 9be4cc378b9c Downloading 82.84MB
 67a7e615a546 Downloading 145.8MB
 9be4cc378b9c Downloading 82.84MB
 67a7e615a546 Downloading 145.8MB
 9be4cc378b9c Downloading 83.89MB
 67a7e615a546 Downloading 145.8MB
 9be4cc378b9c Downloading 83.89MB
 67a7e615a546 Downloading 146.8MB
 9be4cc378b9c Downloading 83.89MB
 67a7e615a546 Downloading 146.8MB
 9be4cc378b9c Downloading 83.89MB
 67a7e615a546 Downloading 146.8MB
 9be4cc378b9c Downloading 83.89MB
 67a7e615a546 Downloading 147.8MB
 9be4cc378b9c Downloading 84.93MB
 67a7e615a546 Downloading 147.8MB
 9be4cc378b9c Downloading 84.93MB
 67a7e615a546 Downloading 148.9MB
 9be4cc378b9c Downloading 84.93MB
 67a7e615a546 Downloading 148.9MB
 9be4cc378b9c Downloading 84.93MB
 67a7e615a546 Downloading 149.9MB
 9be4cc378b9c Downloading 85.98MB
 67a7e615a546 Downloading 149.9MB
 9be4cc378b9c Downloading 85.98MB
 67a7e615a546 Downloading 151MB
 9be4cc378b9c Downloading 85.98MB
 67a7e615a546 Downloading 151MB
 9be4cc378b9c Downloading 85.98MB
 67a7e615a546 Downloading 151MB
 9be4cc378b9c Downloading 87.03MB
 67a7e615a546 Downloading 152MB
 9be4cc378b9c Downloading 87.03MB
 67a7e615a546 Downloading 152MB
 9be4cc378b9c Downloading 87.03MB
 9be4cc378b9c Downloading 87.03MB
 67a7e615a546 Downloading 152MB
 67a7e615a546 Downloading 153.1MB
 9be4cc378b9c Downloading 88.08MB
 67a7e615a546 Downloading 153.1MB
 9be4cc378b9c Downloading 88.08MB
 67a7e615a546 Downloading 153.1MB
 9be4cc378b9c Downloading 88.08MB
 67a7e615a546 Downloading 153.1MB
 9be4cc378b9c Downloading 88.08MB
 67a7e615a546 Downloading 154.1MB
 9be4cc378b9c Downloading 89.13MB
 67a7e615a546 Downloading 154.1MB
 9be4cc378b9c Downloading 89.13MB
 67a7e615a546 Downloading 154.1MB
 9be4cc378b9c Downloading 89.13MB
 67a7e615a546 Downloading 155.2MB
 9be4cc378b9c Downloading 89.13MB
 67a7e615a546 Downloading 155.2MB
 9be4cc378b9c Downloading 90.18MB
 67a7e615a546 Downloading 155.2MB
 9be4cc378b9c Downloading 90.18MB
 67a7e615a546 Downloading 156.2MB
 9be4cc378b9c Downloading 90.18MB
 67a7e615a546 Downloading 156.2MB
 9be4cc378b9c Downloading 91.23MB
 67a7e615a546 Downloading 157.3MB
 9be4cc378b9c Downloading 91.23MB
 67a7e615a546 Downloading 157.3MB
 9be4cc378b9c Downloading 91.23MB
 67a7e615a546 Downloading 157.3MB
 9be4cc378b9c Downloading 92.27MB
 9be4cc378b9c Downloading 92.27MB
 67a7e615a546 Downloading 158.3MB
 67a7e615a546 Downloading 158.3MB
 9be4cc378b9c Downloading 92.27MB
 67a7e615a546 Downloading 158.3MB
 9be4cc378b9c Downloading 92.27MB
 67a7e615a546 Downloading 159.4MB
 9be4cc378b9c Downloading 93.32MB
 67a7e615a546 Downloading 159.4MB
 9be4cc378b9c Downloading 93.32MB
 67a7e615a546 Downloading 159.4MB
 9be4cc378b9c Downloading 93.32MB
 67a7e615a546 Downloading 160.4MB
 9be4cc378b9c Downloading 93.32MB
 67a7e615a546 Downloading 160.4MB
 9be4cc378b9c Downloading 94.37MB
 67a7e615a546 Downloading 160.4MB
 9be4cc378b9c Downloading 94.37MB
 67a7e615a546 Downloading 160.4MB
 9be4cc378b9c Downloading 94.37MB
 67a7e615a546 Downloading 161.5MB
 9be4cc378b9c Downloading 94.37MB
 9be4cc378b9c Downloading 95.42MB
 67a7e615a546 Downloading 161.5MB
 67a7e615a546 Downloading 162.5MB
 9be4cc378b9c Downloading 95.42MB
 67a7e615a546 Downloading 162.5MB
 9be4cc378b9c Downloading 95.42MB
 67a7e615a546 Downloading 162.5MB
 9be4cc378b9c Downloading 96.47MB
 67a7e615a546 Downloading 163.6MB
 9be4cc378b9c Downloading 96.47MB
 67a7e615a546 Downloading 163.6MB
 9be4cc378b9c Downloading 96.47MB
 9be4cc378b9c Downloading 97.52MB
 67a7e615a546 Downloading 163.6MB
 67a7e615a546 Downloading 163.6MB
 9be4cc378b9c Downloading 97.52MB
 67a7e615a546 Downloading 164.6MB
 9be4cc378b9c Downloading 97.52MB
 67a7e615a546 Downloading 164.6MB
 9be4cc378b9c Downloading 98.57MB
 67a7e615a546 Downloading 164.6MB
 9be4cc378b9c Downloading 98.57MB
 67a7e615a546 Downloading 165.7MB
 9be4cc378b9c Downloading 98.57MB
 67a7e615a546 Downloading 165.7MB
 9be4cc378b9c Downloading 99.61MB
 67a7e615a546 Downloading 165.7MB
 9be4cc378b9c Downloading 99.61MB
 67a7e615a546 Downloading 166.7MB
 9be4cc378b9c Downloading 99.61MB
 67a7e615a546 Downloading 166.7MB
 9be4cc378b9c Downloading 100.7MB
 67a7e615a546 Downloading 166.7MB
 9be4cc378b9c Downloading 100.7MB
 67a7e615a546 Downloading 166.7MB
 9be4cc378b9c Downloading 100.7MB
 67a7e615a546 Downloading 167.8MB
 9be4cc378b9c Downloading 100.7MB
 67a7e615a546 Downloading 167.8MB
 9be4cc378b9c Downloading 101.7MB
 67a7e615a546 Downloading 167.8MB
 9be4cc378b9c Downloading 101.7MB
 67a7e615a546 Downloading 168.8MB
 9be4cc378b9c Downloading 101.7MB
 67a7e615a546 Downloading 168.8MB
 9be4cc378b9c Downloading 102.8MB
 67a7e615a546 Downloading 168.8MB
 9be4cc378b9c Downloading 102.8MB
 67a7e615a546 Downloading 169.9MB
 9be4cc378b9c Downloading 102.8MB
 67a7e615a546 Downloading 169.9MB
 9be4cc378b9c Downloading 103.8MB
 67a7e615a546 Downloading 169.9MB
 9be4cc378b9c Downloading 103.8MB
 9be4cc378b9c Downloading 103.8MB
 67a7e615a546 Downloading 169.9MB
 67a7e615a546 Downloading 170.9MB
 9be4cc378b9c Downloading 103.8MB
 67a7e615a546 Downloading 170.9MB
 9be4cc378b9c Downloading 104.9MB
 67a7e615a546 Downloading 170.9MB
 9be4cc378b9c Downloading 104.9MB
 67a7e615a546 Downloading 170.9MB
 9be4cc378b9c Downloading 104.9MB
 67a7e615a546 Downloading 172MB
 9be4cc378b9c Downloading 104.9MB
 67a7e615a546 Downloading 172MB
 9be4cc378b9c Downloading 105.9MB
 67a7e615a546 Downloading 172MB
 9be4cc378b9c Downloading 105.9MB
 67a7e615a546 Downloading 173MB
 9be4cc378b9c Downloading 105.9MB
 67a7e615a546 Downloading 173MB
 9be4cc378b9c Downloading 107MB
 67a7e615a546 Downloading 174.1MB
 9be4cc378b9c Downloading 107MB
 67a7e615a546 Downloading 174.1MB
 9be4cc378b9c Downloading 107MB
 67a7e615a546 Downloading 174.1MB
 9be4cc378b9c Downloading 108MB
 67a7e615a546 Downloading 175.1MB
 9be4cc378b9c Downloading 108MB
 67a7e615a546 Downloading 175.1MB
 9be4cc378b9c Downloading 108MB
 67a7e615a546 Downloading 175.1MB
 9be4cc378b9c Downloading 109.2MB
 67a7e615a546 Downloading 176.2MB
 9be4cc378b9c Download complete 0B
 67a7e615a546 Downloading 176.2MB
 67a7e615a546 Downloading 177.2MB
 67a7e615a546 Downloading 177.2MB
 67a7e615a546 Downloading 178.3MB
 67a7e615a546 Downloading 178.3MB
 67a7e615a546 Downloading 179.3MB
 67a7e615a546 Downloading 179.3MB
 67a7e615a546 Downloading 180.4MB
 67a7e615a546 Downloading 181.4MB
 67a7e615a546 Downloading 181.4MB
 67a7e615a546 Downloading 182.5MB
 67a7e615a546 Downloading 182.5MB
 67a7e615a546 Downloading 183.5MB
 67a7e615a546 Downloading 184.5MB
 67a7e615a546 Downloading 185.6MB
 67a7e615a546 Downloading 185.6MB
 67a7e615a546 Downloading 186.6MB
 67a7e615a546 Downloading 187.7MB
 67a7e615a546 Downloading 188.7MB
 67a7e615a546 Downloading 188.7MB
 67a7e615a546 Downloading 189.8MB
 67a7e615a546 Downloading 190.8MB
 67a7e615a546 Downloading 190.8MB
 67a7e615a546 Downloading 191.9MB
 67a7e615a546 Downloading 191.9MB
 67a7e615a546 Downloading 192.9MB
 67a7e615a546 Downloading 192.9MB
 67a7e615a546 Downloading 194MB
 67a7e615a546 Downloading 195MB
 67a7e615a546 Downloading 195MB
 67a7e615a546 Downloading 196.1MB
 67a7e615a546 Downloading 197.1MB
 67a7e615a546 Downloading 197.1MB
 67a7e615a546 Downloading 198.2MB
 67a7e615a546 Downloading 198.2MB
 67a7e615a546 Downloading 199.2MB
 67a7e615a546 Downloading 200.3MB
 67a7e615a546 Downloading 200.3MB
 67a7e615a546 Downloading 201.3MB
 67a7e615a546 Downloading 201.3MB
 67a7e615a546 Downloading 202.4MB
 67a7e615a546 Downloading 202.4MB
 67a7e615a546 Downloading 203.4MB
 67a7e615a546 Downloading 203.4MB
 67a7e615a546 Downloading 203.4MB
 67a7e615a546 Downloading 204.5MB
 67a7e615a546 Downloading 204.5MB
 67a7e615a546 Downloading 205.5MB
 67a7e615a546 Downloading 206.6MB
 67a7e615a546 Downloading 206.6MB
 67a7e615a546 Downloading 207.6MB
 67a7e615a546 Downloading 208.7MB
 67a7e615a546 Downloading 208.7MB
 67a7e615a546 Downloading 209.7MB
 67a7e615a546 Downloading 210.8MB
 67a7e615a546 Downloading 211.8MB
 67a7e615a546 Downloading 211.8MB
 67a7e615a546 Downloading 212.9MB
 67a7e615a546 Download complete 0B
 67a7e615a546 Extracting 1B
 67a7e615a546 Extracting 1B
 67a7e615a546 Extracting 1B
 67a7e615a546 Extracting 1B
 67a7e615a546 Extracting 1B
 67a7e615a546 Extracting 1B
 67a7e615a546 Extracting 1B
 67a7e615a546 Extracting 1B
 67a7e615a546 Extracting 1B
 67a7e615a546 Extracting 1B
 67a7e615a546 Extracting 2B
 67a7e615a546 Extracting 2B
 67a7e615a546 Extracting 2B
 67a7e615a546 Extracting 2B
 67a7e615a546 Extracting 2B
 67a7e615a546 Extracting 2B
 67a7e615a546 Extracting 2B
 67a7e615a546 Extracting 2B
 67a7e615a546 Extracting 2B
 67a7e615a546 Extracting 2B
 67a7e615a546 Extracting 3B
 67a7e615a546 Extracting 3B
 67a7e615a546 Extracting 3B
 67a7e615a546 Extracting 3B
 67a7e615a546 Extracting 3B
 67a7e615a546 Extracting 3B
 67a7e615a546 Extracting 3B
 67a7e615a546 Extracting 3B
 67a7e615a546 Extracting 3B
 67a7e615a546 Extracting 3B
 67a7e615a546 Extracting 4B
 67a7e615a546 Extracting 4B
 67a7e615a546 Extracting 4B
 67a7e615a546 Extracting 4B
 67a7e615a546 Extracting 4B
 67a7e615a546 Extracting 4B
 67a7e615a546 Extracting 4B
 67a7e615a546 Extracting 4B
 67a7e615a546 Extracting 4B
 67a7e615a546 Extracting 4B
 67a7e615a546 Extracting 5B
 67a7e615a546 Extracting 5B
 67a7e615a546 Extracting 5B
 67a7e615a546 Extracting 5B
 67a7e615a546 Extracting 5B
 67a7e615a546 Extracting 5B
 67a7e615a546 Extracting 5B
 67a7e615a546 Extracting 5B
 67a7e615a546 Extracting 5B
 67a7e615a546 Extracting 6B
 67a7e615a546 Extracting 6B
 67a7e615a546 Extracting 6B
 67a7e615a546 Extracting 6B
 67a7e615a546 Extracting 6B
 67a7e615a546 Extracting 6B
 67a7e615a546 Extracting 6B
 67a7e615a546 Extracting 6B
 67a7e615a546 Extracting 6B
 67a7e615a546 Extracting 6B
 67a7e615a546 Extracting 7B
 67a7e615a546 Extracting 7B
 67a7e615a546 Extracting 7B
 67a7e615a546 Extracting 7B
 67a7e615a546 Extracting 7B
 67a7e615a546 Extracting 7B
 67a7e615a546 Extracting 7B
 67a7e615a546 Extracting 7B
 67a7e615a546 Extracting 7B
 67a7e615a546 Extracting 7B
 67a7e615a546 Extracting 7B
 67a7e615a546 Extracting 8B
 67a7e615a546 Extracting 8B
 67a7e615a546 Extracting 8B
 67a7e615a546 Extracting 8B
 67a7e615a546 Extracting 8B
 67a7e615a546 Extracting 8B
 67a7e615a546 Extracting 8B
 67a7e615a546 Extracting 8B
 67a7e615a546 Extracting 8B
 67a7e615a546 Extracting 8B
 67a7e615a546 Extracting 9B
 67a7e615a546 Extracting 9B
 67a7e615a546 Extracting 9B
 67a7e615a546 Extracting 9B
 67a7e615a546 Extracting 9B
 67a7e615a546 Extracting 9B
 67a7e615a546 Extracting 9B
 67a7e615a546 Extracting 9B
 67a7e615a546 Extracting 9B
 67a7e615a546 Extracting 9B
 67a7e615a546 Extracting 10B
 67a7e615a546 Extracting 10B
 67a7e615a546 Extracting 10B
 67a7e615a546 Extracting 10B
 67a7e615a546 Extracting 10B
 67a7e615a546 Extracting 10B
 67a7e615a546 Extracting 10B
 67a7e615a546 Pull complete 0B
 485c9b31c5a7 Extracting 1B
 485c9b31c5a7 Extracting 1B
 485c9b31c5a7 Extracting 1B
 485c9b31c5a7 Extracting 1B
 485c9b31c5a7 Extracting 1B
 485c9b31c5a7 Extracting 1B
 485c9b31c5a7 Extracting 1B
 485c9b31c5a7 Extracting 1B
 485c9b31c5a7 Extracting 1B
 485c9b31c5a7 Extracting 1B
 485c9b31c5a7 Extracting 2B
 485c9b31c5a7 Extracting 2B
 485c9b31c5a7 Extracting 2B
 0e023ac9b70b Pull complete 0B
 485c9b31c5a7 Pull complete 0B
 09b712853bf1 Pull complete 0B
 82af903fb170 Pull complete 0B
 ee2b70e801d7 Pull complete 0B
 9ba53aabcb21 Extracting 1B
 9ba53aabcb21 Extracting 1B
 9ba53aabcb21 Extracting 1B
 9ba53aabcb21 Pull complete 0B
 9be4cc378b9c Extracting 1B
 9be4cc378b9c Extracting 1B
 9be4cc378b9c Extracting 1B
 9be4cc378b9c Extracting 1B
 9be4cc378b9c Extracting 1B
 9be4cc378b9c Extracting 1B
 9be4cc378b9c Extracting 1B
 9be4cc378b9c Extracting 1B
 9be4cc378b9c Extracting 1B
 9be4cc378b9c Extracting 1B
 9be4cc378b9c Extracting 1B
 9be4cc378b9c Extracting 2B
 9be4cc378b9c Extracting 2B
 9be4cc378b9c Extracting 2B
 9be4cc378b9c Extracting 2B
 9be4cc378b9c Extracting 2B
 9be4cc378b9c Extracting 2B
 9be4cc378b9c Extracting 2B
 9be4cc378b9c Extracting 2B
 9be4cc378b9c Extracting 2B
 9be4cc378b9c Extracting 2B
 9be4cc378b9c Extracting 3B
 9be4cc378b9c Extracting 3B
 9be4cc378b9c Extracting 3B
 9be4cc378b9c Extracting 3B
 9be4cc378b9c Extracting 3B
 9be4cc378b9c Extracting 3B
 9be4cc378b9c Extracting 3B
 9be4cc378b9c Pull complete 0B
 e1f92f48f5be Extracting 1B
 e1f92f48f5be Pull complete 0B
 Image ghcr.io/berriai/litellm:v1.108.0 Pulled 
 Container lf-gateway-lab-postgres-1 Running 
 Container lf-gateway-lab-clickhouse-1 Running 
 Container lf-gateway-lab-langfuse-web-1 Running 
 Container lf-gateway-lab-redis-1 Running 
 Container lf-gateway-lab-minio-1 Running 
 Volume lf-gateway-lab_litellm_postgres_data Creating 
 Volume lf-gateway-lab_litellm_postgres_data Creating 
 Volume lf-gateway-lab_litellm_postgres_data Created 
 Volume lf-gateway-lab_litellm_postgres_data Created 
 Container lf-gateway-lab-litellm-db-1 Creating 
 Container lf-gateway-lab-litellm-db-1 Created 
 Container lf-gateway-lab-litellm-1 Creating 
 Container lf-gateway-lab-litellm-1 Created 
 Container lf-gateway-lab-litellm-db-1 Starting 
 Container lf-gateway-lab-clickhouse-1 Waiting 
 Container lf-gateway-lab-postgres-1 Waiting 
 Container lf-gateway-lab-redis-1 Waiting 
 Container lf-gateway-lab-minio-1 Waiting 
 Container lf-gateway-lab-redis-1 Healthy 
 Container lf-gateway-lab-postgres-1 Healthy 
 Container lf-gateway-lab-clickhouse-1 Healthy 
 Container lf-gateway-lab-minio-1 Healthy 
 Container lf-gateway-lab-litellm-db-1 Started 
 Container lf-gateway-lab-litellm-db-1 Waiting 
 Container lf-gateway-lab-litellm-db-1 Healthy 
 Container lf-gateway-lab-litellm-1 Starting 
 Container lf-gateway-lab-litellm-1 Started 
  LiteLLM live after ~27 s
  image: ghcr.io/berriai/litellm:v1.108.0
✅ LiteLLM http://localhost:18440 (UI /ui, user admin, password = .run/litellm-master-key) — next: 08-litellm-setup.py
exit 0
$ .venv-v4/bin/python -u 08-litellm-setup.py
✓ internal user alice (alice@example.com)
✓ internal user bob (bob@example.com)
✓ team payments
✓ key alice-laptop via /key/generate: user_id alice · team_id None · sk-IDGn…
✓ key bob-laptop via /key/generate: user_id bob · team_id None · sk-izSp…
✓ key checkout-service via /key/service-account/generate: user_id None · team_id payments · sk-DpFR…
✓ /v1/models: ['claude-haiku-4-5', 'claude-haiku-4-5-20251001', 'haiku-broken', 'haiku-via-gateway', 'haiku-broken-chain']
exit 0
```

## 09: the two stopped tries

```text
$ .venv-v4/bin/python -u 09-litellm-calls.py
✓ l1-sdk-basic         HTTP 200 claude-haiku-4-5 {'input': 15, 'output': 5} call 6ef0690f-54fb-423d-b5ef-c434a4e1e499 cost 3.9999999999999996e-05 'pong'
✓ l2-sdk-stream        HTTP 200 claude-haiku-4-5 {'input': 15, 'output': 5} call 5ca3a092-7eb4-4310-ba07-707b0042b7a0 cost None 'pong'
✓ l3-user-override     HTTP 200 claude-haiku-4-5 {'input': 15, 'output': 5} call a346e0ff-5afc-45e3-af07-06f2a9fdae89 cost 3.9999999999999996e-05 'pong'
✓ l4-service-end-user  HTTP 200 claude-haiku-4-5 {'input': 15, 'output': 5} call 551843aa-35ab-44ac-8a8c-f2a76709a3f7 cost 3.9999999999999996e-05 'pong'
✓ l5-service-default   HTTP 200 claude-haiku-4-5 {'input': 15, 'output': 5} call ff64790b-cebe-4199-ab65-c5a2bee77f48 cost 3.9999999999999996e-05 'pong'
✓ l6-sdk-traceparent   HTTP 200 claude-haiku-4-5 {'input': 15, 'output': 5} call 106ead64-7ab3-4754-87da-a26248d41458 cost 3.9999999999999996e-05 'pong'
✓ l7-claude-code       exit 0 'hello gateway' 
A models      dated 200 · alias 403 key_model_access_denied The requested model 'claude-haiku-4-5' is not available for this A
B expiry      before 200 · 401 reached True 0.1 s after expiry (1 calls)
C revocation  before [200, 200] · 401 reached True 0.0 s after delete (1 calls)
D user delete before 200 · 401 reached True 0.0 s after user delete (1 calls) · key/info 404
E spend cap   [(1, 200, '1.3000000000000001e-05'), (2, 200, '1.3000000000000001e-05'), (3, 200, '1.3000000000000001e-05'), (4, 200, '1.3000000000000001e-05'), (5, 200, '1.3000000000000001e-05'), (6, 422, None)] · budget_exceeded Budget has been exceeded! Key=alice-budget (sk-...nobQ) Current cost: 6.500000000000
F rate limit  rpm 2 → [200, 200, 429]
F gateway     12 calls in 4.4 s on one key → [200, 200, 200, 200, 200, 200, 200, 200, 200, 200, 200, 200]
G fallback    LiteLLM haiku-broken → 200 (attempted fallbacks 1) · gateway unknown model → 404 not_found_error model: claude-haiku-4-5-does-not-exist
Traceback (most recent call last):
  File "labs/v4/ai-gateway/09-litellm-calls.py", line 232, in <module>
    broken = owner.mutate("aiGateway.createConnection", {"orgId": st["org_id"], "name": "anthropic-broken",
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "labs/v4/ai-gateway/lablib.py", line 126, in mutate
    return self._result(r)
           ^^^^^^^^^^^^^^^
  File "labs/v4/ai-gateway/lablib.py", line 135, in _result
    raise TrpcError(r.status_code, body)
lablib.TrpcError: HTTP 400 BAD_REQUEST: Provider connection test failed
exit 1
$ .venv-v4/bin/python -u 10-compare-check.py
Traceback (most recent call last):
  File "labs/v4/ai-gateway/10-compare-check.py", line 23, in <module>
    calls, ctl, keys = lt["calls"], lt["controls"], lt["keys"]
                       ~~^^^^^^^^^
KeyError: 'calls'
exit 1
$ .venv-v4/bin/python -u 09-litellm-calls.py
✓ l1-sdk-basic         HTTP 200 claude-haiku-4-5 {'input': 15, 'output': 5} call cfdc68d8-daaf-4b1a-8616-6b5f18c0a0b8 cost 3.9999999999999996e-05 'pong'
✓ l2-sdk-stream        HTTP 200 claude-haiku-4-5 {'input': 15, 'output': 5} call 9f09e16f-232e-4834-99e7-74fc2294ec1b cost None 'pong'
✓ l3-user-override     HTTP 200 claude-haiku-4-5 {'input': 15, 'output': 5} call 20aa8fa7-2597-4a37-999f-9e55b24bc667 cost 3.9999999999999996e-05 'pong'
✓ l4-service-end-user  HTTP 200 claude-haiku-4-5 {'input': 15, 'output': 5} call a28fe6cc-d8f8-41b3-93a0-eedebfc77a9f cost 3.9999999999999996e-05 'pong'
✓ l5-service-default   HTTP 200 claude-haiku-4-5 {'input': 15, 'output': 5} call c1764168-8118-400b-acc9-0f6c0163c901 cost 3.9999999999999996e-05 'pong'
✓ l6-sdk-traceparent   HTTP 200 claude-haiku-4-5 {'input': 15, 'output': 4} call fae145fe-f531-4c51-a0d9-7541f236e61d cost 3.5e-05 'ping'
✓ l7-claude-code       exit 0 'hello gateway' 
Traceback (most recent call last):
  File "labs/v4/ai-gateway/09-litellm-calls.py", line 167, in <module>
    k = gen_key({"key_alias": "alice-dated-only", "user_id": "alice", "models": ["claude-haiku-4-5-20251001"]})
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "labs/v4/ai-gateway/09-litellm-calls.py", line 98, in gen_key
    assert r.status_code == 200, r.text[:300]
           ^^^^^^^^^^^^^^^^^^^^
AssertionError: {"error":{"message":"Key with alias 'alice-dated-only' already exists. Unique key aliases across all keys are required.","type":"bad_request_error","param":"key_alias","code":"400"}}
exit 1
```

## 09–10: the run of record and the fault run

```text
$ .venv-v4/bin/python -u 09-litellm-calls.py
✓ l1-sdk-basic         HTTP 200 claude-haiku-4-5 {'input': 15, 'output': 5} call 5a4d2f0b-eccf-47cf-9d84-99988a0a9820 cost 3.9999999999999996e-05 'pong'
✓ l2-sdk-stream        HTTP 200 claude-haiku-4-5 {'input': 15, 'output': 5} call 1a26d1c1-06d1-4464-9070-df83bf9150e4 cost None 'pong'
✓ l3-user-override     HTTP 200 claude-haiku-4-5 {'input': 15, 'output': 5} call e3653fcb-93f9-48cd-8960-1dad85d6fed8 cost 3.9999999999999996e-05 'pong'
✓ l4-service-end-user  HTTP 200 claude-haiku-4-5 {'input': 15, 'output': 5} call ad0d5412-6524-462b-b5ac-eb39a2836e6e cost 3.9999999999999996e-05 'pong'
✓ l5-service-default   HTTP 200 claude-haiku-4-5 {'input': 15, 'output': 5} call 9b68e2b0-c90b-424a-8242-785596db9567 cost 3.9999999999999996e-05 'pong'
✓ l6-sdk-traceparent   HTTP 200 claude-haiku-4-5 {'input': 15, 'output': 5} call 6957e148-ef0c-4b46-95f1-a6a5910231e6 cost 3.9999999999999996e-05 'pong'
✓ l7-claude-code       exit 0 'hello gateway' 
A models      dated 200 · alias 403 key_model_access_denied The requested model 'claude-haiku-4-5' is not available for this A
B expiry      before 200 · 401 reached True 0.1 s after expiry (1 calls)
C revocation  before [200, 200] · 401 reached True 0.0 s after delete (1 calls)
D user delete before 200 · 401 reached True 0.0 s after user delete (1 calls) · key/info 404
E spend cap   [(1, 200, '1.3000000000000001e-05'), (2, 200, '1.3000000000000001e-05'), (3, 200, '1.3000000000000001e-05'), (4, 200, '1.3000000000000001e-05'), (5, 200, '1.3000000000000001e-05'), (6, 422, None)] · budget_exceeded Budget has been exceeded! Key=alice-budget-1db0c7a2 (sk-...fADA) Current cost: 6.500
F rate limit  rpm 2 → [200, 200, 429]
F gateway     12 calls in 4.2 s on one key → [200, 200, 200, 200, 200, 200, 200, 200, 200, 200, 200, 200]
G fallback    LiteLLM haiku-broken → 200 (attempted fallbacks 1) · gateway unknown model → 404 not_found_error model: claude-haiku-4-5-does-not-exist
G gateway     a second credential with a rejected key: createConnection 400 BAD_REQUEST Provider connection test failed
H latency     direct median 372 ms [380, 393, 348, 357, 372] · langfuse_gateway median 335 ms [363, 330, 343, 333, 335] · litellm median 339 ms [339, 347, 349, 325, 329]
→ run 1db0c7a2 recorded in .run/state.json — next: 10-compare-check.py
exit 0
$ .venv-v4/bin/python -u 10-compare-check.py
── LiteLLM run 1db0c7a2 · LiteLLM ghcr.io/berriai/litellm:v1.108.0
PASS  l1 Anthropic SDK through LiteLLM; generation exported to Langfuse  — HTTP 200 'pong' · chat claude-haiku-4-5
PASS  l1 key alias, key owner, cost, input and output on the generation  — alias alice-laptop · owner alice · cost 3.9999999e-05 · input [{"role": "user", "content": "Reply with exactly o
INFO  l1 model in the response LiteLLM returns vs Anthropic's  — client got 'claude-haiku-4-5' · Anthropic answered 'claude-haiku-4-5-20251001'
PASS  l2 streamed call exported with output  — [{"content": "pong", "role": "assistant", "tool_calls": null
PASS  l3 key owner stays bob; x-litellm-end-user-id is recorded as a separate end user  — owner bob · end user mallory@example.com
PASS  l4 service account key: end user, team and tags  — end user end-user-42 · team payments · tags ['checkout', 'beta']
PASS  l5 service account key without headers: key alias only  — alias checkout-service
INFO  Langfuse user field on LiteLLM generations (identity is in metadata)  — 0 of 55 generations have user_id
PASS  l6 LiteLLM generation lands in the app's trace (traceparent)  — generation trace 90148cd1b9b0cb1105fc31af326eb9ba · app 90148cd1b9b0cb1105fc31af326eb9ba
INFO  l6 parent of the LiteLLM generation  — parent '' · app span 365556b32b83cbc3
PASS  l7 claude -p through LiteLLM; generations carry Claude Code's session  — 1 generations · sessions ['be404bcd'] · cost [0.013494]
PASS  model restriction by exact name: dated ID allowed, alias refused  — dated 200 · alias 403 key_model_access_denied The requested model 'claude-haiku-4-5' is not 
PASS  expiry: 401 within 10 s of the 40 s duration  — 0.1 s, 1 calls
PASS  key delete: the first call after it gets 401  — 0.0 s
PASS  user delete: the user's key stops and is gone  — 401 after 0.0 s · key/info 404
PASS  spend cap: a call over max_budget is refused  — max_budget 6e-05 · call 6 → 422 budget_exceeded Budget has been exceeded! Key=alice-budget-1db0c7a2 (sk-...fADA) Current c
PASS  rate limit: rpm_limit 2, third call in the minute gets 429  — [200, 200, 429]
PASS  fallback: haiku-broken fails, LiteLLM answers from claude-haiku-4-5  — HTTP 200 · attempted fallbacks 1
PASS  gateway with a failing model: the error goes to the client (no fallback setting)  — HTTP 404 not_found_error model: claude-haiku-4-5-does-not-exist
PASS  gateway, self-hosted: no rate limit, 12 back-to-back calls on one key all 200  — 12/12 in 4.2 s (LiteLLM rpm 2 refused the third)
PASS  gateway: a second credential with a key the provider rejects is refused when it is added  — createConnection 400 BAD_REQUEST Provider connection test failed · so no stored credential to fail over from
INFO  latency, 5 calls each after one warm-up (client-side ms, same host)  — direct 372 · langfuse_gateway 335 · litellm 339
PASS  LiteLLM stores virtual keys hashed (pg_dump of its database)  — 1258 lines searched
INFO  provider key in the LiteLLM container's environment (as this lab configures it)  — present: True
INFO  LiteLLM audit log without a licence  — LiteLLM_AuditLog rows: 0
INFO  generations and cost per gateway in this Langfuse project  — langfuse-ai-gateway 80 calls 0.02942 USD · litellm 55 calls 0.05615 USD
── 19 PASS · 0 FAIL · 7 INFO
exit 0
$ env FAULT=1 SKIP_CLAUDE_CODE=1 .venv-v4/bin/python -u 09-litellm-calls.py
✓ l1-sdk-basic         HTTP 200 claude-haiku-4-5 {'input': 15, 'output': 5} call 339fb58f-a441-4def-8f63-78d30ffecde6 cost 3.9999999999999996e-05 'pong'
✓ l2-sdk-stream        HTTP 200 claude-haiku-4-5 {'input': 15, 'output': 5} call 1b0b9866-533a-49fb-a204-40fd4ae4ef82 cost None 'pong'
✓ l3-user-override     HTTP 200 claude-haiku-4-5 {'input': 15, 'output': 5} call d34269f6-549e-4ca0-906e-e6a433dce423 cost 3.9999999999999996e-05 'pong'
✓ l4-service-end-user  HTTP 200 claude-haiku-4-5 {'input': 15, 'output': 5} call 1089b7ad-595a-4290-828b-7e015047954b cost 3.9999999999999996e-05 'pong'
✓ l5-service-default   HTTP 200 claude-haiku-4-5 {'input': 15, 'output': 5} call 5dc7c26e-b8b7-47fd-9be4-ac05483d3236 cost 3.9999999999999996e-05 'pong'
✓ l6-sdk-traceparent   HTTP 200 claude-haiku-4-5 {'input': 15, 'output': 5} call 90c42876-e5cc-4216-b027-158292c45eaa cost 3.9999999999999996e-05 'pong'
→ run dad1dbf0 (FAULT) recorded in .run/state.json — next: 10-compare-check.py
exit 0
$ .venv-v4/bin/python -u 10-compare-check.py
── LiteLLM run dad1dbf0 (FAULT) · LiteLLM ghcr.io/berriai/litellm:v1.108.0
PASS  l1 Anthropic SDK through LiteLLM; generation exported to Langfuse  — HTTP 200 'pong' · chat claude-haiku-4-5
PASS  l1 key alias, key owner, cost, input and output on the generation  — alias alice-laptop · owner alice · cost 3.9999999e-05 · input [{"role": "user", "content": "Reply with exactly o
INFO  l1 model in the response LiteLLM returns vs Anthropic's  — client got 'claude-haiku-4-5' · Anthropic answered 'claude-haiku-4-5-20251001'
PASS  l2 streamed call exported with output  — [{"content": "pong", "role": "assistant", "tool_calls": null
PASS  l3 key owner stays bob; x-litellm-end-user-id is recorded as a separate end user  — owner bob · end user mallory@example.com
FAIL  l4 service account key: end user, team and tags  — end user  · team payments · tags ['checkout', 'beta']
PASS  l5 service account key without headers: key alias only  — alias checkout-service
INFO  Langfuse user field on LiteLLM generations (identity is in metadata)  — 0 of 61 generations have user_id
FAIL  l6 LiteLLM generation lands in the app's trace (traceparent)  — generation trace 3f46147f2298db420e6fdedf2998f8b9 · app 58062c860d051f622713ef2e9b2f6ce0
INFO  l6 parent of the LiteLLM generation  — parent '' · app span fed304834474cd80
INFO  l7 Claude Code not run
PASS  model restriction by exact name: dated ID allowed, alias refused  — dated 200 · alias 403 key_model_access_denied The requested model 'claude-haiku-4-5' is not 
PASS  expiry: 401 within 10 s of the 40 s duration  — 0.1 s, 1 calls
PASS  key delete: the first call after it gets 401  — 0.0 s
PASS  user delete: the user's key stops and is gone  — 401 after 0.0 s · key/info 404
PASS  spend cap: a call over max_budget is refused  — max_budget 6e-05 · call 6 → 422 budget_exceeded Budget has been exceeded! Key=alice-budget-1db0c7a2 (sk-...fADA) Current c
PASS  rate limit: rpm_limit 2, third call in the minute gets 429  — [200, 200, 429]
PASS  fallback: haiku-broken fails, LiteLLM answers from claude-haiku-4-5  — HTTP 200 · attempted fallbacks 1
PASS  gateway with a failing model: the error goes to the client (no fallback setting)  — HTTP 404 not_found_error model: claude-haiku-4-5-does-not-exist
PASS  gateway, self-hosted: no rate limit, 12 back-to-back calls on one key all 200  — 12/12 in 4.2 s (LiteLLM rpm 2 refused the third)
PASS  gateway: a second credential with a key the provider rejects is refused when it is added  — createConnection 400 BAD_REQUEST Provider connection test failed · so no stored credential to fail over from
INFO  latency, 5 calls each after one warm-up (client-side ms, same host)  — direct 372 · langfuse_gateway 335 · litellm 339
PASS  LiteLLM stores virtual keys hashed (pg_dump of its database)  — 1264 lines searched
INFO  provider key in the LiteLLM container's environment (as this lab configures it)  — present: True
INFO  LiteLLM audit log without a licence  — LiteLLM_AuditLog rows: 0
INFO  generations and cost per gateway in this Langfuse project  — langfuse-ai-gateway 80 calls 0.02942 USD · litellm 61 calls 0.05639 USD
── 16 PASS · 2 FAIL · 8 INFO
exit 1
```

## 11–12 chain and the wrong upstream key

```text
$ .venv-v4/bin/python -u 11-chain.py
✓ gateway service account key litellm-upstream sk-lf-320a…
 Container lf-gateway-lab-minio-1 Running 
 Container lf-gateway-lab-postgres-1 Running 
 Container lf-gateway-lab-litellm-db-1 Running 
 Container lf-gateway-lab-redis-1 Running 
 Container lf-gateway-lab-langfuse-web-1 Running 
 Container lf-gateway-lab-clickhouse-1 Running 
 Container lf-gateway-lab-litellm-1 Recreate 
 Container lf-gateway-lab-litellm-1 Recreated 
 Container lf-gateway-lab-postgres-1 Waiting 
 Container lf-gateway-lab-redis-1 Waiting 
 Container lf-gateway-lab-litellm-db-1 Waiting 
 Container lf-gateway-lab-clickhouse-1 Waiting 
 Container lf-gateway-lab-minio-1 Waiting 
 Container lf-gateway-lab-redis-1 Healthy 
 Container lf-gateway-lab-postgres-1 Healthy 
 Container lf-gateway-lab-litellm-db-1 Healthy 
 Container lf-gateway-lab-clickhouse-1 Healthy 
 Container lf-gateway-lab-minio-1 Healthy 
 Container lf-gateway-lab-litellm-1 Starting 
 Container lf-gateway-lab-litellm-1 Started 
✓ LiteLLM restarted with LITELLM_UPSTREAM_GATEWAY_KEY
k1 plain      HTTP 200 model haiku-via-gateway call f56d1895-8a18-4dfd-a36b-efe5f618e20f
k2 headers    HTTP 200 call 5e265962-2241-4c1c-9fcf-692dfcb03cce
k3 spend cap  [(1, 200), (2, 422)] · Budget has been exceeded! Key=ee4ae9…
k4 fallback   HTTP 200 attempted fallbacks 1
→ recorded in .run/state.json — next: 12-chain-check.py
exit 0
$ .venv-v4/bin/python -u 12-chain-check.py
── chain run · 4 LiteLLM generations of haiku-via-gateway · 4 gateway generations
PASS  k1 LiteLLM → gateway → Anthropic answers  — HTTP 200 · response model 'haiku-via-gateway'
PASS  every call that reached the gateway is recorded by the gateway  — 4 of 4 paired
INFO  each chained call is recorded twice in the project (LiteLLM and gateway)  — 4 + 4 generations · cost 0.00016 + 0.00016 USD
PASS  the gateway sees one identity: LiteLLM's service account key  — users ['litellm-upstream'] · LiteLLM keys ['alice-budget-chain-b5e8b1', 'alice-laptop', 'checkout-service']
INFO  k2 client headers on the gateway's record (langfuse-user-id, x-pass-langfuse-user-id, x-pass-langfuse-tags)  — user litellm-upstream · tags []
PASS  the two records of a call are in separate traces (LiteLLM sends no traceparent upstream)  — 4 of 4 separate
PASS  k3 LiteLLM's spend cap stops the call before it reaches the gateway  — [(1, 200), (2, 422)] · gateway records 1 of them
PASS  k4 fallback haiku-broken-chain → haiku-via-gateway, recorded by the gateway  — HTTP 200 · attempted 1
── 6 PASS · 0 FAIL · 2 INFO
exit 0
$ .venv-v4/bin/python -u 11-chain.py
 Container lf-gateway-lab-langfuse-web-1 Running 
 Container lf-gateway-lab-redis-1 Running 
 Container lf-gateway-lab-minio-1 Running 
 Container lf-gateway-lab-litellm-db-1 Running 
 Container lf-gateway-lab-postgres-1 Running 
 Container lf-gateway-lab-clickhouse-1 Running 
 Container lf-gateway-lab-litellm-1 Recreate 
 Container lf-gateway-lab-litellm-1 Recreated 
 Container lf-gateway-lab-postgres-1 Waiting 
 Container lf-gateway-lab-redis-1 Waiting 
 Container lf-gateway-lab-minio-1 Waiting 
 Container lf-gateway-lab-clickhouse-1 Waiting 
 Container lf-gateway-lab-litellm-db-1 Waiting 
 Container lf-gateway-lab-minio-1 Healthy 
 Container lf-gateway-lab-postgres-1 Healthy 
 Container lf-gateway-lab-redis-1 Healthy 
 Container lf-gateway-lab-litellm-db-1 Healthy 
 Container lf-gateway-lab-clickhouse-1 Healthy 
 Container lf-gateway-lab-litellm-1 Starting 
 Container lf-gateway-lab-litellm-1 Started 
✓ LiteLLM restarted with LITELLM_UPSTREAM_GATEWAY_KEY
k1 plain      HTTP 401 model None call cea16105-f1ac-4bc9-95c0-09e50a91d047
k2 headers    HTTP 429 call f8129117-cb8f-4efa-8173-d69e37154c0a
k3 spend cap  [(1, 429)] · No deployments available for selected model, Try again in 5 seconds. All deploym
k4 fallback   HTTP 429 attempted fallbacks None
→ recorded in .run/state.json — next: 12-chain-check.py
exit 0
$ .venv-v4/bin/python -u 12-chain-check.py
── chain run · 1 LiteLLM generations of haiku-via-gateway · 0 gateway generations
FAIL  k1 LiteLLM → gateway → Anthropic answers  — HTTP 401 · response model 'None'
FAIL  every call that reached the gateway is recorded by the gateway  — 0 of 1 paired
INFO  each chained call is recorded twice in the project (LiteLLM and gateway)  — 1 + 0 generations · cost 0 + 0 USD
FAIL  the gateway sees one identity: LiteLLM's service account key  — users [] · LiteLLM keys ['alice-laptop']
INFO  k2 client headers on the gateway's record (langfuse-user-id, x-pass-langfuse-user-id, x-pass-langfuse-tags)  — user - · tags -
FAIL  the two records of a call are in separate traces (LiteLLM sends no traceparent upstream)  — 0 of 1 separate
PASS  k3 LiteLLM's spend cap stops the call before it reaches the gateway  — [(1, 429)] · gateway records 0 of them
FAIL  k4 fallback haiku-broken-chain → haiku-via-gateway, recorded by the gateway  — HTTP 429 · attempted None
── 1 PASS · 5 FAIL · 2 INFO
exit 1
▶ Starting LiteLLM v1.108.0 and its Postgres…
 Container lf-gateway-lab-langfuse-web-1 Running 
 Container lf-gateway-lab-redis-1 Running 
 Container lf-gateway-lab-postgres-1 Running 
 Container lf-gateway-lab-litellm-db-1 Running 
 Container lf-gateway-lab-clickhouse-1 Running 
 Container lf-gateway-lab-minio-1 Running 
 Container lf-gateway-lab-litellm-1 Recreate 
 Container lf-gateway-lab-litellm-1 Recreated 
 Container lf-gateway-lab-clickhouse-1 Waiting 
 Container lf-gateway-lab-redis-1 Waiting 
 Container lf-gateway-lab-postgres-1 Waiting 
 Container lf-gateway-lab-minio-1 Waiting 
 Container lf-gateway-lab-litellm-db-1 Waiting 
 Container lf-gateway-lab-postgres-1 Healthy 
 Container lf-gateway-lab-minio-1 Healthy 
 Container lf-gateway-lab-redis-1 Healthy 
 Container lf-gateway-lab-litellm-db-1 Healthy 
 Container lf-gateway-lab-clickhouse-1 Healthy 
 Container lf-gateway-lab-litellm-1 Starting 
 Container lf-gateway-lab-litellm-1 Started 
  LiteLLM live after ~18 s
  image: ghcr.io/berriai/litellm:v1.108.0
✅ LiteLLM http://localhost:18440 (UI /ui, user admin, password = .run/litellm-master-key) — next: 08-litellm-setup.py
```

## 13–15 Helm

```text
$ bash 13-helm-up.sh
════ 1. kind cluster lf-gateway-helm ════
Creating cluster "lf-gateway-helm" ...
 • Ensuring node image (kindest/node:v1.37.0) 🖼️  ...
 ✓ Ensuring node image (kindest/node:v1.37.0) 🖼️
 • Preparing nodes 📦   ...
 ✓ Preparing nodes 📦 
 • Writing configuration 📜  ...
 ✓ Writing configuration 📜
 • Starting control-plane 🕹️  ...
 ✓ Starting control-plane 🕹️
 • Installing CNI 🔌  ...
 ✓ Installing CNI 🔌
 • Installing StorageClass 💾  ...
 ✓ Installing StorageClass 💾
 • Waiting ≤ 2m0s for control-plane = Ready ⏳  ...
 ✓ Waiting ≤ 2m0s for control-plane = Ready ⏳
 • Ready after 17s 💚
Set kubectl context to "kind-lf-gateway-helm"
You can now use your cluster with:

kubectl cluster-info --context kind-lf-gateway-helm

Have a nice day! 👋
════ 2. cert-manager v1.20.2, clickhouse-operator 0.0.8, Traefik 42.3.0 ════
  ready
════ 3. Self-signed CA and certificates ════
  CA labs/v4/ai-gateway/.run/helm-tls/ca.pem · secrets lf-web-tls, lf-gateway-tls
════ 4. Secrets values (generated once) ════
  wrote labs/v4/ai-gateway/.run/helm-secrets.yaml
════ 5. langfuse chart 2.3.0 (Langfuse 4.88.0) with the gateway ════
  worker could not load the default model prices at start; restarting it
  langfuse-gateway         2     2     docker.langfuse.com/langfuse/ai-gateway:4.88.0
  langfuse-redis           1     1     docker.io/valkey/valkey:8.0
  langfuse-s3-all-in-one   1     1     chrislusf/seaweedfs:4.23
  langfuse-web             1     1     docker.langfuse.com/langfuse/langfuse:4.88.0
  langfuse-worker          1     1     docker.langfuse.com/langfuse/langfuse-worker:4.88.0
════ 6. Over TLS from the host ════
  https://langfuse.127.0.0.1.nip.io:18443/api/public/health  {"status":"OK","version":"4.88.0"}
  https://gateway.127.0.0.1.nip.io:18443/health              {"status":"ok"}
  https://gateway.127.0.0.1.nip.io:18443/ready               {"status":"ready"}
✅ next: .venv-v4/bin/python labs/v4/ai-gateway/14-helm-check.py
exit 0
$ .venv-v4/bin/python -u 14-helm-check.py
✓ alice@example.com added with org role AI_GATEWAY
✓ bob@example.com added with org role AI_GATEWAY
✓ gateway config: project llm-observability · mode FULL
✓ provider credential anthropic-lab created: status ENABLED, shown in the UI as sk-ant...<last 4>
✓ key alice-laptop (user, by alice) sk-lf-91e3… metadata {'team': 'platform', 'cost_center': '1001'}
✓ key bob-laptop (user, by bob) sk-lf-45a4… metadata {'team': 'data', 'cost_center': '2002'}
✓ key checkout-service (serviceAccount, by owner) sk-lf-53cd… metadata {'team': 'payments', 'cost_center': '3003'}
✓ GET /anthropic/v1/models with alice's key: HTTP 200, 15 models, e.g. ['anthropic-lab:claude-fable-5', 'anthropic-lab:claude-fable-5-1', 'anthropic-lab:claude-fable-5-2', 'anthropic-lab:claude-haiku-4-5-20251001']
── Helm run · web https://langfuse.127.0.0.1.nip.io:18443 · gateway https://gateway.127.0.0.1.nip.io:18443
PASS  chart: gateway Deployment with 2 ready replicas  — ready 2 of 2 · image docker.langfuse.com/langfuse/ai-gateway:4.88.0
PASS  chart: web knows the gateway is deployed and its public URL  — https://gateway.127.0.0.1.nip.io:18443
PASS  chart: PodDisruptionBudget keeps all but one gateway pod  — maxUnavailable 1
PASS  chart: graceful shutdown settings  — terminationGracePeriodSeconds 350
PASS  TLS: /health through Traefik with the lab CA  — 200 {"status":"ok"}
PASS  TLS: without the lab CA the certificate is refused  — [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to get local issuer cer
PASS  SDK over HTTPS: 200 and the generation is stored  — trace a4ae7d10bf933de6a5a76d8b67914a69 · [('GENERATION', 'anthropic.messages')]
PASS  the generation is priced (default model prices loaded)  — cost 4e-05 USD · model id cmgt5gnkv000104jx171tbq4e
INFO  chart: the gateway's spend counters  — REDIS_URL host redis://langfuse-redis:6379 · cluster None
PASS  budget on Helm: a key with a total budget of about one call gets 429 once spend passes it  — [200, 200, 429]
PASS  Claude Code over HTTPS without the CA  — exit 1 · API Error: Unable to connect to API: SSL certificate verification failed (UNABLE_TO_VERIFY
PASS  Claude Code over HTTPS with NODE_EXTRA_CA_CERTS  — exit 0 · hello gateway
Warning: no stdin data received in 3s, proceeding without it. If piping from
PASS  the pod serving a stream is deleted: the stream finishes (graceful drain)  — pod langfuse-gateway-6494ccb74f-xwbrl terminating 0.1 s after delete · stream ran 49.5 s more · 2001 chunks, 8000 tokens, stop max_tokens · error None
PASS  that stream's generation is recorded  — [('GENERATION', 'anthropic.messages')]
PASS  the stream outlived the 10 s preStop sleep and the pod logged its drain (SIGTERM → drain)  — 'gateway draining' in its log: True
PASS  rolling restart: new pods ready, old pods gone within the grace period  — rollout status after 16.0 s · old pods gone after 28.6 s (grace period 350 s)
PASS  a gateway pod deleted under traffic: no failed request  — deleted langfuse-gateway-784597fd47-sjzjx before call 4 · [200, 200, 200, 200, 200, 200, 200, 200, 200, 200, 200, 200, 200, 200, 200, 200, 200, 200, 200, 200]
── 16 PASS · 0 FAIL · 1 INFO
exit 0
$ env FAULT=1 .venv-v4/bin/python -u 14-helm-check.py
── Helm run (FAULT: 1 replica) · web https://langfuse.127.0.0.1.nip.io:18443 · gateway https://gateway.127.0.0.1.nip.io:18443
FAIL  chart: gateway Deployment with 2 ready replicas  — ready 1 of 1 · image docker.langfuse.com/langfuse/ai-gateway:4.88.0
PASS  chart: web knows the gateway is deployed and its public URL  — https://gateway.127.0.0.1.nip.io:18443
PASS  chart: PodDisruptionBudget keeps all but one gateway pod  — maxUnavailable 1
PASS  chart: graceful shutdown settings  — terminationGracePeriodSeconds 350
PASS  TLS: /health through Traefik with the lab CA  — 200 {"status":"ok"}
PASS  TLS: without the lab CA the certificate is refused  — [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to get local issuer cer
PASS  SDK over HTTPS: 200 and the generation is stored  — trace 5b58e82215536238abb9fe4e9352d45f · [('GENERATION', 'anthropic.messages')]
PASS  the generation is priced (default model prices loaded)  — cost 4e-05 USD · model id cmgt5gnkv000104jx171tbq4e
FAIL  a gateway pod deleted under traffic: no failed request  — deleted langfuse-gateway-784597fd47-w49zb before call 4 · [200, 200, 200, 200, 503, 503, 503, 503, 503, 503, 503, 503, 503, 503, 503, 503, 200, 200, 200, 200]
── 7 PASS · 2 FAIL · 0 INFO
exit 1
$ 15-helm-down.sh --purge
Deleting cluster "lf-gateway-helm" ...
Deleted nodes: ["lf-gateway-helm-control-plane"]
exit 0
```

## 19 rollover and 21 checks

```text
$ 19-windows.py rollover
· UI: {"ready":["admin","alice","bob"]}
w4 rollover  2026-11-30 00:00:56 UTC · weekly key [200, 200, 429] rate_limit_error This API key has spent $0.00 of its $0.00 weekly budget. The budget resets at 2026- · counters [('2026-11-23T00:00:00+00:00', 544, '0.00008'), ('2026-11-30T00:00:00+00:00', 605344, '0.00008')]
             monthly key [429] rate_limit_error This API key has spent $0.00 of its $0.00 monthly budget. The budget resets at 2026
→ results/rerun/19-windows.json
exit 0
$ 21-rerun-check.py
── re-run checks · windows measured 2026-11-29T22:22Z
PASS  w1 weekly: the first call, under the budget, is answered  — [200, 200, 429]
PASS  w1 weekly: once spend passes the budget the key gets 429  — [200, 200, 429] rate_limit_error This API key has spent $0.00 of its $0.00 weekly budget. The budget reset
PASS  w1 counter window starts 2026-11-23 00:00 UTC (the UTC calendar)  — ['2026-11-23T00:00:00']
PASS  w1 counter TTL runs to the window end plus 10 minutes  — TTL [6426] s · expected ≈ 6426 s (end 2026-11-30)
PASS  w1 the 429 message names the window end  — looks for 2026-11-30T00:00:00Z
PASS  w2 monthly: the first call, under the budget, is answered  — [200, 200, 429]
PASS  w2 monthly: once spend passes the budget the key gets 429  — [200, 200, 429] rate_limit_error This API key has spent $0.00 of its $0.00 monthly budget. The budget rese
PASS  w2 counter window starts 2026-11-01 00:00 UTC (the UTC calendar)  — ['2026-11-01T00:00:00']
PASS  w2 counter TTL runs to the window end plus 10 minutes  — TTL [92811] s · expected ≈ 92810 s (end 2026-12-01)
PASS  w2 the 429 message names the window end  — looks for 2026-12-01T00:00:00Z
INFO  w3 weekly → monthly on the same budget  — same row False · counting started 2026-11-29T22:22:49.524 → 2026-11-29T22:23:15.036 · calls [200, 200, 429] · counters [('2026-11-01', '0.00008')]
PASS  w4 after Monday 00:00 UTC the weekly key that was blocked is answered again  — [200, 200, 429] at 2026-11-30T00:00:56Z
PASS  w4 its spend counts in a new counter for the new week  — [('2026-11-23', 544, '0.00008'), ('2026-11-30', 605344, '0.00008')]
PASS  w4 the monthly key stays blocked across the week boundary  — [429] rate_limit_error This API key has spent $0.00 of its $0.00 monthly budget. The b
PASS  windows: every step has its screenshots, no UI step failed  — 13 screenshots
PASS  cluster r1: a key budget is enforced with the counters in the Redis Cluster  — [200, 200, 429]
PASS  cluster r1: the organization's counters share the slot of its {org} hash tag, on one node  — slot 5438 · tag slot 5438 · keys per node {'gw-redis-c1': 2, 'gw-redis-c2': 0, 'gw-redis-c3': 0}
PASS  cluster r2: the node with that slot down — the key with a budget gets 503  — [503] after 0.6 s
PASS  cluster r2: a key without a budget is still answered  — HTTP 200
PASS  cluster r3: another node down — the budgeted key is still judged from its counter (429)  — back [429] · gw-redis-c2 down [429, 429, 429]
PASS  cluster r4: all nodes back, the counter kept (AOF)  — HTTP 429 · counter 0.00008 USD
PASS  cluster negative: the node list without LANGFUSE_AI_GATEWAY_REDIS_CLUSTER_ENABLED — the gateway refuses to start  — exited exit 1 · gateway startup or shutdown failed: LANGFUSE_AI_GATEWAY_REDIS_URL lists several nodes; set LANGFUSE_AI_GATEWAY_REDIS_CLU
── 21 PASS · 0 FAIL · 1 INFO
exit 0
$ FAULT=1 21-rerun-check.py
── re-run checks (FAULT=1) · windows measured 2026-11-29T22:22Z
PASS  w1 weekly: the first call, under the budget, is answered  — [200, 200, 200]
FAIL  w1 weekly: once spend passes the budget the key gets 429  — [200, 200, 200] 
PASS  w1 counter window starts 2026-11-23 00:00 UTC (the UTC calendar)  — ['2026-11-23T00:00:00']
PASS  w1 counter TTL runs to the window end plus 10 minutes  — TTL [6426] s · expected ≈ 6426 s (end 2026-11-30)
FAIL  w1 the 429 message names the window end  — looks for 2026-11-30T00:00:00Z
PASS  w2 monthly: the first call, under the budget, is answered  — [200, 200, 429]
PASS  w2 monthly: once spend passes the budget the key gets 429  — [200, 200, 429] rate_limit_error This API key has spent $0.00 of its $0.00 monthly budget. The budget rese
FAIL  w2 counter window starts 2026-11-01 00:00 UTC (the UTC calendar)  — ['2026-11-23T00:00:00']
PASS  w2 counter TTL runs to the window end plus 10 minutes  — TTL [92811] s · expected ≈ 92810 s (end 2026-12-01)
PASS  w2 the 429 message names the window end  — looks for 2026-12-01T00:00:00Z
INFO  w3 weekly → monthly on the same budget  — same row False · counting started 2026-11-29T22:22:49.524 → 2026-11-29T22:23:15.036 · calls [200, 200, 429] · counters [('2026-11-01', '0.00008')]
PASS  w4 after Monday 00:00 UTC the weekly key that was blocked is answered again  — [200, 200, 429] at 2026-11-30T00:00:56Z
PASS  w4 its spend counts in a new counter for the new week  — [('2026-11-23', 544, '0.00008'), ('2026-11-30', 605344, '0.00008')]
PASS  w4 the monthly key stays blocked across the week boundary  — [429] rate_limit_error This API key has spent $0.00 of its $0.00 monthly budget. The b
PASS  windows: every step has its screenshots, no UI step failed  — 13 screenshots
PASS  cluster r1: a key budget is enforced with the counters in the Redis Cluster  — [200, 200, 429]
PASS  cluster r1: the organization's counters share the slot of its {org} hash tag, on one node  — slot 5438 · tag slot 5438 · keys per node {'gw-redis-c1': 2, 'gw-redis-c2': 0, 'gw-redis-c3': 0}
FAIL  cluster r2: the node with that slot down — the key with a budget gets 503  — [429, 429] after 40.0 s
PASS  cluster r2: a key without a budget is still answered  — HTTP 200
PASS  cluster r3: another node down — the budgeted key is still judged from its counter (429)  — back [429] · gw-redis-c2 down [429, 429, 429]
PASS  cluster r4: all nodes back, the counter kept (AOF)  — HTTP 429 · counter 0.00008 USD
FAIL  cluster negative: the node list without LANGFUSE_AI_GATEWAY_REDIS_CLUSTER_ENABLED — the gateway refuses to start  — running exit 0 · 
── 16 PASS · 5 FAIL · 1 INFO
exit 1
```
