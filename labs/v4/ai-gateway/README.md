# Langfuse AI Gateway (beta) next to self-hosted Langfuse v4: real Anthropic calls, per-person keys, cost per user, key and model

[English](#english) | [한국어](#한국어)

---

## English

**Verified end to end on 2026-11-05** with **Langfuse v4.75.0 web and worker / `langfuse/ai-gateway` 4.75.0 / SDK 4.17.0 / CH 26.8.22.13** (its own compose project on the `_base/` compose file, `events_only` mode), **real calls to the Anthropic API** with Claude Haiku 4.5 (`claude-haiku-4-5-20251001`), Anthropic Python SDK 1.12.1, Claude Code 2.1.220, Docker 29.9.2, Compose v5.6.1, Python 3.12.14: [05-check.py](05-check.py) passed 34 checks (2 INFO); with an injected fault (a service forgets `langfuse-user-id`, an app forgets `traceparent`) 3 of them failed. [06-ee-audit.sh](06-ee-audit.sh) found no audit record without a licence, and `create` and `delete` in Postgres `audit_logs` with the Enterprise licence. Log: [lab-output.md](lab-output.md). All model calls of the run cost 0.04006 USD (16 generations; 0.0397 of it one Claude Code call), as Langfuse priced them.

**Compared with LiteLLM Proxy, verified end to end on 2026-11-05** in a second run from deleted volumes: 01–05 again (05: 34 PASS, 2 INFO) and steps 07–10 with **LiteLLM Proxy v1.108.0** (`ghcr.io/berriai/litellm:v1.108.0`) on the same Langfuse project, Anthropic key, people and key metadata: [10-compare-check.py](10-compare-check.py) passed 17 checks (7 INFO); with an injected fault (a service forgets `x-litellm-end-user-id`, an app forgets `traceparent`) 2 of them failed. 06 was not re-run in the second run. Model calls of the second run: gateway 0.040 USD, LiteLLM 0.014 USD. See [Compared with LiteLLM Proxy](#compared-with-litellm-proxy).

**Follow-ups verified on 2026-11-05** ([#91](https://github.com/litkhai/langfuse-hols/issues/91)): LiteLLM in front of the gateway ([12-chain-check.py](12-chain-check.py) 6 PASS, 2 INFO; a wrong upstream key fails 5), the gateway through the Helm chart 2.2.3 on kind with Traefik TLS and two replicas ([14-helm-check.py](14-helm-check.py) 15 PASS; one replica fails 2), and the cosign signature of the LiteLLM image (verified; the rotated-out key does not verify). Model calls of the follow-ups: about 0.27 USD at Claude Haiku 4.5 list prices, most of it two 8,000-token streams and four Claude Code calls. See [LiteLLM in front of the gateway](#litellm-in-front-of-the-gateway) and [On Helm with TLS and two replicas](#on-helm-with-tls-and-two-replicas).

**Spend budgets, verified end to end on 2026-11-29** ([#112](https://github.com/litkhai/langfuse-hols/issues/112)) with **Langfuse v4.88.0 web and worker / `langfuse/ai-gateway` 4.88.0 / SDK 4.17.0 / CH 26.8.22.13**, from empty volumes, real Claude Haiku 4.5 calls, Anthropic Python SDK 1.12.1, Claude Code 2.1.330, Docker 29.9.3, Compose v5.7.0, Python 3.12.14, Playwright 1.63.0: 01–05 again on 4.88.0 ([05-check.py](05-check.py) 34 PASS, 2 INFO; its fault run was not repeated), then [16-budgets.py](16-budgets.py) (13 scenarios, 81 screenshots of admin, alice, bob, carol and Mailpit) and [17-budgets-check.py](17-budgets-check.py): 33 PASS, 2 INFO; with injected faults 4 of them failed. Steps 06–15 were not re-run on 4.88.0; their lines above stay as measured on 4.75.0. Model calls of the run: 0.0299 USD (96 generations; 0.0279 of it one Claude Code call), as Langfuse priced them. Log: [results/budgets/run-log.md](results/budgets/run-log.md). See [Spend budgets, measured](#spend-budgets-measured-4880-2026-11-29).

**Steps 01–15 again on 4.88.0, verified end to end on 2026-11-29** ([#128](https://github.com/litkhai/langfuse-hols/issues/128)) with the same versions as the budgets run, from empty volumes, real Claude Haiku 4.5 calls, LiteLLM Proxy v1.108.0 (the 2026-11-05 pin, kept so the comparison stays like for like; its latest release, v1.111.1, was not run): [05-check.py](05-check.py) 34 PASS, 2 INFO, and its fault run 4 FAIL (the three of 2026-11-05, plus the cost GROUP BY, which wants four users: the fault run came first on an empty project and had three). [06-ee-audit.sh](06-ee-audit.sh): no audit record without a licence; with the Enterprise licence `create` and `delete` in Postgres and now also in ClickHouse `audit_logs`. [10-compare-check.py](10-compare-check.py) 19 PASS, 7 INFO (two new checks on the gateway's side: rate limit and a second credential), fault run 2 FAIL. [12-chain-check.py](12-chain-check.py) 6 PASS, 2 INFO, a wrong upstream key 5 FAIL. [14-helm-check.py](14-helm-check.py) on chart 2.3.0 with the image tag 4.88.0 (a new cluster): 16 PASS, 1 INFO (a new check: a spend budget on Helm), on one replica 2 FAIL. New: weekly and monthly budget windows ([19-windows.py](19-windows.py)) and the gateway's counters in a Redis Cluster ([20-redis-cluster.sh](20-redis-cluster.sh)), judged by [21-rerun-check.py](21-rerun-check.py): 21 PASS, 1 INFO, including the weekly rollover measured at 2026-11-30 00:00:56 UTC; with injected faults 5 FAIL. The OpenAI route was not run: the local OpenAI key returned `401` on 2026-11-29. Model calls of the run: 0.155 USD as Langfuse priced them: compose gateway 0.0296 (84 generations), LiteLLM 0.0566 (68, l1–l7 ran three times because two tries stopped in the controls), Helm 0.0685 (35); 0.15 of it five Claude Code calls and one 8,000-token stream. Step log with 171 screenshots of admin, alice and bob after every step: [results/rerun/steps.md](results/rerun/steps.md); output: [results/rerun/run-log.md](results/rerun/run-log.md). See [Again on 4.88.0](#again-on-4880-2026-11-29).

**Guardrails and groups, verified end to end on 2026-12-07** ([#134](https://github.com/litkhai/langfuse-hols/issues/134)) with **Langfuse v4.94.0 web, worker and `langfuse/ai-gateway` 4.94.0 / CH 26.8.22.13** and the Enterprise licence, from empty volumes, real Claude Haiku 4.5 calls, Docker 29.10.1, Compose v5.8.1, Python 3.12.14, Node 26.10.0, Playwright 1.63.0. Steps 01–02 ran again on 4.94.0, then [22-guardrails.py](22-guardrails.py) (12 steps, 30 screenshots of admin, alice and bob), [23-groups.sh](23-groups.sh) (9 steps with the licence, 36 screenshots of admin, alice, bob and carol; one step without it, 4 screenshots) and [24-guardrails-check.py](24-guardrails-check.py): 30 PASS, 5 INFO; with injected faults 4 of them failed. Steps 03–21 were not re-run on 4.94.0; their lines above stay as measured on 4.75.0 and 4.88.0. Model calls of the run: 0.00389 USD for 66 generations (27 of them refused calls, which cost nothing), as Langfuse priced them. Step logs: [results/guardrails/steps.md](results/guardrails/steps.md), [results/groups/steps.md](results/groups/steps.md), [results/groups-nolicence/steps.md](results/groups-nolicence/steps.md); output and checks: [results/run/](results/run/). See [Guardrails, measured](#guardrails-measured-4940-2026-12-07) and [Groups, measured](#groups-for-budgets-and-guardrails-measured-4940-2026-12-07).

The gateway went into public beta with Langfuse v4.75.0 (released 2026-11-04). Apps and coding agents send their OpenAI or Anthropic requests to the gateway with a gateway key; the gateway swaps in the organization's provider key, forwards the request unchanged, and records the call as a Langfuse generation.

### The short answer

| Claim | What the run showed |
|---|---|
| Only the base URL and the API key change | **Yes.** The Anthropic SDK with `base_url=<gateway>/anthropic` and a gateway key got Anthropic's own response (Anthropic `request-id`, dated model, usage), streaming included. `claude -p` worked with `ANTHROPIC_BASE_URL` and `ANTHROPIC_AUTH_TOKEN`. |
| No shared provider keys | **Yes.** The provider key lives once, encrypted, in Postgres (`gateway_ai_connections`); the gateway container has none in its environment; it gets the key from web per request. Gateway keys are Langfuse API keys (`sk-lf-…`) with the role `AI_GATEWAY`, stored hashed. |
| Cost per user, key and model | **Yes.** Every generation carries user, key name, key ID and the key's metadata (`team`, `cost_center`) next to model, usage and cost. One `GROUP BY` over `events_full` gives the table the gateway's Analytics page shows. A user key always records its owner: a `langfuse-user-id` header is ignored. A service account key takes the end user from that header, or falls back to the key name. |
| Tracing for apps you cannot instrument | **Yes, in `FULL` mode:** input and output are stored. **`USAGE` mode** (the default) stores model, usage, cost and latency without input or output. |
| Model allowlist | **Works, by exact ID.** With only `claude-haiku-4-5-20251001` allowed, the model list shows only it and other models get `403`. The alias `claude-haiku-4-5` of the same model **also gets `403`**: the check compares strings. |
| Key expiry, revocation | **Immediate.** An expired key got `401` on the first call after `expiresAt`; a revoked key on the first call after revoke (web evicts it from the resolve cache). |
| Losing gateway access | **Deletes the person's keys.** Changing a member's role to VIEWER made their key fail on the next call, and the key row was gone. Changing the role back does not bring it back; they issue a new key. |
| Losing gateway access, 4.88.0 (2026-11-29) | **Refuses the keys, keeps them.** After the role change to VIEWER the next call got `403 permission_error Gateway access forbidden`; the key row stayed, and once the role was back the same key worked again. |
| Spend budgets, 4.88.0 (2026-11-29) | **Hard stop with `429`, soft at the edge.** Budgets per key, per user, per organization, and defaults for keys and users; a call that starts under the budget completes, so spend passes it by up to the calls in flight. Email alerts at 85, 95 and 100 %, Reset budget, and `503` for budgeted keys when the gateway's Redis is down. |
| Guardrails, 4.94.0 (2026-12-07) | **Regex guardrails work as documented, with one trap.** REDACT reached the model, the caller and the trace as `[REDACTED]`; BLOCK refused in about 20 ms with `400`; LOG passed and flagged; an output guardrail refused JSON and streams. Only admins create them. A request refused by BLOCK alone **keeps the secret in its trace input**. The decision model needs an OpenAI or Vercel connection. |
| Groups, 4.94.0 (2026-12-07) | **A group total stops its members and nobody else; a member default counts each member.** A user's own budget replaces a member default but does not lift a group total. Group guardrails reach members only. Managing groups needs the Enterprise licence (`admin-api`); without it, what was set up stays enforced. |
| Audit logging | **Enterprise only on self-hosted.** Without a licence no audit record is written for key creation or revocation; with the licence both are recorded. On Langfuse Cloud the code always writes them (source, not tested here). |
| SDK trace + gateway | **One trace.** With `traceparent` from a Langfuse SDK span, the gateway's generation got the app's trace ID and the app span as its parent. |

### What runs

```mermaid
flowchart LR
  dev["alice, bob<br/>Anthropic SDK, Claude Code<br/>user keys"] -->|"base URL + gateway key"| gw
  svc["checkout-service<br/>service account key<br/>langfuse-* headers, traceparent"] -->|"base URL + gateway key"| gw
  gw["ai-gateway :18480<br/>langfuse/ai-gateway 4.88.0<br/>stateless"] -->|"resolve key<br/>(shared service key)"| web["Langfuse web :13000<br/>4.88.0"]
  web -->|"provider key, ingestion grant"| gw
  gw -->|"x-api-key: provider key"| an["api.anthropic.com"]
  gw -.->|"generation (OTLP, upload token)"| web
  web --> wk["worker"] --> ch["ClickHouse :18423<br/>events_full"]
  web --> pg["Postgres<br/>provider key encrypted<br/>gateway keys hashed"]
```

| File | Does |
|---|---|
| [docker-compose.yml](docker-compose.yml) | Overlay on `_base/docker-compose.yml`: web and worker with the gateway variables, the `ai-gateway` container, host ports 13000 (web), 18480 (gateway), 18423 (ClickHouse HTTP); the other backends publish nothing. Since 2026-11-29 also `gateway-redis` (the gateway's spend counters, `noeviction`, AOF) and `mailpit` (the limit emails, UI on 18025), with SMTP set on web and worker |
| [lib.sh](lib.sh) | `lab_compose`: the `_base` files plus the overlay as compose project `lf-gateway-lab`, Langfuse pinned to 4.94.0 for this project only (4.75.0 until 2026-11-29, 4.88.0 until 2026-12-07) |
| [lablib.py](lablib.py) | NextAuth login and tRPC calls as the UI makes them, ClickHouse and Postgres queries, `.run/state.json`; `add_member` sends `emails: [...]` (4.94.0) or `email` (earlier) |
| [01-up.sh](01-up.sh) | Generates the gateway service key and the ES256 signing key into `.run/` once, starts the project, waits for web `/api/public/health` and gateway `/health`, `/ready` |
| [02-setup.py](02-setup.py) | Admin setup: two developers with the AI Gateway role, ingestion project and `FULL` mode, the Anthropic credential `anthropic-lab`, three gateway keys with metadata |
| [03-calls.py](03-calls.py) | Seven scenarios with real calls (below). `FAULT=1` injects the fault, `SKIP_CLAUDE_CODE=1` leaves out `claude -p` |
| [04-controls.py](04-controls.py) | Allowlist, expiry, revocation, role change, `USAGE` mode, and what the AI Gateway role may not do |
| [05-check.py](05-check.py) | 34 checks against ClickHouse, Postgres, the gateway container and the v2 observations API |
| [06-ee-audit.sh](06-ee-audit.sh) · [06-audit-probe.py](06-audit-probe.py) | Optional: a key created and revoked without and with the Enterprise licence, audit records counted |
| [docker-compose.litellm.yml](docker-compose.litellm.yml) · [litellm-config.yaml](litellm-config.yaml) | LiteLLM Proxy and its Postgres in the same project, behind the profile `litellm` (host port 18440); models `claude-haiku-4-5`, `claude-haiku-4-5-20251001` and `haiku-broken` (a rejected key, for the fallback), callback `langfuse_otel` |
| [07-litellm-up.sh](07-litellm-up.sh) | Generates LiteLLM's master and salt keys into `.run/` once and starts it |
| [08-litellm-setup.py](08-litellm-setup.py) | The same people and keys on LiteLLM: internal users alice and bob, team `payments`, keys `alice-laptop`, `bob-laptop`, service account key `checkout-service`, same metadata |
| [09-litellm-calls.py](09-litellm-calls.py) | The seven calls against LiteLLM (l1–l7), then model restriction, expiry, key delete, user delete, spend cap, rate limit, fallback, and latency against a direct call. `FAULT=1` injects the fault |
| [10-compare-check.py](10-compare-check.py) | 17 checks (19 since 2026-11-29: the gateway's rate limit and a second credential) on LiteLLM's side (its generations in Langfuse, its database and container) plus INFO rows for the comparison |
| [11-chain.py](11-chain.py) · [12-chain-check.py](12-chain-check.py) | LiteLLM's model `haiku-via-gateway` calls the gateway with a gateway service account key; plain call, client headers, spend cap, fallback; 12 pairs each LiteLLM generation with the gateway's and checks both |
| [helm/](helm/) | `kind-config.yaml` (one node, 443 → 127.0.0.1:18443), `values.yaml` (chart values: gateway on, 2 replicas, Traefik Ingress with TLS, small resources), `traefik-values.yaml` (620 s timeouts) |
| [13-helm-up.sh](13-helm-up.sh) | kind cluster `lf-gateway-helm`, cert-manager v1.20.2, clickhouse-operator 0.0.8, Traefik 42.3.0, a self-signed CA, secrets into `.run/`, chart 2.2.3 (since 2026-11-29: chart 2.3.0 with the image tag 4.88.0); restarts the worker once if it missed the default model prices |
| [14-helm-check.py](14-helm-check.py) | 15 checks (since 2026-11-29 also a spend budget on Helm): what the chart deployed, TLS with and without the CA, SDK and Claude Code over HTTPS, pricing, a stream whose pod is deleted, a rolling restart, a pod deleted under traffic. `FAULT=1` runs on one replica |
| [15-helm-down.sh](15-helm-down.sh) | Deletes the kind cluster; `--purge` also removes its secrets, CA and state in `.run/` |
| [16-budgets.py](16-budgets.py) · [16-screens.mjs](16-screens.mjs) | Spend budgets with real calls, b1–b13 (below); 16-screens.mjs keeps admin, alice, bob and carol signed in (Playwright) and shoots each step, and clicks Edit budget, Reset budget and Show traces. Writes [results/budgets/](results/budgets/) |
| [17-budgets-check.py](17-budgets-check.py) | 33 checks on the recorded results (a positive and a negative per scenario where it has both, the screenshots present). `FAULT=1` injects four faults |
| [18-screens.py](18-screens.py) | After a step of 01–15: admin, alice and bob look at the gateway pages and the project's traces on a freshly loaded page (16-screens.mjs), and the step's printed result lines go into [results/rerun/steps.md](results/rerun/steps.md) |
| [19-windows.py](19-windows.py) | Weekly and monthly key budgets (w1–w3), and a weekly key blocked before a Monday 00:00 UTC; `19-windows.py rollover` after it (w4) |
| [docker-compose.redis-cluster.yml](docker-compose.redis-cluster.yml) · [20-redis-cluster.sh](20-redis-cluster.sh) · [20-redis-cluster.py](20-redis-cluster.py) | Three Redis Cluster nodes (`RC=1` adds the overlay); the gateway first on the node list without cluster mode (it must refuse to start), then on the cluster: a budget, where the counter lands, a node down; back to `gateway-redis` at the end |
| [21-rerun-check.py](21-rerun-check.py) | Checks on 19 and 20, a positive and a negative per scenario where it has both. `FAULT=1` injects four faults |
| [steps.py](steps.py) | Shared by 22 and 23: the step log (UTC time, account, action, exact message, screenshots), gateway calls that keep the trace ID and the time the headers arrived, the generation as `events_full` stored it |
| [22-guardrails.py](22-guardrails.py) | Guardrails with real calls, g01–g12 (below); 16-screens.mjs shoots the Guardrails page, guardrail details and traces for admin, alice and bob |
| [23-groups.sh](23-groups.sh) · [23-groups.py](23-groups.py) | Groups for budgets and guardrails, gr01–gr09, then web and worker without the licence (n01) and back with it |
| [24-guardrails-check.py](24-guardrails-check.py) | Checks on 22 and 23, a positive and a negative per scenario where it has both, INFO for what no document states. `FAULT=1` injects four faults |
| [lab.yaml](lab.yaml) | Publishing keys: a card on the notes site (`web: true`, owner's choice 2026-11-05) |
| [99-down.sh](99-down.sh) | Stops the project; `--purge` also removes its volumes and `.run/` |

| Scenario | Key | What it shows |
|---|---|---|
| s1 sdk-basic | alice (user) | Anthropic SDK, only `base_url` and `api_key` changed |
| s2 sdk-stream | alice (user) | `stream=True`, model ID with the credential prefix `anthropic-lab:` |
| s3 user-key-override | bob (user) | `langfuse-user-id: mallory@example.com` is ignored for a user key |
| s4 service-end-user | checkout-service | end user, session, environment, tags, metadata and trace name from `langfuse-*` headers |
| s5 service-default | checkout-service | no headers: the key name becomes the user |
| s6 sdk-traceparent | checkout-service | a Langfuse SDK span injects `traceparent`; the generation joins that trace |
| s7 claude-code | alice (user) | `claude -p` with `ANTHROPIC_BASE_URL` and `ANTHROPIC_AUTH_TOKEN`, a fresh `CLAUDE_CONFIG_DIR` |

### Run

Needs `ANTHROPIC_API_KEY` in `_base/.env` (or `LF_ENV_FILE`): the gateway always calls `api.anthropic.com` and `api.openai.com`, so there is no mock. The calls use `max_tokens` 10 or less.

```bash
labs/v4/ai-gateway/01-up.sh
.venv-v4/bin/python labs/v4/ai-gateway/02-setup.py
.venv-v4/bin/python labs/v4/ai-gateway/03-calls.py
.venv-v4/bin/python labs/v4/ai-gateway/04-controls.py
.venv-v4/bin/python labs/v4/ai-gateway/05-check.py
PLAYWRIGHT=<path of playwright's index.mjs> .venv-v4/bin/python labs/v4/ai-gateway/16-budgets.py   # budgets, after 01–05; SCREENS=0 without screenshots
.venv-v4/bin/python labs/v4/ai-gateway/17-budgets-check.py
labs/v4/ai-gateway/06-ee-audit.sh                    # optional: needs LANGFUSE_EE_LICENSE_KEY
PLAYWRIGHT=<path> .venv-v4/bin/python labs/v4/ai-gateway/22-guardrails.py   # guardrails, after 01 (EE=1) and 02
PLAYWRIGHT=<path> labs/v4/ai-gateway/23-groups.sh    # groups: needs LANGFUSE_EE_LICENSE_KEY; restarts web and worker twice
.venv-v4/bin/python labs/v4/ai-gateway/24-guardrails-check.py
labs/v4/ai-gateway/07-litellm-up.sh                  # LiteLLM comparison, after 01–05
.venv-v4/bin/python labs/v4/ai-gateway/08-litellm-setup.py
.venv-v4/bin/python labs/v4/ai-gateway/09-litellm-calls.py
.venv-v4/bin/python labs/v4/ai-gateway/10-compare-check.py
.venv-v4/bin/python labs/v4/ai-gateway/11-chain.py      # LiteLLM in front of the gateway, after 07–08
.venv-v4/bin/python labs/v4/ai-gateway/12-chain-check.py
labs/v4/ai-gateway/13-helm-up.sh                     # Helm on kind; independent of the compose project
.venv-v4/bin/python labs/v4/ai-gateway/14-helm-check.py
labs/v4/ai-gateway/15-helm-down.sh                   # --purge also removes the Helm secrets and CA
labs/v4/ai-gateway/99-down.sh                        # --purge removes the volumes and .run/
```

The UI is at http://localhost:13000 (the headless-init user of `_base/.env`): **Organization settings → AI Gateway** has Setup, Models, Gateway keys and Analytics. `LF_ENV_FILE=<path>` points the scripts at another clone's `_base/.env`. The shared stack on :3000 can keep running; this project shares nothing with it.

### Self-hosting: what the gateway needs

- **Langfuse ≥ 4.75.0** for web and gateway, the same version for both. Not in `legacy` write mode: gateway generations are stored only in the v4 tables.
- **On web:** `LANGFUSE_AI_GATEWAY_DEPLOYED=true` (otherwise the UI says the gateway is not deployed), `LANGFUSE_AI_GATEWAY_PUBLIC_URL` (shown in the UI and the setup snippets), `LANGFUSE_AI_GATEWAY_SERVICE_KEY`, `LANGFUSE_AI_GATEWAY_JWT_PRIVATE_KEY` (ES256 PEM; `openssl ecparam -name prime256v1 -genkey -noout`), and `ENCRYPTION_KEY`, which encrypts the provider keys. Changing it makes stored provider keys unreadable.
- **On the gateway:** `LANGFUSE_AI_GATEWAY_WEB_URL`, the same service key, and `LANGFUSE_AI_GATEWAY_ALLOW_HTTP_WEB_URL=true` when web is reached over plain http (only on a private network: web's answers carry the provider key).
- **Supported path: the Helm chart** (`langfuse.gateway.enabled: true`, chart after 2.2.0). The Docker Compose file of Langfuse does not ship the gateway; this lab adds it the way the self-hosting page describes for other setups. It ran read-only, with all capabilities dropped and as non-root.
- **TLS:** the gateway does not terminate TLS. Put it behind a proxy or load balancer with timeouts above 120 s (600 s for the longest streams), no response buffering and a 16 MiB body limit. This lab used plain http on localhost; `claude -p` accepted that.
- **Egress:** the gateway and web call the official provider URLs directly and ignore `HTTP(S)_PROXY`. Azure OpenAI, Amazon Bedrock and internal LLM proxies are not supported in the beta.
- **No licence needed** for the gateway itself on a self-hosted instance (it is enabled for every organization unless `LANGFUSE_AI_GATEWAY_ENABLED` says otherwise); the code is under the MIT part of the repository (`ai-gateway/`, `web/src/features/ai-gateway/`).

### What arrives

One generation per model call, named after the API format (`anthropic.messages`), from `service_name = langfuse-ai-gateway`, ingested over OTLP with the gateway key as `ingestion_api_key`. From s4 (FULL mode):

| Field | Value |
|---|---|
| `provided_model_name` | `claude-haiku-4-5-20251001` (requested `claude-haiku-4-5`, kept as `langfuse.gateway.model.requested`) |
| `usage_details` / `cost_details` | input 15, output 5 tokens · 0.000015 + 0.000025 = 0.00004 USD |
| `user_id` · `session_id` · `environment` · `tags` · `trace_name` | `end-user-42` · `checkout-<run>` · `production` · `checkout, beta` · `checkout-summary` |
| `input` / `output` | the request's `messages` and the assistant message with `stop_reason` |
| metadata | `langfuse.gateway.api_key.{id,name}`, `langfuse.gateway.api_key.metadata.{team,cost_center}`, `langfuse.gateway.connection.{id,name,provider}`, `langfuse.gateway.user_id_source` (`api_key_owner`, `client` or `api_key_name`), `langfuse.gateway.ingestion.mode`, `langfuse.gateway.request.id`, `langfuse.gateway.upstream.request.id` (Anthropic's `request-id`), body sizes, status codes, client user agent; the request's own `langfuse-metadata` keys (`order`, `region`) |

Response headers: `langfuse-trace-id`, `langfuse-observation-id`, `langfuse-request-id`, `langfuse-provider`, plus Anthropic's own `request-id`.

Cost per user, key and model, straight from ClickHouse:

```sql
SELECT user_id,
       metadata_values[indexOf(metadata_names, 'langfuse.gateway.api_key.name')]         AS key_name,
       metadata_values[indexOf(metadata_names, 'langfuse.gateway.api_key.metadata.team')] AS team,
       provided_model_name AS model, count() AS calls, round(sum(total_cost), 6) AS cost_usd
FROM events_full FINAL
WHERE project_id = 'llm-observability' AND has(metadata_names, 'langfuse.gateway.api_key.id')
GROUP BY user_id, key_name, team, model
ORDER BY cost_usd DESC
```

| user | key | team | model | calls | cost (USD) |
|---|---|---|---|---:|---:|
| alice@example.com | alice-laptop | platform | claude-haiku-4-5-20251001 | 7 | 0.039835 |
| bob@example.com | bob-laptop | data | claude-haiku-4-5-20251001 | 3 | 0.000066 |
| *(empty)* | checkout-service | payments | claude-haiku-4-5-20251001 | 1 | 0.000040 |
| checkout-service | checkout-service | payments | claude-haiku-4-5-20251001 | 1 | 0.000040 |
| end-user-42 | checkout-service | payments | claude-haiku-4-5-20251001 | 1 | 0.000040 |
| bob@example.com | bob-temp | data | claude-haiku-4-5-20251001 | 2 | 0.000026 |
| alice@example.com | alice-short | platform | claude-haiku-4-5-20251001 | 1 | 0.000013 |

Alice's 0.0398 USD is almost all the single Claude Code call: Claude Code sends a ~119 KB request (system prompt and 24 tool definitions), for which Anthropic reported 31,590 prompt-cache write tokens. The empty user is s6: inside an app's own trace the gateway keeps the user of the app's spans, and that span set none. The same numbers appear on **Organization settings → AI Gateway → Analytics**, which leaves service account keys out of its per-user charts.

### Controls, measured

| Control | Test | Result |
|---|---|---|
| Allowlist | credential allows only `claude-haiku-4-5-20251001` | model list shows only that ID; `claude-haiku-4-5-20251001` and `anthropic-lab:claude-haiku-4-5-20251001` → 200; `claude-sonnet-4-5-20250929` → **403** `permission_error: Model is not allowed for this provider connection`; the alias `claude-haiku-4-5` → **403** as well; after *Enable all* the alias → 200 |
| Expiry | user key with `expiresAt` = creation + 40 s | 200 before; **401** on the first call after `expiresAt` (0.1 s later) |
| Revocation | key used twice (cached lookup), then revoked | **401** on the first call after revoke |
| Role change | bob AI_GATEWAY → VIEWER → AI_GATEWAY | 401 on the next call; his key row was **deleted**; after the role came back the old key stayed 401 and a newly issued key → 200 |
| Role change, 4.88.0 (2026-11-29) | the same | **403** `permission_error Gateway access forbidden` on the next call (0.0 s); the key row **stays**; after the role came back the old key → 200, a new key → 200 |
| Ingestion mode | one call in `USAGE` | usage and cost recorded, `input` and `output` empty, `langfuse.gateway.ingestion.mode = usage` |
| Role scope | a member with the AI Gateway role calls `createConnection` | **403 FORBIDDEN** |
| Audit log | create + revoke a key, without and with the EE licence | none without; `create`, `delete` in Postgres `audit_logs` with it |

Expiry, revocation and the role change did not wait for the 60 s resolve cache: web evicts the key on revoke and on the role change, and caps a cached lookup at the key's `expiresAt`. Config and credential changes evict the organization's entries too. A role change only stops the key because Langfuse deletes it.

On 4.88.0 the role change keeps the user's keys (langfuse/langfuse#20067: "Role downgrades keep user-bound keys") and refuses them on the next call with 403 instead of 401. The first two 04 runs on 4.88.0 polled for 401 and so reported the key as stopping only at their poll limits (60.5 and 90.6 s); a direct probe showed 403 from the first call on, and 04 now polls for the first non-200.

### Spend budgets, measured (4.88.0, 2026-11-29)

Budgets came with 4.83.0 (per key, per user, a Budgets page, defaults for keys and users) and grew up to 4.88.0: an organization budget (4.84.0, langfuse/langfuse#20460), email alerts at 85, 95 and 100 % of a budget (4.84.0, #20605), the reset period defaulting to *Never* (#20623), *Show traces* in the Budgets table (4.86.0, #20805) and *Reset budget* (4.87.0, #20735). Steps 16 and 17 run all of it with real calls. One call (15 input tokens, up to 5 output) counted 0.00004 USD, so the budgets are tiny.

What it needs on a self-hosted instance: a Redis of the gateway's own for the spend counters (`LANGFUSE_AI_GATEWAY_REDIS_URL`; here `gateway-redis` with `noeviction` and AOF, as the gateway README asks, since total counters never expire), and `SMTP_CONNECTION_URL` plus `EMAIL_FROM_ADDRESS` on web and worker for the emails (here Mailpit). The Budgets page is under **AI Gateway → Budgets**; admins see a Users and an API keys tab and the organization budget, members only their own keys.

| Step | What was done | Result |
|---|---|---|
| b1 key budget | alice puts a total budget of $0.0001 on alice-laptop, which had already spent $0.0282 | spend before the budget does not count; 200, 200, 200, then **429** `rate_limit_error This API key has spent $0.00 of its $0.00 total budget`; the counter stood at $0.00012, one call past the budget |
| b2 concurrent | six calls at once on a $0.00003 budget (about one call) | all six 200, the next 429; the counter reached $0.00024, eight times the budget: the check runs before a call, spend is added after it |
| b3 dropped stream | a stream closed after its first `content_block_delta`, then a complete one | the dropped stream counted $0.000026 (Anthropic reports input usage in `message_start`); the complete stream added its full cost |
| b4 user budget | the admin gives bob a total of $0.00008; bob alternates his two keys | 200 on bob-laptop, 200 on bob-desk, then 429 on both: `This key's user has spent…` |
| b5 who sets what | alice, AI Gateway role | a user budget on herself and a key default: `FORBIDDEN`; a budget on bob's key: `NOT_FOUND`; once the admin changed the budget on her key, changing or removing it: `FORBIDDEN` "A gateway admin set this key's spend budget, so only an admin can change it." |
| b6 key default | the admin sets a key default of $0.00005 | checkout-service (no budget of its own) 200, 200, 429; its own budget of $0.01 replaces the default: 200 |
| b7 user default | a daily user default of $0.00005; carol joins | 200, 200, 429 "The budget resets at 2026-11-30T00:00:00Z"; the counter's TTL was 27,499 s, to midnight UTC plus 10 minutes; removing the default: 200 at once |
| b8 `NONE` mode | two calls on a key with a $0.02 budget | 200, 200; the key's counter did not change ($0.000147 before and after) |
| b9 Redis down | `gateway-redis` stopped | a key with a budget: **503** `overloaded_error Gateway temporarily unavailable` in 207–530 ms; a key without one: 200; after the restart 200 and the counters still there (AOF) |
| b10 alerts | two keys with the same budget ($0.0000222), alerts at 85/95/100 % on one and 100 % only on the other; one call each, 90 % of the budget | 85/95/100: a `WARNING` row at 85 % and two emails, *Gateway key "alice-warn" reached 85% of its budget*, to alice and the owner; 100 % only: no alert, no email |
| b11 reset | alice tries to reset bob's user budget; the admin clicks **Reset budget** on Bob; alice resets her own key | alice: `FORBIDDEN`, bob still 429; the admin's reset moved `counting_started_at` (16:30:53 → 16:34:26 UTC), kept the limit, and bob got 200 on both keys; alice's own key went from 429 to 200 |
| b12 organization budget | alice tries; the admin sets a total of $0.00002 | alice `FORBIDDEN`; checkout-service 200, then no-budget-service (no budget of its own) 429 "This organization has spent…"; removing it: 200 |
| b13 emails | Mailpit | 17 emails: one per blocked key, user and the organization (to the key's owner or the user, and to the owner), the 85 % warning, three invitations; bob got a second limit email after the reset, when he reached the budget again |

![Budgets, Users tab: Bob's budget reached (dot); the UI rounds to whole dollars, so the lab's budgets read $0 / $0](results/budgets/screens/053-b11-alice-may-not-reset-admin-users.jpg)

![Edit key budget: reset period Never, email alerts at 85, 95 and 100 %](results/budgets/screens/051-b10-thresholds-alice-edit-dialog.jpg)

![Reset user budget?, opened from the row menu (captured again after the run and cancelled: the run's capture caught it fading in)](results/budgets/screens/083-b11-reset-dialog-recaptured-admin-reset-dialog.jpg)

![The 85 % warning in Mailpit](results/budgets/screens/070-b13-mailpit-mailpit-message-1.jpg)

Every step was looked at by every account on a freshly loaded page; the step log [results/budgets/steps.md](results/budgets/steps.md) lists each screenshot with the table rows the page showed, and [16-budgets.json](results/budgets/16-budgets.json) has the values the checks read. The UI and the `429` message round to cents or dollars, so they show these sub-cent budgets as `$0 / $0`; the counters in Redis and the Postgres rows carry the exact values.

Not run: weekly and monthly windows, a Redis Cluster, the `gateway.spend.usd` metric, budgets on OpenAI calls (later on 2026-11-29 the windows and a Redis Cluster ran: [Again on 4.88.0](#again-on-4880-2026-11-29)). Changes merged after the 4.88.0 release (langfuse/langfuse#21074, #21084) are not in it and were not tested.

### Again on 4.88.0 (2026-11-29)

Steps 01–15 on Langfuse 4.88.0, plus what the budgets run left out ([#128](https://github.com/litkhai/langfuse-hols/issues/128)). The rows of 2026-11-05 above and below stay as measured on 4.75.0; where 4.88.0 differs it says so here, with the date.

**What changed between 4.75.0 and 4.88.0, measured**

| Question | 4.75.0 (2026-11-05) | 4.88.0 (2026-11-29) |
|---|---|---|
| Role change to VIEWER | the person's user keys are deleted | the key stays and gets `403` from the next call; the same key works again when the role comes back (step 04) |
| Audit records with the Enterprise licence | `create`, `delete` in Postgres `audit_logs` | the same in Postgres and in ClickHouse `audit_logs` (step 06) |
| A second credential whose key the provider rejects | not tried | refused when added: `400 Provider connection test failed` (step 09) |
| Rate limit on a self-hosted instance | none | none: 12 back-to-back calls on one key in 4.2 s, all `200` (step 09) |
| Latency, median of 5 after a warm-up, same host | gateway 526 ms, LiteLLM 547 ms, direct 610 ms | gateway 335 ms, LiteLLM 339 ms, direct 372 ms; the 4 ms between the gateways is within noise |

Members with the AI Gateway role saw *Project Not Found* on the project's traces page in every step (the screenshots of alice and bob): the role reaches the gateway pages, not the project.

**Weekly and monthly windows** ([19-windows.py](19-windows.py), budget $0.00006, about one and a half calls, measured 22:22–22:24 UTC on Sunday 2026-11-29)

| Step | What was done | Result |
|---|---|---|
| w1 weekly | alice puts a `WEEKLY` budget on a new key of hers | 200, 200, **429** "…of its $0.00 weekly budget. The budget resets at 2026-11-30T00:00:00Z."; the counter's window starts Monday 2026-11-23 00:00 UTC; its TTL 6,426 s, to 2026-11-30 00:10 UTC (window end plus 10 minutes); the table shows *Resets: Weekly*, *Next reset: in about 2 hours* |
| w2 monthly | the admin puts a `MONTHLY` budget on a new key of bob's | 200, 200, **429** "…monthly budget. The budget resets at 2026-12-01T00:00:00Z."; window from 2026-11-01, TTL 92,811 s (to 2026-12-01 00:10 UTC); *Next reset: in 1 day* |
| w3 switch | alice changes the w1 budget from weekly to monthly, same amount | a new limit row with a new `counting_started_at`, so spend starts again from 0: 200, 200, 429, counted in the monthly window |
| w4 rollover | a second weekly key, blocked at 22:24 UTC; called again after Monday 00:00 UTC, with the monthly key of w2 | at 2026-11-30 00:00:56 UTC the weekly key answered again: 200, 200, then **429** "…resets at 2026-12-07T00:00:00Z."; its spend went to a new counter for the week of 2026-11-30 (TTL 605,344 s) while last week's counter still had 544 s to live; the monthly key stayed **429** "…resets at 2026-12-01T00:00:00Z." |

The gateway computes windows on UTC calendar boundaries: days at midnight, weeks from Monday, months from the 1st (`ai-gateway/src/spend/window.rs` at v4.88.0, read 2026-11-29). The monthly rollover (2026-12-01 00:00 UTC) was not waited for; its window end is read from the counter's key and TTL and from the `429` message.

**Spend counters in a Redis Cluster** ([20-redis-cluster.sh](20-redis-cluster.sh); three masters of `redis:7.2.16`, no replicas, `cluster-require-full-coverage no`, `noeviction`, AOF)

The 4.88.0 gateway takes every node's URL, comma-separated, in `LANGFUSE_AI_GATEWAY_REDIS_URL` with `LANGFUSE_AI_GATEWAY_REDIS_CLUSTER_ENABLED=true` (gateway README at v4.88.0). Its counter keys carry the organization as a hash tag, `gateway-spend:{<org>}:…`.

| Step | What was done | Result |
|---|---|---|
| negative | the node list without `…_CLUSTER_ENABLED` | the gateway exits at once (exit 1): "LANGFUSE_AI_GATEWAY_REDIS_URL lists several nodes; set LANGFUSE_AI_GATEWAY_REDIS_CLUSTER_ENABLED=true" |
| r1 budget | a total budget of $0.00006 on a new key | 200, 200, **429**, as on a single Redis; both counter keys of the organization on one node, in slot 5438, the slot of `{<org>}` |
| r2 that node down | the node holding slot 5438 stopped | the budgeted key **503** `overloaded_error Gateway temporarily unavailable` within 0.6 s; a key without a budget 200 |
| r3 another node down | the first node back, another stopped | the budgeted key 429, 429, 429: judged from its counter, which is on a node that is up |
| r4 all back | every node up | 429; the counter kept its $0.00008 (AOF) |

So one organization's spend is never spread over the cluster: its counters follow one slot, and a cluster helps with many organizations or with failover through replicas (not run here), not with one organization's load.

**Rate limit and fallback against LiteLLM** (step 09 again, LiteLLM v1.108.0)

| Question | Langfuse AI Gateway 4.88.0 | LiteLLM Proxy v1.108.0 |
|---|---|---|
| Rate limit | **none on a self-hosted instance:** 12 calls in 4.2 s, all `200`. 4.88.0 has per-organization request and byte limits per minute, but its `RateLimitService` applies them only when `NEXT_PUBLIC_LANGFUSE_CLOUD_REGION` is set (Langfuse Cloud) and fails open otherwise (`web/src/features/ai-gateway/server/resolve/gatewayRateLimit.ts`, `RateLimitService.ts` at v4.88.0, read 2026-11-29) | `rpm_limit: 2`: `[200, 200, 429]`, as on 2026-11-05 |
| A failing model | **still no fallback setting:** an unknown model gets `404` from the provider, relayed; the gateway resolves one connection per call (`name:model`, else the first connection that allows the model; `gatewayModelRoutingService.ts`), and a second credential with a rejected key cannot be added (`400`) | `fallbacks`: `haiku-broken` answered from `claude-haiku-4-5`, `x-litellm-attempted-fallbacks: 1` |
| Spend cap | key, user, organization and default budgets, `429` (see [Spend budgets, measured](#spend-budgets-measured-4880-2026-11-29)) | `max_budget` 0.00006 USD: call 6 refused with `422 budget_exceeded`, as on 2026-11-05 |

**Helm: chart 2.3.0 with Langfuse 4.88.0** ([14-helm-check.py](14-helm-check.py); kind 0.33.0, cert-manager v1.20.2, clickhouse-operator 0.0.8, Traefik 42.3.0, a new cluster; `langfuse.image.tag: 4.88.0`, since the chart's appVersion is 4.83.0)

| Check | Result (2026-11-29) |
|---|---|
| What the chart deploys | 2 gateway replicas of `docker.langfuse.com/langfuse/ai-gateway:4.88.0`, PDB `maxUnavailable: 1`, `terminationGracePeriodSeconds: 350`, as with 2.2.3 |
| Spend counters | chart 2.3.0 points the gateway at the bundled Valkey (`LANGFUSE_AI_GATEWAY_REDIS_URL` `redis://langfuse-redis:6379`; the chart's validation refuses a Valkey without `noeviction`); a key with a total budget of $0.00006: 200, 200, 429 |
| TLS, SDK and Claude Code over HTTPS | as on 2026-11-05: refused without the CA, 200 with it; `claude -p` needs `NODE_EXTRA_CA_CERTS` |
| The pod serving a stream is deleted | the 8,000-token stream ran 49.5 s more and finished; the pod logged `gateway draining`; the generation was recorded |
| Rolling restart | new pods ready after 16.0 s, old pods gone after 28.6 s |
| A pod deleted under traffic | 20 of 20 `200` |
| One replica (fault run) | 12 of 20 `503` until the new pod was ready |
| Pricing on a first install | the worker again missed the default model prices at start and 13-helm-up.sh restarted it; then each call was priced (0.00004 USD). Seen on all three fresh installs |

### Guardrails, measured (4.94.0, 2026-12-07)

Guardrails reached general availability with 4.89.0 (2026-11-30): regex guardrails with presets for PII, secrets and prompt injection, keyword lists and custom patterns, plus Amazon Bedrock, OpenAI Moderation, Lakera and a decision model. Each one has an action (BLOCK, REDACT or LOG), a scope (the last turn, the entire input, the output, or both) and targets: everyone in the organization, groups, users or API keys. Step 22 runs the regex kinds with real calls. It assigns guardrails to alice's key, to bob as a user and to the whole organization, and looks at every step as admin, alice and bob.

| Step | What was done | Result |
|---|---|---|
| g02 who manages | alice and bob (AI Gateway role) list and create | listing works; creating is `FORBIDDEN` for both. On the page members see the target kind (*Group*, *API key*) of a guardrail that is not theirs, and the name of their own key; the admin sees every name |
| g03 preview | the editor's regex preview on a text with PII and on a Korean text | 4 PII matches (one phone number found twice, as `+1 415 555 0100` and `415 555 0100`) and both Korean words |
| g04 REDACT | `pii-redact` (email and phone presets) on alice's key, last turn | **200**; the model got `contact [REDACTED] or [REDACTED]` and repeated it; the trace input holds `[REDACTED]`; the generation is a `WARNING`, status *Request matched a guardrail*, `guardrails.outcome = redact` |
| g05 scope | a three-turn conversation with the email in the first turn, under LAST_TURN, then ENTIRE_INPUT | LAST_TURN left the first turn unchanged; ENTIRE_INPUT redacted it too, in effect 0.9 s after the update |
| g06 BLOCK | `secrets-block` (GitHub, Anthropic, AWS key presets) for everyone; bob and alice send a generated, fake `ghp_` token | **400** in 19–20 ms, `invalid_request_error Request blocked by guardrail "secrets-block"`; both refused calls are traced (`error.type = guardrail_blocked`). **Bob's trace keeps the token in its input.** Alice's input is empty, `request.input_omitted = guardrail`, because her key also has the REDACT guardrail |
| g07 LOG | `injection-log` (three prompt-injection presets, entire input) for everyone | **200** with the model's answer; the trace is a `WARNING` with `guardrails.outcome = log`; *Flagged requests* counted 5 that day, across all guardrails |
| g08 keywords | `korean-words` (대외비, 극비) on bob as a user | bob **400**; alice, same text, **200**. The docs describe keyword lists as ASCII words; Korean words matched |
| g09 OUTPUT | `output-email` on checkout-service; the model is asked to write an email address | JSON: **400** `Response blocked by guardrail "output-email"` after 588 ms (the model had answered, `upstream.status_code = 200`); a stream: **400** as one HTTP error, no SSE events; a stream without an email: 200 |
| g09 buffering | a 60-number stream with and without the output guardrail | with it, the headers came at 1,014 ms of 1,014 ms: the whole answer is held back and checked; without it, at 520 ms of 1,043 ms. The docs say output guardrails buffer the response |
| g10 decision model | the *Test* button and `create` with the Anthropic connection | both refused: `Selected gateway connection does not support decision models` (only OpenAI and Vercel connections do, `server/provider/registry.ts`) |
| g11 delete | `korean-words` deleted | bob's next call 200, 0.8 s later |
| g12 page | the Guardrails page as every account; three rows clicked | four guardrails with type, scope, action, targets and *Flagged 7d*; clicking a row selects it and filters the chart to it; there is no details page |

![Guardrails page: Flagged requests and the four guardrails of step 22 (admin)](results/guardrails/screens/024-g12-overview-admin-guardrails.jpg)

![The same page as alice: other people's targets show only as their kind](results/guardrails/screens/026-g12-overview-alice-guardrails.jpg)

Every step was looked at on freshly loaded pages; [results/guardrails/steps.md](results/guardrails/steps.md) lists each screenshot with the table rows the page showed, and [22-guardrails.json](results/guardrails/22-guardrails.json) has the values the checks read. The fake tokens are generated per run, never stored in the results, and cut from the step log; the trace screenshots of g06 show them.

**What follows from it** (*recommendation*): put a REDACT guardrail next to every BLOCK guardrail for secrets and PII on the same targets. A request refused by BLOCK alone keeps its input in the trace, so the secret that was refused is still stored in Langfuse.

### Groups for budgets and guardrails, measured (4.94.0, 2026-12-07)

Groups came to the organization settings with 4.93.0 (2026-12-03): created by hand or synced over SCIM, then used as targets of budgets (a total for the whole group, or a default for each member) and of guardrails. Group management needs the `admin-api` entitlement, so on self-hosted it needs the Enterprise licence. Step 23 adds carol as a third member and makes two groups: **platform** = alice, **data** = bob and carol. One call counted 0.00004 USD.

| Step | What was done | Result |
|---|---|---|
| gr02 who manages | alice lists and creates groups | both `FORBIDDEN` |
| gr04 group total | platform gets a total of $0.0002 | alice: 200 five times, then **429** on call 6, `A group this user belongs to has spent $0.00 of its $0.00 total budget`; bob and carol 200. alice may not remove it (`FORBIDDEN`). A user budget of $1 for alice: still **429**. The layers add up: a group total applies even when the user's own budget allows more |
| gr05 member default | data gets a member default of $0.00012 | bob **429** on call 4, `This key's user has spent…` (the message names a user budget, not the group); carol still 200, then 429 on her fourth call: one counter per member. A user budget for bob replaces the default: 200 after 0.5 s |
| gr06 join, leave | data raised to $1; carol joins the spent platform, then leaves | joined: **429** on her first call; left: 200 after 0.7 s |
| gr06b two defaults | carol also in **ops**, member default $0.00004; then out of data | in data ($1) and ops: 200, 200, 200, so the more permissive default wins; in ops only: 429 after 2.6 s |
| gr07 group guardrail | `data-korean-words` (BLOCK, 대외비, 극비) assigned to data | bob and carol **400**; alice is not stopped by it (her 429 is the spent platform total) |
| gr08 lost counter | the platform counter deleted from the gateway's Redis | the limit had counted for minutes, so the gateway started again from zero: 200, counter $0.00004. With `counting_started_at` moved back 31 days in Postgres, the gateway rebuilt the counter from Langfuse: **429** after 52.1 s (10 tries), counter $0.0006 |
| gr09 views | Budgets → Groups, Groups settings, the group spend query | the owner gets daily spend per group (`executeGroupSpendQuery`): platform $0.001857, data $0.001204. The page shows these sub-cent budgets as `$0 / $0 total` |
| n01 without the licence | web and worker restarted without it; groups and budgets kept | every group API refused: `Unauthorized, user does not have access to entitlement: admin-api` (list, create, group budget, group guardrail, the Groups tab of Budgets). The gateway still enforced both: alice **429** (platform total), bob **400** (`data-korean-words`); the Guardrails page (`v4.94.0 OSS`) still lists the group's guardrail |

![Budgets → Groups: platform's total reached (dot), data without a budget yet (admin)](results/groups/screens/006-gr04-group-total-admin-groupbudgets.jpg)

![Without the licence: the group's guardrail still listed and enforced](results/groups-nolicence/screens/003-n01-nolicence-admin-guardrails.jpg)

How the gateway restores a counter: a TOTAL counter that is missing is rebuilt from Langfuse's recorded spend only if the limit has counted for at least 30 days minus 10 minutes; a younger limit is taken as never used (`ai-gateway/src/spend/window.rs`, `may_have_expired`, and `restore.rs` at v4.94.0; group totals since langfuse/langfuse#21513, in 4.94.0). gr08 backdates the limit row in Postgres to reach that branch without waiting 30 days. The rebuilt counter ($0.0006) is lower than the platform spend that `executeGroupSpendQuery` gives ($0.001857, every call alice made, including those before the group existed); how the restore selects spend was not traced further.

Step logs: [results/groups/steps.md](results/groups/steps.md), [results/groups-nolicence/steps.md](results/groups-nolicence/steps.md).

**What follows from it** (*recommendation*): use a group total for a team's shared cap, and a member default for the cap of each person in a team. Give a person their own budget only to replace a member default: it does not get them past a group total. Keep the Redis of the gateway with AOF (as in this lab). A lost counter of a limit younger than 30 days starts again from zero.

### Evaluator preview on self-hosted (4.94.0, 2026-12-07)

The same stack with the licence, signed in as the admin; nothing saved, no model called ([results/eval-preview/steps.md](results/eval-preview/steps.md)). *Evaluators → New evaluator* offers **LLM-as-a-judge**, **Code evaluator** and **Decision model**. Under the form, *Test with sample observations* filters observations (Root spans, Generations, Experiments, Tools) and listed 66 matches, the gateway's generations. Clicking one opened its trace in a side panel next to the form, with that observation selected. No trace-level target is offered: trace evaluations are gated on Langfuse Cloud (`web/src/features/evals/transcriptEvalsAccess.ts` at v4.94.0).

![New evaluator with a sample observation open next to the form](results/eval-preview/screens/03-sample-selected.jpg)

### Compared with LiteLLM Proxy

Same questions, same Anthropic key, same people and key metadata, same Langfuse project; LiteLLM exports its generations with `langfuse_otel` (OTel v2, `llm_only`, message content on). Measured on 2026-11-05.

| Question | Langfuse AI Gateway 4.75.0 | LiteLLM Proxy v1.108.0 |
|---|---|---|
| Client change | base URL + key; SDK, streaming, `claude -p` worked | the same (`/v1/messages`) |
| Response body | relayed unchanged (`model: claude-haiku-4-5-20251001`) | rewritten: `model` is the requested name `claude-haiku-4-5` |
| Where the provider key lives | encrypted in Langfuse's Postgres; the gateway has none | in the proxy (here its environment; LiteLLM can also keep it in its database, not tested) |
| Client keys at rest | hashed | hashed |
| Who the call belongs to | Langfuse `user_id` = key owner; a header cannot change it | key owner (`user_api_key_user_id`) cannot be changed; the client sets an end user (`x-litellm-end-user-id`); both only in metadata, Langfuse `user_id` empty on 27 of 27 |
| Key, team, tags in Langfuse | key name, key metadata, `langfuse-*` headers | key alias, team, end user, `x-litellm-tags` |
| Sessions | from the agent (`claude-code:<id>`) or a header | Claude Code's session id; empty otherwise |
| `traceparent` from an app span | same trace, **child of the app span** | same trace, **no parent** (flat) |
| Model restriction | exact ID: the alias gets `403` | exact name: the alias gets `403 key_model_access_denied` |
| Expiry, revocation | `401` on the next call | `401` on the next call |
| Person leaves | role change deletes their user keys | user delete deletes their keys |
| Spend cap | none | `max_budget` 0.00006 USD: refused on call 6 with `422 budget_exceeded` at 0.000065 (one call over) |
| Rate limit | none on self-hosted | `rpm_limit: 2`: `[200, 200, 429]` |
| A failing model | error goes to the client (`404`), no fallback setting | `fallbacks`: answered from the next model, `x-litellm-attempted-fallbacks: 1` |
| Providers | OpenAI, Anthropic | 100+ by its docs (only Anthropic run here) |
| Audit log without a licence | none (Enterprise) | none (`LiteLLM_AuditLog` 0 rows; Enterprise by its docs) |
| Latency, median of 5 after a warm-up | 526 ms | 547 ms (a direct call on a new connection: 610 ms) |
| Extra infrastructure | one stateless container next to Langfuse | the proxy and its own Postgres |
| Cost in Langfuse | priced by Langfuse's model table | LiteLLM's own cost, sent as provided cost |

Both gateways were faster than the direct call because they reuse their upstream connection; the direct sample opened a new one each time. With 5 calls on one host, the 21 ms between the gateways is within noise.

**What follows from it** (*recommendation*):
- Needs spend caps, rate limits, fallbacks or providers beyond OpenAI and Anthropic: LiteLLM has them today; the Langfuse gateway does not. (2026-11-29, 4.88.0: spend caps it now has; rate limits only on Langfuse Cloud, and still no fallback, measured.)
- Wants the trace to be the record (user field, nesting under the app span, the provider's response unchanged, evaluations on it): the Langfuse gateway gives that without extra work.
- Both, LiteLLM in front with `langfuse_otel`: caps, limits and fallbacks from LiteLLM, generations in Langfuse; but identity sits in metadata (filter on `user_api_key_*`, the Users view stays empty) and the generation is not nested under the app span.
- Pin LiteLLM by version or digest and verify its cosign signature: on 2026-10-21 its release pipeline was compromised, and credential-stealing malware shipped as `litellm==1.107.0` on PyPI for about 2 hours and in the Docker tags `v1.107.0`, `latest`, `main-latest` and `main-stable` for about 2.5 hours (LiteLLM's incident report). Its repository published 18 GitHub security advisories in 2026 up to 2026-11-05, 5 of them critical; the Langfuse repository published 2. Counts of published advisories are not a security rating; they say how often to plan upgrades.

### LiteLLM in front of the gateway

LiteLLM's model `haiku-via-gateway` points its Anthropic route at the gateway (`api_base: http://ai-gateway:8080/anthropic`; LiteLLM appends `/v1/messages`) with a gateway service account key `litellm-upstream`; clients keep their LiteLLM virtual keys. Measured on 2026-11-05:

| Question | Result |
|---|---|
| Does it answer | `200`; the response `model` is LiteLLM's name `haiku-via-gateway` |
| LiteLLM's spend cap | the second call on a 0.00004 USD key got `422`; the refused call never reached the gateway |
| Fallback `haiku-broken-chain` → `haiku-via-gateway` | `200`, `x-litellm-attempted-fallbacks: 1`, recorded by the gateway |
| Records per call | **two**, LiteLLM's and the gateway's, in separate traces (LiteLLM sends no `traceparent` upstream), so the project counts the cost twice |
| Who the gateway sees | one identity for every caller: the key `litellm-upstream` (user source `api_key_name`) |
| Client headers | `langfuse-user-id` is not forwarded (LiteLLM forwards `x-` headers only); `x-pass-langfuse-user-id` and `x-pass-langfuse-tags` did not arrive on `/v1/messages` either |
| A wrong upstream key | the first call `401`; LiteLLM then cooled the deployment down and answered `429 No deployments available` (fault run) |

**What follows from it** (*recommendation*): chain them only when you need LiteLLM's caps and fallbacks and also want the provider key out of LiteLLM. Then turn off one of the two Langfuse exports, or send them to different projects, and attribute people from LiteLLM's metadata: the gateway sees only LiteLLM's key.

### On Helm with TLS and two replicas

The supported self-hosted path, on a local kind cluster: kind 0.33.0 (one node), cert-manager v1.20.2 and clickhouse-operator 0.0.8 (the chart's ClickHouse runs on the operator), Traefik 42.3.0 (v3.7.17) as the TLS front, the langfuse chart 2.2.3 (Langfuse 4.75.0) with [helm/values.yaml](helm/values.yaml): `langfuse.gateway.enabled: true`, `replicas: 2`, an Ingress with TLS on `gateway.127.0.0.1.nip.io`. Langfuse's page shows ingress-nginx annotations; ingress-nginx was retired in March 2026 (Kubernetes' announcement; the repository is archived, last push 2026-03-23), so Traefik takes the long timeouts on its entrypoint (`620s`) and does not buffer responses. Measured on 2026-11-05, from a deleted cluster:

| Check | Result |
|---|---|
| What the chart deploys | gateway Deployment with 2 replicas, Service, Ingress, PDB `maxUnavailable: 1`, `terminationGracePeriodSeconds: 350`; web gets `LANGFUSE_AI_GATEWAY_DEPLOYED=true` and the public URL; the gateway reaches web on its in-cluster Service over http (`LANGFUSE_AI_GATEWAY_ALLOW_HTTP_WEB_URL=true`) |
| TLS | `/health` with the lab CA `200`; without it `CERTIFICATE_VERIFY_FAILED` |
| Clients over HTTPS | Anthropic SDK with the CA (anthropic 1.12.1 runs on httpx2: pass `anthropic.DefaultHttpxClient(verify=…)`; an `httpx.Client` is refused); `claude -p` fails without `NODE_EXTRA_CA_CERTS` and works with it |
| The pod serving a stream is deleted | the stream ran 49.5 s more and finished (8,000 tokens); the pod logged `gateway draining`; the generation was recorded |
| Rolling restart | new pods ready after 16.4 s, old pods gone after 28.9 s |
| A pod deleted under traffic | 20 of 20 calls `200` |
| One replica (fault run) | deleting the only pod: 14 of 20 calls `503` until the new pod was ready |
| Pricing on a first install | the worker started before Postgres answered, logged `Error upserting default model prices` and did not retry: 87 model rows, none for `claude-haiku-4-5`, every cost 0. A worker restart loaded them (188 rows) and costs appeared; 13-helm-up.sh now does that. Seen on both fresh installs |

A short stream finishes inside the 10 s `preStop` sleep, before the pod even gets `SIGTERM`; the 8,000-token stream outlived it and was carried by the drain.

### Image signature (LiteLLM)

`cosign verify` (cosign v3.1.4) of `ghcr.io/berriai/litellm@sha256:c560d317…` against `cosign.pub` at LiteLLM commit `e82a3c6`: verified. The key file's SHA-256 equals the fingerprint LiteLLM's docs publish (`e3fe3e08…`). Negative control: the key from before the October rotation (commit `0112e53`) gives `no matching signatures`.

### Gaps

- **Allowlists match strings, not models.** The provider's model list gives dated IDs for older models (`claude-haiku-4-5-20251001`) and undated ones for newer models. Clients that send an alias get `403` once a credential has an explicit list, so allow the IDs your clients actually send, or tell clients to send the listed ID.
- **Losing gateway access deletes keys** (4.75.0; 4.88.0 keeps them and refuses them with 403, see [Controls, measured](#controls-measured)). A role change to VIEWER (or NONE) removes the person's user keys at once. Restoring the role does not restore them. Use service account keys for anything that must survive membership changes.
- **Audit records need the Enterprise licence on a self-hosted instance** (`isAuditLogEnabled`: Cloud always, self-hosted only with the `audit-logs` entitlement). Without it, key creation and revocation leave no trace.
- **The OpenAI route was not run** (no OpenAI key; on 2026-11-29 the local key returned `401`, so it was left out again). Responses, Chat Completions, Codex and Copilot are documented by Langfuse but not tested here.
- **LiteLLM, not run:** its Enterprise features (SSO beyond 5 users, audit logs, per-key guardrails), Redis and more than one proxy instance, credentials stored in its database, budgets on users and teams, long streams and failures on LiteLLM's side.
- **Not run:** the Helm chart on a cloud cluster, the HPA, certificates from cert-manager, the memory budget and `503` under load, Claude Desktop, turn grouping for Claude Code (`CLAUDE_CODE_PROPAGATE_TRACEPARENT`), `NONE` mode, Langfuse Cloud and its rate limits.
- **Known beta cost bugs** (Langfuse's list, not reproduced here): estimated cost on failed or cancelled OpenAI calls, OpenAI cache writes at $0, Anthropic 1-hour cache writes at the 5-minute rate. Input over 5 MiB is not stored; output over 1 MiB is cut in the record.
- **Analytics loses the names of deleted keys.** Keys that were revoked or removed by a role change show up as raw IDs in *Cost by gateway key*; the name stays in each generation's `langfuse.gateway.api_key.name`, so a ClickHouse query still has it.
- **Key metadata is fixed at creation.** To change `team` or `cost_center`, issue a new key and revoke the old one.
- **One trace per model call** for Claude Code by default (s7: one call, one trace, session `claude-code:<id>`); use sessions or turn grouping.
- **Generic names:** every generation is `anthropic.messages`; set `langfuse-trace-name` per call when you want something else.
- **Guardrails, not run** (2026-12-07): Amazon Bedrock, OpenAI Moderation and Lakera (each needs its own account), the decision model (needs an OpenAI or Vercel connection; the Anthropic one was refused), and guardrails on the OpenAI route. Topics and trace-level evaluations were left out ([#134](https://github.com/litkhai/langfuse-hols/issues/134)); trace-level evaluations are Cloud-only by the source.
- **BLOCK alone keeps the refused input in the trace** (4.94.0). Only a REDACT guardrail on the same request leaves the input out (`request.input_omitted = guardrail`). The guardrail docs do not say this.
- **A lost total counter starts again from zero** when its limit is younger than 30 days (4.94.0). Measured for a group total; the source applies the same rule to key and user totals.
- **Group management needs the Enterprise licence on a self-hosted instance** (`admin-api`); without it groups cannot be listed, changed or used in new budgets and guardrails, while existing ones stay enforced. SCIM sync of groups was not run.

### Sources (all read 2026-11-04)

- Langfuse: [AI Gateway overview](https://langfuse.com/docs/gateway/overview) · [Concepts](https://langfuse.com/docs/gateway/concepts) · [Set up as an admin](https://langfuse.com/docs/gateway/get-started/admin-setup) · [Send your first request](https://langfuse.com/docs/gateway/get-started/first-request) · [Authentication (keys)](https://langfuse.com/docs/gateway/features/api-keys) · [Model management](https://langfuse.com/docs/gateway/features/models) · [Tracing](https://langfuse.com/docs/gateway/features/tracing) · [REST API](https://langfuse.com/docs/gateway/features/rest-api) · [Analytics](https://langfuse.com/docs/gateway/features/analytics) · [Known limitations](https://langfuse.com/faq/all/ai-gateway-known-limitations) · [Self-hosting the AI Gateway](https://langfuse.com/self-hosting/configuration/ai-gateway) · [Claude Code with the gateway](https://langfuse.com/integrations/developer-tools/claude-code-gateway)
- Helm and the TLS front (read 2026-11-05): [langfuse chart](https://github.com/langfuse/langfuse-k8s) 2.2.3 values · [Traefik chart](https://github.com/traefik/traefik-helm-chart) 42.3.0 · [Ingress NGINX retirement](https://kubernetes.io/blog/2025/11/11/ingress-nginx-retirement/) and the [archived repository](https://github.com/kubernetes/ingress-nginx) · [LiteLLM: forward client headers](https://docs.litellm.ai/docs/proxy/forward_client_headers)
- LiteLLM (read 2026-11-05): [docs index](https://docs.litellm.ai/llms.txt) · [Virtual keys](https://docs.litellm.ai/docs/proxy/virtual_keys) · [Budgets, rate limits](https://docs.litellm.ai/docs/proxy/users) · [Customers / end users](https://docs.litellm.ai/docs/proxy/customers) · [Fallbacks](https://docs.litellm.ai/docs/proxy/reliability) · [Claude Code](https://docs.litellm.ai/docs/proxy/client_setup/claude_code) · [OpenTelemetry v2, `langfuse_otel`](https://docs.litellm.ai/docs/observability/opentelemetry_v2) · [Audit logs](https://docs.litellm.ai/docs/proxy/audit_logs) · [Docker image security](https://docs.litellm.ai/docs/proxy/docker_image_security) · [Oct 21, 2026 incident](https://docs.litellm.ai/blog/security-incident-oct-21-2026) · [security advisories](https://github.com/BerriAI/litellm/security/advisories) · [releases](https://github.com/BerriAI/litellm/releases) (v1.108.0, 2026-11-04)
- Release and image: [langfuse v4.75.0](https://github.com/langfuse/langfuse/releases/tag/v4.75.0) (2026-11-04) · [`langfuse/ai-gateway` on Docker Hub](https://hub.docker.com/r/langfuse/ai-gateway) (tag 4.75.0)
- Source read at v4.75.0: `ai-gateway/src/resolution/contracts.rs` (official provider origins), `ai-gateway/src/providers/mod.rs` (origin override only in tests), `web/src/features/ai-gateway/server/router.ts` (tRPC control plane), `web/src/features/ai-gateway/fns/isGatewayModelAllowed.ts` (exact match), `web/src/features/ai-gateway/server/apiKey/{gatewayApiKeyService,userBoundApiKeys}.ts` (revoke, delete on role change), `web/src/features/ai-gateway/server/availability.ts`, `web/src/features/audit-logs/isAuditLogEnabled.ts`
- Read 2026-11-29 for the budgets: releases [v4.84.0](https://github.com/langfuse/langfuse/releases/tag/v4.84.0) to [v4.88.0](https://github.com/langfuse/langfuse/releases/tag/v4.88.0) (2026-11-26) and their pull requests #20460, #20605, #20623, #20735, #20805, #20067; source at v4.88.0: `web/src/features/ai-gateway/server/router.ts` (`createSpendLimits`, `setSpendLimits`, `resetSpendLimit`, `setDefaultSpendLimit`, `setOrganizationSpendLimit`), `server/spendLimits/gatewaySpendLimitService.ts` (who may change or reset what), `server/spendLimits/gatewaySpendLimitAlertService.ts`, `constants/gatewaySpendBudgetAlertThresholds.ts` (85, 95, 100; default 100), `packages/shared/prisma/schema.prisma` (`gateway_spend_limits`, `gateway_spend_limit_alerts`), `ai-gateway/README.md` (Budgets) and `ai-gateway/src/spend/` (counter keys, alerts)
- Read 2026-12-07 for guardrails and groups: [Guardrails](https://langfuse.com/docs/gateway/features/guardrails) · [Budgets](https://langfuse.com/docs/gateway/features/budgets) · changelogs [AI Gateway guardrails](https://langfuse.com/changelog/2026-11-27-ai-gateway-guardrails) (2026-11-27), [decision model guardrails](https://langfuse.com/changelog/2026-11-30-ai-gateway-decision-model-guardrails) (2026-11-30), [SCIM groups](https://langfuse.com/changelog/2026-12-02-scim-groups) (2026-12-02), [group budgets and guardrails](https://langfuse.com/changelog/2026-12-03-ai-gateway-group-budgets-and-guardrails) (2026-12-03) · releases [v4.89.0](https://github.com/langfuse/langfuse/releases/tag/v4.89.0) to [v4.94.0](https://github.com/langfuse/langfuse/releases/tag/v4.94.0) (2026-12-04) and langfuse/langfuse#21513 · source at v4.94.0: `web/src/features/ai-gateway/server/guardrails/{gatewayGuardrailRouter,gatewayGuardrailService}.ts`, `types/{gatewayGuardrail,gatewayTargetAssignment}.ts`, `constants/gatewayGuardrailTemplates.ts`, `server/provider/registry.ts` (decision models), `fns/spendLimits/pickEffectiveGroupSpendLimit.ts`, `web/src/features/groups/server/groupsRouter.ts`, `packages/shared/src/features/entitlements/entitlements.ts` (`admin-api`), `ai-gateway/src/spend/{window,restore}.rs`, `web/src/features/evals/transcriptEvalsAccess.ts`

---

## 한국어

**2026-11-05 처음부터 끝까지 검증.** 대상은 **Langfuse v4.75.0 web·worker / `langfuse/ai-gateway` 4.75.0 / SDK 4.17.0 / CH 26.8.22.13**(`_base/` compose 파일 위의 별도 compose 프로젝트, `events_only` 모드)이고, Claude Haiku 4.5(`claude-haiku-4-5-20251001`)로 **Anthropic API를 실제로 호출**했습니다(Anthropic Python SDK 1.12.1, Claude Code 2.1.220, Docker 29.9.2, Compose v5.6.1, Python 3.12.14). [05-check.py](05-check.py)는 34개 검사를 통과했습니다(INFO 2개). 결함을 넣으면(서비스가 `langfuse-user-id`를, 앱이 `traceparent`를 빠뜨림) 그중 3개가 실패합니다. [06-ee-audit.sh](06-ee-audit.sh)는 라이선스 없이는 감사 기록이 없고, Enterprise 라이선스가 있으면 Postgres `audit_logs`에 `create`와 `delete`가 남는 것을 확인했습니다. 로그: [lab-output.md](lab-output.md). 이 실행의 모델 호출 비용은 Langfuse 계산으로 0.04006 USD였습니다(generation 16개, 그중 0.0397은 Claude Code 호출 한 번).

**LiteLLM Proxy와의 비교도 2026-11-05 처음부터 끝까지 검증했습니다.** 볼륨을 지우고 다시 돌린 두 번째 실행에서 01–05를 다시 돌렸고(05: 34 PASS, INFO 2개), 07–10단계로 **LiteLLM Proxy v1.108.0**(`ghcr.io/berriai/litellm:v1.108.0`)을 같은 Langfuse 프로젝트, Anthropic 키, 사람, 키 metadata로 돌렸습니다. [10-compare-check.py](10-compare-check.py)는 17개 검사를 통과했습니다(INFO 7개). 결함을 넣으면(서비스가 `x-litellm-end-user-id`를, 앱이 `traceparent`를 빠뜨림) 그중 2개가 실패합니다. 두 번째 실행에서 06은 다시 돌리지 않았습니다. 두 번째 실행의 모델 호출 비용: 게이트웨이 0.040 USD, LiteLLM 0.014 USD. [LiteLLM Proxy와 비교](#litellm-proxy와-비교)를 보세요.

**후속 확인도 2026-11-05 검증했습니다**([#91](https://github.com/litkhai/langfuse-hols/issues/91)). LiteLLM을 게이트웨이 앞에 잇는 구성([12-chain-check.py](12-chain-check.py) 6 PASS, INFO 2개, 위쪽 키를 틀리게 넣으면 5개 실패), kind 위 Helm 차트 2.2.3과 Traefik TLS, replica 2개인 게이트웨이([14-helm-check.py](14-helm-check.py) 15 PASS, replica 1개면 2개 실패), LiteLLM 이미지의 cosign 서명(검증됨, 교체 전 키로는 검증 안 됨)입니다. 후속 확인의 모델 호출 비용은 Claude Haiku 4.5 정가 기준 약 0.27 USD로, 대부분 8,000토큰 스트림 두 번과 Claude Code 호출 네 번입니다. [LiteLLM을 게이트웨이 앞에 잇기](#litellm을-게이트웨이-앞에-잇기)와 [Helm, TLS, replica 2개](#helm-tls-replica-2개)를 보세요.

**지출 예산은 2026-11-29 처음부터 끝까지 검증했습니다**([#112](https://github.com/litkhai/langfuse-hols/issues/112)). 대상은 **Langfuse v4.88.0 web·worker / `langfuse/ai-gateway` 4.88.0 / SDK 4.17.0 / CH 26.8.22.13**이고, 빈 볼륨에서 시작해 Claude Haiku 4.5를 실제로 호출했습니다(Anthropic Python SDK 1.12.1, Claude Code 2.1.330, Docker 29.9.3, Compose v5.7.0, Python 3.12.14, Playwright 1.63.0). 4.88.0에서 01–05를 다시 돌렸고([05-check.py](05-check.py) 34 PASS, INFO 2개, 결함 주입 실행은 다시 하지 않음), 이어서 [16-budgets.py](16-budgets.py)(시나리오 13개, admin·alice·bob·carol·Mailpit 스크린샷 81장)와 [17-budgets-check.py](17-budgets-check.py)를 돌렸습니다. 17은 33개 검사를 통과했고(INFO 2개), 결함을 넣으면 그중 4개가 실패합니다. 06–15단계는 4.88.0에서 다시 돌리지 않았으므로 위의 해당 문단은 4.75.0 측정값 그대로입니다. 이 실행의 모델 호출 비용은 Langfuse 계산으로 0.0299 USD였습니다(generation 96개, 그중 0.0279는 Claude Code 호출 한 번). 로그: [results/budgets/run-log.md](results/budgets/run-log.md). [지출 예산, 측정값](#지출-예산-측정값4880-2026-11-29)을 보세요.

**4.88.0에서 01–15단계를 다시 돌려 2026-11-29 처음부터 끝까지 검증했습니다**([#128](https://github.com/litkhai/langfuse-hols/issues/128)). 버전은 지출 예산 실행과 같고, 빈 볼륨에서 시작해 Claude Haiku 4.5를 실제로 호출했습니다. LiteLLM Proxy는 같은 조건으로 비교하려고 2026-11-05의 v1.108.0을 그대로 썼습니다(최신 릴리스 v1.111.1은 돌리지 않음). [05-check.py](05-check.py)는 34 PASS, INFO 2개입니다. 결함 주입 실행은 4개가 실패했습니다. 2026-11-05의 3개에, 사용자 네 명을 요구하는 비용 GROUP BY 검사가 더해졌습니다. 결함 실행을 빈 프로젝트에서 먼저 돌려 사용자가 셋뿐이었기 때문입니다. [06-ee-audit.sh](06-ee-audit.sh): 라이선스 없이는 감사 기록이 없고, Enterprise 라이선스가 있으면 `create`와 `delete`가 Postgres에 남고 이제 ClickHouse `audit_logs`에도 남습니다. [10-compare-check.py](10-compare-check.py)는 19 PASS, INFO 7개입니다(게이트웨이 쪽 rate limit과 두 번째 credential 검사가 새로 들어감). 결함 실행은 2개가 실패했습니다. [12-chain-check.py](12-chain-check.py)는 6 PASS, INFO 2개이고, 위쪽 키를 틀리게 넣으면 5개가 실패합니다. [14-helm-check.py](14-helm-check.py)는 차트 2.3.0과 이미지 태그 4.88.0(새 클러스터)에서 16 PASS, INFO 1개입니다(Helm 위 지출 예산 검사가 새로 들어감). replica 1개면 2개가 실패합니다. 새로 주·월 단위 예산 창([19-windows.py](19-windows.py))과 Redis Cluster에 둔 게이트웨이 카운터([20-redis-cluster.sh](20-redis-cluster.sh))를 [21-rerun-check.py](21-rerun-check.py)로 판정했습니다. 21 PASS, INFO 1개로, 2026-11-30 00:00:56 UTC에 잰 주 단위 경계 넘기도 들어 있습니다. 결함을 넣으면 5개가 실패합니다. OpenAI 경로는 돌리지 않았습니다. 로컬 OpenAI 키가 2026-11-29에 `401`을 돌려줬습니다. 이 실행의 모델 호출 비용: Langfuse 계산으로 0.155 USD입니다. compose 게이트웨이 0.0296(generation 84개), LiteLLM 0.0566(68개, 두 번 controls에서 멈춰 l1–l7을 세 번 돌림), Helm 0.0685(35개)이고, 그중 0.15는 Claude Code 호출 다섯 번과 8,000토큰 스트림 한 번입니다. 단계마다 admin·alice·bob이 본 화면 171장과 단계 로그는 [results/rerun/steps.md](results/rerun/steps.md), 출력은 [results/rerun/run-log.md](results/rerun/run-log.md)에 있습니다. [4.88.0에서 다시](#4880에서-다시2026-11-29)를 보세요.

**가드레일과 그룹은 2026-12-07 처음부터 끝까지 검증했습니다**([#134](https://github.com/litkhai/langfuse-hols/issues/134)). 대상은 **Langfuse v4.94.0 web·worker와 `langfuse/ai-gateway` 4.94.0 / CH 26.8.22.13**에 Enterprise 라이선스를 넣은 구성이고, 빈 볼륨에서 시작해 Claude Haiku 4.5를 실제로 호출했습니다(Docker 29.10.1, Compose v5.8.1, Python 3.12.14, Node 26.10.0, Playwright 1.63.0). 4.94.0에서 01–02를 다시 돌린 뒤 [22-guardrails.py](22-guardrails.py)(12단계, admin·alice·bob 스크린샷 30장), [23-groups.sh](23-groups.sh)(라이선스가 있는 9단계와 스크린샷 36장, 라이선스 없는 1단계와 스크린샷 4장, carol 포함), [24-guardrails-check.py](24-guardrails-check.py)를 돌렸습니다. 24는 30 PASS, INFO 5개이고, 결함을 넣으면 그중 4개가 실패합니다. 03–21단계는 4.94.0에서 다시 돌리지 않았으므로 위의 해당 문단은 4.75.0과 4.88.0 측정값 그대로입니다. 이 실행의 모델 호출 비용은 Langfuse 계산으로 0.00389 USD였습니다(generation 66개, 그중 27개는 거부된 호출이라 비용 0). 단계 로그: [results/guardrails/steps.md](results/guardrails/steps.md), [results/groups/steps.md](results/groups/steps.md), [results/groups-nolicence/steps.md](results/groups-nolicence/steps.md). 출력과 판정은 [results/run/](results/run/)에 있습니다. [가드레일, 측정값](#가드레일-측정값4940-2026-12-07)과 [그룹, 측정값](#그룹-예산과-그룹-가드레일-측정값4940-2026-12-07)을 보세요.

게이트웨이는 Langfuse v4.75.0(2026-11-04 출시)과 함께 공개 베타가 됐습니다. 앱과 코딩 에이전트가 OpenAI나 Anthropic 요청을 게이트웨이 키와 함께 게이트웨이로 보내면, 게이트웨이가 조직의 공급자 키로 바꿔 끼워 요청을 그대로 넘기고, 그 호출을 Langfuse generation으로 기록합니다.

### 짧은 답

| 주장 | 실행 결과 |
|---|---|
| base URL과 API 키만 바꾸면 된다 | **예.** Anthropic SDK에 `base_url=<gateway>/anthropic`과 게이트웨이 키만 주면 Anthropic의 응답이 그대로 왔습니다(Anthropic `request-id`, 날짜가 붙은 모델, usage). 스트리밍도 같습니다. `claude -p`도 `ANTHROPIC_BASE_URL`과 `ANTHROPIC_AUTH_TOKEN`으로 동작했습니다. |
| 공급자 키를 나눠 갖지 않는다 | **예.** 공급자 키는 Postgres(`gateway_ai_connections`)에 한 번, 암호화되어 있습니다. 게이트웨이 컨테이너 환경에는 없고, 요청마다 web에서 받아 씁니다. 게이트웨이 키는 역할이 `AI_GATEWAY`인 Langfuse API 키(`sk-lf-…`)이고 해시로 저장됩니다. |
| 사용자·키·모델별 비용 | **예.** 모든 generation에 모델, 사용량, 비용과 함께 사용자, 키 이름, 키 ID, 키 metadata(`team`, `cost_center`)가 붙습니다. `events_full`에 `GROUP BY` 하나면 게이트웨이 Analytics 화면과 같은 표가 나옵니다. 사용자 키는 언제나 키 주인을 기록하고 `langfuse-user-id` 헤더는 무시합니다. 서비스 계정 키는 그 헤더에서 최종 사용자를 받고, 없으면 키 이름을 씁니다. |
| 계측할 수 없는 앱도 tracing | **`FULL` 모드에서 예:** 입력과 출력이 저장됩니다. 기본값인 **`USAGE` 모드**는 모델, 사용량, 비용, 지연 시간만 저장하고 입력과 출력은 저장하지 않습니다. |
| 모델 허용 목록 | **정확한 ID로만 동작합니다.** `claude-haiku-4-5-20251001`만 허용하면 모델 목록에 그것만 보이고 다른 모델은 `403`입니다. 같은 모델의 별칭 `claude-haiku-4-5`도 **`403`입니다**. 문자열을 비교하기 때문입니다. |
| 키 만료, 폐기 | **즉시.** 만료된 키는 `expiresAt` 뒤 첫 호출부터, 폐기한 키는 폐기 뒤 첫 호출부터 `401`이었습니다(web이 resolve 캐시에서 지웁니다). |
| 게이트웨이 권한을 잃으면 | **그 사람의 키가 삭제됩니다.** 멤버의 역할을 VIEWER로 바꾸자 다음 호출부터 키가 실패했고, 키 행이 사라졌습니다. 역할을 되돌려도 키는 돌아오지 않으며 새로 발급해야 합니다. |
| 게이트웨이 권한을 잃으면, 4.88.0(2026-11-29) | **키는 남기고 거부합니다.** 역할을 VIEWER로 바꾸자 다음 호출이 `403 permission_error Gateway access forbidden`이었고, 키 행은 그대로였습니다. 역할을 되돌리자 같은 키가 다시 동작했습니다. |
| 지출 예산, 4.88.0(2026-11-29) | **`429`로 확실히 막고, 경계에서는 조금 넘칩니다.** 키별·사용자별·조직 예산과 키·사용자 기본 예산이 있습니다. 예산 안에서 시작한 호출은 끝까지 가므로, 진행 중이던 호출만큼 예산을 넘을 수 있습니다. 85·95·100 % 이메일 알림, 예산 초기화(Reset budget)가 있고, 게이트웨이 Redis가 죽으면 예산이 걸린 키는 `503`입니다. |
| 가드레일, 4.94.0(2026-12-07) | **정규식 가드레일은 문서대로 동작하지만 함정이 하나 있습니다.** REDACT는 모델, 호출자, trace 모두에서 `[REDACTED]`로 보였고, BLOCK은 약 20 ms 만에 `400`으로 거부했으며, LOG는 통과시키고 표시만 했습니다. 출력 가드레일은 JSON과 스트림 모두 거부했습니다. 만들 수 있는 사람은 관리자뿐입니다. BLOCK 하나로만 거부된 요청은 **trace 입력에 비밀값이 그대로 남습니다.** decision model에는 OpenAI나 Vercel 연결이 필요합니다. |
| 그룹, 4.94.0(2026-12-07) | **그룹 합계 예산은 그 그룹 멤버만 막고, 멤버 기본 예산은 멤버마다 따로 셉니다.** 사람에게 준 예산은 멤버 기본 예산을 대신하지만 그룹 합계를 풀어 주지는 않습니다. 그룹 가드레일은 멤버에게만 적용됩니다. 그룹 관리는 Enterprise 라이선스(`admin-api`)가 필요하고, 라이선스가 없어도 이미 설정한 것은 계속 적용됩니다. |
| 감사 로그 | **셀프호스팅에서는 Enterprise 전용.** 라이선스가 없으면 키 생성과 폐기에 감사 기록이 남지 않고, 라이선스가 있으면 둘 다 남습니다. Langfuse Cloud에서는 코드상 항상 기록합니다(소스 확인, 실행하지 않음). |
| SDK trace + 게이트웨이 | **trace 하나.** Langfuse SDK span의 `traceparent`를 넘기면 게이트웨이 generation이 앱의 trace ID를 쓰고 앱 span을 부모로 삼았습니다. |

### 구성

```mermaid
flowchart LR
  dev["alice, bob<br/>Anthropic SDK, Claude Code<br/>사용자 키"] -->|"base URL + 게이트웨이 키"| gw
  svc["checkout-service<br/>서비스 계정 키<br/>langfuse-* 헤더, traceparent"] -->|"base URL + 게이트웨이 키"| gw
  gw["ai-gateway :18480<br/>langfuse/ai-gateway 4.88.0<br/>상태 없음"] -->|"키 확인<br/>(공유 service key)"| web["Langfuse web :13000<br/>4.88.0"]
  web -->|"공급자 키, 기록 권한"| gw
  gw -->|"x-api-key: 공급자 키"| an["api.anthropic.com"]
  gw -.->|"generation (OTLP, upload token)"| web
  web --> wk["worker"] --> ch["ClickHouse :18423<br/>events_full"]
  web --> pg["Postgres<br/>공급자 키는 암호화<br/>게이트웨이 키는 해시"]
```

| 파일 | 하는 일 |
|---|---|
| [docker-compose.yml](docker-compose.yml) | `_base/docker-compose.yml` 위의 overlay: 게이트웨이 변수를 넣은 web과 worker, `ai-gateway` 컨테이너, 호스트 포트 13000(web), 18480(게이트웨이), 18423(ClickHouse HTTP). 나머지 백엔드는 포트를 열지 않습니다. 2026-11-29부터 `gateway-redis`(게이트웨이 지출 카운터, `noeviction`, AOF)와 `mailpit`(한도 이메일, UI는 18025)도 있고, web과 worker에 SMTP를 설정합니다 |
| [lib.sh](lib.sh) | `lab_compose`: `_base` 파일과 overlay를 compose 프로젝트 `lf-gateway-lab`으로 묶고, 이 프로젝트에만 Langfuse 4.94.0을 고정(2026-11-29 전까지는 4.75.0, 2026-12-07 전까지는 4.88.0) |
| [lablib.py](lablib.py) | UI와 같은 방식의 NextAuth 로그인과 tRPC 호출, ClickHouse·Postgres 조회, `.run/state.json`. `add_member`는 `emails: [...]`(4.94.0) 또는 `email`(이전 버전)을 보냄 |
| [01-up.sh](01-up.sh) | 게이트웨이 service key와 ES256 서명 키를 `.run/`에 한 번 만들고, 프로젝트를 띄워 web `/api/public/health`와 게이트웨이 `/health`, `/ready`를 기다립니다 |
| [02-setup.py](02-setup.py) | 관리자 설정: AI Gateway 역할의 개발자 두 명, 기록 프로젝트와 `FULL` 모드, Anthropic 자격 증명 `anthropic-lab`, metadata가 붙은 게이트웨이 키 세 개 |
| [03-calls.py](03-calls.py) | 실제 호출 시나리오 7개(아래). `FAULT=1`은 결함 주입, `SKIP_CLAUDE_CODE=1`은 `claude -p` 생략 |
| [04-controls.py](04-controls.py) | 허용 목록, 만료, 폐기, 역할 변경, `USAGE` 모드, AI Gateway 역할이 못 하는 일 |
| [05-check.py](05-check.py) | ClickHouse, Postgres, 게이트웨이 컨테이너, v2 observations API로 34개 검사 |
| [06-ee-audit.sh](06-ee-audit.sh) · [06-audit-probe.py](06-audit-probe.py) | 선택: Enterprise 라이선스 없이와 있이 키 하나를 만들고 폐기해 감사 기록을 셉니다 |
| [docker-compose.litellm.yml](docker-compose.litellm.yml) · [litellm-config.yaml](litellm-config.yaml) | 같은 프로젝트 안의 LiteLLM Proxy와 그 Postgres, 프로필 `litellm`(호스트 포트 18440). 모델 `claude-haiku-4-5`, `claude-haiku-4-5-20251001`, `haiku-broken`(fallback 시험용으로 거부되는 키), 콜백 `langfuse_otel` |
| [07-litellm-up.sh](07-litellm-up.sh) | LiteLLM master key와 salt key를 `.run/`에 한 번 만들고 띄웁니다 |
| [08-litellm-setup.py](08-litellm-setup.py) | LiteLLM에 같은 사람과 키: 내부 사용자 alice·bob, 팀 `payments`, 키 `alice-laptop`, `bob-laptop`, 서비스 계정 키 `checkout-service`, 같은 metadata |
| [09-litellm-calls.py](09-litellm-calls.py) | LiteLLM으로 같은 호출 7개(l1–l7), 이어서 모델 제한, 만료, 키 삭제, 사용자 삭제, 예산 상한, rate limit, fallback, 직접 호출과의 지연 비교. `FAULT=1`은 결함 주입 |
| [10-compare-check.py](10-compare-check.py) | LiteLLM 쪽 17개 검사(2026-11-29부터 19개: 게이트웨이의 rate limit과 두 번째 credential 추가)(Langfuse에 들어간 generation, LiteLLM DB와 컨테이너)와 비교용 INFO 행 |
| [11-chain.py](11-chain.py) · [12-chain-check.py](12-chain-check.py) | LiteLLM의 모델 `haiku-via-gateway`가 게이트웨이 서비스 계정 키로 게이트웨이를 부름. 일반 호출, 클라이언트 헤더, 예산 상한, fallback. 12는 LiteLLM generation과 게이트웨이 generation을 짝지어 양쪽을 검사 |
| [helm/](helm/) | `kind-config.yaml`(노드 하나, 443 → 127.0.0.1:18443), `values.yaml`(차트 값: 게이트웨이 켬, replica 2개, TLS Traefik Ingress, 작은 자원), `traefik-values.yaml`(620초 타임아웃) |
| [13-helm-up.sh](13-helm-up.sh) | kind 클러스터 `lf-gateway-helm`, cert-manager v1.20.2, clickhouse-operator 0.0.8, Traefik 42.3.0, 자체 서명 CA, `.run/`의 비밀값, 차트 2.2.3(2026-11-29부터 차트 2.3.0, 이미지 태그 4.88.0). worker가 기본 모델 가격을 못 읽었으면 한 번 재시작 |
| [14-helm-check.py](14-helm-check.py) | 15개 검사(2026-11-29부터 Helm 위의 지출 예산 포함): 차트가 배포한 것, CA 있이·없이 TLS, HTTPS로 SDK와 Claude Code, 가격 계산, 처리 중인 파드를 지운 스트림, rolling restart, 트래픽 중 파드 삭제. `FAULT=1`은 replica 1개로 |
| [15-helm-down.sh](15-helm-down.sh) | kind 클러스터를 지웁니다. `--purge`는 `.run/`의 비밀값, CA, 상태까지 |
| [16-budgets.py](16-budgets.py) · [16-screens.mjs](16-screens.mjs) | 실제 호출로 지출 예산 b1–b13(아래). 16-screens.mjs가 admin·alice·bob·carol을 로그인한 채로 두고(Playwright) 단계마다 화면을 찍으며, Edit budget·Reset budget·Show traces는 화면에서 누릅니다. 결과는 [results/budgets/](results/budgets/) |
| [17-budgets-check.py](17-budgets-check.py) | 기록된 결과에 대한 33개 검사(양성·음성이 둘 다 있는 시나리오는 하나씩, 스크린샷 존재). `FAULT=1`은 결함 네 개를 넣습니다 |
| [18-screens.py](18-screens.py) | 01–15의 각 단계 뒤에 admin·alice·bob이 새로 불러온 게이트웨이 화면과 프로젝트 trace 화면을 찍고(16-screens.mjs), 그 단계가 출력한 결과 줄과 함께 [results/rerun/steps.md](results/rerun/steps.md)에 남김 |
| [19-windows.py](19-windows.py) | 주·월 단위 키 예산(w1–w3)과, 월요일 00:00 UTC 전에 막아 둔 주 단위 키. 그 시각이 지나면 `19-windows.py rollover`(w4) |
| [docker-compose.redis-cluster.yml](docker-compose.redis-cluster.yml) · [20-redis-cluster.sh](20-redis-cluster.sh) · [20-redis-cluster.py](20-redis-cluster.py) | Redis Cluster 노드 3개(`RC=1`이 overlay를 더함). cluster 모드 없이 노드 목록만 준 게이트웨이가 시작을 거부하는지 본 뒤, 클러스터 위에서 예산, 카운터 위치, 노드 정지를 시험하고 끝에 `gateway-redis`로 되돌림 |
| [21-rerun-check.py](21-rerun-check.py) | 19와 20의 결과 검사. 양성·음성이 둘 다 있는 시나리오는 하나씩. `FAULT=1`은 결함 4개를 넣음 |
| [steps.py](steps.py) | 22와 23이 함께 씀: 단계 로그(UTC 시각, 계정, 한 일, 그대로 옮긴 메시지, 스크린샷), trace ID와 헤더 도착 시각을 남기는 게이트웨이 호출, `events_full`에 저장된 generation |
| [22-guardrails.py](22-guardrails.py) | 실제 호출로 guardrail g01–g12(아래). 16-screens.mjs가 admin·alice·bob의 Guardrails 화면, guardrail 상세, trace를 찍음 |
| [23-groups.sh](23-groups.sh) · [23-groups.py](23-groups.py) | 예산과 guardrail에 쓰는 그룹 gr01–gr09, 이어서 라이선스 없이 web·worker(n01), 다시 라이선스 적용 |
| [24-guardrails-check.py](24-guardrails-check.py) | 22와 23에 대한 검사. 양성·음성이 둘 다 있는 시나리오는 하나씩, 문서에 없는 동작은 INFO. `FAULT=1`은 결함 네 개를 넣음 |
| [lab.yaml](lab.yaml) | 게시 키: notes 사이트의 실습 카드(`web: true`, 2026-11-05 소유자 결정) |
| [99-down.sh](99-down.sh) | 프로젝트를 멈춥니다. `--purge`는 볼륨과 `.run/`까지 지웁니다 |

| 시나리오 | 키 | 보여 주는 것 |
|---|---|---|
| s1 sdk-basic | alice(사용자) | Anthropic SDK에서 `base_url`과 `api_key`만 바꿈 |
| s2 sdk-stream | alice(사용자) | `stream=True`, 자격 증명 접두사 `anthropic-lab:`이 붙은 모델 ID |
| s3 user-key-override | bob(사용자) | 사용자 키에서는 `langfuse-user-id: mallory@example.com`이 무시됨 |
| s4 service-end-user | checkout-service | `langfuse-*` 헤더로 최종 사용자, 세션, 환경, 태그, metadata, trace 이름 |
| s5 service-default | checkout-service | 헤더가 없으면 키 이름이 사용자 |
| s6 sdk-traceparent | checkout-service | Langfuse SDK span이 `traceparent`를 넣고, generation이 그 trace에 들어감 |
| s7 claude-code | alice(사용자) | `ANTHROPIC_BASE_URL`, `ANTHROPIC_AUTH_TOKEN`, 새 `CLAUDE_CONFIG_DIR`로 `claude -p` |

### 실행

`_base/.env`(또는 `LF_ENV_FILE`)에 `ANTHROPIC_API_KEY`가 있어야 합니다. 게이트웨이는 언제나 `api.anthropic.com`과 `api.openai.com`을 부르므로 mock이 없습니다. 호출은 `max_tokens` 10 이하입니다.

```bash
labs/v4/ai-gateway/01-up.sh
.venv-v4/bin/python labs/v4/ai-gateway/02-setup.py
.venv-v4/bin/python labs/v4/ai-gateway/03-calls.py
.venv-v4/bin/python labs/v4/ai-gateway/04-controls.py
.venv-v4/bin/python labs/v4/ai-gateway/05-check.py
PLAYWRIGHT=<playwright의 index.mjs 경로> .venv-v4/bin/python labs/v4/ai-gateway/16-budgets.py   # 지출 예산, 01–05 뒤. SCREENS=0이면 스크린샷 없이
.venv-v4/bin/python labs/v4/ai-gateway/17-budgets-check.py
labs/v4/ai-gateway/06-ee-audit.sh                    # 선택: LANGFUSE_EE_LICENSE_KEY 필요
PLAYWRIGHT=<경로> .venv-v4/bin/python labs/v4/ai-gateway/22-guardrails.py   # guardrail, 01(EE=1)과 02 뒤
PLAYWRIGHT=<경로> labs/v4/ai-gateway/23-groups.sh    # 그룹: LANGFUSE_EE_LICENSE_KEY 필요, web·worker를 두 번 재시작
.venv-v4/bin/python labs/v4/ai-gateway/24-guardrails-check.py
labs/v4/ai-gateway/07-litellm-up.sh                  # LiteLLM 비교, 01–05 다음에
.venv-v4/bin/python labs/v4/ai-gateway/08-litellm-setup.py
.venv-v4/bin/python labs/v4/ai-gateway/09-litellm-calls.py
.venv-v4/bin/python labs/v4/ai-gateway/10-compare-check.py
.venv-v4/bin/python labs/v4/ai-gateway/11-chain.py      # LiteLLM을 게이트웨이 앞에, 07–08 다음에
.venv-v4/bin/python labs/v4/ai-gateway/12-chain-check.py
labs/v4/ai-gateway/13-helm-up.sh                     # kind 위 Helm, compose 프로젝트와 무관
.venv-v4/bin/python labs/v4/ai-gateway/14-helm-check.py
labs/v4/ai-gateway/15-helm-down.sh                   # --purge는 Helm 비밀값과 CA까지 삭제
labs/v4/ai-gateway/99-down.sh                        # --purge는 볼륨과 .run/까지 삭제
```

UI는 http://localhost:13000(`_base/.env`의 headless-init 사용자)입니다. **Organization settings → AI Gateway**에 Setup, Models, Gateway keys, Analytics가 있습니다. `LF_ENV_FILE=<경로>`를 주면 다른 클론의 `_base/.env`를 읽습니다. :3000의 공유 스택은 계속 돌아가도 됩니다. 이 프로젝트는 그것과 아무것도 공유하지 않습니다.

### 셀프호스팅: 게이트웨이에 필요한 것

- **Langfuse ≥ 4.75.0**, web과 게이트웨이가 같은 버전. `legacy` 쓰기 모드는 안 됩니다. 게이트웨이 generation은 v4 테이블에만 저장됩니다.
- **web에:** `LANGFUSE_AI_GATEWAY_DEPLOYED=true`(없으면 UI가 게이트웨이가 배포되지 않았다고 표시), `LANGFUSE_AI_GATEWAY_PUBLIC_URL`(UI와 설정 스니펫에 표시), `LANGFUSE_AI_GATEWAY_SERVICE_KEY`, `LANGFUSE_AI_GATEWAY_JWT_PRIVATE_KEY`(ES256 PEM, `openssl ecparam -name prime256v1 -genkey -noout`), 그리고 공급자 키를 암호화하는 `ENCRYPTION_KEY`. 이 값을 바꾸면 저장된 공급자 키를 읽을 수 없습니다.
- **게이트웨이에:** `LANGFUSE_AI_GATEWAY_WEB_URL`, 같은 service key, web에 평문 http로 닿을 때는 `LANGFUSE_AI_GATEWAY_ALLOW_HTTP_WEB_URL=true`(사설 네트워크에서만. web의 응답에 공급자 키가 들어 있습니다).
- **지원 경로는 Helm 차트**(`langfuse.gateway.enabled: true`, 2.2.0 이후 차트)입니다. Langfuse의 Docker Compose 파일에는 게이트웨이가 없습니다. 이 실습은 셀프호스팅 페이지가 다른 구성용으로 적은 방법으로 게이트웨이를 붙였습니다. 읽기 전용 파일시스템, 모든 capability 제거, non-root로 돌았습니다.
- **TLS:** 게이트웨이는 TLS를 직접 종료하지 않습니다. 앞에 프록시나 로드 밸런서를 두고 타임아웃을 120초보다 길게(가장 긴 스트림은 600초), 응답 버퍼링을 끄고, 본문 한도를 16 MiB로 잡으세요. 이 실습은 localhost에서 평문 http를 썼고 `claude -p`는 그대로 받아들였습니다.
- **외부 통신:** 게이트웨이와 web은 공식 공급자 URL을 직접 부르고 `HTTP(S)_PROXY`를 무시합니다. 베타에서는 Azure OpenAI, Amazon Bedrock, 사내 LLM 프록시를 지원하지 않습니다.
- 셀프호스팅에서 게이트웨이 자체에는 **라이선스가 필요 없습니다**(`LANGFUSE_AI_GATEWAY_ENABLED`로 막지 않으면 모든 조직에서 켜짐). 코드는 저장소의 MIT 부분(`ai-gateway/`, `web/src/features/ai-gateway/`)에 있습니다.

### 들어오는 것

모델 호출 하나에 generation 하나입니다. 이름은 API 형식(`anthropic.messages`), `service_name = langfuse-ai-gateway`, OTLP로 들어오고 `ingestion_api_key`는 게이트웨이 키입니다. s4(FULL 모드)에서:

| 필드 | 값 |
|---|---|
| `provided_model_name` | `claude-haiku-4-5-20251001`(요청한 이름 `claude-haiku-4-5`는 `langfuse.gateway.model.requested`에 남음) |
| `usage_details` / `cost_details` | 입력 15, 출력 5토큰 · 0.000015 + 0.000025 = 0.00004 USD |
| `user_id` · `session_id` · `environment` · `tags` · `trace_name` | `end-user-42` · `checkout-<run>` · `production` · `checkout, beta` · `checkout-summary` |
| `input` / `output` | 요청의 `messages`와 `stop_reason`이 있는 assistant 메시지 |
| metadata | `langfuse.gateway.api_key.{id,name}`, `langfuse.gateway.api_key.metadata.{team,cost_center}`, `langfuse.gateway.connection.{id,name,provider}`, `langfuse.gateway.user_id_source`(`api_key_owner`, `client`, `api_key_name`), `langfuse.gateway.ingestion.mode`, `langfuse.gateway.request.id`, `langfuse.gateway.upstream.request.id`(Anthropic의 `request-id`), 본문 크기, 상태 코드, 클라이언트 user agent, 그리고 요청의 `langfuse-metadata` 키(`order`, `region`) |

응답 헤더: `langfuse-trace-id`, `langfuse-observation-id`, `langfuse-request-id`, `langfuse-provider`, 그리고 Anthropic의 `request-id`.

사용자·키·모델별 비용을 ClickHouse에서 바로:

```sql
SELECT user_id,
       metadata_values[indexOf(metadata_names, 'langfuse.gateway.api_key.name')]         AS key_name,
       metadata_values[indexOf(metadata_names, 'langfuse.gateway.api_key.metadata.team')] AS team,
       provided_model_name AS model, count() AS calls, round(sum(total_cost), 6) AS cost_usd
FROM events_full FINAL
WHERE project_id = 'llm-observability' AND has(metadata_names, 'langfuse.gateway.api_key.id')
GROUP BY user_id, key_name, team, model
ORDER BY cost_usd DESC
```

| 사용자 | 키 | team | 모델 | 호출 | 비용(USD) |
|---|---|---|---|---:|---:|
| alice@example.com | alice-laptop | platform | claude-haiku-4-5-20251001 | 7 | 0.039835 |
| bob@example.com | bob-laptop | data | claude-haiku-4-5-20251001 | 3 | 0.000066 |
| *(비어 있음)* | checkout-service | payments | claude-haiku-4-5-20251001 | 1 | 0.000040 |
| checkout-service | checkout-service | payments | claude-haiku-4-5-20251001 | 1 | 0.000040 |
| end-user-42 | checkout-service | payments | claude-haiku-4-5-20251001 | 1 | 0.000040 |
| bob@example.com | bob-temp | data | claude-haiku-4-5-20251001 | 2 | 0.000026 |
| alice@example.com | alice-short | platform | claude-haiku-4-5-20251001 | 1 | 0.000013 |

Alice의 0.0398 USD는 거의 전부 Claude Code 호출 한 번입니다. Claude Code는 약 119 KB의 요청(시스템 프롬프트와 도구 정의 24개)을 보냈고, Anthropic은 프롬프트 캐시 쓰기 31,590토큰으로 보고했습니다. 사용자가 빈 행은 s6입니다. 앱 자신의 trace 안에서는 게이트웨이가 앱 span의 사용자를 그대로 두는데, 그 span에 사용자가 없었습니다. 같은 숫자가 **Organization settings → AI Gateway → Analytics**에도 나오며, 이 화면의 사용자별 차트는 서비스 계정 키를 뺍니다.

### 통제, 측정값

| 통제 | 시험 | 결과 |
|---|---|---|
| 허용 목록 | 자격 증명이 `claude-haiku-4-5-20251001`만 허용 | 모델 목록에 그 ID만 보임. `claude-haiku-4-5-20251001`과 `anthropic-lab:claude-haiku-4-5-20251001` → 200, `claude-sonnet-4-5-20250929` → **403** `permission_error: Model is not allowed for this provider connection`, 별칭 `claude-haiku-4-5`도 → **403**. *Enable all* 뒤에는 별칭 → 200 |
| 만료 | `expiresAt` = 생성 + 40초인 사용자 키 | 만료 전 200, `expiresAt` 뒤 첫 호출(0.1초 뒤)부터 **401** |
| 폐기 | 두 번 써서(조회가 캐시됨) 폐기 | 폐기 뒤 첫 호출부터 **401** |
| 역할 변경 | bob AI_GATEWAY → VIEWER → AI_GATEWAY | 다음 호출부터 401, 키 행이 **삭제됨**. 역할을 되돌린 뒤에도 옛 키는 401이고, 새로 발급한 키 → 200 |
| 역할 변경, 4.88.0(2026-11-29) | 위와 같음 | 다음 호출(0.0초)부터 **403** `permission_error Gateway access forbidden`, 키 행은 **남음**. 역할을 되돌리자 옛 키 → 200, 새 키 → 200 |
| 기록 모드 | `USAGE`에서 호출 한 번 | 사용량과 비용은 기록, `input`과 `output`은 비어 있음, `langfuse.gateway.ingestion.mode = usage` |
| 역할 범위 | AI Gateway 역할 멤버가 `createConnection` 호출 | **403 FORBIDDEN** |
| 감사 로그 | EE 라이선스 없이와 있이 키 생성 + 폐기 | 없이는 기록 없음, 있으면 Postgres `audit_logs`에 `create`, `delete` |

만료, 폐기, 역할 변경은 60초 resolve 캐시를 기다리지 않았습니다. web이 폐기와 역할 변경 때 키를 캐시에서 지우고, 캐시된 조회를 키의 `expiresAt`까지로 자릅니다. 설정과 자격 증명을 바꿔도 그 조직의 캐시가 지워집니다. 역할 변경으로 키가 멈추는 것은 Langfuse가 키를 지우기 때문입니다.

4.88.0에서는 역할을 바꿔도 사용자 키가 남고(langfuse/langfuse#20067: "Role downgrades keep user-bound keys"), 다음 호출부터 401이 아니라 403으로 거부됩니다. 4.88.0에서 처음 두 번 돌린 04는 401만 기다렸기 때문에 키가 poll 한도(60.5초, 90.6초)에서야 멈춘 것처럼 기록했습니다. 직접 찔러 보니 첫 호출부터 403이었고, 지금의 04는 200이 아닌 첫 응답을 기다립니다.

### 지출 예산, 측정값(4.88.0, 2026-11-29)

예산은 4.83.0에서 들어왔고(키별·사용자별 예산, Budgets 페이지, 키·사용자 기본 예산) 4.88.0까지 계속 늘었습니다. 조직 예산(4.84.0, langfuse/langfuse#20460), 예산의 85·95·100 %에서 보내는 이메일 알림(4.84.0, #20605), 기본 초기화 주기 *Never*(#20623), Budgets 표의 *Show traces*(4.86.0, #20805), *Reset budget*(4.87.0, #20735)입니다. 16·17단계가 이 모두를 실제 호출로 돌립니다. 호출 한 번(입력 15토큰, 출력 최대 5토큰)이 0.00004 USD로 잡혀서 예산도 아주 작게 잡았습니다.

셀프호스팅에서 필요한 것은 두 가지입니다. 지출 카운터를 둘 게이트웨이 전용 Redis(`LANGFUSE_AI_GATEWAY_REDIS_URL`. 여기서는 `gateway-redis`이고, total 카운터는 만료되지 않으므로 게이트웨이 README대로 `noeviction`과 AOF를 켰습니다), 그리고 이메일을 보낼 web·worker의 `SMTP_CONNECTION_URL`과 `EMAIL_FROM_ADDRESS`(여기서는 Mailpit)입니다. Budgets 페이지는 **AI Gateway → Budgets**에 있습니다. 관리자는 Users·API keys 탭과 조직 예산을 보고, 멤버는 자기 키만 봅니다.

| 단계 | 한 일 | 결과 |
|---|---|---|
| b1 키 예산 | alice가 이미 $0.0282를 쓴 alice-laptop에 총액 $0.0001 예산을 겁니다 | 예산 전에 쓴 금액은 세지 않습니다. 200, 200, 200 뒤 **429** `rate_limit_error This API key has spent $0.00 of its $0.00 total budget`. 막힐 때 카운터는 $0.00012로, 한 호출만큼 넘었습니다 |
| b2 동시 호출 | 호출 한 번 정도인 $0.00003 예산에 6건을 한꺼번에 | 6건 모두 200, 다음 호출은 429. 카운터는 예산의 8배인 $0.00024까지 올랐습니다. 검사는 호출 전에, 지출 반영은 호출 뒤에 일어납니다 |
| b3 끊긴 스트림 | 첫 `content_block_delta` 뒤에 닫은 스트림, 이어서 끝까지 받은 스트림 | 끊긴 스트림도 $0.000026이 잡혔습니다(Anthropic은 입력 사용량을 `message_start`에 보냅니다). 끝까지 받은 스트림은 비용 전체가 더해졌습니다 |
| b4 사용자 예산 | 관리자가 bob에게 총액 $0.00008. bob이 키 두 개를 번갈아 씁니다 | bob-laptop 200, bob-desk 200, 그다음 두 키 모두 429: `This key's user has spent…` |
| b5 누가 무엇을 | AI Gateway 역할의 alice | 자기 사용자 예산과 키 기본 예산: `FORBIDDEN`. bob의 키에 예산: `NOT_FOUND`. 관리자가 alice 키의 예산을 바꾼 뒤 그 예산의 변경·삭제: `FORBIDDEN` "A gateway admin set this key's spend budget, so only an admin can change it." |
| b6 키 기본 예산 | 관리자가 키 기본 예산 $0.00005 | 자체 예산이 없는 checkout-service가 200, 200, 429. 자체 예산 $0.01을 주자 기본 예산 대신 그것이 적용되어 200 |
| b7 사용자 기본 예산 | 하루 $0.00005인 사용자 기본 예산, carol 합류 | 200, 200, 429 "The budget resets at 2026-11-30T00:00:00Z". 카운터 TTL은 27,499초로 UTC 자정 + 10분까지였습니다. 기본 예산을 지우자 곧바로 200 |
| b8 `NONE` 모드 | 예산 $0.02인 키로 두 번 호출 | 200, 200. 키의 카운터는 그대로였습니다(전후 모두 $0.000147) |
| b9 Redis 중단 | `gateway-redis` 정지 | 예산이 걸린 키: 207–530 ms 만에 **503** `overloaded_error Gateway temporarily unavailable`. 예산 없는 키: 200. 다시 띄운 뒤 200이고 카운터도 남아 있었습니다(AOF) |
| b10 알림 | 같은 예산($0.0000222)의 키 두 개. 하나는 85·95·100 %, 하나는 100 %만. 각각 예산의 90 %가 되도록 한 번씩 호출 | 85·95·100 % 쪽: 85 %의 `WARNING` 행과 이메일 두 통(*Gateway key "alice-warn" reached 85% of its budget*, alice와 owner에게). 100 %만인 쪽: 알림도 이메일도 없음 |
| b11 초기화 | alice가 bob의 사용자 예산을 초기화하려 합니다. 관리자가 Bob 행에서 **Reset budget**을 누릅니다. alice가 자기 키를 초기화합니다 | alice: `FORBIDDEN`, bob은 여전히 429. 관리자의 초기화는 `counting_started_at`만 옮기고(16:30:53 → 16:34:26 UTC) 한도는 그대로 두었으며, bob은 두 키 모두 200. alice의 자기 키는 429에서 200으로 |
| b12 조직 예산 | alice가 시도, 관리자가 총액 $0.00002 | alice `FORBIDDEN`. checkout-service 200, 이어서 자체 예산이 없는 no-budget-service가 429 "This organization has spent…". 지우자 200 |
| b13 이메일 | Mailpit | 17통: 막힌 키·사용자·조직마다 한 통씩(키 주인이나 그 사용자, 그리고 owner에게), 85 % 경고, 초대 3통. bob은 초기화 뒤 다시 예산에 닿아 한도 이메일을 한 번 더 받았습니다 |

![Budgets의 Users 탭: Bob의 예산 도달(점). 화면은 달러 단위로 반올림해서 이 실습의 예산은 $0 / $0으로 보입니다](results/budgets/screens/053-b11-alice-may-not-reset-admin-users.jpg)

![Edit key budget: 초기화 주기 Never, 85·95·100 % 이메일 알림](results/budgets/screens/051-b10-thresholds-alice-edit-dialog.jpg)

![행 메뉴에서 연 Reset user budget?(실행 중 캡처는 다이얼로그가 나타나는 도중이라, 실행 뒤 같은 화면을 다시 열어 찍고 취소했습니다)](results/budgets/screens/083-b11-reset-dialog-recaptured-admin-reset-dialog.jpg)

![Mailpit에 온 85 % 경고](results/budgets/screens/070-b13-mailpit-mailpit-message-1.jpg)

모든 단계를 모든 계정이 새로 불러온 화면으로 확인했습니다. 단계 로그 [results/budgets/steps.md](results/budgets/steps.md)에 스크린샷마다 화면에 나온 표의 행을 적었고, 검사가 읽는 값은 [16-budgets.json](results/budgets/16-budgets.json)에 있습니다. 화면과 `429` 메시지는 센트나 달러 단위로 반올림하므로 1센트도 안 되는 이 예산은 `$0 / $0`으로 보입니다. 정확한 값은 Redis 카운터와 Postgres 행에 있습니다.

돌리지 않은 것: 주·월 단위 창, Redis Cluster, `gateway.spend.usd` 지표, OpenAI 호출의 예산(같은 날 늦게 주·월 단위 창과 Redis Cluster를 돌렸습니다: [4.88.0에서 다시](#4880에서-다시2026-11-29)). 4.88.0 릴리스 뒤에 머지된 변경(langfuse/langfuse#21074, #21084)은 이 릴리스에 없으며 시험하지 않았습니다.

### 4.88.0에서 다시(2026-11-29)

Langfuse 4.88.0에서 01–15단계를 다시 돌리고, 지출 예산 실행에서 빠진 것을 더했습니다([#128](https://github.com/litkhai/langfuse-hols/issues/128)). 위아래의 2026-11-05 표는 4.75.0 측정값 그대로 두고, 4.88.0에서 달라진 점만 여기에 날짜와 함께 적습니다.

**4.75.0과 4.88.0 사이에 바뀐 것, 측정값**

| 질문 | 4.75.0(2026-11-05) | 4.88.0(2026-11-29) |
|---|---|---|
| 역할을 VIEWER로 변경 | 그 사람의 사용자 키가 지워짐 | 키는 남고 다음 호출부터 `403`. 역할을 되돌리면 같은 키가 다시 동작(04단계) |
| Enterprise 라이선스의 감사 기록 | Postgres `audit_logs`에 `create`, `delete` | Postgres와 ClickHouse `audit_logs` 모두에 같은 기록(06단계) |
| 공급자가 거부하는 키로 두 번째 credential 추가 | 시험 안 함 | 추가할 때 거부: `400 Provider connection test failed`(09단계) |
| 셀프호스팅의 rate limit | 없음 | 없음: 한 키로 4.2초에 12번 연달아 불러 모두 `200`(09단계) |
| 지연, 예열 뒤 5회 중앙값(같은 호스트) | 게이트웨이 526 ms, LiteLLM 547 ms, 직접 610 ms | 게이트웨이 335 ms, LiteLLM 339 ms, 직접 372 ms. 두 게이트웨이의 4 ms 차이는 잡음 범위 |

AI Gateway 역할의 멤버는 모든 단계에서 프로젝트의 trace 화면에 *Project Not Found*가 떴습니다(alice와 bob 스크린샷). 이 역할로는 게이트웨이 화면까지만 들어가고 프로젝트에는 들어가지 못합니다.

**주·월 단위 창**([19-windows.py](19-windows.py), 예산 $0.00006, 호출 한 번 반 정도, 일요일인 2026-11-29 22:22–22:24 UTC 측정)

| 단계 | 한 일 | 결과 |
|---|---|---|
| w1 주 단위 | alice가 자기 새 키에 `WEEKLY` 예산 설정 | 200, 200, **429** "…of its $0.00 weekly budget. The budget resets at 2026-11-30T00:00:00Z.". 카운터 창은 월요일 2026-11-23 00:00 UTC부터, TTL은 6,426초로 2026-11-30 00:10 UTC까지(창 끝 + 10분). 표에는 *Resets: Weekly*, *Next reset: in about 2 hours* |
| w2 월 단위 | 관리자가 bob의 새 키에 `MONTHLY` 예산 설정 | 200, 200, **429** "…monthly budget. The budget resets at 2026-12-01T00:00:00Z.". 창은 2026-11-01부터, TTL 92,811초(2026-12-01 00:10 UTC까지). *Next reset: in 1 day* |
| w3 주기 변경 | alice가 w1 예산을 같은 금액의 월 단위로 변경 | limit 행이 새로 생기고 `counting_started_at`도 새로 잡혀 지출을 0부터 다시 셈: 200, 200, 429, 월 단위 창에 집계 |
| w4 경계 넘기 | 22:24 UTC에 막아 둔 두 번째 주 단위 키와 w2의 월 단위 키를 월요일 00:00 UTC 뒤에 다시 호출 | 2026-11-30 00:00:56 UTC에 주 단위 키가 다시 응답: 200, 200, 그다음 **429** "…resets at 2026-12-07T00:00:00Z.". 지출은 2026-11-30 주의 새 카운터(TTL 605,344초)에 쌓였고, 지난주 카운터는 544초가 남아 있었음. 월 단위 키는 그대로 **429** "…resets at 2026-12-01T00:00:00Z." |

게이트웨이는 UTC 달력 경계로 창을 나눕니다. 하루는 자정, 한 주는 월요일, 한 달은 1일부터입니다(v4.88.0의 `ai-gateway/src/spend/window.rs`, 2026-11-29 확인). 월 단위 경계(2026-12-01 00:00 UTC)는 기다리지 않았습니다. 그 창의 끝은 카운터 키와 TTL, `429` 메시지로 확인했습니다.

**Redis Cluster에 둔 지출 카운터**([20-redis-cluster.sh](20-redis-cluster.sh). `redis:7.2.16` master 3개, replica 없음, `cluster-require-full-coverage no`, `noeviction`, AOF)

4.88.0 게이트웨이는 `LANGFUSE_AI_GATEWAY_REDIS_URL`에 모든 노드 URL을 쉼표로 이어 받고, `LANGFUSE_AI_GATEWAY_REDIS_CLUSTER_ENABLED=true`를 함께 줍니다(v4.88.0 게이트웨이 README). 카운터 키에는 조직이 hash tag로 들어 있습니다: `gateway-spend:{<org>}:…`.

| 단계 | 한 일 | 결과 |
|---|---|---|
| 음성 대조 | `…_CLUSTER_ENABLED` 없이 노드 목록만 줌 | 게이트웨이가 바로 종료(exit 1): "LANGFUSE_AI_GATEWAY_REDIS_URL lists several nodes; set LANGFUSE_AI_GATEWAY_REDIS_CLUSTER_ENABLED=true" |
| r1 예산 | 새 키에 총액 $0.00006 | 단일 Redis와 같이 200, 200, **429**. 조직의 카운터 키 두 개가 모두 한 노드의 slot 5438, 즉 `{<org>}`의 slot에 있음 |
| r2 그 노드 정지 | slot 5438을 가진 노드를 멈춤 | 예산 있는 키는 0.6초 안에 **503** `overloaded_error Gateway temporarily unavailable`, 예산 없는 키는 200 |
| r3 다른 노드 정지 | 첫 노드를 되살리고 다른 노드를 멈춤 | 예산 있는 키 429, 429, 429. 카운터가 살아 있는 노드에 있으므로 정상 판정 |
| r4 모두 복구 | 모든 노드 기동 | 429. 카운터 $0.00008이 그대로 남음(AOF) |

한 조직의 지출은 클러스터에 흩어지지 않습니다. 카운터가 slot 하나를 따라가기 때문에, 클러스터가 도움이 되는 경우는 조직이 많을 때나 replica로 장애를 넘길 때(여기서는 돌리지 않음)입니다. 한 조직의 부하를 나누는 데는 도움이 되지 않습니다.

**LiteLLM과 rate limit·fallback 다시 비교**(09단계 재실행, LiteLLM v1.108.0)

| 질문 | Langfuse AI Gateway 4.88.0 | LiteLLM Proxy v1.108.0 |
|---|---|---|
| Rate limit | **셀프호스팅에는 없음:** 4.2초에 12번, 모두 `200`. 4.88.0에는 조직별 분당 요청 수·바이트 한도가 있지만, `RateLimitService`가 `NEXT_PUBLIC_LANGFUSE_CLOUD_REGION`이 설정된 경우(Langfuse Cloud)에만 적용하고 그 밖에는 통과시킵니다(v4.88.0의 `web/src/features/ai-gateway/server/resolve/gatewayRateLimit.ts`, `RateLimitService.ts`, 2026-11-29 확인) | `rpm_limit: 2`: 2026-11-05와 같이 `[200, 200, 429]` |
| 실패하는 모델 | **여전히 fallback 설정 없음:** 없는 모델은 공급자의 `404`가 그대로 전달됨. 게이트웨이는 호출마다 connection 하나만 고르고(`name:model`, 아니면 그 모델을 허용하는 첫 connection, `gatewayModelRoutingService.ts`), 거부되는 키로는 두 번째 credential을 추가할 수 없음(`400`) | `fallbacks`: `haiku-broken`을 `claude-haiku-4-5`로 응답, `x-litellm-attempted-fallbacks: 1` |
| 예산 상한 | 키·사용자·조직·기본 예산, `429`([지출 예산, 측정값](#지출-예산-측정값4880-2026-11-29)) | `max_budget` 0.00006 USD: 2026-11-05와 같이 6번째 호출이 `422 budget_exceeded` |

**Helm: 차트 2.3.0과 Langfuse 4.88.0**([14-helm-check.py](14-helm-check.py). kind 0.33.0, cert-manager v1.20.2, clickhouse-operator 0.0.8, Traefik 42.3.0, 새 클러스터. 차트의 appVersion이 4.83.0이라 `langfuse.image.tag: 4.88.0`)

| 확인 | 결과(2026-11-29) |
|---|---|
| 차트가 배포한 것 | `docker.langfuse.com/langfuse/ai-gateway:4.88.0` replica 2개, PDB `maxUnavailable: 1`, `terminationGracePeriodSeconds: 350`. 2.2.3과 같음 |
| 지출 카운터 | 차트 2.3.0은 게이트웨이를 번들 Valkey에 연결(`LANGFUSE_AI_GATEWAY_REDIS_URL` `redis://langfuse-redis:6379`. `noeviction`이 아닌 Valkey는 차트 검증이 거부). 총액 $0.00006 예산을 건 키: 200, 200, 429 |
| TLS, HTTPS로 SDK와 Claude Code | 2026-11-05와 같음: CA 없이는 거부, CA와 함께면 200. `claude -p`는 `NODE_EXTRA_CA_CERTS`가 있어야 함 |
| 스트림을 처리하던 파드 삭제 | 8,000토큰 스트림이 49.5초 더 이어져 끝남. 파드가 `gateway draining`을 기록, generation 저장 |
| rolling restart | 새 파드 준비 16.0초, 이전 파드 정리 28.6초 |
| 트래픽 중 파드 삭제 | 20건 모두 `200` |
| replica 1개(결함 실행) | 새 파드가 준비될 때까지 20건 중 12건 `503` |
| 첫 설치의 가격 | 이번에도 worker가 시작할 때 기본 모델 가격을 못 읽어 13-helm-up.sh가 재시작했고, 그 뒤 호출마다 가격이 붙음(0.00004 USD). 새 설치 세 번 모두 같았음 |

### 가드레일, 측정값(4.94.0, 2026-12-07)

가드레일은 4.89.0(2026-11-30)에서 정식 출시됐습니다. PII·비밀값·프롬프트 인젝션 preset, 키워드 목록, 직접 쓴 정규식으로 만드는 정규식 가드레일이 있고, Amazon Bedrock, OpenAI Moderation, Lakera, decision model도 있습니다. 가드레일마다 동작(BLOCK, REDACT, LOG), 범위(마지막 턴, 입력 전체, 출력, 또는 둘 다), 대상(조직 전체, 그룹, 사용자, API 키)을 정합니다. 22단계는 정규식 가드레일을 실제 호출로 돌립니다. alice의 키, 사용자 bob, 조직 전체에 가드레일을 걸고, 단계마다 admin·alice·bob 화면을 확인합니다.

| 단계 | 한 일 | 결과 |
|---|---|---|
| g02 관리 권한 | alice와 bob(AI Gateway 역할)이 목록 조회와 생성을 시도 | 조회는 되고 생성은 둘 다 `FORBIDDEN`. 화면에서 멤버는 남의 가드레일 대상을 종류(*Group*, *API key*)로만 보고, 자기 키는 이름으로 봅니다. 관리자는 모든 이름을 봅니다 |
| g03 미리보기 | 편집 화면의 정규식 미리보기에 PII가 든 글과 한국어 글을 넣음 | PII 4건(전화번호 하나가 `+1 415 555 0100`과 `415 555 0100`로 두 번 잡힘), 한국어 단어 2개 모두 |
| g04 REDACT | `pii-redact`(email, phone preset)를 alice의 키에, 마지막 턴 범위로 | **200**. 모델이 받은 글은 `contact [REDACTED] or [REDACTED]`였고 그대로 따라 말했습니다. trace 입력에도 `[REDACTED]`. generation은 `WARNING`, 상태 *Request matched a guardrail*, `guardrails.outcome = redact` |
| g05 범위 | 첫 턴에 이메일이 있는 3턴 대화를 LAST_TURN으로, 이어서 ENTIRE_INPUT으로 | LAST_TURN은 첫 턴을 건드리지 않았고, ENTIRE_INPUT은 첫 턴도 가렸습니다. 수정 뒤 0.9 s에 적용 |
| g06 BLOCK | `secrets-block`(GitHub, Anthropic, AWS 키 preset)을 조직 전체에. bob과 alice가 생성한 가짜 `ghp_` 토큰을 보냄 | 19–20 ms 만에 **400** `invalid_request_error Request blocked by guardrail "secrets-block"`. 거부된 호출도 둘 다 trace에 남습니다(`error.type = guardrail_blocked`). **bob의 trace 입력에는 토큰이 그대로 있습니다.** alice의 입력은 비어 있고 `request.input_omitted = guardrail`입니다. alice의 키에는 REDACT 가드레일도 걸려 있기 때문입니다 |
| g07 LOG | `injection-log`(프롬프트 인젝션 preset 3개, 입력 전체)를 조직 전체에 | 모델 답과 함께 **200**. trace는 `WARNING`, `guardrails.outcome = log`. *Flagged requests*는 그날 모든 가드레일을 합쳐 5건 |
| g08 키워드 | `korean-words`(대외비, 극비)를 사용자 bob에게 | bob **400**, 같은 글을 보낸 alice는 **200**. 문서는 키워드 목록을 ASCII 단어로 설명하지만 한국어 단어도 걸렸습니다 |
| g09 OUTPUT | `output-email`을 checkout-service에. 모델에게 이메일 주소를 쓰게 함 | JSON: 588 ms 뒤 **400** `Response blocked by guardrail "output-email"`(모델은 답했음, `upstream.status_code = 200`). 스트림: SSE 이벤트 없이 HTTP 오류 하나로 **400**. 이메일이 없는 스트림은 200 |
| g09 버퍼링 | 숫자 60개를 세는 스트림을 출력 가드레일이 있을 때와 없을 때 | 있으면 헤더가 1,014 ms 중 1,014 ms에 왔습니다. 답 전체를 붙잡아 두고 검사한 뒤 보냅니다. 없으면 1,043 ms 중 520 ms. 문서도 출력 가드레일이 응답을 버퍼링한다고 적고 있습니다 |
| g10 decision model | Anthropic 연결로 *Test* 버튼과 `create` | 둘 다 거부: `Selected gateway connection does not support decision models`(OpenAI와 Vercel 연결만 지원, `server/provider/registry.ts`) |
| g11 삭제 | `korean-words` 삭제 | 0.8 s 뒤 bob의 다음 호출 200 |
| g12 화면 | 모든 계정으로 Guardrails 화면, 행 3개 클릭 | 가드레일 4개가 종류, 범위, 동작, 대상, *Flagged 7d*와 함께 나옵니다. 행을 누르면 그 행이 선택되고 차트가 그 가드레일로 좁혀질 뿐, 상세 화면은 없습니다 |

![Guardrails 화면: Flagged requests와 22단계의 가드레일 4개(admin)](results/guardrails/screens/024-g12-overview-admin-guardrails.jpg)

![alice가 본 같은 화면: 남의 대상은 종류로만 보입니다](results/guardrails/screens/026-g12-overview-alice-guardrails.jpg)

모든 단계는 새로 불러온 화면으로 확인했습니다. [results/guardrails/steps.md](results/guardrails/steps.md)에 스크린샷마다 화면에 나온 표의 행이 있고, [22-guardrails.json](results/guardrails/22-guardrails.json)에 판정이 읽는 값이 있습니다. 가짜 토큰은 실행마다 새로 만들고 결과 파일에 저장하지 않으며 단계 로그에서도 잘라 냅니다. g06의 trace 스크린샷에는 보입니다.

**정리**(*권장*): 비밀값과 PII를 막는 BLOCK 가드레일에는 같은 대상에 REDACT 가드레일을 함께 거세요. BLOCK 하나로만 거부된 요청은 입력이 trace에 남으므로, 막은 비밀값이 Langfuse에는 저장됩니다.

### 그룹 예산과 그룹 가드레일, 측정값(4.94.0, 2026-12-07)

그룹은 4.93.0(2026-12-03)에서 조직 설정에 들어왔습니다. 직접 만들거나 SCIM으로 동기화하고, 예산(그룹 전체 합계, 또는 멤버마다의 기본 예산)과 가드레일의 대상으로 씁니다. 그룹 관리에는 `admin-api` entitlement가 필요하므로 셀프호스팅에서는 Enterprise 라이선스가 있어야 합니다. 23단계는 세 번째 멤버 carol을 더하고 그룹 두 개를 만듭니다. **platform** = alice, **data** = bob과 carol. 호출 한 번은 0.00004 USD로 계산됐습니다.

| 단계 | 한 일 | 결과 |
|---|---|---|
| gr02 관리 권한 | alice가 그룹 조회와 생성을 시도 | 둘 다 `FORBIDDEN` |
| gr04 그룹 합계 | platform에 합계 $0.0002 | alice는 다섯 번 200, 여섯 번째에 **429** `A group this user belongs to has spent $0.00 of its $0.00 total budget`. bob과 carol은 200. alice는 이 예산을 지울 수 없습니다(`FORBIDDEN`). alice에게 사용자 예산 $1을 줘도 계속 **429**. 예산은 겹쳐 적용됩니다. 본인 예산이 더 넉넉해도 그룹 합계가 막습니다 |
| gr05 멤버 기본 예산 | data에 멤버 기본 예산 $0.00012 | bob은 네 번째 호출에서 **429** `This key's user has spent…`(메시지는 그룹이 아니라 사용자 예산이라고 말합니다). carol은 여전히 200이었다가 자기 네 번째 호출에서 429. 멤버마다 카운터가 따로입니다. bob에게 사용자 예산을 주면 기본 예산을 대신해 0.5 s 뒤 200 |
| gr06 가입, 탈퇴 | data를 $1로 올리고, carol을 이미 다 쓴 platform에 넣었다가 뺌 | 넣자마자 첫 호출이 **429**, 빼고 0.7 s 뒤 200 |
| gr06b 기본 예산 두 개 | carol을 멤버 기본 예산 $0.00004인 **ops**에도 넣고, 이어서 data에서 뺌 | data($1)와 ops에 같이 있을 때 200, 200, 200. 더 넉넉한 기본 예산이 적용됩니다. ops에만 있을 때 2.6 s 뒤 429 |
| gr07 그룹 가드레일 | `data-korean-words`(BLOCK, 대외비, 극비)를 data에 | bob과 carol **400**. alice는 이 가드레일에 걸리지 않습니다(alice의 429는 다 쓴 platform 합계 때문) |
| gr08 카운터 유실 | 게이트웨이 Redis에서 platform 카운터를 지움 | 예산이 생긴 지 몇 분이라 게이트웨이는 0부터 다시 셌습니다. 200, 카운터 $0.00004. Postgres에서 `counting_started_at`을 31일 앞으로 당기자 게이트웨이가 Langfuse 기록으로 카운터를 다시 만들었습니다. 52.1 s 뒤(10번 시도) **429**, 카운터 $0.0006 |
| gr09 화면 | Budgets → Groups, Groups 설정, 그룹 지출 조회 | owner는 그룹별 일일 지출을 받습니다(`executeGroupSpendQuery`): platform $0.001857, data $0.001204. 화면은 1센트도 안 되는 예산을 `$0 / $0 total`로 보여 줍니다 |
| n01 라이선스 없이 | 그룹과 예산은 둔 채 web과 worker를 라이선스 없이 재시작 | 그룹 API는 모두 거부: `Unauthorized, user does not have access to entitlement: admin-api`(조회, 생성, 그룹 예산, 그룹 가드레일, Budgets의 Groups 탭). 게이트웨이는 그래도 둘 다 적용했습니다. alice **429**(platform 합계), bob **400**(`data-korean-words`). Guardrails 화면(`v4.94.0 OSS`)에도 그룹 가드레일이 그대로 보입니다 |

![Budgets → Groups: platform 합계 도달(점), data는 아직 예산 없음(admin)](results/groups/screens/006-gr04-group-total-admin-groupbudgets.jpg)

![라이선스 없이: 그룹 가드레일이 그대로 보이고 계속 적용됩니다](results/groups-nolicence/screens/003-n01-nolicence-admin-guardrails.jpg)

게이트웨이가 카운터를 되살리는 방식: 사라진 TOTAL 카운터는 예산이 30일에서 10분을 뺀 기간 이상 셌을 때만 Langfuse에 기록된 지출로 다시 만듭니다. 그보다 짧게 센 예산은 한 번도 쓰지 않은 것으로 봅니다(v4.94.0의 `ai-gateway/src/spend/window.rs` `may_have_expired`와 `restore.rs`. 그룹 합계는 langfuse/langfuse#21513부터, 4.94.0에 포함). gr08은 30일을 기다리지 않고 이 분기를 타려고 Postgres의 예산 행을 앞당깁니다. 다시 만든 카운터($0.0006)는 `executeGroupSpendQuery`가 준 platform 지출($0.001857, 그룹이 생기기 전 호출까지 포함한 alice의 모든 호출)보다 작습니다. 복원이 어떤 지출을 고르는지는 더 추적하지 않았습니다.

단계 로그: [results/groups/steps.md](results/groups/steps.md), [results/groups-nolicence/steps.md](results/groups-nolicence/steps.md).

**정리**(*권장*): 팀이 함께 쓰는 상한은 그룹 합계로, 팀원 한 명 한 명의 상한은 멤버 기본 예산으로 거세요. 사람에게 따로 주는 예산은 멤버 기본 예산을 대신할 때만 쓰세요. 그룹 합계를 넘게 해 주지는 않습니다. 게이트웨이 Redis는 이 실습처럼 AOF로 두세요. 30일이 안 된 예산의 카운터를 잃으면 0부터 다시 셉니다.

### 셀프호스팅의 evaluator 미리보기(4.94.0, 2026-12-07)

라이선스를 넣은 같은 스택에 admin으로 들어가 확인했고, 저장한 것도 모델 호출도 없습니다([results/eval-preview/steps.md](results/eval-preview/steps.md)). *Evaluators → New evaluator*에는 **LLM-as-a-judge**, **Code evaluator**, **Decision model**이 있습니다. 양식 아래 *Test with sample observations*가 observation을 거르고(Root spans, Generations, Experiments, Tools) 게이트웨이 generation 66건을 보여 줬습니다. 하나를 누르면 양식 옆 패널에 그 trace가 열리고 해당 observation이 선택됩니다. trace 단위 대상은 없습니다. trace 평가는 Langfuse Cloud에서만 열립니다(v4.94.0의 `web/src/features/evals/transcriptEvalsAccess.ts`).

![New evaluator 양식 옆에 샘플 observation을 연 화면](results/eval-preview/screens/03-sample-selected.jpg)

### LiteLLM Proxy와 비교

같은 질문, 같은 Anthropic 키, 같은 사람과 키 metadata, 같은 Langfuse 프로젝트입니다. LiteLLM은 `langfuse_otel`(OTel v2, `llm_only`, 메시지 내용 포함)로 generation을 보냅니다. 2026-11-05 측정.

| 질문 | Langfuse AI Gateway 4.75.0 | LiteLLM Proxy v1.108.0 |
|---|---|---|
| 클라이언트 변경 | base URL + 키. SDK, 스트리밍, `claude -p` 동작 | 같음(`/v1/messages`) |
| 응답 본문 | 그대로 전달(`model: claude-haiku-4-5-20251001`) | 바뀜: `model`이 요청한 이름 `claude-haiku-4-5` |
| 공급자 키 위치 | Langfuse Postgres에 암호화. 게이트웨이에는 없음 | 프록시가 보관(여기서는 환경 변수. LiteLLM DB에 둘 수도 있으나 시험하지 않음) |
| 클라이언트 키 저장 | 해시 | 해시 |
| 호출의 주인 | Langfuse `user_id` = 키 주인. 헤더로 못 바꿈 | 키 주인(`user_api_key_user_id`)은 못 바꿈. 최종 사용자는 클라이언트가 정함(`x-litellm-end-user-id`). 둘 다 metadata에만 있고 Langfuse `user_id`는 27개 중 27개가 비어 있음 |
| Langfuse의 키·팀·태그 | 키 이름, 키 metadata, `langfuse-*` 헤더 | 키 별칭, 팀, 최종 사용자, `x-litellm-tags` |
| 세션 | 에이전트에서(`claude-code:<id>`) 또는 헤더 | Claude Code의 세션 ID. 그 밖에는 비어 있음 |
| 앱 span의 `traceparent` | 같은 trace, **앱 span의 자식** | 같은 trace, **부모 없음**(평평함) |
| 모델 제한 | 정확한 ID: 별칭은 `403` | 정확한 이름: 별칭은 `403 key_model_access_denied` |
| 만료, 폐기 | 다음 호출부터 `401` | 다음 호출부터 `401` |
| 사람이 떠날 때 | 역할 변경이 사용자 키를 지움 | 사용자 삭제가 키를 지움 |
| 예산 상한 | 없음 | `max_budget` 0.00006 USD: 6번째 호출이 0.000065에서 `422 budget_exceeded`(한 호출만큼 초과) |
| Rate limit | 셀프호스팅에는 없음 | `rpm_limit: 2`: `[200, 200, 429]` |
| 실패하는 모델 | 에러가 클라이언트로(`404`), fallback 설정 없음 | `fallbacks`: 다음 모델로 응답, `x-litellm-attempted-fallbacks: 1` |
| 공급자 | OpenAI, Anthropic | 문서상 100개 이상(여기서는 Anthropic만 실행) |
| 라이선스 없는 감사 로그 | 없음(Enterprise) | 없음(`LiteLLM_AuditLog` 0행, 문서상 Enterprise) |
| 지연 시간, 워밍업 뒤 5회 중앙값 | 526 ms | 547 ms(새 연결로 한 직접 호출: 610 ms) |
| 추가 인프라 | Langfuse 옆 상태 없는 컨테이너 하나 | 프록시와 전용 Postgres |
| Langfuse의 비용 | Langfuse 모델 가격표로 계산 | LiteLLM이 계산한 비용을 provided cost로 보냄 |

두 게이트웨이가 직접 호출보다 빨랐던 것은 upstream 연결을 재사용하기 때문입니다. 직접 호출 쪽은 매번 새 연결을 열었습니다. 한 호스트에서 5회라 두 게이트웨이 사이의 21 ms 차이는 오차 범위입니다.

**정리** (*권장, 측정 아님*):
- 예산 상한, rate limit, fallback, OpenAI·Anthropic 밖의 공급자가 필요하면: 지금은 LiteLLM에 있고 Langfuse 게이트웨이에는 없습니다. (2026-11-29, 4.88.0: 예산 상한은 이제 있습니다. rate limit은 Langfuse Cloud에만 있고 fallback은 여전히 없음을 측정했습니다.)
- trace를 기록 그 자체로 쓰고 싶으면(사용자 칸, 앱 span 아래 중첩, 공급자 응답 그대로, 그 위의 평가): Langfuse 게이트웨이가 별도 작업 없이 줍니다.
- 둘 다, 즉 LiteLLM을 앞에 두고 `langfuse_otel`로 보내면: 상한·제한·fallback은 LiteLLM이, generation은 Langfuse가 갖습니다. 다만 사람 정보가 metadata에만 있고(`user_api_key_*`로 필터, Users 화면은 비어 있음) generation이 앱 span 아래에 들어가지 않습니다.
- LiteLLM은 버전이나 digest로 고정하고 cosign 서명을 확인하세요. 2026-10-21 릴리스 파이프라인이 뚫려, 자격 증명을 훔치는 악성 코드가 PyPI의 `litellm==1.107.0`으로 약 2시간, Docker 태그 `v1.107.0`, `latest`, `main-latest`, `main-stable`로 약 2.5시간 배포됐습니다(LiteLLM 사고 보고). 이 저장소는 2026년(2026-11-05까지) GitHub 보안 공지를 18건 냈고 그중 5건이 critical입니다. Langfuse 저장소는 2건입니다. 공지 건수는 보안 등급이 아니라 업그레이드를 얼마나 자주 계획해야 하는지를 말해 줍니다.

### LiteLLM을 게이트웨이 앞에 잇기

LiteLLM의 모델 `haiku-via-gateway`가 Anthropic 경로를 게이트웨이로 보냅니다(`api_base: http://ai-gateway:8080/anthropic`, LiteLLM이 `/v1/messages`를 붙임). 키는 게이트웨이의 서비스 계정 키 `litellm-upstream`이고, 클라이언트는 LiteLLM 가상 키를 그대로 씁니다. 2026-11-05 측정:

| 질문 | 결과 |
|---|---|
| 응답이 오나 | `200`. 응답의 `model`은 LiteLLM의 이름 `haiku-via-gateway` |
| LiteLLM 예산 상한 | 0.00004 USD 키의 두 번째 호출이 `422`. 막힌 호출은 게이트웨이까지 가지 않음 |
| Fallback `haiku-broken-chain` → `haiku-via-gateway` | `200`, `x-litellm-attempted-fallbacks: 1`, 게이트웨이가 기록 |
| 호출당 기록 | **두 개**. LiteLLM의 것과 게이트웨이의 것이 서로 다른 trace에 있음(LiteLLM이 위쪽으로 `traceparent`를 보내지 않음). 프로젝트 비용이 두 번 잡힘 |
| 게이트웨이가 보는 사람 | 모든 호출이 한 사람: 키 `litellm-upstream`(사용자 출처 `api_key_name`) |
| 클라이언트 헤더 | `langfuse-user-id`는 전달되지 않음(LiteLLM은 `x-` 헤더만 넘김). `x-pass-langfuse-user-id`, `x-pass-langfuse-tags`도 `/v1/messages`에서는 도착하지 않음 |
| 위쪽 키가 틀리면 | 첫 호출 `401`. 이후 LiteLLM이 그 배포를 쉬게 해서(cooldown) `429 No deployments available`(결함 실행) |

**정리** (*권장*): LiteLLM의 상한·fallback이 필요하면서 공급자 키도 LiteLLM 밖에 두고 싶을 때만 이으세요. 그때는 Langfuse로 보내는 쪽을 하나만 켜거나 서로 다른 프로젝트로 나누고, 사람별 분석은 LiteLLM의 metadata로 하세요. 게이트웨이에는 LiteLLM의 키 하나만 보입니다.

### Helm, TLS, replica 2개

지원하는 셀프호스팅 경로를 로컬 kind 클러스터에서 돌렸습니다. kind 0.33.0(노드 하나), cert-manager v1.20.2와 clickhouse-operator 0.0.8(차트의 ClickHouse는 operator 위에서 돌아감), TLS 앞단 Traefik 42.3.0(v3.7.17), langfuse 차트 2.2.3(Langfuse 4.75.0)과 [helm/values.yaml](helm/values.yaml): `langfuse.gateway.enabled: true`, `replicas: 2`, `gateway.127.0.0.1.nip.io`에 TLS Ingress. Langfuse 페이지는 ingress-nginx 어노테이션을 예로 들지만 ingress-nginx는 2026년 3월에 퇴역했으므로(Kubernetes 공지, 저장소는 archive 상태이고 마지막 push 2026-03-23) Traefik을 썼습니다. Traefik은 응답을 버퍼링하지 않고, 긴 타임아웃(`620s`)은 entrypoint에 둡니다. 2026-11-05, 지운 클러스터에서 처음부터 측정:

| 검사 | 결과 |
|---|---|
| 차트가 배포하는 것 | replica 2개인 게이트웨이 Deployment, Service, Ingress, PDB `maxUnavailable: 1`, `terminationGracePeriodSeconds: 350`. web에는 `LANGFUSE_AI_GATEWAY_DEPLOYED=true`와 공개 URL. 게이트웨이는 클러스터 안 Service로 web에 http로 접속(`LANGFUSE_AI_GATEWAY_ALLOW_HTTP_WEB_URL=true`) |
| TLS | 실습 CA로 `/health` `200`, CA 없이는 `CERTIFICATE_VERIFY_FAILED` |
| HTTPS 클라이언트 | CA를 준 Anthropic SDK(anthropic 1.12.1은 httpx2 위에서 돌아서 `anthropic.DefaultHttpxClient(verify=…)`로 넘겨야 하고 `httpx.Client`는 거부됨). `claude -p`는 `NODE_EXTRA_CA_CERTS` 없이는 실패, 있으면 동작 |
| 스트림을 처리하던 파드를 지움 | 스트림이 49.5초 더 이어져 끝까지 나옴(8,000토큰). 그 파드가 `gateway draining`을 기록. generation도 기록됨 |
| Rolling restart | 새 파드 준비 16.4초, 이전 파드가 모두 사라지기까지 28.9초 |
| 트래픽 중 파드 하나 삭제 | 20건 중 20건 `200` |
| replica 1개(결함 실행) | 하나뿐인 파드를 지우자 새 파드가 준비될 때까지 20건 중 14건 `503` |
| 첫 설치의 가격 계산 | worker가 Postgres보다 먼저 떠서 `Error upserting default model prices`를 남기고 다시 시도하지 않음: 모델 행 87개, `claude-haiku-4-5` 없음, 모든 비용 0. worker를 재시작하자 188개가 되고 비용이 붙음. 13-helm-up.sh가 이제 이 재시작을 함. 처음부터 설치한 두 번 모두 발생 |

짧은 스트림은 파드가 `SIGTERM`을 받기도 전에, 10초 `preStop` 대기 안에 끝납니다. 8,000토큰 스트림은 그보다 길어서 drain 단계가 받아 냈습니다.

### 이미지 서명(LiteLLM)

`ghcr.io/berriai/litellm@sha256:c560d317…`을 LiteLLM 커밋 `e82a3c6`의 `cosign.pub`로 `cosign verify`(cosign v3.1.4)했고, 검증됐습니다. 키 파일의 SHA-256은 LiteLLM 문서에 적힌 지문(`e3fe3e08…`)과 같습니다. 음성 대조: 10월 교체 전의 키(커밋 `0112e53`)로는 `no matching signatures`입니다.

### 한계

- **허용 목록은 모델이 아니라 문자열을 맞춥니다.** 공급자의 모델 목록은 오래된 모델에는 날짜가 붙은 ID(`claude-haiku-4-5-20251001`), 새 모델에는 날짜 없는 ID를 줍니다. 자격 증명에 명시적인 목록이 생기면 별칭을 보내는 클라이언트는 `403`을 받습니다. 클라이언트가 실제로 보내는 ID를 허용하거나, 목록에 있는 ID를 보내게 하세요.
- **게이트웨이 권한을 잃으면 키가 지워집니다**(4.75.0. 4.88.0은 키를 남기고 403으로 거부합니다. [통제, 측정값](#통제-측정값) 참고). VIEWER(또는 NONE)로 바꾸면 그 사람의 사용자 키가 바로 삭제되고, 역할을 되돌려도 복구되지 않습니다. 멤버십 변화에도 살아 있어야 하는 것은 서비스 계정 키로 쓰세요.
- **셀프호스팅에서 감사 기록에는 Enterprise 라이선스가 필요합니다**(`isAuditLogEnabled`: Cloud는 항상, 셀프호스팅은 `audit-logs` entitlement가 있을 때만). 없으면 키 생성과 폐기가 아무 흔적도 남기지 않습니다.
- **OpenAI 경로는 실행하지 않았습니다**(OpenAI 키 없음. 2026-11-29에도 로컬 키가 `401`을 돌려줘 다시 빠졌습니다). Responses, Chat Completions, Codex, Copilot은 Langfuse 문서에 있지만 여기서 시험하지 않았습니다.
- **LiteLLM, 실행하지 않은 것:** Enterprise 기능(5명 넘는 SSO, 감사 로그, 키별 guardrail), Redis와 프록시 여러 대, DB에 저장한 자격 증명, 사용자·팀 예산, LiteLLM 쪽의 긴 스트림과 장애.
- **실행하지 않은 것:** 클라우드 클러스터의 Helm 차트, HPA, cert-manager가 발급한 인증서, 메모리 예산과 부하 시 `503`, Claude Desktop, Claude Code 턴 묶기(`CLAUDE_CODE_PROPAGATE_TRACEPARENT`), `NONE` 모드, Langfuse Cloud와 그 rate limit.
- **알려진 베타 비용 버그**(Langfuse 목록, 여기서 재현하지 않음): 실패하거나 취소된 OpenAI 호출의 추정 비용, OpenAI 캐시 쓰기 $0, Anthropic 1시간 캐시 쓰기를 5분 요율로 계산. 5 MiB가 넘는 입력은 저장되지 않고, 1 MiB가 넘는 출력은 기록에서 잘립니다.
- **Analytics는 지워진 키의 이름을 잃습니다.** 폐기되거나 역할 변경으로 지워진 키는 *Cost by gateway key*에 ID로만 나옵니다. 이름은 각 generation의 `langfuse.gateway.api_key.name`에 남아 있으므로 ClickHouse 쿼리에서는 보입니다.
- **키 metadata는 만들 때 정해집니다.** `team`이나 `cost_center`를 바꾸려면 새 키를 발급하고 옛 키를 폐기하세요.
- Claude Code는 기본적으로 **모델 호출 하나가 trace 하나**입니다(s7: 호출 하나, trace 하나, 세션 `claude-code:<id>`). 세션이나 턴 묶기를 쓰세요.
- **이름이 일반적입니다:** 모든 generation이 `anthropic.messages`입니다. 다른 이름이 필요하면 호출마다 `langfuse-trace-name`을 주세요.
- **가드레일, 실행하지 않은 것**(2026-12-07): Amazon Bedrock, OpenAI Moderation, Lakera(각각 따로 계정이 필요), decision model(OpenAI나 Vercel 연결이 필요하고 Anthropic 연결은 거부됨), OpenAI 경로의 가드레일. Topics와 trace 단위 평가는 범위에서 뺐습니다([#134](https://github.com/litkhai/langfuse-hols/issues/134)). trace 단위 평가는 소스상 Cloud 전용입니다.
- **BLOCK 하나로는 거부된 입력이 trace에 남습니다**(4.94.0). 같은 요청에 REDACT 가드레일이 함께 걸려야 입력이 빠집니다(`request.input_omitted = guardrail`). 가드레일 문서에는 이 내용이 없습니다.
- **TOTAL 카운터를 잃으면 0부터 다시 셉니다.** 예산이 30일이 안 됐을 때입니다(4.94.0). 그룹 합계로 쟀고, 소스는 키와 사용자 합계에도 같은 규칙을 씁니다.
- **셀프호스팅에서 그룹 관리에는 Enterprise 라이선스가 필요합니다**(`admin-api`). 라이선스가 없으면 그룹을 조회하거나 바꾸거나 새 예산과 가드레일에 쓸 수 없지만, 이미 있는 것은 계속 적용됩니다. SCIM 그룹 동기화는 돌리지 않았습니다.

### 출처(모두 2026-11-04 확인)

위 English 절의 목록과 같습니다: Helm과 TLS 앞단(langfuse 차트 2.2.3, Traefik 차트 42.3.0, Ingress NGINX 퇴역 공지와 archive된 저장소, LiteLLM 헤더 전달 문서; 2026-11-05 확인), LiteLLM 문서(가상 키, 예산·rate limit, 최종 사용자, fallback, Claude Code, OpenTelemetry v2, 감사 로그, 이미지 보안, 2026-10-21 사고 보고, 보안 공지, 릴리스; 2026-11-05 확인), Langfuse AI Gateway 문서(개요, 개념, 관리자 설정, 첫 요청, 키, 모델 관리, tracing, REST API, Analytics, 알려진 한계, 셀프호스팅, Claude Code), 릴리스 v4.75.0과 `langfuse/ai-gateway` 이미지, v4.75.0 소스 파일. 가드레일과 그룹(2026-12-07 확인): Guardrails와 Budgets 문서, changelog 2026-11-27·11-30·12-02·12-03, 릴리스 v4.89.0–v4.94.0과 langfuse/langfuse#21513, v4.94.0 소스 파일(English 절에 목록).
