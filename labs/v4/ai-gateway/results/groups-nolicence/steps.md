# 23-groups.py without the licence — step log

Run 2026-12-07 10:36 UTC · Langfuse web, worker and ai-gateway 4.94.0 · claude-haiku-4-5 through the gateway · screenshots in [screens/](screens/), each taken on a freshly loaded page.

## n01 — web and worker without the Enterprise licence

Time: 10:37:10 UTC

Done:

- 23-groups.sh restarted web and worker without LANGFUSE_EE_LICENSE_KEY; the groups, budgets and guardrails of gr03–gr07 stay in Postgres
- owner: list and create groups, set a group budget, create a group guardrail, list group budgets
- alice: one call (platform total spent in gr04); bob: the Korean sentence (data guardrail of gr07)

Measured:

- groups.list: refused FORBIDDEN — “Unauthorized, user does not have access to entitlement: admin-api”
- groups.create: refused FORBIDDEN — “Unauthorized, user does not have access to entitlement: admin-api”
- group budget: refused FORBIDDEN — “Unauthorized, user does not have access to entitlement: admin-api”
- group guardrail: refused FORBIDDEN — “Unauthorized, user does not have access to entitlement: admin-api”
- budget list: refused FORBIDDEN — “Unauthorized, user does not have access to entitlement: admin-api”
- alice: HTTP 429 in 20 ms — “rate_limit_error A group this user belongs to has spent $0.00 of its $0.00 total budget. An admin can raise or remove the budget.”
- bob: HTTP 400 in 33 ms — “invalid_request_error Request blocked by guardrail "data-korean-words"”

UI:

- **admin** · groups · `/organization/ch-workshop/settings/groups` → [001-n01-nolicence-admin-groups.jpg](screens/001-n01-nolicence-admin-groups.jpg)
- **admin** · groupbudgets · `/organization/ch-workshop/ai-gateway/budgets?tab=groups` → [002-n01-nolicence-admin-groupbudgets.jpg](screens/002-n01-nolicence-admin-groupbudgets.jpg)
  - `A Alice | $0 / $1 | Never`
  - `B Bob | $0 / $1 | Never`
  - `C Carol | Unlimited`
  - `WA Workshop Admin | Unlimited`
- **admin** · guardrails · `/organization/ch-workshop/ai-gateway/guardrails` → [003-n01-nolicence-admin-guardrails.jpg](screens/003-n01-nolicence-admin-guardrails.jpg)
  - `Aa data-korean-words | Last turn | Block | data | 3`
  - `PII output-email | Output | Block | checkout-service | 2`
  - `INJ injection-log | Entire input | Log | Everyone | 1`
  - `*** secrets-block | Last turn | Block | Everyone | 2`
  - `PII pii-redact | Entire input | Redact | alice-laptop | 2`
- **alice** · groupbudgets · `/organization/ch-workshop/ai-gateway/budgets?tab=groups` → [004-n01-nolicence-alice-groupbudgets.jpg](screens/004-n01-nolicence-alice-groupbudgets.jpg)
  - `alice-laptop | A Alice | Unlimited`
