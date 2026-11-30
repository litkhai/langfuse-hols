# Re-run of steps 01–15 on 4.88.0 — step log (#128)

Each step: what ran, the lines it printed, and what admin, alice and bob saw on a freshly loaded page afterwards. Screenshots in [screens/](screens/), 1440 wide, light theme, UTC.

s09 appears twice: the first try stopped before its controls finished (a credential with a rejected key, refused at `createConnection`); the second entry is the run of record. A second try (stopped on a LiteLLM key alias left by the first) and a 10 on the first try's state were stopped by hand while their screenshots were being taken, so they left screenshots 081–090 and no entry here. 19 (w1–w4) and 20 (c1–c4) log their own steps. Members with the AI Gateway role see *Project Not Found* on the project's traces page: the role reaches the gateway pages only.

## s01-up — Stack up (01-up.sh)

Logged 2026-11-29 22:16 UTC.


Printed:

```
▶ generated gateway service key and JWT signing key in labs/v4/ai-gateway/.run
▶ Starting lf-gateway-lab (Langfuse 4.88.0 web · worker · ai-gateway + backends)…
▶ Waiting for web (first boot runs the Postgres and ClickHouse migrations)…
  versions: web docker.io/langfuse/langfuse:4.88.0 · gateway image docker.io/langfuse/ai-gateway:4.88.0
✅ UI http://localhost:13000 · gateway http://localhost:18480 — next: 02-setup.py
exit 0
```

## s02-setup — People, credential, keys (02-setup.py)

Logged 2026-11-29 22:17 UTC.

- exit 0

Printed:

```
✓ alice@example.com added with org role AI_GATEWAY
✓ bob@example.com added with org role AI_GATEWAY
✓ gateway config: project llm-observability · mode FULL
✓ provider credential anthropic-lab created: status ENABLED, shown in the UI as sk-ant...<last 4>
✓ key alice-laptop (user, by alice) sk-lf-6fc1… metadata {'team': 'platform', 'cost_center': '1001'}
✓ key bob-laptop (user, by bob) sk-lf-36ab… metadata {'team': 'data', 'cost_center': '2002'}
✓ key checkout-service (serviceAccount, by owner) sk-lf-bc81… metadata {'team': 'payments', 'cost_center': '3003'}
✓ GET /anthropic/v1/models with alice's key: HTTP 200, 15 models, e.g. ['anthropic-lab:claude-fable-5', 'anthropic-lab:claude-fable-5-1', 'anthropic-lab:claude-fable-5-2', 'anthropic-lab:claude-haiku-4-5-20251001']
exit 0
```

UI (freshly loaded):

- **admin** · overview · `/organization/ch-workshop/ai-gateway` → [001-s02-setup-admin-overview.jpg](screens/001-s02-setup-admin-overview.jpg)
- **admin** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [002-s02-setup-admin-apikeys.jpg](screens/002-s02-setup-admin-apikeys.jpg)
  - `2026-11-29 22:16:48 | checkout-service | sk-lf-...9fc5 | Service account | No expiration | No budget | Not used (7d) | All models | +2`
  - `2026-11-29 22:16:48 | bob-laptop | sk-lf-...a5e2 | B Bob | No expiration | No budget | Not used (7d) | All models | team: data +1`
  - `2026-11-29 22:16:48 | alice-laptop | sk-lf-...99b6 | A Alice | No expiration | No budget | Not used (7d) | All models | +2`
- **admin** · /project/llm-observability/traces · `/project/llm-observability/traces` → [003-s02-setup-admin-llm-observability-traces.jpg](screens/003-s02-setup-admin-llm-observability-traces.jpg)
- **alice** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [004-s02-setup-alice-apikeys.jpg](screens/004-s02-setup-alice-apikeys.jpg)
  - `2026-11-29 22:16:48 | alice-laptop | sk-lf-...99b6 | A Alice | No expiration | No budget | Not used (7d) | All models | +2`
- **alice** · /project/llm-observability/traces · `/project/llm-observability/traces` → [005-s02-setup-alice-llm-observability-traces.jpg](screens/005-s02-setup-alice-llm-observability-traces.jpg)
- **bob** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [006-s02-setup-bob-apikeys.jpg](screens/006-s02-setup-bob-apikeys.jpg)
  - `2026-11-29 22:16:48 | bob-laptop | sk-lf-...a5e2 | B Bob | No expiration | No budget | Not used (7d) | All models | team: data +1`
- **bob** · /project/llm-observability/traces · `/project/llm-observability/traces` → [007-s02-setup-bob-llm-observability-traces.jpg](screens/007-s02-setup-bob-llm-observability-traces.jpg)

## s03f-calls-fault — Calls with the injected fault (FAULT=1 SKIP_CLAUDE_CODE=1 03-calls.py)

Logged 2026-11-29 22:17 UTC.

- exit 0

Printed:

```
✓ s1-sdk-basic         HTTP 200 claude-haiku-4-5-20251001 {'input': 15, 'output': 5} trace 9643f6ba6d119eb178120c7a47e3956b 'pong'
✓ s2-sdk-stream        HTTP 200 claude-haiku-4-5-20251001 {'input': 15, 'output': 5} trace 740f2fb66dde1d5224d7d1b9e4e0e662 'pong'
✓ s3-user-key-override HTTP 200 claude-haiku-4-5-20251001 {'input': 15, 'output': 5} trace 7018fd984d0c9f5474e759052801f4ba 'pong'
✓ s4-service-end-user  HTTP 200 claude-haiku-4-5-20251001 {'input': 15, 'output': 5} trace 919fd5537c1582cf8204b35aba123d43 'pong'
✓ s5-service-default   HTTP 200 claude-haiku-4-5-20251001 {'input': 15, 'output': 5} trace dbeb091d309305640ca27ff9efe0f59a 'pong'
✓ s6-sdk-traceparent   HTTP 200 claude-haiku-4-5-20251001 {'input': 15, 'output': 5} trace 07e2b870c28ec9beb9c670195f84fbc0 'pong'
· s7-claude-code skipped
→ run d8dc58ec (FAULT) recorded in .run/state.json — next: 04-controls.py, then 05-check.py
exit 0
```

UI (freshly loaded):

- **admin** · overview · `/organization/ch-workshop/ai-gateway` → [008-s03f-calls-fault-admin-overview.jpg](screens/008-s03f-calls-fault-admin-overview.jpg)
- **admin** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [009-s03f-calls-fault-admin-apikeys.jpg](screens/009-s03f-calls-fault-admin-apikeys.jpg)
  - `2026-11-29 22:16:48 | checkout-service | sk-lf-...9fc5 | Service account | No expiration | No budget | 8 seconds ago | All models | +2`
  - `2026-11-29 22:16:48 | bob-laptop | sk-lf-...a5e2 | B Bob | No expiration | No budget | 9 seconds ago | All models | team: data +1`
  - `2026-11-29 22:16:48 | alice-laptop | sk-lf-...99b6 | A Alice | No expiration | No budget | 10 seconds ago | All models | +2`
