# Run log — spend budgets on Langfuse 4.88.0 (#112)

Run on **2026-11-29** (16:10–16:36 UTC) on macOS, Docker 29.9.3, Compose v5.7.0, Python 3.12.14 (`.venv-v4`: langfuse 4.17.0, anthropic 1.12.1, httpx 0.28.1), Claude Code 2.1.330, Node 26.10.0 with Playwright 1.63.0 for the screenshots.
Images: `langfuse/langfuse:4.88.0` · `langfuse/langfuse-worker:4.88.0` · `langfuse/ai-gateway:4.88.0` (`sha256:44d58fc7…`) · `clickhouse/clickhouse-server:26.8.22.13` · `postgres:17.11` · `redis:7.2.16` (BullMQ and the gateway's own) · `axllent/mailpit:v1.33.1` · MinIO by digest (the `_base/` pins).
Real calls to the Anthropic API with Claude Haiku 4.5 (`claude-haiku-4-5-20251001`). The volumes of the 2026-11-22 attempt on 4.83.0 were deleted first; the stack started from empty volumes.

Key IDs and masked keys below are from a local lab instance (ports on 127.0.0.1 only); secret keys are never printed.

## 01–05

```text
$ 01-up.sh
  web healthy after ~18 s
  gateway /health → {"status":"ok"}
  gateway /ready → {"status":"ready"}
  versions: web docker.io/langfuse/langfuse:4.88.0 · gateway image docker.io/langfuse/ai-gateway:4.88.0
$ 02-setup.py
✓ alice@example.com added with org role AI_GATEWAY
✓ bob@example.com added with org role AI_GATEWAY
✓ gateway config: project llm-observability · mode FULL
✓ provider credential anthropic-lab created: status ENABLED, shown in the UI as sk-ant...<last 4>
✓ key alice-laptop (user, by alice) sk-lf-7338… metadata {'team': 'platform', 'cost_center': '1001'}
✓ key bob-laptop (user, by bob) sk-lf-dd9d… metadata {'team': 'data', 'cost_center': '2002'}
✓ key checkout-service (serviceAccount, by owner) sk-lf-7043… metadata {'team': 'payments', 'cost_center': '3003'}
✓ GET /anthropic/v1/models with alice's key: HTTP 200, 15 models, e.g. ['anthropic-lab:claude-fable-5', 'anthropic-lab:claude-fable-5-1', 'anthropic-lab:claude-fable-5-2', 'anthropic-lab:claude-haiku-4-5-20251001']
$ 03-calls.py
✓ s1-sdk-basic         HTTP 200 claude-haiku-4-5-20251001 {'input': 15, 'output': 5} trace 174a3886b4bc7cf1b07f5af4024729d4 'pong'
✓ s2-sdk-stream        HTTP 200 claude-haiku-4-5-20251001 {'input': 15, 'output': 5} trace 5af24f14caf6d964943b82d164281eca 'pong'
✓ s3-user-key-override HTTP 200 claude-haiku-4-5-20251001 {'input': 15, 'output': 5} trace 980b2ad2a29d0db79faade6884b8b4b5 'pong'
✓ s4-service-end-user  HTTP 200 claude-haiku-4-5-20251001 {'input': 15, 'output': 5} trace 680d2b46043cf2598fea44ff7bfa6c43 'pong'
✓ s5-service-default   HTTP 200 claude-haiku-4-5-20251001 {'input': 15, 'output': 5} trace 6fb3e65c53aead9047cb923c7d58133c 'pong'
✓ s6-sdk-traceparent   HTTP 200 claude-haiku-4-5-20251001 {'input': 15, 'output': 5} trace eea702fcb5e1a1ae9104e9b51f38b4e6 'pong'
✓ s7-claude-code      exit 0 (2.1.330 (Claude Code)) 'hello gateway'
→ run a7b771ce recorded in .run/state.json — next: 04-controls.py, then 05-check.py
$ 04-controls.py
A allowlist   listed ['anthropic-lab:claude-haiku-4-5-20251001'] · dated 200 · alias 403 · prefixed 200 · other 403 · after reset 200
B expiry      before 200 · 401 reached True 0.1 s after expiresAt (1 calls)
C revocation  before [200, 200] · 401 reached True 0.0 s after revoke (1 calls)
D role change before 200 · VIEWER → 403 after 0.0 s · key rows left 1 · back to AI_GATEWAY: old key 200 · new key 200
E USAGE mode  HTTP 200 trace 0b017a67967643495c4a68f09a5903bb (mode back to FULL)
· AI Gateway role → createConnection: {'allowed': False, 'status': 403, 'code': 'FORBIDDEN'}
→ recorded in .run/state.json — next: 05-check.py
$ 05-check.py
── run a7b771ce · Langfuse 4.88.0
PASS  s1 Anthropic SDK through the gateway answers like Anthropic  — HTTP 200, 'pong', provider header anthropic, Anthropic request-id req_011ChXWpCrzyHaHS2A3j4Das
PASS  s1 response header langfuse-trace-id points at a stored generation  — trace 174a3886b4bc7cf1b07f5af4024729d4
PASS  s1 generation: API format as name, the provider's dated model  — anthropic.messages · claude-haiku-4-5-20251001 (requested claude-haiku-4-5)
PASS  s1 usage and cost recorded  — usage {'cache_read_input_tokens': 0, 'input_tokens': 15, 'output_tokens': 5, 'input_cache_creation_5m': 0, 'input_cache_creation_1h': 0, 'total': 20} · cost total 4e-05 USD
PASS  s1 FULL mode stores input and output  — input {"messages":[{"role":"user","content":"Reply with exactly one word: po…
PASS  s1 user key → trace user is the key owner  — user alice@example.com · source api_key_owner
PASS  s1 key name and key metadata on the generation  — key alice-laptop · team platform · cost_center 1001
PASS  s2 streamed call: output and time to first token recorded  — start 2026-11-29 16:13:08.561000 · first token 2026-11-29 16:13:08.861000
PASS  s3 user key ignores langfuse-user-id: mallory@example.com  — user bob@example.com
PASS  s4 service account key + langfuse-user-id → end user  — user end-user-42 · source client
PASS  s4 session, environment, tags and trace name from headers  — checkout-a7b771ce · production · ['checkout', 'beta'] · checkout-summary
PASS  s4 request metadata next to the key's own metadata  — order A-1001 · region kr · cost_center 3003
PASS  s5 service account key without headers → key name as user  — user checkout-service
PASS  s6 gateway reuses the app's trace ID from traceparent  — gateway eea702fcb5e1a1ae9104e9b51f38b4e6 · app eea702fcb5e1a1ae9104e9b51f38b4e6
PASS  s6 generation is a child of the app's span  — parent 338bcd06cd75ba18 · app span 338bcd06cd75ba18
PASS  s6 the app's own span is in the same trace  — {'name': 'checkout-request', 'service_name': 'checkout-app'}
PASS  s7 claude -p through the gateway  — 2.1.330 (Claude Code) · exit 0 · 'hello gateway'
PASS  s7 Claude Code calls: session claude-code:<id>, agent.name claude-code, user = key owner  — 1 generations · 1 traces · 1 session · models ['claude-haiku-4-5-20251001'] · input tokens [10] · claude-cli/2.1.330 (external, sdk-cli)
PASS  cost per user, key and model from events_full (one GROUP BY)  — 7 groups
        alice@example.com      alice-laptop     platform  claude-haiku-4-5-20251001     19 calls  0.028198 USD
        bob@example.com        bob-laptop       data      claude-haiku-4-5-20251001     15 calls  0.000222 USD
        bob@example.com        bob-temp         data      claude-haiku-4-5-20251001      8 calls  0.000104 USD
        alice@example.com      alice-short      platform  claude-haiku-4-5-20251001      4 calls  0.000052 USD
                               checkout-service payments  claude-haiku-4-5-20251001      1 calls  0.000040 USD
        checkout-service       checkout-service payments  claude-haiku-4-5-20251001      1 calls  0.000040 USD
        end-user-42            checkout-service payments  claude-haiku-4-5-20251001      1 calls  0.000040 USD
PASS  provider key is stored encrypted in Postgres (gateway_ai_connections)  — UI shows sk-ant...<last 4> · stored value 270 chars
PASS  gateway keys are not stored in plain text (pg_dump of api_keys)  — 47 lines searched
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
PASS  v2 observations API returns the s1 generation  — HTTP 200 · [('GENERATION', 'anthropic.messages', '01ad956af84738af')]
── 34 PASS · 0 FAIL · 2 INFO
```

The first two runs of 04 on this stack polled bob's key for 401 after the role change and stopped at their poll limit (60 s, then 90 s and 120 s): the key had been refused with **403** from the first call on, which a direct probe confirmed (403 at 0, 5, … 147 s; 200 again once the role was back). 04 now polls for the first non-200; the run above is the one with that fix.

## 16 and 17

```text
$ 16-budgets.py
· UI: {"ready":["admin","alice","bob"]}
b1 key budget 0.0001 on alice-laptop (spent 0.028198 before): [200, 200, 200, 429] · counter 0.00012
b2 6 concurrent on a 0.00003 budget: [200, 200, 200, 200, 200, 200] · next 429 · counter 0.00024
b3 stream dropped after ['message_start', 'content_block_start', 'ping', 'content_block_delta']: counter 2.6e-05 · after a full stream 0.000147
b4 user budget 0.00008 on bob: [('bob-laptop', 200), ('bob-desk', 200), ('bob-laptop', 429)] · after [('bob-laptop', 429), ('bob-desk', 429)]
b5 alice_user_budget_self: FORBIDDEN · alice_set_default: FORBIDDEN · alice_budget_on_bobs_key: NOT_FOUND · owner_sets_alice_key: ok · alice_changes_owner_budget: FORBIDDEN · alice_removes_owner_budget: FORBIDDEN
b6 key default 0.00005: checkout-service [200, 200, 429] · with its own budget 200
b7 user default daily 0.00005: carol [200, 200, 429] · default removed → 200 · TTLs [27499]
b8 NONE mode: True · calls [200, 200]
b9 Redis down: with budget [503, 503, 503] ([207, 517, 530] ms) · without 200 · up again [200, 200]
b10 per call $0.00002000, budgets $0.0000222222: warn 200 nowarn 200 · new emails [('Gateway key "alice-warn" reached 85% of its budget in "ClickHouse Workshop"', ['alice-warn']), ('Gateway key "alice-warn" reached 85% of its budget in "ClickHouse Workshop"', ['alice-warn'])] · alerts [{'spend_limit_id': 'cmx226onu004grx07au9qmpmf', 'type': 'WARNING', 'threshold_percent': 85}]
b11 bob before {'bob-laptop': 429, 'bob-desk': 429} · alice resets bob: FORBIDDEN → bob 429 · admin resets in UI → bob [200, 200] · alice-laptop 429 → reset by alice → 200
b12 org budget: alice FORBIDDEN · calls [('checkout-service', 200), ('no-budget-service', 429), ('no-budget-service', 429)] · removed → 200
b13 17 emails: ['admin@example.com'] Organization "ClickHouse Workshop" reached its budget; ['admin@example.com'] Gateway user "Bob" reached its budget in "ClickHouse Workshop"; ['bob@example.com'] Gateway user "Bob" reached its budget in "ClickHouse Workshop"; ['admin@example.com'] Gateway key "alice-warn" reached 85% of its budget in "ClickHouse Workshop"; ['alice@example.com'] Gateway key "alice-warn" reached 85% of its budget in "ClickHouse Workshop"; ['admin@example.com'] Gateway user "Carol" reached its budget in "ClickHouse Workshop"; ['carol@example.com'] Gateway user "Carol" reached its budget in "ClickHouse Workshop"; ['carol@example.com'] Workshop Admin invited you to join the "ClickHouse Workshop" organization on Langfuse; ['admin@example.com'] Gateway key "checkout-service" reached its budget in "ClickHouse Workshop"; ['admin@example.com'] Gateway user "Bob" reached its budget in "ClickHouse Workshop"; ['bob@example.com'] Gateway user "Bob" reached its budget in "ClickHouse Workshop"; ['admin@example.com'] Gateway key "alice-burst" reached its budget in "ClickHouse Workshop"
✅ results in labs/v4/ai-gateway/results/budgets (steps.md, 16-budgets.json, screens/); next: 17-budgets-check.py
$ 17-budgets-check.py
PASS  b1 spend before the budget does not count  — $0.028198 before, first call 200
PASS  b1 calls until 429, and the key stays blocked  — [200, 200, 200, 429] · then 429
PASS  b1 the counter passed the budget at the block (overrun)  — $0.000120 on $0.0001
PASS  b2 concurrent calls all pass the check (soft limit)  — [200, 200, 200, 200, 200, 200]
PASS  b2 the next call is blocked  — next 429 · counter $0.000240 on $3e-05
INFO  b3 a stream dropped after the first delta  — HTTP 200 · events ['message_start', 'content_block_start', 'ping', 'content_block_delta'] · counted $0.000026
PASS  b3 a complete stream adds its cost  — $0.000147
PASS  b4 one user budget counts across both of bob's keys  — [('bob-laptop', 200), ('bob-desk', 200), ('bob-laptop', 429)]
PASS  b4 after the block both keys get 429  — [('bob-desk', 429), ('bob-laptop', 429)]
PASS  b5 alice user budget self: refused  — FORBIDDEN Forbidden, user does not have access to this resource or action
PASS  b5 alice set default: refused  — FORBIDDEN Forbidden, user does not have access to this resource or action
PASS  b5 alice changes owner budget: refused  — FORBIDDEN A gateway admin set this key's spend budget, so only an admin can change it.
PASS  b5 alice removes owner budget: refused  — FORBIDDEN A gateway admin set this key's spend budget, so only an admin can change it.
PASS  b5 alice budget on bob's key: refused  — NOT_FOUND Gateway key not found
PASS  b5 the owner may change the budget alice set; it stays as the owner set it  — $0.02
PASS  b6 a key without a budget hits the key default  — [200, 200, 429]
PASS  b6 an own budget replaces the default  — 200
PASS  b7 a new member hits the daily user default  — [200, 200, 429]
PASS  b7 removing the default lifts it at once  — 200
PASS  b7 daily counters expire (TTL at most a day plus 10 minutes)  — [27499]
INFO  b8 ingestion mode NONE on a key with a budget  — calls [200, 200] · counter $0.000147 → $0.000147
PASS  b9 Redis down: a key with a budget gets 503  — [503, 503, 503] in [207, 517, 530] ms
PASS  b9 Redis down: a key without a budget still works  — 200
PASS  b9 Redis back: calls work and counters survived (AOF)  — [200, 200] · b1 counter $0.000120
PASS  b10 one call past 85 % on a budget with 85/95/100 emails a warning  — 90% · alerts [{'spend_limit_id': 'cmx226onu004grx07au9qmpmf', 'threshold_percent': 85, 'type': 'WARNING'}] · [(['admin@example.com'], 'Gateway key "alice-warn" reached 85% of its budget in "ClickHouse Workshop"'), (['alice@example.com'], 'Gateway key "alice-warn" reached 85% of its budget in "ClickHouse Workshop"')]
PASS  b10 the same spend on a budget with only 100 % emails nothing  — 90% · flags [] · emails 0
PASS  b11 a member may not reset a user budget; bob stays blocked  — FORBIDDEN · bob 429
PASS  b11 the owner's reset starts counting afresh, keeps the limit, and bob calls again  — 2026-11-29T16:30:53.736 → 2026-11-29T16:34:26.994 · $8e-05 · [200, 200]
PASS  b11 a member resets a budget she set on her own key  — 429 → 200
PASS  b12 a member may not set the organization budget  — FORBIDDEN
PASS  b12 the organization budget blocks a key with no budget of its own; removing it lifts it  — [('checkout-service', 200), ('no-budget-service', 429), ('no-budget-service', 429)] · rate_limit_error This organization has spent $0.00 of its $0.00 total budget. An · removed → 200
PASS  b13 limit emails reached Mailpit  — 17 emails · 5 alert rows
PASS  every step has its screenshots, for admin, alice, bob, carol and Mailpit  — 81 shots in 14 steps · missing []
PASS  every UI step worked (no fallback to tRPC)  — []
PASS  no step without a screenshot  — []
── 33 PASS · 0 FAIL · 2 INFO
$ FAULT=1 17-budgets-check.py
FAIL  b1 calls until 429, and the key stays blocked  — [200, 200, 200, 429] · then 200
FAIL  b10 one call past 85 % on a budget with 85/95/100 emails a warning  — 90% · alerts [{'spend_limit_id': 'cmx226onu004grx07au9qmpmf', 'threshold_percent': 85, 'type': 'WARNING'}] · []
FAIL  b11 the owner's reset starts counting afresh, keeps the limit, and bob calls again  — 2026-11-29T16:30:53.736 → 2026-11-29T16:30:53.736 · $8e-05 · [200, 200]
FAIL  every step has its screenshots, for admin, alice, bob, carol and Mailpit  — 81 shots in 14 steps · missing ['missing.jpg']
── 29 PASS · 4 FAIL · 2 INFO (FAULT=1)
```

Per step, what was done and what each account's UI showed: [steps.md](steps.md); the recorded values: [16-budgets.json](16-budgets.json).