- **admin** · /project/llm-observability/traces · `/project/llm-observability/traces` → [010-s03f-calls-fault-admin-llm-observability-traces.jpg](screens/010-s03f-calls-fault-admin-llm-observability-traces.jpg)
  - `2026-11-29 22:17:13 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
  - `2026-11-29 22:17:13 | checkout-request | checkout-request | {"order": "A-1002"} | {"reply": "pong"} | {"scope.attributes.public_key":"pk-lf-workshop-public","scope.version":"4.17.0","scope.name":"lang`
  - `2026-11-29 22:17:12 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
  - `2026-11-29 22:17:12 | anthropic.messages | checkout-summary | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assistan`
  - `2026-11-29 22:17:11 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
  - `2026-11-29 22:17:11 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
  - `2026-11-29 22:17:10 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
- **alice** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [011-s03f-calls-fault-alice-apikeys.jpg](screens/011-s03f-calls-fault-alice-apikeys.jpg)
  - `2026-11-29 22:16:48 | alice-laptop | sk-lf-...99b6 | A Alice | No expiration | No budget | 15 seconds ago | All models | +2`
- **alice** · /project/llm-observability/traces · `/project/llm-observability/traces` → [012-s03f-calls-fault-alice-llm-observability-traces.jpg](screens/012-s03f-calls-fault-alice-llm-observability-traces.jpg)
- **bob** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [013-s03f-calls-fault-bob-apikeys.jpg](screens/013-s03f-calls-fault-bob-apikeys.jpg)
  - `2026-11-29 22:16:48 | bob-laptop | sk-lf-...a5e2 | B Bob | No expiration | No budget | 19 seconds ago | All models | team: data +1`
- **bob** · /project/llm-observability/traces · `/project/llm-observability/traces` → [014-s03f-calls-fault-bob-llm-observability-traces.jpg](screens/014-s03f-calls-fault-bob-llm-observability-traces.jpg)

## s04-controls — Controls (04-controls.py)

Logged 2026-11-29 22:18 UTC.

- exit 0

Printed:

```
A allowlist   listed ['anthropic-lab:claude-haiku-4-5-20251001'] · dated 200 · alias 403 · prefixed 200 · other 403 · after reset 200
B expiry      before 200 · 401 reached True 0.1 s after expiresAt (1 calls)
C revocation  before [200, 200] · 401 reached True 0.0 s after revoke (1 calls)
D role change before 200 · VIEWER → 403 after 0.0 s · key rows left 1 · back to AI_GATEWAY: old key 200 · new key 200
E USAGE mode  HTTP 200 trace 2ddcdde12f69b994671727e34bd0b886 (mode back to FULL)
· AI Gateway role → createConnection: {'allowed': False, 'status': 403, 'code': 'FORBIDDEN'}
→ recorded in .run/state.json — next: 05-check.py
exit 0
```

UI (freshly loaded):

- **admin** · overview · `/organization/ch-workshop/ai-gateway` → [015-s04-controls-admin-overview.jpg](screens/015-s04-controls-admin-overview.jpg)
- **admin** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [016-s04-controls-admin-apikeys.jpg](screens/016-s04-controls-admin-apikeys.jpg)
  - `2026-11-29 22:18:21 | bob-laptop | sk-lf-...a1b7 | B Bob | No expiration | No budget | 7 seconds ago | All models | team: data +1`
  - `2026-11-29 22:17:37 | alice-short | sk-lf-...b0dc | A Alice | Expired on 2026-11-29 22:18:17 | No budget | 51 seconds ago | All models | team: platform`
  - `2026-11-29 22:16:48 | checkout-service | sk-lf-...9fc5 | Service account | No expiration | No budget | 1 minute ago | All models | +2`
  - `2026-11-29 22:16:48 | bob-laptop | sk-lf-...a5e2 | B Bob | No expiration | No budget | 7 seconds ago | All models | team: data +1`
  - `2026-11-29 22:16:48 | alice-laptop | sk-lf-...99b6 | A Alice | No expiration | No budget | 7 seconds ago | All models | +2`
- **admin** · /project/llm-observability/traces · `/project/llm-observability/traces` → [017-s04-controls-admin-llm-observability-traces.jpg](screens/017-s04-controls-admin-llm-observability-traces.jpg)
  - `2026-11-29 22:18:21 | anthropic.messages | anthropic.messages | — No value | — No value | {"langfuse.gateway.user_id_source":"api_key_owner","langfuse.gateway.upstream.status_code":200,"langfuse.gatew`
  - `2026-11-29 22:18:21 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hello","type":"text"}],"role":"assistant","stop_reason":"max_tokens`
  - `2026-11-29 22:18:20 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} |`
  - `2026-11-29 22:18:17 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} |`
  - `2026-11-29 22:18:17 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} |`
  - `2026-11-29 22:18:17 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hello","type":"text"}],"role":"assistant","stop_reason":"max_tokens`
  - `2026-11-29 22:17:37 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hi","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} `
  - `2026-11-29 22:17:36 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hi","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} `
  - `2026-11-29 22:17:36 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hello","type":"text"}],"role":"assistant","stop_reason":"max_tokens`
  - `2026-11-29 22:17:35 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} |`
  - `2026-11-29 22:17:13 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
  - `2026-11-29 22:17:13 | checkout-request | checkout-request | {"order": "A-1002"} | {"reply": "pong"} | {"scope.attributes.public_key":"pk-lf-workshop-public","scope.version":"4.17.0","scope.name":"lang`
- **alice** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [018-s04-controls-alice-apikeys.jpg](screens/018-s04-controls-alice-apikeys.jpg)
  - `2026-11-29 22:17:37 | alice-short | sk-lf-...b0dc | A Alice | Expired on 2026-11-29 22:18:17 | No budget | 56 seconds ago | All models | team: platform`
  - `2026-11-29 22:16:48 | alice-laptop | sk-lf-...99b6 | A Alice | No expiration | No budget | 12 seconds ago | All models | +2`
- **alice** · /project/llm-observability/traces · `/project/llm-observability/traces` → [019-s04-controls-alice-llm-observability-traces.jpg](screens/019-s04-controls-alice-llm-observability-traces.jpg)
- **bob** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [020-s04-controls-bob-apikeys.jpg](screens/020-s04-controls-bob-apikeys.jpg)
  - `2026-11-29 22:18:21 | bob-laptop | sk-lf-...a1b7 | B Bob | No expiration | No budget | 17 seconds ago | All models | team: data +1`
  - `2026-11-29 22:16:48 | bob-laptop | sk-lf-...a5e2 | B Bob | No expiration | No budget | 17 seconds ago | All models | team: data +1`
- **bob** · /project/llm-observability/traces · `/project/llm-observability/traces` → [021-s04-controls-bob-llm-observability-traces.jpg](screens/021-s04-controls-bob-llm-observability-traces.jpg)

## s05f-check-fault — Check on the fault run: must fail (05-check.py)

Logged 2026-11-29 22:19 UTC.

- exit 1

Printed:

```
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
```

UI (freshly loaded):

- **admin** · overview · `/organization/ch-workshop/ai-gateway` → [022-s05f-check-fault-admin-overview.jpg](screens/022-s05f-check-fault-admin-overview.jpg)
- **admin** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [023-s05f-check-fault-admin-apikeys.jpg](screens/023-s05f-check-fault-admin-apikeys.jpg)
  - `2026-11-29 22:18:21 | bob-laptop | sk-lf-...a1b7 | B Bob | No expiration | No budget | 28 seconds ago | All models | team: data +1`
  - `2026-11-29 22:17:37 | alice-short | sk-lf-...b0dc | A Alice | Expired on 2026-11-29 22:18:17 | No budget | 1 minute ago | All models | team: platform`
  - `2026-11-29 22:16:48 | checkout-service | sk-lf-...9fc5 | Service account | No expiration | No budget | 2 minutes ago | All models | +2`
  - `2026-11-29 22:16:48 | bob-laptop | sk-lf-...a5e2 | B Bob | No expiration | No budget | 28 seconds ago | All models | team: data +1`
  - `2026-11-29 22:16:48 | alice-laptop | sk-lf-...99b6 | A Alice | No expiration | No budget | 27 seconds ago | All models | +2`
- **admin** · /project/llm-observability/traces · `/project/llm-observability/traces` → [024-s05f-check-fault-admin-llm-observability-traces.jpg](screens/024-s05f-check-fault-admin-llm-observability-traces.jpg)
  - `2026-11-29 22:18:21 | anthropic.messages | anthropic.messages | — No value | — No value | {"langfuse.gateway.user_id_source":"api_key_owner","langfuse.gateway.upstream.status_code":200,"langfuse.gatew`
  - `2026-11-29 22:18:21 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hello","type":"text"}],"role":"assistant","stop_reason":"max_tokens`
  - `2026-11-29 22:18:20 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} |`
  - `2026-11-29 22:18:17 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} |`
  - `2026-11-29 22:18:17 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} |`
  - `2026-11-29 22:18:17 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hello","type":"text"}],"role":"assistant","stop_reason":"max_tokens`
  - `2026-11-29 22:17:37 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hi","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} `
  - `2026-11-29 22:17:36 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hi","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} `
  - `2026-11-29 22:17:36 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hello","type":"text"}],"role":"assistant","stop_reason":"max_tokens`
  - `2026-11-29 22:17:35 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} |`
  - `2026-11-29 22:17:13 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
  - `2026-11-29 22:17:13 | checkout-request | checkout-request | {"order": "A-1002"} | {"reply": "pong"} | {"scope.attributes.public_key":"pk-lf-workshop-public","scope.version":"4.17.0","scope.name":"lang`
- **alice** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [025-s05f-check-fault-alice-apikeys.jpg](screens/025-s05f-check-fault-alice-apikeys.jpg)
  - `2026-11-29 22:17:37 | alice-short | sk-lf-...b0dc | A Alice | Expired on 2026-11-29 22:18:17 | No budget | 1 minute ago | All models | team: platform`
  - `2026-11-29 22:16:48 | alice-laptop | sk-lf-...99b6 | A Alice | No expiration | No budget | 32 seconds ago | All models | +2`
- **alice** · /project/llm-observability/traces · `/project/llm-observability/traces` → [026-s05f-check-fault-alice-llm-observability-traces.jpg](screens/026-s05f-check-fault-alice-llm-observability-traces.jpg)
- **bob** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [027-s05f-check-fault-bob-apikeys.jpg](screens/027-s05f-check-fault-bob-apikeys.jpg)
  - `2026-11-29 22:18:21 | bob-laptop | sk-lf-...a1b7 | B Bob | No expiration | No budget | 37 seconds ago | All models | team: data +1`
  - `2026-11-29 22:16:48 | bob-laptop | sk-lf-...a5e2 | B Bob | No expiration | No budget | 37 seconds ago | All models | team: data +1`
- **bob** · /project/llm-observability/traces · `/project/llm-observability/traces` → [028-s05f-check-fault-bob-llm-observability-traces.jpg](screens/028-s05f-check-fault-bob-llm-observability-traces.jpg)

## s03-calls — Calls, normal (03-calls.py)

Logged 2026-11-29 22:19 UTC.

- exit 0

Printed:

```
✓ s1-sdk-basic         HTTP 200 claude-haiku-4-5-20251001 {'input': 15, 'output': 5} trace 8b2f086924bc6ff568d00ef6495b7f1e 'pong'
✓ s2-sdk-stream        HTTP 200 claude-haiku-4-5-20251001 {'input': 15, 'output': 5} trace 8f82c1594235b9598555a42dba7d0168 'pong'
✓ s3-user-key-override HTTP 200 claude-haiku-4-5-20251001 {'input': 15, 'output': 5} trace d8166049ec4dade4594158ac7691fc30 'pong'
✓ s4-service-end-user  HTTP 200 claude-haiku-4-5-20251001 {'input': 15, 'output': 5} trace 60446285da3f6d9c40be84fd602dfb33 'pong'
✓ s5-service-default   HTTP 200 claude-haiku-4-5-20251001 {'input': 15, 'output': 5} trace 20c6c2739591fdf26bd5de2a2c5b8303 'pong'
✓ s6-sdk-traceparent   HTTP 200 claude-haiku-4-5-20251001 {'input': 15, 'output': 5} trace 5682960b9b6eef52fb25a2a5d4c639ff 'pong'
✓ s7-claude-code      exit 0 (2.1.330 (Claude Code)) 'hello gateway'
→ run 16313357 recorded in .run/state.json — next: 04-controls.py, then 05-check.py
exit 0
```

UI (freshly loaded):

- **admin** · overview · `/organization/ch-workshop/ai-gateway` → [029-s03-calls-admin-overview.jpg](screens/029-s03-calls-admin-overview.jpg)
- **admin** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [030-s03-calls-admin-apikeys.jpg](screens/030-s03-calls-admin-apikeys.jpg)
  - `2026-11-29 22:18:21 | bob-laptop | sk-lf-...a1b7 | B Bob | No expiration | No budget | 11 seconds ago | All models | team: data +1`
  - `2026-11-29 22:17:37 | alice-short | sk-lf-...b0dc | A Alice | Expired on 2026-11-29 22:18:17 | No budget | 2 minutes ago | All models | team: platform`
  - `2026-11-29 22:16:48 | checkout-service | sk-lf-...9fc5 | Service account | No expiration | No budget | 9 seconds ago | All models | +2`
  - `2026-11-29 22:16:48 | bob-laptop | sk-lf-...a5e2 | B Bob | No expiration | No budget | 54 seconds ago | All models | team: data +1`
  - `2026-11-29 22:16:48 | alice-laptop | sk-lf-...99b6 | A Alice | No expiration | No budget | 8 seconds ago | All models | +2`
- **admin** · /project/llm-observability/traces · `/project/llm-observability/traces` → [031-s03-calls-admin-llm-observability-traces.jpg](screens/031-s03-calls-admin-llm-observability-traces.jpg)
  - `2026-11-29 22:19:06 | anthropic.messages | claude-code | {"messages":[{"role":"user","content":[{"type":"text","text":"<system-reminder>\n# Environment\nYou have been invoked in the following environm`
  - `2026-11-29 22:19:05 | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assistant","stop_reason":"e`
  - `2026-11-29 22:19:05 | checkout-request | checkout-request | {"order": "A-1002"} | {"reply": "pong"} | {"scope.attributes.public_key":"pk-lf-workshop-public","scope.version":"4.17.0","scope.name":"lang`
  - `2026-11-29 22:19:05 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
  - `2026-11-29 22:19:04 | anthropic.messages | checkout-summary | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assistan`
  - `2026-11-29 22:19:04 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
  - `2026-11-29 22:19:03 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
  - `2026-11-29 22:19:03 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
  - `2026-11-29 22:18:21 | anthropic.messages | anthropic.messages | — No value | — No value | {"langfuse.gateway.user_id_source":"api_key_owner","langfuse.gateway.upstream.status_code":200,"langfuse.gatew`
  - `2026-11-29 22:18:21 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hello","type":"text"}],"role":"assistant","stop_reason":"max_tokens`
  - `2026-11-29 22:18:20 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} |`
  - `2026-11-29 22:18:17 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} |`
- **alice** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [032-s03-calls-alice-apikeys.jpg](screens/032-s03-calls-alice-apikeys.jpg)
  - `2026-11-29 22:17:37 | alice-short | sk-lf-...b0dc | A Alice | Expired on 2026-11-29 22:18:17 | No budget | 2 minutes ago | All models | team: platform`
  - `2026-11-29 22:16:48 | alice-laptop | sk-lf-...99b6 | A Alice | No expiration | No budget | 14 seconds ago | All models | +2`
- **alice** · /project/llm-observability/traces · `/project/llm-observability/traces` → [033-s03-calls-alice-llm-observability-traces.jpg](screens/033-s03-calls-alice-llm-observability-traces.jpg)
- **bob** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [034-s03-calls-bob-apikeys.jpg](screens/034-s03-calls-bob-apikeys.jpg)
  - `2026-11-29 22:18:21 | bob-laptop | sk-lf-...a1b7 | B Bob | No expiration | No budget | 21 seconds ago | All models | team: data +1`
  - `2026-11-29 22:16:48 | bob-laptop | sk-lf-...a5e2 | B Bob | No expiration | No budget | 1 minute ago | All models | team: data +1`
- **bob** · /project/llm-observability/traces · `/project/llm-observability/traces` → [035-s03-calls-bob-llm-observability-traces.jpg](screens/035-s03-calls-bob-llm-observability-traces.jpg)

## s05-check — Check (05-check.py)

Logged 2026-11-29 22:19 UTC.

- exit 0

Printed:

```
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

UI (freshly loaded):

- **admin** · overview · `/organization/ch-workshop/ai-gateway` → [036-s05-check-admin-overview.jpg](screens/036-s05-check-admin-overview.jpg)
- **admin** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [037-s05-check-admin-apikeys.jpg](screens/037-s05-check-admin-apikeys.jpg)
  - `2026-11-29 22:18:21 | bob-laptop | sk-lf-...a1b7 | B Bob | No expiration | No budget | 37 seconds ago | All models | team: data +1`
  - `2026-11-29 22:17:37 | alice-short | sk-lf-...b0dc | A Alice | Expired on 2026-11-29 22:18:17 | No budget | 2 minutes ago | All models | team: platform`
  - `2026-11-29 22:16:48 | checkout-service | sk-lf-...9fc5 | Service account | No expiration | No budget | 35 seconds ago | All models | +2`
  - `2026-11-29 22:16:48 | bob-laptop | sk-lf-...a5e2 | B Bob | No expiration | No budget | 1 minute ago | All models | team: data +1`
  - `2026-11-29 22:16:48 | alice-laptop | sk-lf-...99b6 | A Alice | No expiration | No budget | 35 seconds ago | All models | +2`
- **admin** · /project/llm-observability/traces · `/project/llm-observability/traces` → [038-s05-check-admin-llm-observability-traces.jpg](screens/038-s05-check-admin-llm-observability-traces.jpg)
  - `2026-11-29 22:19:06 | anthropic.messages | claude-code | {"messages":[{"role":"user","content":[{"type":"text","text":"<system-reminder>\n# Environment\nYou have been invoked in the following environm`
  - `2026-11-29 22:19:05 | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assistant","stop_reason":"e`
  - `2026-11-29 22:19:05 | checkout-request | checkout-request | {"order": "A-1002"} | {"reply": "pong"} | {"scope.attributes.public_key":"pk-lf-workshop-public","scope.version":"4.17.0","scope.name":"lang`
  - `2026-11-29 22:19:05 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
  - `2026-11-29 22:19:04 | anthropic.messages | checkout-summary | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assistan`
  - `2026-11-29 22:19:04 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
  - `2026-11-29 22:19:03 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
  - `2026-11-29 22:19:03 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
  - `2026-11-29 22:18:21 | anthropic.messages | anthropic.messages | — No value | — No value | {"langfuse.gateway.user_id_source":"api_key_owner","langfuse.gateway.upstream.status_code":200,"langfuse.gatew`
  - `2026-11-29 22:18:21 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hello","type":"text"}],"role":"assistant","stop_reason":"max_tokens`
  - `2026-11-29 22:18:20 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} |`
  - `2026-11-29 22:18:17 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} |`
- **alice** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [039-s05-check-alice-apikeys.jpg](screens/039-s05-check-alice-apikeys.jpg)
  - `2026-11-29 22:17:37 | alice-short | sk-lf-...b0dc | A Alice | Expired on 2026-11-29 22:18:17 | No budget | 2 minutes ago | All models | team: platform`
  - `2026-11-29 22:16:48 | alice-laptop | sk-lf-...99b6 | A Alice | No expiration | No budget | 40 seconds ago | All models | +2`
- **alice** · /project/llm-observability/traces · `/project/llm-observability/traces` → [040-s05-check-alice-llm-observability-traces.jpg](screens/040-s05-check-alice-llm-observability-traces.jpg)
- **bob** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [041-s05-check-bob-apikeys.jpg](screens/041-s05-check-bob-apikeys.jpg)
  - `2026-11-29 22:18:21 | bob-laptop | sk-lf-...a1b7 | B Bob | No expiration | No budget | 47 seconds ago | All models | team: data +1`
  - `2026-11-29 22:16:48 | bob-laptop | sk-lf-...a5e2 | B Bob | No expiration | No budget | 2 minutes ago | All models | team: data +1`
- **bob** · /project/llm-observability/traces · `/project/llm-observability/traces` → [042-s05-check-bob-llm-observability-traces.jpg](screens/042-s05-check-bob-llm-observability-traces.jpg)

## w1-weekly — a weekly key budget

Logged 2026-11-29 22:23 UTC.

Measured:

- alice's key `win-weekly`, WEEKLY budget $6e-05: calls [200, 200, 429]
- 429: “rate_limit_error This API key has spent $0.00 of its $0.00 weekly budget. The budget resets at 2026-11-30T00:00:00Z.”
- counter keys: [('2026-11-23T00:00:00+00:00', 6426, '0.00008')] (window start, TTL s, USD)
- expected from the UTC calendar at 2026-11-29T22:22:53Z: window 2026-11-23 – 2026-11-30, TTL ≈ 6426 s

UI (freshly loaded):

- **admin** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [043-w1-weekly-admin-keys.jpg](screens/043-w1-weekly-admin-keys.jpg)
  - `alice-laptop | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `checkout-service | Service account | Unlimited`
  - `win-weekly | A Alice | $0 / $0 | Weekly | in about 2 hours`
- **alice** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [044-w1-weekly-alice-keys.jpg](screens/044-w1-weekly-alice-keys.jpg)
  - `alice-laptop | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `win-weekly | A Alice | $0 / $0 | Weekly | in about 2 hours`
- **bob** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [045-w1-weekly-bob-keys.jpg](screens/045-w1-weekly-bob-keys.jpg)
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
- **alice** · edit-dialog → [046-w1-weekly-alice-edit-dialog.jpg](screens/046-w1-weekly-alice-edit-dialog.jpg)
  - dialog: “Edit key budget Close Applies to requests with win-weekly. Budget Requests with this key are rejected once the budget is reached, until it resets. $ Daily Weekly Monthly Never Email alerts Emails the key owner and organization owners when usage reaches a selected threshold. 85% 95% 100% Cancel Remove budget Save changes”

## w2-monthly — a monthly key budget set by the admin on bob's key

Logged 2026-11-29 22:23 UTC.

Measured:

- bob (budget set by the owner)'s key `win-monthly`, MONTHLY budget $6e-05: calls [200, 200, 429]
- 429: “rate_limit_error This API key has spent $0.00 of its $0.00 monthly budget. The budget resets at 2026-12-01T00:00:00Z.”
- counter keys: [('2026-11-01T00:00:00+00:00', 92811, '0.000075')] (window start, TTL s, USD)
- expected from the UTC calendar at 2026-11-29T22:23:09Z: window 2026-11-01 – 2026-12-01, TTL ≈ 92810 s

UI (freshly loaded):

- **admin** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [047-w2-monthly-admin-keys.jpg](screens/047-w2-monthly-admin-keys.jpg)
  - `alice-laptop | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `checkout-service | Service account | Unlimited`
  - `win-monthly | B Bob | $0 / $0 | Monthly | in 1 day`
  - `win-weekly | A Alice | $0 / $0 | Weekly | in about 2 hours`
- **bob** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [048-w2-monthly-bob-keys.jpg](screens/048-w2-monthly-bob-keys.jpg)
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `win-monthly | B Bob | $0 / $0 | Monthly | in 1 day`

## w3-switch — alice changes her weekly budget to monthly

Logged 2026-11-29 22:24 UTC.

Measured:

- limit row before: WEEKLY · counting started 2026-11-29T22:22:49.524 · after: MONTHLY · counting started 2026-11-29T22:23:15.036 · same row: False
- calls after the change (65 s later, past the 60 s resolve cache): [200, 200, 429] rate_limit_error This API key has spent $0.00 of its $0.00 monthly budget. The budget resets at 2026-12-01T00:00:00Z.
- counter keys: [('2026-11-01T00:00:00+00:00', 92736, '0.00008')]

UI (freshly loaded):

- **admin** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [049-w3-switch-admin-keys.jpg](screens/049-w3-switch-admin-keys.jpg)
  - `alice-laptop | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `checkout-service | Service account | Unlimited`
  - `win-monthly | B Bob | $0 / $0 | Monthly | in 1 day`
  - `win-weekly | A Alice | $0 / $0 | Monthly | in 1 day`
- **alice** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [050-w3-switch-alice-keys.jpg](screens/050-w3-switch-alice-keys.jpg)
  - `alice-laptop | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `win-weekly | A Alice | $0 / $0 | Monthly | in 1 day`

## w4-before-rollover — a second weekly key, blocked before the week ends

Logged 2026-11-29 22:24 UTC.

Measured:

- alice's key `win-week-roll`, WEEKLY budget $6e-05: calls [200, 200, 429]
- 429: “rate_limit_error This API key has spent $0.00 of its $0.00 weekly budget. The budget resets at 2026-11-30T00:00:00Z.”
- counter keys: [('2026-11-23T00:00:00+00:00', 6326, '0.00008')] (window start, TTL s, USD)
- expected from the UTC calendar at 2026-11-29T22:24:33Z: window 2026-11-23 – 2026-11-30, TTL ≈ 6326 s

UI (freshly loaded):

- **admin** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [051-w4-before-rollover-admin-keys.jpg](screens/051-w4-before-rollover-admin-keys.jpg)
  - `alice-laptop | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `checkout-service | Service account | Unlimited`
  - `win-monthly | B Bob | $0 / $0 | Monthly | in 1 day`
  - `win-weekly | A Alice | $0 / $0 | Monthly | in 1 day`
  - `win-week-roll | A Alice | $0 / $0 | Weekly | in about 2 hours`
- **alice** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [052-w4-before-rollover-alice-keys.jpg](screens/052-w4-before-rollover-alice-keys.jpg)
  - `alice-laptop | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `win-weekly | A Alice | $0 / $0 | Monthly | in 1 day`
  - `win-week-roll | A Alice | $0 / $0 | Weekly | in about 2 hours`

## s06-ee-audit — Audit log with and without the Enterprise licence (06-ee-audit.sh)

Logged 2026-11-29 22:26 UTC.

- exit 0

Printed:

```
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

UI (freshly loaded):

- **admin** · overview · `/organization/ch-workshop/ai-gateway` → [053-s06-ee-audit-admin-overview.jpg](screens/053-s06-ee-audit-admin-overview.jpg)
- **admin** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [054-s06-ee-audit-admin-apikeys.jpg](screens/054-s06-ee-audit-admin-apikeys.jpg)
  - `2026-11-29 22:24:58 | rc-key | sk-lf-...4497 | A Alice | No expiration | $0 / $0 total | Not used (7d) | All models | +1`
  - `2026-11-29 22:24:29 | win-week-roll | sk-lf-...1c96 | A Alice | No expiration | $0 / $0 weekly | 2 minutes ago | All models | lab: windows`
  - `2026-11-29 22:23:04 | win-monthly | sk-lf-...dd0d | B Bob | No expiration | $0 / $0 monthly | 3 minutes ago | All models | lab: windows`
  - `2026-11-29 22:22:49 | win-weekly | sk-lf-...edfa | A Alice | No expiration | $0 / $0 monthly | 2 minutes ago | All models | lab: windows`
  - `2026-11-29 22:18:21 | bob-laptop | sk-lf-...a1b7 | B Bob | No expiration | No budget | 7 minutes ago | All models | team: data +1`
  - `2026-11-29 22:17:37 | alice-short | sk-lf-...b0dc | A Alice | Expired on 2026-11-29 22:18:17 | No budget | 9 minutes ago | All models | team: platform`
  - `2026-11-29 22:16:48 | checkout-service | sk-lf-...9fc5 | Service account | No expiration | No budget | 7 minutes ago | All models | +2`
  - `2026-11-29 22:16:48 | bob-laptop | sk-lf-...a5e2 | B Bob | No expiration | No budget | 8 minutes ago | All models | team: data +1`
  - `2026-11-29 22:16:48 | alice-laptop | sk-lf-...99b6 | A Alice | No expiration | No budget | 7 minutes ago | All models | +2`
- **admin** · /project/llm-observability/traces · `/project/llm-observability/traces` → [055-s06-ee-audit-admin-llm-observability-traces.jpg](screens/055-s06-ee-audit-admin-llm-observability-traces.jpg)
  - `2026-11-29 22:24:33 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[],"role":"assistant"} | {"langfuse.gateway.us`
  - `2026-11-29 22:24:31 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
  - `2026-11-29 22:24:29 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
  - `2026-11-29 22:24:24 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[],"role":"assistant"} | {"langfuse.gateway.us`
  - `2026-11-29 22:24:22 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
  - `2026-11-29 22:24:20 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
  - `2026-11-29 22:23:09 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[],"role":"assistant"} | {"langfuse.gateway.us`
  - `2026-11-29 22:23:07 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"ping","type":"text"}],"role":"assist`
  - `2026-11-29 22:23:05 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
  - `2026-11-29 22:22:53 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[],"role":"assistant"} | {"langfuse.gateway.us`
  - `2026-11-29 22:22:51 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
  - `2026-11-29 22:22:49 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
- **alice** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [056-s06-ee-audit-alice-apikeys.jpg](screens/056-s06-ee-audit-alice-apikeys.jpg)
  - `2026-11-29 22:24:58 | rc-key | sk-lf-...4497 | A Alice | No expiration | $0 / $0 total | Not used (7d) | All models | +1`
  - `2026-11-29 22:24:29 | win-week-roll | sk-lf-...1c96 | A Alice | No expiration | $0 / $0 weekly | 2 minutes ago | All models | lab: windows`
  - `2026-11-29 22:22:49 | win-weekly | sk-lf-...edfa | A Alice | No expiration | $0 / $0 monthly | 2 minutes ago | All models | lab: windows`
  - `2026-11-29 22:17:37 | alice-short | sk-lf-...b0dc | A Alice | Expired on 2026-11-29 22:18:17 | No budget | 9 minutes ago | All models | team: platform`
  - `2026-11-29 22:16:48 | alice-laptop | sk-lf-...99b6 | A Alice | No expiration | No budget | 7 minutes ago | All models | +2`
- **alice** · /project/llm-observability/traces · `/project/llm-observability/traces` → [057-s06-ee-audit-alice-llm-observability-traces.jpg](screens/057-s06-ee-audit-alice-llm-observability-traces.jpg)
- **bob** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [058-s06-ee-audit-bob-apikeys.jpg](screens/058-s06-ee-audit-bob-apikeys.jpg)
  - `2026-11-29 22:23:04 | win-monthly | sk-lf-...dd0d | B Bob | No expiration | $0 / $0 monthly | 3 minutes ago | All models | lab: windows`
  - `2026-11-29 22:18:21 | bob-laptop | sk-lf-...a1b7 | B Bob | No expiration | No budget | 7 minutes ago | All models | team: data +1`
  - `2026-11-29 22:16:48 | bob-laptop | sk-lf-...a5e2 | B Bob | No expiration | No budget | 8 minutes ago | All models | team: data +1`
- **bob** · /project/llm-observability/traces · `/project/llm-observability/traces` → [059-s06-ee-audit-bob-llm-observability-traces.jpg](screens/059-s06-ee-audit-bob-llm-observability-traces.jpg)

## s07-litellm-up — LiteLLM Proxy up (07-litellm-up.sh)

Logged 2026-11-29 22:28 UTC.

- exit 0

Printed:

```
▶ generated LiteLLM master key and salt key in labs/v4/ai-gateway/.run
▶ Starting LiteLLM v1.108.0 and its Postgres…
  image: ghcr.io/berriai/litellm:v1.108.0
✅ LiteLLM http://localhost:18440 (UI /ui, user admin, password = .run/litellm-master-key) — next: 08-litellm-setup.py
exit 0
```

UI (freshly loaded):

- **admin** · overview · `/organization/ch-workshop/ai-gateway` → [060-s07-litellm-up-admin-overview.jpg](screens/060-s07-litellm-up-admin-overview.jpg)
- **admin** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [061-s07-litellm-up-admin-apikeys.jpg](screens/061-s07-litellm-up-admin-apikeys.jpg)
  - `2026-11-29 22:24:58 | rc-key | sk-lf-...4497 | A Alice | No expiration | $0 / $0 total | Not used (7d) | All models | +1`
  - `2026-11-29 22:24:29 | win-week-roll | sk-lf-...1c96 | A Alice | No expiration | $0 / $0 weekly | 4 minutes ago | All models | lab: windows`
  - `2026-11-29 22:23:04 | win-monthly | sk-lf-...dd0d | B Bob | No expiration | $0 / $0 monthly | 5 minutes ago | All models | lab: windows`
  - `2026-11-29 22:22:49 | win-weekly | sk-lf-...edfa | A Alice | No expiration | $0 / $0 monthly | 4 minutes ago | All models | lab: windows`
  - `2026-11-29 22:18:21 | bob-laptop | sk-lf-...a1b7 | B Bob | No expiration | No budget | 10 minutes ago | All models | team: data +1`
  - `2026-11-29 22:17:37 | alice-short | sk-lf-...b0dc | A Alice | Expired on 2026-11-29 22:18:17 | No budget | 11 minutes ago | All models | team: platform`
  - `2026-11-29 22:16:48 | checkout-service | sk-lf-...9fc5 | Service account | No expiration | No budget | 10 minutes ago | All models | +2`
  - `2026-11-29 22:16:48 | bob-laptop | sk-lf-...a5e2 | B Bob | No expiration | No budget | 10 minutes ago | All models | team: data +1`
  - `2026-11-29 22:16:48 | alice-laptop | sk-lf-...99b6 | A Alice | No expiration | No budget | 9 minutes ago | All models | +2`
- **admin** · /project/llm-observability/traces · `/project/llm-observability/traces` → [062-s07-litellm-up-admin-llm-observability-traces.jpg](screens/062-s07-litellm-up-admin-llm-observability-traces.jpg)
  - `2026-11-29 22:24:33 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[],"role":"assistant"} | {"langfuse.gateway.us`
  - `2026-11-29 22:24:31 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
  - `2026-11-29 22:24:29 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
  - `2026-11-29 22:24:24 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[],"role":"assistant"} | {"langfuse.gateway.us`
  - `2026-11-29 22:24:22 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
  - `2026-11-29 22:24:20 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
  - `2026-11-29 22:23:09 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[],"role":"assistant"} | {"langfuse.gateway.us`
  - `2026-11-29 22:23:07 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"ping","type":"text"}],"role":"assist`
  - `2026-11-29 22:23:05 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
  - `2026-11-29 22:22:53 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[],"role":"assistant"} | {"langfuse.gateway.us`
  - `2026-11-29 22:22:51 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
  - `2026-11-29 22:22:49 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
- **alice** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [063-s07-litellm-up-alice-apikeys.jpg](screens/063-s07-litellm-up-alice-apikeys.jpg)
  - `2026-11-29 22:24:58 | rc-key | sk-lf-...4497 | A Alice | No expiration | $0 / $0 total | Not used (7d) | All models | +1`
  - `2026-11-29 22:24:29 | win-week-roll | sk-lf-...1c96 | A Alice | No expiration | $0 / $0 weekly | 4 minutes ago | All models | lab: windows`
  - `2026-11-29 22:22:49 | win-weekly | sk-lf-...edfa | A Alice | No expiration | $0 / $0 monthly | 4 minutes ago | All models | lab: windows`
  - `2026-11-29 22:17:37 | alice-short | sk-lf-...b0dc | A Alice | Expired on 2026-11-29 22:18:17 | No budget | 11 minutes ago | All models | team: platform`
  - `2026-11-29 22:16:48 | alice-laptop | sk-lf-...99b6 | A Alice | No expiration | No budget | 10 minutes ago | All models | +2`
- **alice** · /project/llm-observability/traces · `/project/llm-observability/traces` → [064-s07-litellm-up-alice-llm-observability-traces.jpg](screens/064-s07-litellm-up-alice-llm-observability-traces.jpg)
- **bob** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [065-s07-litellm-up-bob-apikeys.jpg](screens/065-s07-litellm-up-bob-apikeys.jpg)
  - `2026-11-29 22:23:04 | win-monthly | sk-lf-...dd0d | B Bob | No expiration | $0 / $0 monthly | 6 minutes ago | All models | lab: windows`
  - `2026-11-29 22:18:21 | bob-laptop | sk-lf-...a1b7 | B Bob | No expiration | No budget | 10 minutes ago | All models | team: data +1`
  - `2026-11-29 22:16:48 | bob-laptop | sk-lf-...a5e2 | B Bob | No expiration | No budget | 10 minutes ago | All models | team: data +1`
- **bob** · /project/llm-observability/traces · `/project/llm-observability/traces` → [066-s07-litellm-up-bob-llm-observability-traces.jpg](screens/066-s07-litellm-up-bob-llm-observability-traces.jpg)

## s08-litellm-setup — LiteLLM keys and people (08-litellm-setup.py)

Logged 2026-11-29 22:29 UTC.

- exit 0

Printed:

```
✓ internal user alice (alice@example.com)
✓ internal user bob (bob@example.com)
✓ team payments
✓ key alice-laptop via /key/generate: user_id alice · team_id None · sk-IDGn…
✓ key bob-laptop via /key/generate: user_id bob · team_id None · sk-izSp…
✓ key checkout-service via /key/service-account/generate: user_id None · team_id payments · sk-DpFR…
✓ /v1/models: ['claude-haiku-4-5', 'claude-haiku-4-5-20251001', 'haiku-broken', 'haiku-via-gateway', 'haiku-broken-chain']
exit 0
```

UI (freshly loaded):

- **admin** · overview · `/organization/ch-workshop/ai-gateway` → [067-s08-litellm-setup-admin-overview.jpg](screens/067-s08-litellm-setup-admin-overview.jpg)
- **admin** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [068-s08-litellm-setup-admin-apikeys.jpg](screens/068-s08-litellm-setup-admin-apikeys.jpg)
  - `2026-11-29 22:24:58 | rc-key | sk-lf-...4497 | A Alice | No expiration | $0 / $0 total | Not used (7d) | All models | +1`
  - `2026-11-29 22:24:29 | win-week-roll | sk-lf-...1c96 | A Alice | No expiration | $0 / $0 weekly | 4 minutes ago | All models | lab: windows`
  - `2026-11-29 22:23:04 | win-monthly | sk-lf-...dd0d | B Bob | No expiration | $0 / $0 monthly | 6 minutes ago | All models | lab: windows`
  - `2026-11-29 22:22:49 | win-weekly | sk-lf-...edfa | A Alice | No expiration | $0 / $0 monthly | 5 minutes ago | All models | lab: windows`
  - `2026-11-29 22:18:21 | bob-laptop | sk-lf-...a1b7 | B Bob | No expiration | No budget | 10 minutes ago | All models | team: data +1`
  - `2026-11-29 22:17:37 | alice-short | sk-lf-...b0dc | A Alice | Expired on 2026-11-29 22:18:17 | No budget | 11 minutes ago | All models | team: platform`
  - `2026-11-29 22:16:48 | checkout-service | sk-lf-...9fc5 | Service account | No expiration | No budget | 10 minutes ago | All models | +2`
  - `2026-11-29 22:16:48 | bob-laptop | sk-lf-...a5e2 | B Bob | No expiration | No budget | 11 minutes ago | All models | team: data +1`
  - `2026-11-29 22:16:48 | alice-laptop | sk-lf-...99b6 | A Alice | No expiration | No budget | 10 minutes ago | All models | +2`
- **admin** · /project/llm-observability/traces · `/project/llm-observability/traces` → [069-s08-litellm-setup-admin-llm-observability-traces.jpg](screens/069-s08-litellm-setup-admin-llm-observability-traces.jpg)
  - `2026-11-29 22:24:33 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[],"role":"assistant"} | {"langfuse.gateway.us`
  - `2026-11-29 22:24:31 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
  - `2026-11-29 22:24:29 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
  - `2026-11-29 22:24:24 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[],"role":"assistant"} | {"langfuse.gateway.us`
  - `2026-11-29 22:24:22 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
  - `2026-11-29 22:24:20 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
  - `2026-11-29 22:23:09 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[],"role":"assistant"} | {"langfuse.gateway.us`
  - `2026-11-29 22:23:07 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"ping","type":"text"}],"role":"assist`
  - `2026-11-29 22:23:05 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
  - `2026-11-29 22:22:53 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[],"role":"assistant"} | {"langfuse.gateway.us`
  - `2026-11-29 22:22:51 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
  - `2026-11-29 22:22:49 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
- **alice** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [070-s08-litellm-setup-alice-apikeys.jpg](screens/070-s08-litellm-setup-alice-apikeys.jpg)
  - `2026-11-29 22:24:58 | rc-key | sk-lf-...4497 | A Alice | No expiration | $0 / $0 total | Not used (7d) | All models | +1`
  - `2026-11-29 22:24:29 | win-week-roll | sk-lf-...1c96 | A Alice | No expiration | $0 / $0 weekly | 4 minutes ago | All models | lab: windows`
  - `2026-11-29 22:22:49 | win-weekly | sk-lf-...edfa | A Alice | No expiration | $0 / $0 monthly | 5 minutes ago | All models | lab: windows`
  - `2026-11-29 22:17:37 | alice-short | sk-lf-...b0dc | A Alice | Expired on 2026-11-29 22:18:17 | No budget | 11 minutes ago | All models | team: platform`
  - `2026-11-29 22:16:48 | alice-laptop | sk-lf-...99b6 | A Alice | No expiration | No budget | 10 minutes ago | All models | +2`
- **alice** · /project/llm-observability/traces · `/project/llm-observability/traces` → [071-s08-litellm-setup-alice-llm-observability-traces.jpg](screens/071-s08-litellm-setup-alice-llm-observability-traces.jpg)
- **bob** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [072-s08-litellm-setup-bob-apikeys.jpg](screens/072-s08-litellm-setup-bob-apikeys.jpg)
  - `2026-11-29 22:23:04 | win-monthly | sk-lf-...dd0d | B Bob | No expiration | $0 / $0 monthly | 6 minutes ago | All models | lab: windows`
  - `2026-11-29 22:18:21 | bob-laptop | sk-lf-...a1b7 | B Bob | No expiration | No budget | 10 minutes ago | All models | team: data +1`
  - `2026-11-29 22:16:48 | bob-laptop | sk-lf-...a5e2 | B Bob | No expiration | No budget | 11 minutes ago | All models | team: data +1`
- **bob** · /project/llm-observability/traces · `/project/llm-observability/traces` → [073-s08-litellm-setup-bob-llm-observability-traces.jpg](screens/073-s08-litellm-setup-bob-llm-observability-traces.jpg)

## s09-litellm-calls — Calls and controls through LiteLLM, rate limit and fallback on both (09-litellm-calls.py)

Logged 2026-11-29 22:30 UTC.

- exit 1

Printed:

```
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
exit 1
```

UI (freshly loaded):

- **admin** · overview · `/organization/ch-workshop/ai-gateway` → [074-s09-litellm-calls-admin-overview.jpg](screens/074-s09-litellm-calls-admin-overview.jpg)
- **admin** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [075-s09-litellm-calls-admin-apikeys.jpg](screens/075-s09-litellm-calls-admin-apikeys.jpg)
  - `2026-11-29 22:24:58 | rc-key | sk-lf-...4497 | A Alice | No expiration | $0 / $0 total | Not used (7d) | All models | +1`
  - `2026-11-29 22:24:29 | win-week-roll | sk-lf-...1c96 | A Alice | No expiration | $0 / $0 weekly | 6 minutes ago | All models | lab: windows`
  - `2026-11-29 22:23:04 | win-monthly | sk-lf-...dd0d | B Bob | No expiration | $0 / $0 monthly | 7 minutes ago | All models | lab: windows`
  - `2026-11-29 22:22:49 | win-weekly | sk-lf-...edfa | A Alice | No expiration | $0 / $0 monthly | 6 minutes ago | All models | lab: windows`
  - `2026-11-29 22:18:21 | bob-laptop | sk-lf-...a1b7 | B Bob | No expiration | No budget | 11 minutes ago | All models | team: data +1`
  - `2026-11-29 22:17:37 | alice-short | sk-lf-...b0dc | A Alice | Expired on 2026-11-29 22:18:17 | No budget | 13 minutes ago | All models | team: platform`
  - `2026-11-29 22:16:48 | checkout-service | sk-lf-...9fc5 | Service account | No expiration | No budget | 11 minutes ago | All models | +2`
  - `2026-11-29 22:16:48 | bob-laptop | sk-lf-...a5e2 | B Bob | No expiration | No budget | 12 minutes ago | All models | team: data +1`
  - `2026-11-29 22:16:48 | alice-laptop | sk-lf-...99b6 | A Alice | No expiration | No budget | 8 seconds ago | All models | +2`
- **admin** · /project/llm-observability/traces · `/project/llm-observability/traces` → [076-s09-litellm-calls-admin-llm-observability-traces.jpg](screens/076-s09-litellm-calls-admin-llm-observability-traces.jpg)
  - `2026-11-29 22:30:24 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[],"role":"assistant"} | {"langfuse.gateway.user_id_source":"api_key_owner","`
  - `2026-11-29 22:30:24 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Hi"}] | [{"content": "#", "role": "assistant", "tool_calls": null, "function_call": null, "provider_`
  - `2026-11-29 22:30:24 | chat haiku-broken | chat haiku-broken | [{"role": "user", "content": "Hi"}] | — No value | {"provider":"anthropic","scope.version":"1.108.0","scope.name":"litellm","resourceAttri`
  - `2026-11-29 22:30:23 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} |`
  - `2026-11-29 22:30:23 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hi","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} `
  - `2026-11-29 22:30:23 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hi","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} `
  - `2026-11-29 22:30:22 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} |`
  - `2026-11-29 22:30:22 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} |`
  - `2026-11-29 22:30:22 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hello","type":"text"}],"role":"assistant","stop_reason":"max_tokens`
  - `2026-11-29 22:30:21 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hello","type":"text"}],"role":"assistant","stop_reason":"max_tokens`
  - `2026-11-29 22:30:21 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hi","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} `
  - `2026-11-29 22:30:21 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hi","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} `
- **alice** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [077-s09-litellm-calls-alice-apikeys.jpg](screens/077-s09-litellm-calls-alice-apikeys.jpg)
  - `2026-11-29 22:24:58 | rc-key | sk-lf-...4497 | A Alice | No expiration | $0 / $0 total | Not used (7d) | All models | +1`
  - `2026-11-29 22:24:29 | win-week-roll | sk-lf-...1c96 | A Alice | No expiration | $0 / $0 weekly | 6 minutes ago | All models | lab: windows`
  - `2026-11-29 22:22:49 | win-weekly | sk-lf-...edfa | A Alice | No expiration | $0 / $0 monthly | 6 minutes ago | All models | lab: windows`
  - `2026-11-29 22:17:37 | alice-short | sk-lf-...b0dc | A Alice | Expired on 2026-11-29 22:18:17 | No budget | 13 minutes ago | All models | team: platform`
  - `2026-11-29 22:16:48 | alice-laptop | sk-lf-...99b6 | A Alice | No expiration | No budget | 13 seconds ago | All models | +2`
- **alice** · /project/llm-observability/traces · `/project/llm-observability/traces` → [078-s09-litellm-calls-alice-llm-observability-traces.jpg](screens/078-s09-litellm-calls-alice-llm-observability-traces.jpg)
- **bob** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [079-s09-litellm-calls-bob-apikeys.jpg](screens/079-s09-litellm-calls-bob-apikeys.jpg)
  - `2026-11-29 22:23:04 | win-monthly | sk-lf-...dd0d | B Bob | No expiration | $0 / $0 monthly | 8 minutes ago | All models | lab: windows`
  - `2026-11-29 22:18:21 | bob-laptop | sk-lf-...a1b7 | B Bob | No expiration | No budget | 12 minutes ago | All models | team: data +1`
  - `2026-11-29 22:16:48 | bob-laptop | sk-lf-...a5e2 | B Bob | No expiration | No budget | 12 minutes ago | All models | team: data +1`
- **bob** · /project/llm-observability/traces · `/project/llm-observability/traces` → [080-s09-litellm-calls-bob-llm-observability-traces.jpg](screens/080-s09-litellm-calls-bob-llm-observability-traces.jpg)

## c1-cluster-budget — a key budget with the counters in a Redis Cluster

Logged 2026-11-29 22:33 UTC.

Measured:

- alice's key `rc-key`, total budget $0.00006: [200, 200, 429] — rate_limit_error This API key has spent $0.00 of its $0.00 total budget. An admin can raise or remove the budget.
- counter `gateway-spend:{ch-workshop}:cmx2f0jm1000gpb0727u0gn1j:1795991579208:0` on gw-redis-c1, slot 5438; the slot of the hash tag {ch-workshop} is 5438
- gateway-spend keys per node: {'gw-redis-c1': 2, 'gw-redis-c2': 0, 'gw-redis-c3': 0}
- slots per node: {'gw-redis-c1': ['0-5460'], 'gw-redis-c2': ['5461-10922'], 'gw-redis-c3': ['10923-16383']}

UI (freshly loaded):

- **admin** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [091-c1-cluster-budget-admin-keys.jpg](screens/091-c1-cluster-budget-admin-keys.jpg)
  - `alice-laptop | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `checkout-service | Service account | Unlimited`
  - `rc-key | A Alice | $0 / $0 | Never`
  - `rc-key | A Alice | $0 / $0 | Never`
  - `rc-key | A Alice | $0 / $0 | Never`
  - `win-monthly | B Bob | $0 / $0 | Monthly | in 1 day`
  - `win-weekly | A Alice | $0 / $0 | Monthly | in 1 day`
- **alice** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [092-c1-cluster-budget-alice-keys.jpg](screens/092-c1-cluster-budget-alice-keys.jpg)
  - `alice-laptop | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `rc-key | A Alice | $0 / $0 | Never`
  - `rc-key | A Alice | $0 / $0 | Never`
  - `rc-key | A Alice | $0 / $0 | Never`
  - `win-weekly | A Alice | $0 / $0 | Monthly | in 1 day`
  - `win-week-roll | A Alice | $0 / $0 | Weekly | in about 1 hour`

## c2-holder-down — the node holding the organization's slot (gw-redis-c1) is stopped

Logged 2026-11-29 22:33 UTC.

Measured:

- rc-key (budget): [503] after 0.6 s — overloaded_error Gateway temporarily unavailable
- alice-laptop (no budget): 200

UI (freshly loaded):

- **admin** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [093-c2-holder-down-admin-keys.jpg](screens/093-c2-holder-down-admin-keys.jpg)
  - `alice-laptop | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `checkout-service | Service account | Unlimited`
  - `rc-key | A Alice | $0 / $0 | Never`
  - `rc-key | A Alice | $0 / $0 | Never`
  - `rc-key | A Alice | $0 / $0 | Never`
  - `win-monthly | B Bob | $0 / $0 | Monthly | in 1 day`
  - `win-weekly | A Alice | $0 / $0 | Monthly | in 1 day`
- **alice** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [094-c2-holder-down-alice-keys.jpg](screens/094-c2-holder-down-alice-keys.jpg)
  - `alice-laptop | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `rc-key | A Alice | $0 / $0 | Never`
  - `rc-key | A Alice | $0 / $0 | Never`
  - `rc-key | A Alice | $0 / $0 | Never`
  - `win-weekly | A Alice | $0 / $0 | Monthly | in 1 day`
  - `win-week-roll | A Alice | $0 / $0 | Weekly | in about 1 hour`

## c3-other-down — gw-redis-c1 back; another node (gw-redis-c2) stopped

Logged 2026-11-29 22:33 UTC.

Measured:

- rc-key once gw-redis-c1 is back: [429] after 0.0 s
- rc-key while gw-redis-c2 is down: [429, 429, 429] — rate_limit_error This API key has spent $0.00 of its $0.00 total budget. An admin can raise or remove the budget.

UI (freshly loaded):

- **admin** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [095-c3-other-down-admin-keys.jpg](screens/095-c3-other-down-admin-keys.jpg)
  - `alice-laptop | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `checkout-service | Service account | Unlimited`
  - `rc-key | A Alice | $0 / $0 | Never`
  - `rc-key | A Alice | $0 / $0 | Never`
  - `rc-key | A Alice | $0 / $0 | Never`
  - `win-monthly | B Bob | $0 / $0 | Monthly | in 1 day`
  - `win-weekly | A Alice | $0 / $0 | Monthly | in 1 day`
- **alice** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [096-c3-other-down-alice-keys.jpg](screens/096-c3-other-down-alice-keys.jpg)
  - `alice-laptop | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `rc-key | A Alice | $0 / $0 | Never`
  - `rc-key | A Alice | $0 / $0 | Never`
  - `rc-key | A Alice | $0 / $0 | Never`
  - `win-weekly | A Alice | $0 / $0 | Monthly | in 1 day`
  - `win-week-roll | A Alice | $0 / $0 | Weekly | in about 1 hour`

## c4-all-back — every node up again

Logged 2026-11-29 22:33 UTC.

Measured:

- rc-key: 429 — rate_limit_error This API key has spent $0.00 of its $0.00 total budget. An admin can raise or remove the budget.
- counter value after the restarts: 0.00008 USD (AOF on)
- ['cluster_state:ok']

UI (freshly loaded):

- **admin** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [097-c4-all-back-admin-keys.jpg](screens/097-c4-all-back-admin-keys.jpg)
  - `alice-laptop | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `checkout-service | Service account | Unlimited`
  - `rc-key | A Alice | $0 / $0 | Never`
  - `rc-key | A Alice | $0 / $0 | Never`
  - `rc-key | A Alice | $0 / $0 | Never`
  - `win-monthly | B Bob | $0 / $0 | Monthly | in 1 day`
  - `win-weekly | A Alice | $0 / $0 | Monthly | in 1 day`
- **alice** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [098-c4-all-back-alice-keys.jpg](screens/098-c4-all-back-alice-keys.jpg)
  - `alice-laptop | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `rc-key | A Alice | $0 / $0 | Never`
  - `rc-key | A Alice | $0 / $0 | Never`
  - `rc-key | A Alice | $0 / $0 | Never`
  - `win-weekly | A Alice | $0 / $0 | Monthly | in 1 day`
  - `win-week-roll | A Alice | $0 / $0 | Weekly | in about 1 hour`

## s09-litellm-calls — Calls and controls through LiteLLM, rate limit and fallback on both (09-litellm-calls.py)

Logged 2026-11-29 22:35 UTC.

- exit 0

Printed:

```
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
```

UI (freshly loaded):

- **admin** · overview · `/organization/ch-workshop/ai-gateway` → [099-s09-litellm-calls-admin-overview.jpg](screens/099-s09-litellm-calls-admin-overview.jpg)
- **admin** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [100-s09-litellm-calls-admin-apikeys.jpg](screens/100-s09-litellm-calls-admin-apikeys.jpg)
  - `2026-11-29 22:32:59 | rc-key | sk-lf-...3814 | A Alice | No expiration | $0 / $0 total | 2 minutes ago | All models | +1`
  - `2026-11-29 22:31:54 | rc-key | sk-lf-...6da7 | A Alice | No expiration | $0 / $0 total | 3 minutes ago | All models | +1`
  - `2026-11-29 22:24:58 | rc-key | sk-lf-...4497 | A Alice | No expiration | $0 / $0 total | Not used (7d) | All models | +1`
  - `2026-11-29 22:24:29 | win-week-roll | sk-lf-...1c96 | A Alice | No expiration | $0 / $0 weekly | 11 minutes ago | All models | lab: windows`
  - `2026-11-29 22:23:04 | win-monthly | sk-lf-...dd0d | B Bob | No expiration | $0 / $0 monthly | 12 minutes ago | All models | lab: windows`
  - `2026-11-29 22:22:49 | win-weekly | sk-lf-...edfa | A Alice | No expiration | $0 / $0 monthly | 11 minutes ago | All models | lab: windows`
  - `2026-11-29 22:18:21 | bob-laptop | sk-lf-...a1b7 | B Bob | No expiration | No budget | 16 minutes ago | All models | team: data +1`
  - `2026-11-29 22:17:37 | alice-short | sk-lf-...b0dc | A Alice | Expired on 2026-11-29 22:18:17 | No budget | 18 minutes ago | All models | team: platform`
  - `2026-11-29 22:16:48 | checkout-service | sk-lf-...9fc5 | Service account | No expiration | No budget | 16 minutes ago | All models | +2`
  - `2026-11-29 22:16:48 | bob-laptop | sk-lf-...a5e2 | B Bob | No expiration | No budget | 17 minutes ago | All models | team: data +1`
- **admin** · /project/llm-observability/traces · `/project/llm-observability/traces` → [101-s09-litellm-calls-admin-llm-observability-traces.jpg](screens/101-s09-litellm-calls-admin-llm-observability-traces.jpg)
  - `2026-11-29 22:35:19 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Hi"}] | [{"content": "#", "role": "assistant", "tool_calls": null, "function_call": null, "provider_`
  - `2026-11-29 22:35:19 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Hi"}] | [{"content": "Hi", "role": "assistant", "tool_calls": null, "function_call": null, "provider`
  - `2026-11-29 22:35:19 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Hi"}] | [{"content": "Hello", "role": "assistant", "tool_calls": null, "function_call": null, "provi`
  - `2026-11-29 22:35:18 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Hi"}] | [{"content": "#", "role": "assistant", "tool_calls": null, "function_call": null, "provider_`
  - `2026-11-29 22:35:18 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Hi"}] | [{"content": "#", "role": "assistant", "tool_calls": null, "function_call": null, "provider_`
  - `2026-11-29 22:35:18 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Hi"}] | [{"content": "#", "role": "assistant", "tool_calls": null, "function_call": null, "provider_`
  - `2026-11-29 22:35:17 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} |`
  - `2026-11-29 22:35:17 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hello","type":"text"}],"role":"assistant","stop_reason":"max_tokens`
  - `2026-11-29 22:35:17 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} |`
  - `2026-11-29 22:35:16 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} |`
  - `2026-11-29 22:35:16 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hi","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} `
  - `2026-11-29 22:35:16 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} |`
- **alice** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [102-s09-litellm-calls-alice-apikeys.jpg](screens/102-s09-litellm-calls-alice-apikeys.jpg)
  - `2026-11-29 22:32:59 | rc-key | sk-lf-...3814 | A Alice | No expiration | $0 / $0 total | 2 minutes ago | All models | +1`
  - `2026-11-29 22:31:54 | rc-key | sk-lf-...6da7 | A Alice | No expiration | $0 / $0 total | 4 minutes ago | All models | +1`
  - `2026-11-29 22:24:58 | rc-key | sk-lf-...4497 | A Alice | No expiration | $0 / $0 total | Not used (7d) | All models | +1`
  - `2026-11-29 22:24:29 | win-week-roll | sk-lf-...1c96 | A Alice | No expiration | $0 / $0 weekly | 11 minutes ago | All models | lab: windows`
  - `2026-11-29 22:22:49 | win-weekly | sk-lf-...edfa | A Alice | No expiration | $0 / $0 monthly | 11 minutes ago | All models | lab: windows`
  - `2026-11-29 22:17:37 | alice-short | sk-lf-...b0dc | A Alice | Expired on 2026-11-29 22:18:17 | No budget | 18 minutes ago | All models | team: platform`
  - `2026-11-29 22:16:48 | alice-laptop | sk-lf-...99b6 | A Alice | No expiration | No budget | 14 seconds ago | All models | +2`
- **alice** · /project/llm-observability/traces · `/project/llm-observability/traces` → [103-s09-litellm-calls-alice-llm-observability-traces.jpg](screens/103-s09-litellm-calls-alice-llm-observability-traces.jpg)
- **bob** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [104-s09-litellm-calls-bob-apikeys.jpg](screens/104-s09-litellm-calls-bob-apikeys.jpg)
  - `2026-11-29 22:23:04 | win-monthly | sk-lf-...dd0d | B Bob | No expiration | $0 / $0 monthly | 12 minutes ago | All models | lab: windows`
  - `2026-11-29 22:18:21 | bob-laptop | sk-lf-...a1b7 | B Bob | No expiration | No budget | 17 minutes ago | All models | team: data +1`
  - `2026-11-29 22:16:48 | bob-laptop | sk-lf-...a5e2 | B Bob | No expiration | No budget | 17 minutes ago | All models | team: data +1`
- **bob** · /project/llm-observability/traces · `/project/llm-observability/traces` → [105-s09-litellm-calls-bob-llm-observability-traces.jpg](screens/105-s09-litellm-calls-bob-llm-observability-traces.jpg)

## s10-compare-check — Compare check (10-compare-check.py)

Logged 2026-11-29 22:36 UTC.

- exit 0

Printed:

```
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
```

UI (freshly loaded):

- **admin** · overview · `/organization/ch-workshop/ai-gateway` → [106-s10-compare-check-admin-overview.jpg](screens/106-s10-compare-check-admin-overview.jpg)
- **admin** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [107-s10-compare-check-admin-apikeys.jpg](screens/107-s10-compare-check-admin-apikeys.jpg)
  - `2026-11-29 22:32:59 | rc-key | sk-lf-...3814 | A Alice | No expiration | $0 / $0 total | 2 minutes ago | All models | +1`
  - `2026-11-29 22:31:54 | rc-key | sk-lf-...6da7 | A Alice | No expiration | $0 / $0 total | 4 minutes ago | All models | +1`
  - `2026-11-29 22:24:58 | rc-key | sk-lf-...4497 | A Alice | No expiration | $0 / $0 total | Not used (7d) | All models | +1`
  - `2026-11-29 22:24:29 | win-week-roll | sk-lf-...1c96 | A Alice | No expiration | $0 / $0 weekly | 11 minutes ago | All models | lab: windows`
  - `2026-11-29 22:23:04 | win-monthly | sk-lf-...dd0d | B Bob | No expiration | $0 / $0 monthly | 13 minutes ago | All models | lab: windows`
  - `2026-11-29 22:22:49 | win-weekly | sk-lf-...edfa | A Alice | No expiration | $0 / $0 monthly | 11 minutes ago | All models | lab: windows`
  - `2026-11-29 22:18:21 | bob-laptop | sk-lf-...a1b7 | B Bob | No expiration | No budget | 17 minutes ago | All models | team: data +1`
  - `2026-11-29 22:17:37 | alice-short | sk-lf-...b0dc | A Alice | Expired on 2026-11-29 22:18:17 | No budget | 18 minutes ago | All models | team: platform`
  - `2026-11-29 22:16:48 | checkout-service | sk-lf-...9fc5 | Service account | No expiration | No budget | 17 minutes ago | All models | +2`
  - `2026-11-29 22:16:48 | bob-laptop | sk-lf-...a5e2 | B Bob | No expiration | No budget | 17 minutes ago | All models | team: data +1`
- **admin** · /project/llm-observability/traces · `/project/llm-observability/traces` → [108-s10-compare-check-admin-llm-observability-traces.jpg](screens/108-s10-compare-check-admin-llm-observability-traces.jpg)
  - `2026-11-29 22:35:19 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Hi"}] | [{"content": "#", "role": "assistant", "tool_calls": null, "function_call": null, "provider_`
  - `2026-11-29 22:35:19 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Hi"}] | [{"content": "Hi", "role": "assistant", "tool_calls": null, "function_call": null, "provider`
  - `2026-11-29 22:35:19 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Hi"}] | [{"content": "Hello", "role": "assistant", "tool_calls": null, "function_call": null, "provi`
  - `2026-11-29 22:35:18 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Hi"}] | [{"content": "#", "role": "assistant", "tool_calls": null, "function_call": null, "provider_`
  - `2026-11-29 22:35:18 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Hi"}] | [{"content": "#", "role": "assistant", "tool_calls": null, "function_call": null, "provider_`
  - `2026-11-29 22:35:18 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Hi"}] | [{"content": "#", "role": "assistant", "tool_calls": null, "function_call": null, "provider_`
  - `2026-11-29 22:35:17 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} |`
  - `2026-11-29 22:35:17 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hello","type":"text"}],"role":"assistant","stop_reason":"max_tokens`
  - `2026-11-29 22:35:17 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} |`
  - `2026-11-29 22:35:16 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} |`
  - `2026-11-29 22:35:16 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hi","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} `
  - `2026-11-29 22:35:16 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} |`
- **alice** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [109-s10-compare-check-alice-apikeys.jpg](screens/109-s10-compare-check-alice-apikeys.jpg)
  - `2026-11-29 22:32:59 | rc-key | sk-lf-...3814 | A Alice | No expiration | $0 / $0 total | 2 minutes ago | All models | +1`
  - `2026-11-29 22:31:54 | rc-key | sk-lf-...6da7 | A Alice | No expiration | $0 / $0 total | 4 minutes ago | All models | +1`
  - `2026-11-29 22:24:58 | rc-key | sk-lf-...4497 | A Alice | No expiration | $0 / $0 total | Not used (7d) | All models | +1`
  - `2026-11-29 22:24:29 | win-week-roll | sk-lf-...1c96 | A Alice | No expiration | $0 / $0 weekly | 11 minutes ago | All models | lab: windows`
  - `2026-11-29 22:22:49 | win-weekly | sk-lf-...edfa | A Alice | No expiration | $0 / $0 monthly | 11 minutes ago | All models | lab: windows`
  - `2026-11-29 22:17:37 | alice-short | sk-lf-...b0dc | A Alice | Expired on 2026-11-29 22:18:17 | No budget | 18 minutes ago | All models | team: platform`
  - `2026-11-29 22:16:48 | alice-laptop | sk-lf-...99b6 | A Alice | No expiration | No budget | 36 seconds ago | All models | +2`
- **alice** · /project/llm-observability/traces · `/project/llm-observability/traces` → [110-s10-compare-check-alice-llm-observability-traces.jpg](screens/110-s10-compare-check-alice-llm-observability-traces.jpg)
- **bob** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [111-s10-compare-check-bob-apikeys.jpg](screens/111-s10-compare-check-bob-apikeys.jpg)
  - `2026-11-29 22:23:04 | win-monthly | sk-lf-...dd0d | B Bob | No expiration | $0 / $0 monthly | 13 minutes ago | All models | lab: windows`
  - `2026-11-29 22:18:21 | bob-laptop | sk-lf-...a1b7 | B Bob | No expiration | No budget | 17 minutes ago | All models | team: data +1`
  - `2026-11-29 22:16:48 | bob-laptop | sk-lf-...a5e2 | B Bob | No expiration | No budget | 18 minutes ago | All models | team: data +1`
- **bob** · /project/llm-observability/traces · `/project/llm-observability/traces` → [112-s10-compare-check-bob-llm-observability-traces.jpg](screens/112-s10-compare-check-bob-llm-observability-traces.jpg)

## s09f-litellm-fault — LiteLLM calls with the injected fault (FAULT=1 SKIP_CLAUDE_CODE=1 09-litellm-calls.py)

Logged 2026-11-29 22:36 UTC.

- exit 0

Printed:

```
✓ l1-sdk-basic         HTTP 200 claude-haiku-4-5 {'input': 15, 'output': 5} call 339fb58f-a441-4def-8f63-78d30ffecde6 cost 3.9999999999999996e-05 'pong'
✓ l2-sdk-stream        HTTP 200 claude-haiku-4-5 {'input': 15, 'output': 5} call 1b0b9866-533a-49fb-a204-40fd4ae4ef82 cost None 'pong'
✓ l3-user-override     HTTP 200 claude-haiku-4-5 {'input': 15, 'output': 5} call d34269f6-549e-4ca0-906e-e6a433dce423 cost 3.9999999999999996e-05 'pong'
✓ l4-service-end-user  HTTP 200 claude-haiku-4-5 {'input': 15, 'output': 5} call 1089b7ad-595a-4290-828b-7e015047954b cost 3.9999999999999996e-05 'pong'
✓ l5-service-default   HTTP 200 claude-haiku-4-5 {'input': 15, 'output': 5} call 5dc7c26e-b8b7-47fd-9be4-ac05483d3236 cost 3.9999999999999996e-05 'pong'
✓ l6-sdk-traceparent   HTTP 200 claude-haiku-4-5 {'input': 15, 'output': 5} call 90c42876-e5cc-4216-b027-158292c45eaa cost 3.9999999999999996e-05 'pong'
→ run dad1dbf0 (FAULT) recorded in .run/state.json — next: 10-compare-check.py
exit 0
```

UI (freshly loaded):

- **admin** · overview · `/organization/ch-workshop/ai-gateway` → [113-s09f-litellm-fault-admin-overview.jpg](screens/113-s09f-litellm-fault-admin-overview.jpg)
- **admin** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [114-s09f-litellm-fault-admin-apikeys.jpg](screens/114-s09f-litellm-fault-admin-apikeys.jpg)
  - `2026-11-29 22:32:59 | rc-key | sk-lf-...3814 | A Alice | No expiration | $0 / $0 total | 2 minutes ago | All models | +1`
  - `2026-11-29 22:31:54 | rc-key | sk-lf-...6da7 | A Alice | No expiration | $0 / $0 total | 4 minutes ago | All models | +1`
  - `2026-11-29 22:24:58 | rc-key | sk-lf-...4497 | A Alice | No expiration | $0 / $0 total | Not used (7d) | All models | +1`
  - `2026-11-29 22:24:29 | win-week-roll | sk-lf-...1c96 | A Alice | No expiration | $0 / $0 weekly | 12 minutes ago | All models | lab: windows`
  - `2026-11-29 22:23:04 | win-monthly | sk-lf-...dd0d | B Bob | No expiration | $0 / $0 monthly | 13 minutes ago | All models | lab: windows`
  - `2026-11-29 22:22:49 | win-weekly | sk-lf-...edfa | A Alice | No expiration | $0 / $0 monthly | 12 minutes ago | All models | lab: windows`
  - `2026-11-29 22:18:21 | bob-laptop | sk-lf-...a1b7 | B Bob | No expiration | No budget | 17 minutes ago | All models | team: data +1`
  - `2026-11-29 22:17:37 | alice-short | sk-lf-...b0dc | A Alice | Expired on 2026-11-29 22:18:17 | No budget | 19 minutes ago | All models | team: platform`
  - `2026-11-29 22:16:48 | checkout-service | sk-lf-...9fc5 | Service account | No expiration | No budget | 17 minutes ago | All models | +2`
  - `2026-11-29 22:16:48 | bob-laptop | sk-lf-...a5e2 | B Bob | No expiration | No budget | 18 minutes ago | All models | team: data +1`
- **admin** · /project/llm-observability/traces · `/project/llm-observability/traces` → [115-s09f-litellm-fault-admin-llm-observability-traces.jpg](screens/115-s09f-litellm-fault-admin-llm-observability-traces.jpg)
  - `2026-11-29 22:36:06 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Reply with exactly one word: pong"}] | [{"content": "pong", "role": "assistant", "tool_calls": null,`
  - `2026-11-29 22:36:06 | checkout-request-litellm | checkout-request-litellm | {"order": "A-2002"} | {"reply": "pong"} | {"scope.attributes.public_key":"pk-lf-workshop-public","scope.version":"4.17.0","s`
  - `2026-11-29 22:36:05 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Reply with exactly one word: pong"}] | [{"content": "pong", "role": "assistant", "tool_calls": null,`
  - `2026-11-29 22:36:05 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Reply with exactly one word: pong"}] | [{"content": "pong", "role": "assistant", "tool_calls": null,`
  - `2026-11-29 22:36:04 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Reply with exactly one word: pong"}] | [{"content": "pong", "role": "assistant", "tool_calls": null,`
  - `2026-11-29 22:36:04 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Reply with exactly one word: pong"}] | [{"content": "pong", "role": "assistant", "tool_calls": null,`
  - `2026-11-29 22:36:03 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Reply with exactly one word: pong"}] | [{"content": "pong", "role": "assistant", "tool_calls": null,`
  - `2026-11-29 22:35:19 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Hi"}] | [{"content": "#", "role": "assistant", "tool_calls": null, "function_call": null, "provider_`
  - `2026-11-29 22:35:19 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Hi"}] | [{"content": "Hi", "role": "assistant", "tool_calls": null, "function_call": null, "provider`
  - `2026-11-29 22:35:19 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Hi"}] | [{"content": "Hello", "role": "assistant", "tool_calls": null, "function_call": null, "provi`
  - `2026-11-29 22:35:18 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Hi"}] | [{"content": "#", "role": "assistant", "tool_calls": null, "function_call": null, "provider_`
  - `2026-11-29 22:35:18 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Hi"}] | [{"content": "#", "role": "assistant", "tool_calls": null, "function_call": null, "provider_`
- **alice** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [116-s09f-litellm-fault-alice-apikeys.jpg](screens/116-s09f-litellm-fault-alice-apikeys.jpg)
  - `2026-11-29 22:32:59 | rc-key | sk-lf-...3814 | A Alice | No expiration | $0 / $0 total | 2 minutes ago | All models | +1`
  - `2026-11-29 22:31:54 | rc-key | sk-lf-...6da7 | A Alice | No expiration | $0 / $0 total | 4 minutes ago | All models | +1`
  - `2026-11-29 22:24:58 | rc-key | sk-lf-...4497 | A Alice | No expiration | $0 / $0 total | Not used (7d) | All models | +1`
  - `2026-11-29 22:24:29 | win-week-roll | sk-lf-...1c96 | A Alice | No expiration | $0 / $0 weekly | 12 minutes ago | All models | lab: windows`
  - `2026-11-29 22:22:49 | win-weekly | sk-lf-...edfa | A Alice | No expiration | $0 / $0 monthly | 12 minutes ago | All models | lab: windows`
  - `2026-11-29 22:17:37 | alice-short | sk-lf-...b0dc | A Alice | Expired on 2026-11-29 22:18:17 | No budget | 19 minutes ago | All models | team: platform`
  - `2026-11-29 22:16:48 | alice-laptop | sk-lf-...99b6 | A Alice | No expiration | No budget | 1 minute ago | All models | +2`
- **alice** · /project/llm-observability/traces · `/project/llm-observability/traces` → [117-s09f-litellm-fault-alice-llm-observability-traces.jpg](screens/117-s09f-litellm-fault-alice-llm-observability-traces.jpg)
- **bob** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [118-s09f-litellm-fault-bob-apikeys.jpg](screens/118-s09f-litellm-fault-bob-apikeys.jpg)
  - `2026-11-29 22:23:04 | win-monthly | sk-lf-...dd0d | B Bob | No expiration | $0 / $0 monthly | 13 minutes ago | All models | lab: windows`
  - `2026-11-29 22:18:21 | bob-laptop | sk-lf-...a1b7 | B Bob | No expiration | No budget | 17 minutes ago | All models | team: data +1`
  - `2026-11-29 22:16:48 | bob-laptop | sk-lf-...a5e2 | B Bob | No expiration | No budget | 18 minutes ago | All models | team: data +1`
- **bob** · /project/llm-observability/traces · `/project/llm-observability/traces` → [119-s09f-litellm-fault-bob-llm-observability-traces.jpg](screens/119-s09f-litellm-fault-bob-llm-observability-traces.jpg)

## s10f-compare-fault — Compare check on the fault run: must fail (10-compare-check.py)

Logged 2026-11-29 22:36 UTC.

- exit 1

Printed:

```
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

UI (freshly loaded):

- **admin** · overview · `/organization/ch-workshop/ai-gateway` → [120-s10f-compare-fault-admin-overview.jpg](screens/120-s10f-compare-fault-admin-overview.jpg)
- **admin** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [121-s10f-compare-fault-admin-apikeys.jpg](screens/121-s10f-compare-fault-admin-apikeys.jpg)
  - `2026-11-29 22:32:59 | rc-key | sk-lf-...3814 | A Alice | No expiration | $0 / $0 total | 3 minutes ago | All models | +1`
  - `2026-11-29 22:31:54 | rc-key | sk-lf-...6da7 | A Alice | No expiration | $0 / $0 total | 5 minutes ago | All models | +1`
  - `2026-11-29 22:24:58 | rc-key | sk-lf-...4497 | A Alice | No expiration | $0 / $0 total | Not used (7d) | All models | +1`
  - `2026-11-29 22:24:29 | win-week-roll | sk-lf-...1c96 | A Alice | No expiration | $0 / $0 weekly | 12 minutes ago | All models | lab: windows`
  - `2026-11-29 22:23:04 | win-monthly | sk-lf-...dd0d | B Bob | No expiration | $0 / $0 monthly | 13 minutes ago | All models | lab: windows`
  - `2026-11-29 22:22:49 | win-weekly | sk-lf-...edfa | A Alice | No expiration | $0 / $0 monthly | 12 minutes ago | All models | lab: windows`
  - `2026-11-29 22:18:21 | bob-laptop | sk-lf-...a1b7 | B Bob | No expiration | No budget | 18 minutes ago | All models | team: data +1`
  - `2026-11-29 22:17:37 | alice-short | sk-lf-...b0dc | A Alice | Expired on 2026-11-29 22:18:17 | No budget | 19 minutes ago | All models | team: platform`
  - `2026-11-29 22:16:48 | checkout-service | sk-lf-...9fc5 | Service account | No expiration | No budget | 17 minutes ago | All models | +2`
  - `2026-11-29 22:16:48 | bob-laptop | sk-lf-...a5e2 | B Bob | No expiration | No budget | 18 minutes ago | All models | team: data +1`
- **admin** · /project/llm-observability/traces · `/project/llm-observability/traces` → [122-s10f-compare-fault-admin-llm-observability-traces.jpg](screens/122-s10f-compare-fault-admin-llm-observability-traces.jpg)
  - `2026-11-29 22:36:06 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Reply with exactly one word: pong"}] | [{"content": "pong", "role": "assistant", "tool_calls": null,`
  - `2026-11-29 22:36:06 | checkout-request-litellm | checkout-request-litellm | {"order": "A-2002"} | {"reply": "pong"} | {"scope.attributes.public_key":"pk-lf-workshop-public","scope.version":"4.17.0","s`
  - `2026-11-29 22:36:05 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Reply with exactly one word: pong"}] | [{"content": "pong", "role": "assistant", "tool_calls": null,`
  - `2026-11-29 22:36:05 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Reply with exactly one word: pong"}] | [{"content": "pong", "role": "assistant", "tool_calls": null,`
  - `2026-11-29 22:36:04 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Reply with exactly one word: pong"}] | [{"content": "pong", "role": "assistant", "tool_calls": null,`
  - `2026-11-29 22:36:04 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Reply with exactly one word: pong"}] | [{"content": "pong", "role": "assistant", "tool_calls": null,`
  - `2026-11-29 22:36:03 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Reply with exactly one word: pong"}] | [{"content": "pong", "role": "assistant", "tool_calls": null,`
  - `2026-11-29 22:35:19 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Hi"}] | [{"content": "#", "role": "assistant", "tool_calls": null, "function_call": null, "provider_`
  - `2026-11-29 22:35:19 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Hi"}] | [{"content": "Hi", "role": "assistant", "tool_calls": null, "function_call": null, "provider`
  - `2026-11-29 22:35:19 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Hi"}] | [{"content": "Hello", "role": "assistant", "tool_calls": null, "function_call": null, "provi`
  - `2026-11-29 22:35:18 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Hi"}] | [{"content": "#", "role": "assistant", "tool_calls": null, "function_call": null, "provider_`
  - `2026-11-29 22:35:18 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Hi"}] | [{"content": "#", "role": "assistant", "tool_calls": null, "function_call": null, "provider_`
- **alice** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [123-s10f-compare-fault-alice-apikeys.jpg](screens/123-s10f-compare-fault-alice-apikeys.jpg)
  - `2026-11-29 22:32:59 | rc-key | sk-lf-...3814 | A Alice | No expiration | $0 / $0 total | 3 minutes ago | All models | +1`
  - `2026-11-29 22:31:54 | rc-key | sk-lf-...6da7 | A Alice | No expiration | $0 / $0 total | 5 minutes ago | All models | +1`
  - `2026-11-29 22:24:58 | rc-key | sk-lf-...4497 | A Alice | No expiration | $0 / $0 total | Not used (7d) | All models | +1`
  - `2026-11-29 22:24:29 | win-week-roll | sk-lf-...1c96 | A Alice | No expiration | $0 / $0 weekly | 12 minutes ago | All models | lab: windows`
  - `2026-11-29 22:22:49 | win-weekly | sk-lf-...edfa | A Alice | No expiration | $0 / $0 monthly | 12 minutes ago | All models | lab: windows`
  - `2026-11-29 22:17:37 | alice-short | sk-lf-...b0dc | A Alice | Expired on 2026-11-29 22:18:17 | No budget | 19 minutes ago | All models | team: platform`
  - `2026-11-29 22:16:48 | alice-laptop | sk-lf-...99b6 | A Alice | No expiration | No budget | 1 minute ago | All models | +2`
- **alice** · /project/llm-observability/traces · `/project/llm-observability/traces` → [124-s10f-compare-fault-alice-llm-observability-traces.jpg](screens/124-s10f-compare-fault-alice-llm-observability-traces.jpg)
- **bob** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [125-s10f-compare-fault-bob-apikeys.jpg](screens/125-s10f-compare-fault-bob-apikeys.jpg)
  - `2026-11-29 22:23:04 | win-monthly | sk-lf-...dd0d | B Bob | No expiration | $0 / $0 monthly | 14 minutes ago | All models | lab: windows`
  - `2026-11-29 22:18:21 | bob-laptop | sk-lf-...a1b7 | B Bob | No expiration | No budget | 18 minutes ago | All models | team: data +1`
  - `2026-11-29 22:16:48 | bob-laptop | sk-lf-...a5e2 | B Bob | No expiration | No budget | 18 minutes ago | All models | team: data +1`
- **bob** · /project/llm-observability/traces · `/project/llm-observability/traces` → [126-s10f-compare-fault-bob-llm-observability-traces.jpg](screens/126-s10f-compare-fault-bob-llm-observability-traces.jpg)

## s11-chain — LiteLLM in front of the gateway (11-chain.py)

Logged 2026-11-29 22:37 UTC.

- exit 0

Printed:

```
✓ gateway service account key litellm-upstream sk-lf-320a…
✓ LiteLLM restarted with LITELLM_UPSTREAM_GATEWAY_KEY
→ recorded in .run/state.json — next: 12-chain-check.py
exit 0
```

UI (freshly loaded):

- **admin** · overview · `/organization/ch-workshop/ai-gateway` → [127-s11-chain-admin-overview.jpg](screens/127-s11-chain-admin-overview.jpg)
- **admin** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [128-s11-chain-admin-apikeys.jpg](screens/128-s11-chain-admin-apikeys.jpg)
  - `2026-11-29 22:36:49 | litellm-upstream | sk-lf-...cbd5 | Service account | No expiration | No budget | 7 seconds ago | All models | +2`
  - `2026-11-29 22:32:59 | rc-key | sk-lf-...3814 | A Alice | No expiration | $0 / $0 total | 4 minutes ago | All models | +1`
  - `2026-11-29 22:31:54 | rc-key | sk-lf-...6da7 | A Alice | No expiration | $0 / $0 total | 5 minutes ago | All models | +1`
  - `2026-11-29 22:24:58 | rc-key | sk-lf-...4497 | A Alice | No expiration | $0 / $0 total | Not used (7d) | All models | +1`
  - `2026-11-29 22:24:29 | win-week-roll | sk-lf-...1c96 | A Alice | No expiration | $0 / $0 weekly | 13 minutes ago | All models | lab: windows`
  - `2026-11-29 22:23:04 | win-monthly | sk-lf-...dd0d | B Bob | No expiration | $0 / $0 monthly | 14 minutes ago | All models | lab: windows`
  - `2026-11-29 22:22:49 | win-weekly | sk-lf-...edfa | A Alice | No expiration | $0 / $0 monthly | 13 minutes ago | All models | lab: windows`
  - `2026-11-29 22:18:21 | bob-laptop | sk-lf-...a1b7 | B Bob | No expiration | No budget | 18 minutes ago | All models | team: data +1`
  - `2026-11-29 22:17:37 | alice-short | sk-lf-...b0dc | A Alice | Expired on 2026-11-29 22:18:17 | No budget | 20 minutes ago | All models | team: platform`
  - `2026-11-29 22:16:48 | checkout-service | sk-lf-...9fc5 | Service account | No expiration | No budget | 18 minutes ago | All models | +2`
- **admin** · /project/llm-observability/traces · `/project/llm-observability/traces` → [129-s11-chain-admin-llm-observability-traces.jpg](screens/129-s11-chain-admin-llm-observability-traces.jpg)
  - `2026-11-29 22:37:17 | anthropic.messages | anthropic.messages | {"messages":[{"role": "user", "content": "Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"ass`
  - `2026-11-29 22:37:17 | chat haiku-via-gateway | chat haiku-via-gateway | [{"role": "user", "content": "Reply with exactly one word: pong"}] | [{"content": "pong", "role": "assistant", "tool_calls": nul`
  - `2026-11-29 22:37:17 | chat haiku-broken-chain | chat haiku-broken-chain | [{"role": "user", "content": "Reply with exactly one word: pong"}] | — No value | {"provider":"anthropic","scope.version":"1.1`
  - `2026-11-29 22:37:13 | anthropic.messages | anthropic.messages | {"messages":[{"role": "user", "content": "Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"ass`
  - `2026-11-29 22:37:13 | chat haiku-via-gateway | chat haiku-via-gateway | [{"role": "user", "content": "Reply with exactly one word: pong"}] | [{"content": "pong", "role": "assistant", "tool_calls": nul`
  - `2026-11-29 22:37:13 | anthropic.messages | anthropic.messages | {"messages":[{"role": "user", "content": "Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"ass`
  - `2026-11-29 22:37:13 | chat haiku-via-gateway | chat haiku-via-gateway | [{"role": "user", "content": "Reply with exactly one word: pong"}] | [{"content": "pong", "role": "assistant", "tool_calls": nul`
  - `2026-11-29 22:37:12 | anthropic.messages | anthropic.messages | {"messages":[{"role": "user", "content": "Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"ass`
  - `2026-11-29 22:37:12 | chat haiku-via-gateway | chat haiku-via-gateway | [{"role": "user", "content": "Reply with exactly one word: pong"}] | [{"content": "pong", "role": "assistant", "tool_calls": nul`
  - `2026-11-29 22:36:06 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Reply with exactly one word: pong"}] | [{"content": "pong", "role": "assistant", "tool_calls": null,`
  - `2026-11-29 22:36:06 | checkout-request-litellm | checkout-request-litellm | {"order": "A-2002"} | {"reply": "pong"} | {"scope.attributes.public_key":"pk-lf-workshop-public","scope.version":"4.17.0","s`
  - `2026-11-29 22:36:05 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Reply with exactly one word: pong"}] | [{"content": "pong", "role": "assistant", "tool_calls": null,`
- **alice** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [130-s11-chain-alice-apikeys.jpg](screens/130-s11-chain-alice-apikeys.jpg)
  - `2026-11-29 22:32:59 | rc-key | sk-lf-...3814 | A Alice | No expiration | $0 / $0 total | 4 minutes ago | All models | +1`
  - `2026-11-29 22:31:54 | rc-key | sk-lf-...6da7 | A Alice | No expiration | $0 / $0 total | 6 minutes ago | All models | +1`
  - `2026-11-29 22:24:58 | rc-key | sk-lf-...4497 | A Alice | No expiration | $0 / $0 total | Not used (7d) | All models | +1`
  - `2026-11-29 22:24:29 | win-week-roll | sk-lf-...1c96 | A Alice | No expiration | $0 / $0 weekly | 13 minutes ago | All models | lab: windows`
  - `2026-11-29 22:22:49 | win-weekly | sk-lf-...edfa | A Alice | No expiration | $0 / $0 monthly | 13 minutes ago | All models | lab: windows`
  - `2026-11-29 22:17:37 | alice-short | sk-lf-...b0dc | A Alice | Expired on 2026-11-29 22:18:17 | No budget | 20 minutes ago | All models | team: platform`
  - `2026-11-29 22:16:48 | alice-laptop | sk-lf-...99b6 | A Alice | No expiration | No budget | 2 minutes ago | All models | +2`
- **alice** · /project/llm-observability/traces · `/project/llm-observability/traces` → [131-s11-chain-alice-llm-observability-traces.jpg](screens/131-s11-chain-alice-llm-observability-traces.jpg)
- **bob** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [132-s11-chain-bob-apikeys.jpg](screens/132-s11-chain-bob-apikeys.jpg)
  - `2026-11-29 22:23:04 | win-monthly | sk-lf-...dd0d | B Bob | No expiration | $0 / $0 monthly | 14 minutes ago | All models | lab: windows`
  - `2026-11-29 22:18:21 | bob-laptop | sk-lf-...a1b7 | B Bob | No expiration | No budget | 19 minutes ago | All models | team: data +1`
  - `2026-11-29 22:16:48 | bob-laptop | sk-lf-...a5e2 | B Bob | No expiration | No budget | 19 minutes ago | All models | team: data +1`
- **bob** · /project/llm-observability/traces · `/project/llm-observability/traces` → [133-s11-chain-bob-llm-observability-traces.jpg](screens/133-s11-chain-bob-llm-observability-traces.jpg)

## s12-chain-check — Chain check (12-chain-check.py)

Logged 2026-11-29 22:38 UTC.

- exit 0

Printed:

```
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
```

UI (freshly loaded):

- **admin** · overview · `/organization/ch-workshop/ai-gateway` → [134-s12-chain-check-admin-overview.jpg](screens/134-s12-chain-check-admin-overview.jpg)
- **admin** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [135-s12-chain-check-admin-apikeys.jpg](screens/135-s12-chain-check-admin-apikeys.jpg)
  - `2026-11-29 22:36:49 | litellm-upstream | sk-lf-...cbd5 | Service account | No expiration | No budget | 33 seconds ago | All models | +2`
  - `2026-11-29 22:32:59 | rc-key | sk-lf-...3814 | A Alice | No expiration | $0 / $0 total | 4 minutes ago | All models | +1`
  - `2026-11-29 22:31:54 | rc-key | sk-lf-...6da7 | A Alice | No expiration | $0 / $0 total | 6 minutes ago | All models | +1`
  - `2026-11-29 22:24:58 | rc-key | sk-lf-...4497 | A Alice | No expiration | $0 / $0 total | Not used (7d) | All models | +1`
  - `2026-11-29 22:24:29 | win-week-roll | sk-lf-...1c96 | A Alice | No expiration | $0 / $0 weekly | 13 minutes ago | All models | lab: windows`
  - `2026-11-29 22:23:04 | win-monthly | sk-lf-...dd0d | B Bob | No expiration | $0 / $0 monthly | 15 minutes ago | All models | lab: windows`
  - `2026-11-29 22:22:49 | win-weekly | sk-lf-...edfa | A Alice | No expiration | $0 / $0 monthly | 13 minutes ago | All models | lab: windows`
  - `2026-11-29 22:18:21 | bob-laptop | sk-lf-...a1b7 | B Bob | No expiration | No budget | 19 minutes ago | All models | team: data +1`
  - `2026-11-29 22:17:37 | alice-short | sk-lf-...b0dc | A Alice | Expired on 2026-11-29 22:18:17 | No budget | 20 minutes ago | All models | team: platform`
  - `2026-11-29 22:16:48 | checkout-service | sk-lf-...9fc5 | Service account | No expiration | No budget | 19 minutes ago | All models | +2`
- **admin** · /project/llm-observability/traces · `/project/llm-observability/traces` → [136-s12-chain-check-admin-llm-observability-traces.jpg](screens/136-s12-chain-check-admin-llm-observability-traces.jpg)
  - `2026-11-29 22:37:17 | anthropic.messages | anthropic.messages | {"messages":[{"role": "user", "content": "Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"ass`
  - `2026-11-29 22:37:17 | chat haiku-via-gateway | chat haiku-via-gateway | [{"role": "user", "content": "Reply with exactly one word: pong"}] | [{"content": "pong", "role": "assistant", "tool_calls": nul`
  - `2026-11-29 22:37:17 | chat haiku-broken-chain | chat haiku-broken-chain | [{"role": "user", "content": "Reply with exactly one word: pong"}] | — No value | {"provider":"anthropic","scope.version":"1.1`
  - `2026-11-29 22:37:13 | anthropic.messages | anthropic.messages | {"messages":[{"role": "user", "content": "Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"ass`
  - `2026-11-29 22:37:13 | chat haiku-via-gateway | chat haiku-via-gateway | [{"role": "user", "content": "Reply with exactly one word: pong"}] | [{"content": "pong", "role": "assistant", "tool_calls": nul`
  - `2026-11-29 22:37:13 | anthropic.messages | anthropic.messages | {"messages":[{"role": "user", "content": "Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"ass`
  - `2026-11-29 22:37:13 | chat haiku-via-gateway | chat haiku-via-gateway | [{"role": "user", "content": "Reply with exactly one word: pong"}] | [{"content": "pong", "role": "assistant", "tool_calls": nul`
  - `2026-11-29 22:37:12 | anthropic.messages | anthropic.messages | {"messages":[{"role": "user", "content": "Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"ass`
  - `2026-11-29 22:37:12 | chat haiku-via-gateway | chat haiku-via-gateway | [{"role": "user", "content": "Reply with exactly one word: pong"}] | [{"content": "pong", "role": "assistant", "tool_calls": nul`
  - `2026-11-29 22:36:06 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Reply with exactly one word: pong"}] | [{"content": "pong", "role": "assistant", "tool_calls": null,`
  - `2026-11-29 22:36:06 | checkout-request-litellm | checkout-request-litellm | {"order": "A-2002"} | {"reply": "pong"} | {"scope.attributes.public_key":"pk-lf-workshop-public","scope.version":"4.17.0","s`
  - `2026-11-29 22:36:05 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Reply with exactly one word: pong"}] | [{"content": "pong", "role": "assistant", "tool_calls": null,`
- **alice** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [137-s12-chain-check-alice-apikeys.jpg](screens/137-s12-chain-check-alice-apikeys.jpg)
  - `2026-11-29 22:32:59 | rc-key | sk-lf-...3814 | A Alice | No expiration | $0 / $0 total | 4 minutes ago | All models | +1`
  - `2026-11-29 22:31:54 | rc-key | sk-lf-...6da7 | A Alice | No expiration | $0 / $0 total | 6 minutes ago | All models | +1`
  - `2026-11-29 22:24:58 | rc-key | sk-lf-...4497 | A Alice | No expiration | $0 / $0 total | Not used (7d) | All models | +1`
  - `2026-11-29 22:24:29 | win-week-roll | sk-lf-...1c96 | A Alice | No expiration | $0 / $0 weekly | 13 minutes ago | All models | lab: windows`
  - `2026-11-29 22:22:49 | win-weekly | sk-lf-...edfa | A Alice | No expiration | $0 / $0 monthly | 14 minutes ago | All models | lab: windows`
  - `2026-11-29 22:17:37 | alice-short | sk-lf-...b0dc | A Alice | Expired on 2026-11-29 22:18:17 | No budget | 20 minutes ago | All models | team: platform`
  - `2026-11-29 22:16:48 | alice-laptop | sk-lf-...99b6 | A Alice | No expiration | No budget | 3 minutes ago | All models | +2`
- **alice** · /project/llm-observability/traces · `/project/llm-observability/traces` → [138-s12-chain-check-alice-llm-observability-traces.jpg](screens/138-s12-chain-check-alice-llm-observability-traces.jpg)
- **bob** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [139-s12-chain-check-bob-apikeys.jpg](screens/139-s12-chain-check-bob-apikeys.jpg)
  - `2026-11-29 22:23:04 | win-monthly | sk-lf-...dd0d | B Bob | No expiration | $0 / $0 monthly | 15 minutes ago | All models | lab: windows`
  - `2026-11-29 22:18:21 | bob-laptop | sk-lf-...a1b7 | B Bob | No expiration | No budget | 19 minutes ago | All models | team: data +1`
  - `2026-11-29 22:16:48 | bob-laptop | sk-lf-...a5e2 | B Bob | No expiration | No budget | 20 minutes ago | All models | team: data +1`
- **bob** · /project/llm-observability/traces · `/project/llm-observability/traces` → [140-s12-chain-check-bob-llm-observability-traces.jpg](screens/140-s12-chain-check-bob-llm-observability-traces.jpg)

## s11f-chain-fault — Chain with a wrong upstream key (11-chain.py)

Logged 2026-11-29 22:38 UTC.

- exit 0

Printed:

```
✓ LiteLLM restarted with LITELLM_UPSTREAM_GATEWAY_KEY
→ recorded in .run/state.json — next: 12-chain-check.py
exit 0
```

UI (freshly loaded):

- **admin** · overview · `/organization/ch-workshop/ai-gateway` → [141-s11f-chain-fault-admin-overview.jpg](screens/141-s11f-chain-fault-admin-overview.jpg)
- **admin** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [142-s11f-chain-fault-admin-apikeys.jpg](screens/142-s11f-chain-fault-admin-apikeys.jpg)
  - `2026-11-29 22:36:49 | litellm-upstream | sk-lf-...cbd5 | Service account | No expiration | No budget | 1 minute ago | All models | +2`
  - `2026-11-29 22:32:59 | rc-key | sk-lf-...3814 | A Alice | No expiration | $0 / $0 total | 5 minutes ago | All models | +1`
  - `2026-11-29 22:31:54 | rc-key | sk-lf-...6da7 | A Alice | No expiration | $0 / $0 total | 7 minutes ago | All models | +1`
  - `2026-11-29 22:24:58 | rc-key | sk-lf-...4497 | A Alice | No expiration | $0 / $0 total | Not used (7d) | All models | +1`
  - `2026-11-29 22:24:29 | win-week-roll | sk-lf-...1c96 | A Alice | No expiration | $0 / $0 weekly | 14 minutes ago | All models | lab: windows`
  - `2026-11-29 22:23:04 | win-monthly | sk-lf-...dd0d | B Bob | No expiration | $0 / $0 monthly | 15 minutes ago | All models | lab: windows`
  - `2026-11-29 22:22:49 | win-weekly | sk-lf-...edfa | A Alice | No expiration | $0 / $0 monthly | 14 minutes ago | All models | lab: windows`
  - `2026-11-29 22:18:21 | bob-laptop | sk-lf-...a1b7 | B Bob | No expiration | No budget | 20 minutes ago | All models | team: data +1`
  - `2026-11-29 22:17:37 | alice-short | sk-lf-...b0dc | A Alice | Expired on 2026-11-29 22:18:17 | No budget | 21 minutes ago | All models | team: platform`
  - `2026-11-29 22:16:48 | checkout-service | sk-lf-...9fc5 | Service account | No expiration | No budget | 19 minutes ago | All models | +2`
- **admin** · /project/llm-observability/traces · `/project/llm-observability/traces` → [143-s11f-chain-fault-admin-llm-observability-traces.jpg](screens/143-s11f-chain-fault-admin-llm-observability-traces.jpg)
  - `2026-11-29 22:38:28 | chat haiku-broken-chain | chat haiku-broken-chain | [{"role": "user", "content": "Reply with exactly one word: pong"}] | — No value | {"provider":"anthropic","scope.version":"1.1`
  - `2026-11-29 22:38:28 | chat haiku-via-gateway | chat haiku-via-gateway | [{"role": "user", "content": "Reply with exactly one word: pong"}] | — No value | {"provider":"anthropic","scope.version":"1.108`
  - `2026-11-29 22:37:17 | anthropic.messages | anthropic.messages | {"messages":[{"role": "user", "content": "Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"ass`
  - `2026-11-29 22:37:17 | chat haiku-via-gateway | chat haiku-via-gateway | [{"role": "user", "content": "Reply with exactly one word: pong"}] | [{"content": "pong", "role": "assistant", "tool_calls": nul`
  - `2026-11-29 22:37:17 | chat haiku-broken-chain | chat haiku-broken-chain | [{"role": "user", "content": "Reply with exactly one word: pong"}] | — No value | {"provider":"anthropic","scope.version":"1.1`
  - `2026-11-29 22:37:13 | anthropic.messages | anthropic.messages | {"messages":[{"role": "user", "content": "Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"ass`
  - `2026-11-29 22:37:13 | chat haiku-via-gateway | chat haiku-via-gateway | [{"role": "user", "content": "Reply with exactly one word: pong"}] | [{"content": "pong", "role": "assistant", "tool_calls": nul`
  - `2026-11-29 22:37:13 | anthropic.messages | anthropic.messages | {"messages":[{"role": "user", "content": "Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"ass`
  - `2026-11-29 22:37:13 | chat haiku-via-gateway | chat haiku-via-gateway | [{"role": "user", "content": "Reply with exactly one word: pong"}] | [{"content": "pong", "role": "assistant", "tool_calls": nul`
  - `2026-11-29 22:37:12 | anthropic.messages | anthropic.messages | {"messages":[{"role": "user", "content": "Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"ass`
  - `2026-11-29 22:37:12 | chat haiku-via-gateway | chat haiku-via-gateway | [{"role": "user", "content": "Reply with exactly one word: pong"}] | [{"content": "pong", "role": "assistant", "tool_calls": nul`
  - `2026-11-29 22:36:06 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Reply with exactly one word: pong"}] | [{"content": "pong", "role": "assistant", "tool_calls": null,`
- **alice** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [144-s11f-chain-fault-alice-apikeys.jpg](screens/144-s11f-chain-fault-alice-apikeys.jpg)
  - `2026-11-29 22:32:59 | rc-key | sk-lf-...3814 | A Alice | No expiration | $0 / $0 total | 5 minutes ago | All models | +1`
  - `2026-11-29 22:31:54 | rc-key | sk-lf-...6da7 | A Alice | No expiration | $0 / $0 total | 7 minutes ago | All models | +1`
  - `2026-11-29 22:24:58 | rc-key | sk-lf-...4497 | A Alice | No expiration | $0 / $0 total | Not used (7d) | All models | +1`
  - `2026-11-29 22:24:29 | win-week-roll | sk-lf-...1c96 | A Alice | No expiration | $0 / $0 weekly | 14 minutes ago | All models | lab: windows`
  - `2026-11-29 22:22:49 | win-weekly | sk-lf-...edfa | A Alice | No expiration | $0 / $0 monthly | 14 minutes ago | All models | lab: windows`
  - `2026-11-29 22:17:37 | alice-short | sk-lf-...b0dc | A Alice | Expired on 2026-11-29 22:18:17 | No budget | 21 minutes ago | All models | team: platform`
  - `2026-11-29 22:16:48 | alice-laptop | sk-lf-...99b6 | A Alice | No expiration | No budget | 3 minutes ago | All models | +2`
- **alice** · /project/llm-observability/traces · `/project/llm-observability/traces` → [145-s11f-chain-fault-alice-llm-observability-traces.jpg](screens/145-s11f-chain-fault-alice-llm-observability-traces.jpg)
- **bob** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [146-s11f-chain-fault-bob-apikeys.jpg](screens/146-s11f-chain-fault-bob-apikeys.jpg)
  - `2026-11-29 22:23:04 | win-monthly | sk-lf-...dd0d | B Bob | No expiration | $0 / $0 monthly | 16 minutes ago | All models | lab: windows`
  - `2026-11-29 22:18:21 | bob-laptop | sk-lf-...a1b7 | B Bob | No expiration | No budget | 20 minutes ago | All models | team: data +1`
  - `2026-11-29 22:16:48 | bob-laptop | sk-lf-...a5e2 | B Bob | No expiration | No budget | 20 minutes ago | All models | team: data +1`
- **bob** · /project/llm-observability/traces · `/project/llm-observability/traces` → [147-s11f-chain-fault-bob-llm-observability-traces.jpg](screens/147-s11f-chain-fault-bob-llm-observability-traces.jpg)

## s12f-chain-check-fault — Chain check on the fault run: must fail (12-chain-check.py)

Logged 2026-11-29 22:39 UTC.

- exit 1

Printed:

```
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
```

UI (freshly loaded):

- **admin** · overview · `/organization/ch-workshop/ai-gateway` → [148-s12f-chain-check-fault-admin-overview.jpg](screens/148-s12f-chain-check-fault-admin-overview.jpg)
- **admin** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [149-s12f-chain-check-fault-admin-apikeys.jpg](screens/149-s12f-chain-check-fault-admin-apikeys.jpg)
  - `2026-11-29 22:36:49 | litellm-upstream | sk-lf-...cbd5 | Service account | No expiration | No budget | 2 minutes ago | All models | +2`
  - `2026-11-29 22:32:59 | rc-key | sk-lf-...3814 | A Alice | No expiration | $0 / $0 total | 5 minutes ago | All models | +1`
  - `2026-11-29 22:31:54 | rc-key | sk-lf-...6da7 | A Alice | No expiration | $0 / $0 total | 7 minutes ago | All models | +1`
  - `2026-11-29 22:24:58 | rc-key | sk-lf-...4497 | A Alice | No expiration | $0 / $0 total | Not used (7d) | All models | +1`
  - `2026-11-29 22:24:29 | win-week-roll | sk-lf-...1c96 | A Alice | No expiration | $0 / $0 weekly | 14 minutes ago | All models | lab: windows`
  - `2026-11-29 22:23:04 | win-monthly | sk-lf-...dd0d | B Bob | No expiration | $0 / $0 monthly | 16 minutes ago | All models | lab: windows`
  - `2026-11-29 22:22:49 | win-weekly | sk-lf-...edfa | A Alice | No expiration | $0 / $0 monthly | 15 minutes ago | All models | lab: windows`
  - `2026-11-29 22:18:21 | bob-laptop | sk-lf-...a1b7 | B Bob | No expiration | No budget | 20 minutes ago | All models | team: data +1`
  - `2026-11-29 22:17:37 | alice-short | sk-lf-...b0dc | A Alice | Expired on 2026-11-29 22:18:17 | No budget | 21 minutes ago | All models | team: platform`
  - `2026-11-29 22:16:48 | checkout-service | sk-lf-...9fc5 | Service account | No expiration | No budget | 20 minutes ago | All models | +2`
- **admin** · /project/llm-observability/traces · `/project/llm-observability/traces` → [150-s12f-chain-check-fault-admin-llm-observability-traces.jpg](screens/150-s12f-chain-check-fault-admin-llm-observability-traces.jpg)
  - `2026-11-29 22:38:28 | chat haiku-broken-chain | chat haiku-broken-chain | [{"role": "user", "content": "Reply with exactly one word: pong"}] | — No value | {"provider":"anthropic","scope.version":"1.1`
  - `2026-11-29 22:38:28 | chat haiku-via-gateway | chat haiku-via-gateway | [{"role": "user", "content": "Reply with exactly one word: pong"}] | — No value | {"provider":"anthropic","scope.version":"1.108`
  - `2026-11-29 22:37:17 | anthropic.messages | anthropic.messages | {"messages":[{"role": "user", "content": "Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"ass`
  - `2026-11-29 22:37:17 | chat haiku-via-gateway | chat haiku-via-gateway | [{"role": "user", "content": "Reply with exactly one word: pong"}] | [{"content": "pong", "role": "assistant", "tool_calls": nul`
  - `2026-11-29 22:37:17 | chat haiku-broken-chain | chat haiku-broken-chain | [{"role": "user", "content": "Reply with exactly one word: pong"}] | — No value | {"provider":"anthropic","scope.version":"1.1`
  - `2026-11-29 22:37:13 | anthropic.messages | anthropic.messages | {"messages":[{"role": "user", "content": "Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"ass`
  - `2026-11-29 22:37:13 | chat haiku-via-gateway | chat haiku-via-gateway | [{"role": "user", "content": "Reply with exactly one word: pong"}] | [{"content": "pong", "role": "assistant", "tool_calls": nul`
  - `2026-11-29 22:37:13 | anthropic.messages | anthropic.messages | {"messages":[{"role": "user", "content": "Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"ass`
  - `2026-11-29 22:37:13 | chat haiku-via-gateway | chat haiku-via-gateway | [{"role": "user", "content": "Reply with exactly one word: pong"}] | [{"content": "pong", "role": "assistant", "tool_calls": nul`
  - `2026-11-29 22:37:12 | anthropic.messages | anthropic.messages | {"messages":[{"role": "user", "content": "Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"ass`
  - `2026-11-29 22:37:12 | chat haiku-via-gateway | chat haiku-via-gateway | [{"role": "user", "content": "Reply with exactly one word: pong"}] | [{"content": "pong", "role": "assistant", "tool_calls": nul`
  - `2026-11-29 22:36:06 | chat claude-haiku-4-5 | chat claude-haiku-4-5 | [{"role": "user", "content": "Reply with exactly one word: pong"}] | [{"content": "pong", "role": "assistant", "tool_calls": null,`
- **alice** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [151-s12f-chain-check-fault-alice-apikeys.jpg](screens/151-s12f-chain-check-fault-alice-apikeys.jpg)
  - `2026-11-29 22:32:59 | rc-key | sk-lf-...3814 | A Alice | No expiration | $0 / $0 total | 5 minutes ago | All models | +1`
  - `2026-11-29 22:31:54 | rc-key | sk-lf-...6da7 | A Alice | No expiration | $0 / $0 total | 7 minutes ago | All models | +1`
  - `2026-11-29 22:24:58 | rc-key | sk-lf-...4497 | A Alice | No expiration | $0 / $0 total | Not used (7d) | All models | +1`
  - `2026-11-29 22:24:29 | win-week-roll | sk-lf-...1c96 | A Alice | No expiration | $0 / $0 weekly | 15 minutes ago | All models | lab: windows`
  - `2026-11-29 22:22:49 | win-weekly | sk-lf-...edfa | A Alice | No expiration | $0 / $0 monthly | 15 minutes ago | All models | lab: windows`
  - `2026-11-29 22:17:37 | alice-short | sk-lf-...b0dc | A Alice | Expired on 2026-11-29 22:18:17 | No budget | 21 minutes ago | All models | team: platform`
  - `2026-11-29 22:16:48 | alice-laptop | sk-lf-...99b6 | A Alice | No expiration | No budget | 4 minutes ago | All models | +2`
- **alice** · /project/llm-observability/traces · `/project/llm-observability/traces` → [152-s12f-chain-check-fault-alice-llm-observability-traces.jpg](screens/152-s12f-chain-check-fault-alice-llm-observability-traces.jpg)
- **bob** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [153-s12f-chain-check-fault-bob-apikeys.jpg](screens/153-s12f-chain-check-fault-bob-apikeys.jpg)
  - `2026-11-29 22:23:04 | win-monthly | sk-lf-...dd0d | B Bob | No expiration | $0 / $0 monthly | 16 minutes ago | All models | lab: windows`
  - `2026-11-29 22:18:21 | bob-laptop | sk-lf-...a1b7 | B Bob | No expiration | No budget | 20 minutes ago | All models | team: data +1`
  - `2026-11-29 22:16:48 | bob-laptop | sk-lf-...a5e2 | B Bob | No expiration | No budget | 21 minutes ago | All models | team: data +1`
- **bob** · /project/llm-observability/traces · `/project/llm-observability/traces` → [154-s12f-chain-check-fault-bob-llm-observability-traces.jpg](screens/154-s12f-chain-check-fault-bob-llm-observability-traces.jpg)

## s13-helm-up — Helm chart 2.3.0 with Langfuse 4.88.0 on kind (13-helm-up.sh)

Logged 2026-11-29 22:46 UTC.

- exit 0

Printed:

```
 ✓ Ensuring node image (kindest/node:v1.37.0) 🖼️
 ✓ Preparing nodes 📦
 ✓ Writing configuration 📜
 ✓ Starting control-plane 🕹️
 ✓ Installing CNI 🔌
 ✓ Installing StorageClass 💾
 ✓ Waiting ≤ 2m0s for control-plane = Ready ⏳
✅ next: .venv-v4/bin/python labs/v4/ai-gateway/14-helm-check.py
exit 0
```

## s14-helm-check — Helm checks (14-helm-check.py)

Logged 2026-11-29 22:49 UTC.

- exit 0

Printed:

```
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
PASS  the pod serving a stream is deleted: the stream finishes (graceful drain)  — pod langfuse-gateway-6494ccb74f-xwbrl terminating 0.1 s after delete · stream ran 49.5 s more · 2001 chunks, 8000 tokens, stop max_tokens · error None
PASS  that stream's generation is recorded  — [('GENERATION', 'anthropic.messages')]
PASS  the stream outlived the 10 s preStop sleep and the pod logged its drain (SIGTERM → drain)  — 'gateway draining' in its log: True
PASS  rolling restart: new pods ready, old pods gone within the grace period  — rollout status after 16.0 s · old pods gone after 28.6 s (grace period 350 s)
PASS  a gateway pod deleted under traffic: no failed request  — deleted langfuse-gateway-784597fd47-sjzjx before call 4 · [200, 200, 200, 200, 200, 200, 200, 200, 200, 200, 200, 200, 200, 200, 200, 200, 200, 200, 200, 200]
── 16 PASS · 0 FAIL · 1 INFO
exit 0
```

UI (freshly loaded):

- **admin** · overview · `/organization/ch-workshop/ai-gateway` → [155-s14-helm-check-admin-overview.jpg](screens/155-s14-helm-check-admin-overview.jpg)
- **admin** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [156-s14-helm-check-admin-apikeys.jpg](screens/156-s14-helm-check-admin-apikeys.jpg)
  - `2026-11-29 22:47:21 | helm-budget | sk-lf-...7741 | A Alice | No expiration | $0 / $0 total | 2 minutes ago | All models | lab: helm`
  - `2026-11-29 22:47:10 | checkout-service | sk-lf-...eb97 | Service account | No expiration | No budget | Not used (7d) | All models | +2`
  - `2026-11-29 22:47:10 | bob-laptop | sk-lf-...6b11 | B Bob | No expiration | No budget | Not used (7d) | All models | team: data +1`
  - `2026-11-29 22:47:10 | alice-laptop | sk-lf-...9c45 | A Alice | No expiration | No budget | 9 seconds ago | All models | +2`
- **admin** · /project/llm-observability/traces · `/project/llm-observability/traces` → [157-s14-helm-check-admin-llm-observability-traces.jpg](screens/157-s14-helm-check-admin-llm-observability-traces.jpg)
  - `2026-11-29 22:49:14 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} |`
  - `2026-11-29 22:49:13 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} |`
  - `2026-11-29 22:49:12 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hello","type":"text"}],"role":"assistant","stop_reason":"max_tokens`
  - `2026-11-29 22:49:11 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} |`
  - `2026-11-29 22:49:11 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hello","type":"text"}],"role":"assistant","stop_reason":"max_tokens`
  - `2026-11-29 22:49:10 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hi","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} `
  - `2026-11-29 22:49:09 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} |`
  - `2026-11-29 22:49:08 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hi","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} `
  - `2026-11-29 22:49:07 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} |`
  - `2026-11-29 22:49:06 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hello","type":"text"}],"role":"assistant","stop_reason":"max_tokens`
  - `2026-11-29 22:49:05 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hello","type":"text"}],"role":"assistant","stop_reason":"max_tokens`
  - `2026-11-29 22:49:04 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} |`
- **alice** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [158-s14-helm-check-alice-apikeys.jpg](screens/158-s14-helm-check-alice-apikeys.jpg)
  - `2026-11-29 22:47:21 | helm-budget | sk-lf-...7741 | A Alice | No expiration | $0 / $0 total | 2 minutes ago | All models | lab: helm`
  - `2026-11-29 22:47:10 | alice-laptop | sk-lf-...9c45 | A Alice | No expiration | No budget | 15 seconds ago | All models | +2`
- **alice** · /project/llm-observability/traces · `/project/llm-observability/traces` → [159-s14-helm-check-alice-llm-observability-traces.jpg](screens/159-s14-helm-check-alice-llm-observability-traces.jpg)
- **bob** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [160-s14-helm-check-bob-apikeys.jpg](screens/160-s14-helm-check-bob-apikeys.jpg)
  - `2026-11-29 22:47:10 | bob-laptop | sk-lf-...6b11 | B Bob | No expiration | No budget | Not used (7d) | All models | team: data +1`
- **bob** · /project/llm-observability/traces · `/project/llm-observability/traces` → [161-s14-helm-check-bob-llm-observability-traces.jpg](screens/161-s14-helm-check-bob-llm-observability-traces.jpg)

## s14f-helm-fault — Helm checks on one gateway replica: must fail (FAULT=1 14-helm-check.py)

Logged 2026-11-29 22:50 UTC.

- exit 1

Printed:

```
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
```

UI (freshly loaded):

- **admin** · overview · `/organization/ch-workshop/ai-gateway` → [162-s14f-helm-fault-admin-overview.jpg](screens/162-s14f-helm-fault-admin-overview.jpg)
- **admin** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [163-s14f-helm-fault-admin-apikeys.jpg](screens/163-s14f-helm-fault-admin-apikeys.jpg)
  - `2026-11-29 22:47:21 | helm-budget | sk-lf-...7741 | A Alice | No expiration | $0 / $0 total | 3 minutes ago | All models | lab: helm`
  - `2026-11-29 22:47:10 | checkout-service | sk-lf-...eb97 | Service account | No expiration | No budget | Not used (7d) | All models | +2`
  - `2026-11-29 22:47:10 | bob-laptop | sk-lf-...6b11 | B Bob | No expiration | No budget | Not used (7d) | All models | team: data +1`
  - `2026-11-29 22:47:10 | alice-laptop | sk-lf-...9c45 | A Alice | No expiration | No budget | 9 seconds ago | All models | +2`
- **admin** · /project/llm-observability/traces · `/project/llm-observability/traces` → [164-s14f-helm-fault-admin-llm-observability-traces.jpg](screens/164-s14f-helm-fault-admin-llm-observability-traces.jpg)
  - `2026-11-29 22:50:02 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hello","type":"text"}],"role":"assistant","stop_reason":"max_tokens`
  - `2026-11-29 22:50:01 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hello","type":"text"}],"role":"assistant","stop_reason":"max_tokens`
  - `2026-11-29 22:50:00 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hi","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} `
  - `2026-11-29 22:49:59 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hello","type":"text"}],"role":"assistant","stop_reason":"max_tokens`
  - `2026-11-29 22:49:52 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} |`
  - `2026-11-29 22:49:51 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hello","type":"text"}],"role":"assistant","stop_reason":"max_tokens`
  - `2026-11-29 22:49:50 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} |`
  - `2026-11-29 22:49:49 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} |`
  - `2026-11-29 22:49:40 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assist`
  - `2026-11-29 22:49:14 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} |`
  - `2026-11-29 22:49:13 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} |`
  - `2026-11-29 22:49:12 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hello","type":"text"}],"role":"assistant","stop_reason":"max_tokens`
- **alice** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [165-s14f-helm-fault-alice-apikeys.jpg](screens/165-s14f-helm-fault-alice-apikeys.jpg)
  - `2026-11-29 22:47:21 | helm-budget | sk-lf-...7741 | A Alice | No expiration | $0 / $0 total | 3 minutes ago | All models | lab: helm`
  - `2026-11-29 22:47:10 | alice-laptop | sk-lf-...9c45 | A Alice | No expiration | No budget | 14 seconds ago | All models | +2`
- **alice** · /project/llm-observability/traces · `/project/llm-observability/traces` → [166-s14f-helm-fault-alice-llm-observability-traces.jpg](screens/166-s14f-helm-fault-alice-llm-observability-traces.jpg)
- **bob** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [167-s14f-helm-fault-bob-apikeys.jpg](screens/167-s14f-helm-fault-bob-apikeys.jpg)
  - `2026-11-29 22:47:10 | bob-laptop | sk-lf-...6b11 | B Bob | No expiration | No budget | Not used (7d) | All models | team: data +1`
- **bob** · /project/llm-observability/traces · `/project/llm-observability/traces` → [168-s14f-helm-fault-bob-llm-observability-traces.jpg](screens/168-s14f-helm-fault-bob-llm-observability-traces.jpg)

## s15-helm-down — kind cluster deleted (15-helm-down.sh --purge)

Logged 2026-11-29 22:51 UTC.


Printed:

```
exit 0
```

## w4-after-rollover — after Monday 00:00 UTC: the weekly key and the monthly key

Logged 2026-11-30 00:01 UTC.

Measured:

- run at 2026-11-30T00:00:56Z, after the week's end 2026-11-30T00:00:00+00:00
- weekly key `win-week-roll` (blocked before): [200, 200, 429] rate_limit_error This API key has spent $0.00 of its $0.00 weekly budget. The budget resets at 2026-12-07T00:00:00Z.
- its counters: [('2026-11-23T00:00:00+00:00', 544, '0.00008'), ('2026-11-30T00:00:00+00:00', 605344, '0.00008')]
- monthly key `win-monthly` (blocked before): [429] rate_limit_error This API key has spent $0.00 of its $0.00 monthly budget. The budget resets at 2026-12-01T00:00:00Z.
- its counters: [('2026-11-01T00:00:00+00:00', 86943, '0.000075')]

UI (freshly loaded):

- **admin** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [169-w4-after-rollover-admin-keys.jpg](screens/169-w4-after-rollover-admin-keys.jpg)
  - `alice-laptop | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `checkout-service | Service account | Unlimited`
  - `litellm-upstream | Service account | Unlimited`
  - `rc-key | A Alice | $0 / $0 | Never`
  - `rc-key | A Alice | $0 / $0 | Never`
  - `rc-key | A Alice | $0 / $0 | Never`
  - `win-monthly | B Bob | $0 / $0 | Monthly | in about 24 hours`
- **alice** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [170-w4-after-rollover-alice-keys.jpg](screens/170-w4-after-rollover-alice-keys.jpg)
  - `alice-laptop | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `rc-key | A Alice | $0 / $0 | Never`
  - `rc-key | A Alice | $0 / $0 | Never`
  - `rc-key | A Alice | $0 / $0 | Never`
  - `win-weekly | A Alice | $0 / $0 | Monthly | in about 24 hours`
  - `win-week-roll | A Alice | $0 / $0 | Weekly | in 7 days`
- **bob** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [171-w4-after-rollover-bob-keys.jpg](screens/171-w4-after-rollover-bob-keys.jpg)
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `win-monthly | B Bob | $0 / $0 | Monthly | in about 24 hours`
