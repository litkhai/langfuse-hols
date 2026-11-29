# 16-budgets.py step log

Run 2026-11-29 16:29 UTC · Langfuse web, worker and ai-gateway 4.88.0 · claude-haiku-4-5 through the gateway · screenshots in [screens/](screens/), each taken on a freshly loaded page.

## b0 — before any budget

Done:

- 01–05 ran on this stack; no budget exists yet

Measured:

- gateway_spend_limits rows: 0

UI:

- **admin** · users · `/organization/ch-workshop/ai-gateway/budgets` → [001-b00-start-admin-users.jpg](screens/001-b00-start-admin-users.jpg)
  - `A Alice | Unlimited`
  - `B Bob | Unlimited`
  - `WA Workshop Admin | Unlimited`
- **admin** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [002-b00-start-admin-keys.jpg](screens/002-b00-start-admin-keys.jpg)
  - `alice-laptop | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
- **admin** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [003-b00-start-admin-apikeys.jpg](screens/003-b00-start-admin-apikeys.jpg)
  - `2026-11-29 16:29:09 | bob-laptop | sk-lf-...8b4c | B Bob | No expiration | No budget | 44 seconds ago | All models | team: data +1`
  - `2026-11-29 16:28:25 | alice-short | sk-lf-...45fc | A Alice | Expired on 2026-11-29 16:29:05 | No budget | 1 minute ago | All models | team: platform`
  - `2026-11-29 16:24:31 | bob-laptop | sk-lf-...29bb | B Bob | No expiration | No budget | 45 seconds ago | All models | team: data +1`
  - `2026-11-29 16:21:46 | alice-short | sk-lf-...849a | A Alice | Expired on 2026-11-29 16:22:26 | No budget | 8 minutes ago | All models | team: platform`
  - `2026-11-29 16:18:45 | bob-laptop | sk-lf-...8321 | B Bob | No expiration | No budget | 5 minutes ago | All models | team: data +1`
  - `2026-11-29 16:16:30 | alice-short | sk-lf-...2c7d | A Alice | Expired on 2026-11-29 16:17:10 | No budget | 13 minutes ago | All models | team: platform`
  - `2026-11-29 16:15:03 | bob-laptop | sk-lf-...2b59 | B Bob | No expiration | No budget | 11 minutes ago | All models | team: data +1`
  - `2026-11-29 16:13:18 | alice-short | sk-lf-...c8e2 | A Alice | Expired on 2026-11-29 16:13:58 | No budget | 17 minutes ago | All models | team: platform`
  - `2026-11-29 16:12:57 | checkout-service | sk-lf-...9ea1 | Service account | No expiration | No budget | 17 minutes ago | All models | +2`
  - `2026-11-29 16:12:57 | bob-laptop | sk-lf-...f6ab | B Bob | No expiration | No budget | 15 minutes ago | All models | team: data +1`
- **alice** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [004-b00-start-alice-keys.jpg](screens/004-b00-start-alice-keys.jpg)
  - `alice-laptop | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
- **alice** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [005-b00-start-alice-apikeys.jpg](screens/005-b00-start-alice-apikeys.jpg)
  - `2026-11-29 16:28:25 | alice-short | sk-lf-...45fc | A Alice | Expired on 2026-11-29 16:29:05 | No budget | 2 minutes ago | All models | team: platform`
  - `2026-11-29 16:21:46 | alice-short | sk-lf-...849a | A Alice | Expired on 2026-11-29 16:22:26 | No budget | 8 minutes ago | All models | team: platform`
  - `2026-11-29 16:16:30 | alice-short | sk-lf-...2c7d | A Alice | Expired on 2026-11-29 16:17:10 | No budget | 13 minutes ago | All models | team: platform`
  - `2026-11-29 16:13:18 | alice-short | sk-lf-...c8e2 | A Alice | Expired on 2026-11-29 16:13:58 | No budget | 17 minutes ago | All models | team: platform`
  - `2026-11-29 16:12:57 | alice-laptop | sk-lf-...6133 | A Alice | No expiration | No budget | 49 seconds ago | All models | +2`
- **bob** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [006-b00-start-bob-keys.jpg](screens/006-b00-start-bob-keys.jpg)
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
- **bob** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [007-b00-start-bob-apikeys.jpg](screens/007-b00-start-bob-apikeys.jpg)
  - `2026-11-29 16:29:09 | bob-laptop | sk-lf-...8b4c | B Bob | No expiration | No budget | 54 seconds ago | All models | team: data +1`
  - `2026-11-29 16:24:31 | bob-laptop | sk-lf-...29bb | B Bob | No expiration | No budget | 55 seconds ago | All models | team: data +1`
  - `2026-11-29 16:18:45 | bob-laptop | sk-lf-...8321 | B Bob | No expiration | No budget | 6 minutes ago | All models | team: data +1`
  - `2026-11-29 16:15:03 | bob-laptop | sk-lf-...2b59 | B Bob | No expiration | No budget | 11 minutes ago | All models | team: data +1`
  - `2026-11-29 16:12:57 | bob-laptop | sk-lf-...f6ab | B Bob | No expiration | No budget | 15 minutes ago | All models | team: data +1`

## b1 — key budget (alice, her own key)

Done:

- alice: createSpendLimits API_KEY alice-laptop, TOTAL $0.0001 (alert thresholds left out: the default)
- calls on alice-laptop until the first non-200 (1 s apart), then one more

Measured:

- spend on the key before the budget: $0.028198 in 19 generations (not counted)
- statuses [200, 200, 200, 429] · after the block 429 rate_limit_error This API key has spent $0.00 of its $0.00 total budget. An admin can raise or remove the budget.
- counter $0.000120 · row alert_thresholds [100]

UI:

- **admin** · users · `/organization/ch-workshop/ai-gateway/budgets` → [008-b01-key-budget-admin-users.jpg](screens/008-b01-key-budget-admin-users.jpg)
  - `A Alice | Unlimited`
  - `B Bob | Unlimited`
  - `WA Workshop Admin | Unlimited`
- **admin** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [009-b01-key-budget-admin-keys.jpg](screens/009-b01-key-budget-admin-keys.jpg)
  - `alice-laptop | A Alice | $0 / $0 | Never`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
- **alice** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [010-b01-key-budget-alice-keys.jpg](screens/010-b01-key-budget-alice-keys.jpg)
  - `alice-laptop | A Alice | $0 / $0 | Never`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
- **bob** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [011-b01-key-budget-bob-keys.jpg](screens/011-b01-key-budget-bob-keys.jpg)
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`

## b2 — six concurrent calls on a budget of about one call

Done:

- alice: new key alice-burst, TOTAL $0.00003
- 6 calls at once, then one more

Measured:

- burst [200, 200, 200, 200, 200, 200] · next 429
- counter $0.000240 = 8.0× the budget

UI:

- **admin** · users · `/organization/ch-workshop/ai-gateway/budgets` → [012-b02-concurrent-admin-users.jpg](screens/012-b02-concurrent-admin-users.jpg)
  - `A Alice | Unlimited`
  - `B Bob | Unlimited`
  - `WA Workshop Admin | Unlimited`
- **admin** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [013-b02-concurrent-admin-keys.jpg](screens/013-b02-concurrent-admin-keys.jpg)
  - `alice-burst | A Alice | $0 / $0 | Never`
  - `alice-laptop | A Alice | $0 / $0 | Never`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
- **alice** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [014-b02-concurrent-alice-keys.jpg](screens/014-b02-concurrent-alice-keys.jpg)
  - `alice-burst | A Alice | $0 / $0 | Never`
  - `alice-laptop | A Alice | $0 / $0 | Never`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
- **bob** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [015-b02-concurrent-bob-keys.jpg](screens/015-b02-concurrent-bob-keys.jpg)
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`

## b3 — a stream the client drops

Done:

- alice: new key alice-stream, TOTAL $0.01
- stream (max_tokens 300) closed after the first content_block_delta
- then a complete stream (max_tokens 20)

Measured:

- dropped stream HTTP 200, events seen ['message_start', 'content_block_start', 'ping', 'content_block_delta'], counter after it $0.000026
- complete stream HTTP 200, counter after it $0.000147

UI:

- **admin** · users · `/organization/ch-workshop/ai-gateway/budgets` → [016-b03-stream-drop-admin-users.jpg](screens/016-b03-stream-drop-admin-users.jpg)
  - `A Alice | Unlimited`
  - `B Bob | Unlimited`
  - `WA Workshop Admin | Unlimited`
- **admin** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [017-b03-stream-drop-admin-keys.jpg](screens/017-b03-stream-drop-admin-keys.jpg)
  - `alice-burst | A Alice | $0 / $0 | Never`
  - `alice-laptop | A Alice | $0 / $0 | Never`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-stream | A Alice | $0 / $0.01 | Never`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
- **alice** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [018-b03-stream-drop-alice-keys.jpg](screens/018-b03-stream-drop-alice-keys.jpg)
  - `alice-burst | A Alice | $0 / $0 | Never`
  - `alice-laptop | A Alice | $0 / $0 | Never`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-stream | A Alice | $0 / $0.01 | Never`
- **bob** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [019-b03-stream-drop-bob-keys.jpg](screens/019-b03-stream-drop-bob-keys.jpg)
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`

## b4 — user budget across two keys (owner on bob)

Done:

- bob: new key bob-desk
- admin: createSpendLimits USER bob, TOTAL $0.00008
- bob alternates bob-laptop / bob-desk until a non-200

Measured:

- calls [('bob-laptop', 200), ('bob-desk', 200), ('bob-laptop', 429)]
- after: [('bob-laptop', 429, "rate_limit_error This key's user has spent $0.00 of its $0.00 total budget. An admin can raise or remove the budget."), ('bob-desk', 429, "rate_limit_error This key's user has spent $0.00 of its $0.00 total budget. An admin can raise or remove the budget.")]
- counter $0.000080

UI:

- **admin** · users · `/organization/ch-workshop/ai-gateway/budgets` → [020-b04-user-budget-admin-users.jpg](screens/020-b04-user-budget-admin-users.jpg)
  - `A Alice | Unlimited`
  - `B Bob | $0 / $0 | Never`
  - `WA Workshop Admin | Unlimited`
- **admin** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [021-b04-user-budget-admin-keys.jpg](screens/021-b04-user-budget-admin-keys.jpg)
  - `alice-burst | A Alice | $0 / $0 | Never`
  - `alice-laptop | A Alice | $0 / $0 | Never`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-stream | A Alice | $0 / $0.01 | Never`
  - `bob-desk | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
- **alice** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [022-b04-user-budget-alice-keys.jpg](screens/022-b04-user-budget-alice-keys.jpg)
  - `alice-burst | A Alice | $0 / $0 | Never`
  - `alice-laptop | A Alice | $0 / $0 | Never`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-stream | A Alice | $0 / $0.01 | Never`
- **bob** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [023-b04-user-budget-bob-keys.jpg](screens/023-b04-user-budget-bob-keys.jpg)
  - `bob-desk | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`

## b5 — who may set what

Done:

- alice tries: a user budget on herself, a key default, a budget on bob's key
- admin changes the budget alice set on alice-stream to $0.02
- alice tries to change and to remove that budget

Measured:

- alice_user_budget_self: FORBIDDEN — Forbidden, user does not have access to this resource or action
- alice_set_default: FORBIDDEN — Forbidden, user does not have access to this resource or action
- alice_budget_on_bobs_key: NOT_FOUND — Gateway key not found
- owner_sets_alice_key: ok
- alice_changes_owner_budget: FORBIDDEN — A gateway admin set this key's spend budget, so only an admin can change it.
- alice_removes_owner_budget: FORBIDDEN — A gateway admin set this key's spend budget, so only an admin can change it.
- alice-stream row after: $0.02 TOTAL

UI:

- **admin** · users · `/organization/ch-workshop/ai-gateway/budgets` → [024-b05-who-sets-what-admin-users.jpg](screens/024-b05-who-sets-what-admin-users.jpg)
  - `A Alice | Unlimited`
  - `B Bob | $0 / $0 | Never`
  - `WA Workshop Admin | Unlimited`
- **admin** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [025-b05-who-sets-what-admin-keys.jpg](screens/025-b05-who-sets-what-admin-keys.jpg)
  - `alice-burst | A Alice | $0 / $0 | Never`
  - `alice-laptop | A Alice | $0 / $0 | Never`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-stream | A Alice | $0 / $0.02 | Never`
  - `bob-desk | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
- **alice** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [026-b05-who-sets-what-alice-keys.jpg](screens/026-b05-who-sets-what-alice-keys.jpg)
  - `alice-burst | A Alice | $0 / $0 | Never`
  - `alice-laptop | A Alice | $0 / $0 | Never`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-stream | A Alice | $0 / $0.02 | Never`
- **bob** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [027-b05-who-sets-what-bob-keys.jpg](screens/027-b05-who-sets-what-bob-keys.jpg)
  - `bob-desk | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`

## b6 — key default (admin)

Done:

- admin: setDefaultSpendLimit API_KEY, TOTAL $0.00005
- checkout-service (service account key, no budget) until a non-200
- UI shot while the default is on
- admin: own budget TOTAL $0.01 on checkout-service, one call; default removed

Measured:

- defaults {"API_KEY": {"interval": "TOTAL", "limitUsd": 5e-05, "alertThresholds": [100]}, "USER": null}
- checkout-service [200, 200, 429] · with its own budget 200

UI:

- **admin** · users · `/organization/ch-workshop/ai-gateway/budgets` → [028-b06-key-default-admin-users.jpg](screens/028-b06-key-default-admin-users.jpg)
  - `A Alice | Unlimited`
  - `B Bob | $0 / $0 | Never`
  - `WA Workshop Admin | Unlimited`
- **admin** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [029-b06-key-default-admin-keys.jpg](screens/029-b06-key-default-admin-keys.jpg)
  - `alice-burst | A Alice | $0 / $0 | Never`
  - `alice-laptop | A Alice | $0 / $0 | Never`
  - `alice-short | A Alice | $0 / $0 Default | Never`
  - `alice-short | A Alice | $0 / $0 Default | Never`
  - `alice-short | A Alice | $0 / $0 Default | Never`
  - `alice-short | A Alice | $0 / $0 Default | Never`
  - `alice-stream | A Alice | $0 / $0.02 | Never`
  - `bob-desk | B Bob | $0 / $0 Default | Never`
  - `bob-laptop | B Bob | $0 / $0 Default | Never`
  - `bob-laptop | B Bob | $0 / $0 Default | Never`
- **alice** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [030-b06-key-default-alice-keys.jpg](screens/030-b06-key-default-alice-keys.jpg)
  - `alice-burst | A Alice | $0 / $0 | Never`
  - `alice-laptop | A Alice | $0 / $0 | Never`
  - `alice-short | A Alice | $0 / $0 Default | Never`
  - `alice-short | A Alice | $0 / $0 Default | Never`
  - `alice-short | A Alice | $0 / $0 Default | Never`
  - `alice-short | A Alice | $0 / $0 Default | Never`
  - `alice-stream | A Alice | $0 / $0.02 | Never`
- **bob** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [031-b06-key-default-bob-keys.jpg](screens/031-b06-key-default-bob-keys.jpg)
  - `bob-desk | B Bob | $0 / $0 Default | Never`
  - `bob-laptop | B Bob | $0 / $0 Default | Never`
  - `bob-laptop | B Bob | $0 / $0 Default | Never`
  - `bob-laptop | B Bob | $0 / $0 Default | Never`
  - `bob-laptop | B Bob | $0 / $0 Default | Never`
  - `bob-laptop | B Bob | $0 / $0 Default | Never`
- **admin** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [032-b06-own-budget-replaces-default-admin-keys.jpg](screens/032-b06-own-budget-replaces-default-admin-keys.jpg)
  - `alice-burst | A Alice | $0 / $0 | Never`
  - `alice-laptop | A Alice | $0 / $0 | Never`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-stream | A Alice | $0 / $0.02 | Never`
  - `bob-desk | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`

## b7 — user default, daily (admin; new member carol)

Done:

- carol signs up, admin adds her with the AI Gateway role; carol creates carol-laptop
- admin: setDefaultSpendLimit USER, DAILY $0.00005
- carol until a non-200; UI shot; default removed; one more call

Measured:

- carol [200, 200, 429] · after removing the default 200
- TTLs of the counters that expire (s): [27499] at 2026-11-29T16:31:53 UTC

UI:

- **admin** · users · `/organization/ch-workshop/ai-gateway/budgets` → [033-b07-user-default-admin-users.jpg](screens/033-b07-user-default-admin-users.jpg)
  - `A Alice | $0 / $0 Default | Daily | in about 7 hours`
  - `B Bob | $0 / $0 | Never`
  - `C Carol | $0 / $0 Default | Daily | in about 7 hours`
  - `WA Workshop Admin | $0 / $0 Default | Daily | in about 7 hours`
- **admin** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [034-b07-user-default-admin-keys.jpg](screens/034-b07-user-default-admin-keys.jpg)
  - `alice-burst | A Alice | $0 / $0 | Never`
  - `alice-laptop | A Alice | $0 / $0 | Never`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-stream | A Alice | $0 / $0.02 | Never`
  - `bob-desk | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
- **alice** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [035-b07-user-default-alice-keys.jpg](screens/035-b07-user-default-alice-keys.jpg)
  - `alice-burst | A Alice | $0 / $0 | Never`
  - `alice-laptop | A Alice | $0 / $0 | Never`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-stream | A Alice | $0 / $0.02 | Never`
- **bob** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [036-b07-user-default-bob-keys.jpg](screens/036-b07-user-default-bob-keys.jpg)
  - `bob-desk | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
- **carol** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [037-b07-user-default-carol-keys.jpg](screens/037-b07-user-default-carol-keys.jpg)
  - `carol-laptop | C Carol | Unlimited`
- **admin** · users · `/organization/ch-workshop/ai-gateway/budgets` → [038-b07-default-removed-admin-users.jpg](screens/038-b07-default-removed-admin-users.jpg)
  - `A Alice | Unlimited`
  - `B Bob | $0 / $0 | Never`
  - `C Carol | Unlimited`
  - `WA Workshop Admin | Unlimited`
- **admin** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [039-b07-default-removed-admin-keys.jpg](screens/039-b07-default-removed-admin-keys.jpg)
  - `alice-burst | A Alice | $0 / $0 | Never`
  - `alice-laptop | A Alice | $0 / $0 | Never`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-stream | A Alice | $0 / $0.02 | Never`
  - `bob-desk | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
- **alice** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [040-b07-default-removed-alice-keys.jpg](screens/040-b07-default-removed-alice-keys.jpg)
  - `alice-burst | A Alice | $0 / $0 | Never`
  - `alice-laptop | A Alice | $0 / $0 | Never`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-stream | A Alice | $0 / $0.02 | Never`
- **bob** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [041-b07-default-removed-bob-keys.jpg](screens/041-b07-default-removed-bob-keys.jpg)
  - `bob-desk | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
- **carol** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [042-b07-default-removed-carol-keys.jpg](screens/042-b07-default-removed-carol-keys.jpg)
  - `carol-laptop | C Carol | Unlimited`

## b8 — ingestion mode NONE on a key with a budget

Done:

- admin: ingestion mode NONE, 65 s for the resolve cache
- 2 calls on alice-stream
- mode back to FULL

Measured:

- set NONE: True 
- calls [200, 200]
- counter $0.000147 → $0.000147

UI:

- **admin** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [043-b08-none-mode-admin-keys.jpg](screens/043-b08-none-mode-admin-keys.jpg)
  - `alice-burst | A Alice | $0 / $0 | Never`
  - `alice-laptop | A Alice | $0 / $0 | Never`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-stream | A Alice | $0 / $0.02 | Never`
  - `bob-desk | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
- **alice** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [044-b08-none-mode-alice-keys.jpg](screens/044-b08-none-mode-alice-keys.jpg)
  - `alice-burst | A Alice | $0 / $0 | Never`
  - `alice-laptop | A Alice | $0 / $0 | Never`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-stream | A Alice | $0 / $0.02 | Never`

## b9 — the gateway's Redis stopped

Done:

- admin: new service account key no-budget-service (no budget)
- docker stop gateway-redis; 3 calls on alice-stream, 1 on no-budget-service
- UI shot while it is down; docker start; 2 calls on alice-stream

Measured:

- with a budget [503, 503, 503] in [207, 517, 530] ms: overloaded_error Gateway temporarily unavailable
- without a budget 200
- after the restart [200, 200]
- b1 counter after the restart $0.000120 (AOF)

UI:

- **admin** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [045-b09-redis-down-admin-keys.jpg](screens/045-b09-redis-down-admin-keys.jpg)
  - `alice-burst | A Alice | $0 / $0 | Never`
  - `alice-laptop | A Alice | $0 / $0 | Never`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-stream | A Alice | $0 / $0.02 | Never`
  - `bob-desk | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
- **alice** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [046-b09-redis-down-alice-keys.jpg](screens/046-b09-redis-down-alice-keys.jpg)
  - `alice-burst | A Alice | $0 / $0 | Never`
  - `alice-laptop | A Alice | $0 / $0 | Never`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-stream | A Alice | $0 / $0.02 | Never`
- **admin** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [047-b09-redis-up-admin-keys.jpg](screens/047-b09-redis-up-admin-keys.jpg)
  - `alice-burst | A Alice | $0 / $0 | Never`
  - `alice-laptop | A Alice | $0 / $0 | Never`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-stream | A Alice | $0 / $0.02 | Never`
  - `bob-desk | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
- **alice** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [048-b09-redis-up-alice-keys.jpg](screens/048-b09-redis-up-alice-keys.jpg)
  - `alice-burst | A Alice | $0 / $0 | Never`
  - `alice-laptop | A Alice | $0 / $0 | Never`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-stream | A Alice | $0 / $0.02 | Never`

## b10 — warning thresholds (alice, her own keys)

Done:

- calibration: alice-cal ($1 budget), one call with max_tokens 1 → $0.00002000 counted
- alice-warn: TOTAL $0.0000222222, alert thresholds 85/95/100 · alice-nowarn: same amount, 100 only
- one call on each (≈ 90 % of the budget), then wait for Mailpit; Edit budget opened on both in the UI

Measured:

- calls warn 200 · nowarn 200
- counters warn $0.00002000 · nowarn $0.00002000
- alert flags in Redis: warn ['gateway-spend:{ch-workshop}:cmx226onu004grx07au9qmpmf:1795970030682:0:alerted:0.0000222222:85'] · nowarn []
- gateway_spend_limit_alerts: [{'spend_limit_id': 'cmx226onu004grx07au9qmpmf', 'type': 'WARNING', 'threshold_percent': 85}]
- new emails: [(['admin@example.com'], 'Gateway key "alice-warn" reached 85% of its budget in "ClickHouse Workshop"', ['alice-warn']), (['alice@example.com'], 'Gateway key "alice-warn" reached 85% of its budget in "ClickHouse Workshop"', ['alice-warn'])]

UI:

- **admin** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [049-b10-after-one-call-admin-keys.jpg](screens/049-b10-after-one-call-admin-keys.jpg)
  - `alice-burst | A Alice | $0 / $0 | Never`
  - `alice-cal | A Alice | $0 / $1 | Never`
  - `alice-laptop | A Alice | $0 / $0 | Never`
  - `alice-nowarn | A Alice | $0 / $0 | Never`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-stream | A Alice | $0 / $0.02 | Never`
  - `alice-warn | A Alice | $0 / $0 | Never`
- **alice** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [050-b10-after-one-call-alice-keys.jpg](screens/050-b10-after-one-call-alice-keys.jpg)
  - `alice-burst | A Alice | $0 / $0 | Never`
  - `alice-cal | A Alice | $0 / $1 | Never`
  - `alice-laptop | A Alice | $0 / $0 | Never`
  - `alice-nowarn | A Alice | $0 / $0 | Never`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-stream | A Alice | $0 / $0.02 | Never`
  - `alice-warn | A Alice | $0 / $0 | Never`
- **alice** · edit-dialog → [051-b10-thresholds-alice-edit-dialog.jpg](screens/051-b10-thresholds-alice-edit-dialog.jpg)
  - dialog: “Edit key budget Close Applies to requests with alice-warn. Budget Requests with this key are rejected once the budget is reached. $ Daily Weekly Monthly Never Email alerts Emails the key owner and organization owners when usage reaches a selected threshold. 85% 95% 100% Cancel Remove budget Save changes”
  - checkbox '85%': true
  - checkbox '95%': true
  - checkbox '100%': true
- **alice** · edit-dialog → [052-b10-thresholds-alice-edit-dialog.jpg](screens/052-b10-thresholds-alice-edit-dialog.jpg)
  - dialog: “Edit key budget Close Applies to requests with alice-nowarn. Budget Requests with this key are rejected once the budget is reached. $ Daily Weekly Monthly Never Email alerts Emails the key owner and organization owners when usage reaches a selected threshold. 85% 95% 100% Cancel Remove budget Save changes”
  - checkbox '85%': false
  - checkbox '95%': false
  - checkbox '100%': true

## b11 — reset budget

Done:

- alice tries resetSpendLimit USER bob
- admin: Budgets → Users → Bob → Reset budget (UI)
- alice: Budgets → API keys → alice-laptop → Reset budget (UI)

Measured:

- bob before {'bob-laptop': 429, 'bob-desk': 429} · alice's reset: FORBIDDEN Forbidden, user does not have access to this resource or action · bob after it 429
- admin's reset: counting_started_at 2026-11-29T16:30:53.736 → 2026-11-29T16:34:26.994, limit $8e-05 → $8e-05
- bob after the reset [('bob-laptop', 200), ('bob-desk', 200)], new counter $0.000160 (2 counters of this limit in Redis)
- alice-laptop 429 → after alice's reset 200

UI:

- **admin** · users · `/organization/ch-workshop/ai-gateway/budgets` → [053-b11-alice-may-not-reset-admin-users.jpg](screens/053-b11-alice-may-not-reset-admin-users.jpg)
  - `A Alice | Unlimited`
  - `B Bob | $0 / $0 | Never`
  - `C Carol | Unlimited`
  - `WA Workshop Admin | Unlimited`
- **bob** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [054-b11-alice-may-not-reset-bob-keys.jpg](screens/054-b11-alice-may-not-reset-bob-keys.jpg)
  - `bob-desk | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
- **admin** · menu → [055-b11-admin-resets-bob-admin-menu.jpg](screens/055-b11-admin-resets-bob-admin-menu.jpg)
- **admin** · dialog → [056-b11-admin-resets-bob-admin-reset-dialog.jpg](screens/056-b11-admin-resets-bob-admin-reset-dialog.jpg)
  - dialog: “Reset user budget? Close Resets Bob's spend to $0 for this period. Their budget limit stays unchanged. Cancel Reset budget”
- **admin** · users → [057-b11-admin-resets-bob-admin-users-after-reset.jpg](screens/057-b11-admin-resets-bob-admin-users-after-reset.jpg)
  - `A Alice | Unlimited`
  - `B Bob | $0 / $0 | Never`
  - `C Carol | Unlimited`
  - `WA Workshop Admin | Unlimited`
- **alice** · menu → [058-b11-alice-resets-own-key-alice-menu.jpg](screens/058-b11-alice-resets-own-key-alice-menu.jpg)
- **alice** · dialog → [059-b11-alice-resets-own-key-alice-reset-dialog.jpg](screens/059-b11-alice-resets-own-key-alice-reset-dialog.jpg)
  - dialog: “Reset key budget? Close Resets alice-laptop's spend to $0 for this period. Its budget limit stays unchanged. Cancel Reset budget”
- **alice** · keys → [060-b11-alice-resets-own-key-alice-keys-after-reset.jpg](screens/060-b11-alice-resets-own-key-alice-keys-after-reset.jpg)
  - `alice-burst | A Alice | $0 / $0 | Never`
  - `alice-cal | A Alice | $0 / $1 | Never`
  - `alice-laptop | A Alice | $0 / $0 | Never`
  - `alice-nowarn | A Alice | $0 / $0 | Never`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-stream | A Alice | $0 / $0.02 | Never`
  - `alice-warn | A Alice | $0 / $0 | Never`
- **admin** · users · `/organization/ch-workshop/ai-gateway/budgets` → [061-b11-after-resets-admin-users.jpg](screens/061-b11-after-resets-admin-users.jpg)
  - `A Alice | Unlimited`
  - `B Bob | $0 / $0 | Never`
  - `C Carol | Unlimited`
  - `WA Workshop Admin | Unlimited`
- **admin** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [062-b11-after-resets-admin-keys.jpg](screens/062-b11-after-resets-admin-keys.jpg)
  - `alice-burst | A Alice | $0 / $0 | Never`
  - `alice-cal | A Alice | $0 / $1 | Never`
  - `alice-laptop | A Alice | $0 / $0 | Never`
  - `alice-nowarn | A Alice | $0 / $0 | Never`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-stream | A Alice | $0 / $0.02 | Never`
  - `alice-warn | A Alice | $0 / $0 | Never`
- **alice** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [063-b11-after-resets-alice-keys.jpg](screens/063-b11-after-resets-alice-keys.jpg)
  - `alice-burst | A Alice | $0 / $0 | Never`
  - `alice-cal | A Alice | $0 / $1 | Never`
  - `alice-laptop | A Alice | $0 / $0 | Never`
  - `alice-nowarn | A Alice | $0 / $0 | Never`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-stream | A Alice | $0 / $0.02 | Never`
  - `alice-warn | A Alice | $0 / $0 | Never`
- **bob** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [064-b11-after-resets-bob-keys.jpg](screens/064-b11-after-resets-bob-keys.jpg)
  - `bob-desk | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
- **carol** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [065-b11-after-resets-carol-keys.jpg](screens/065-b11-after-resets-carol-keys.jpg)
  - `carol-laptop | C Carol | Unlimited`

## b12 — organization budget

Done:

- alice tries setOrganizationSpendLimit
- admin: organization budget TOTAL $0.00002
- checkout-service (own budget $0.01), then no-budget-service twice
- UI shot; organization budget removed; one call

Measured:

- alice: FORBIDDEN Forbidden, user does not have access to this resource or action
- calls [('checkout-service', 200, ''), ('no-budget-service', 429, 'rate_limit_error This organization has spent $0.00 of its $0.00 total budget. An admin can'), ('no-budget-service', 429, 'rate_limit_error This organization has spent $0.00 of its $0.00 total budget. An admin can')]
- after removing it: 200

UI:

- **admin** · users · `/organization/ch-workshop/ai-gateway/budgets` → [066-b12-org-budget-admin-users.jpg](screens/066-b12-org-budget-admin-users.jpg)
  - `A Alice | Unlimited`
  - `B Bob | $0 / $0 | Never`
  - `C Carol | Unlimited`
  - `WA Workshop Admin | Unlimited`
- **admin** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [067-b12-org-budget-admin-keys.jpg](screens/067-b12-org-budget-admin-keys.jpg)
  - `alice-burst | A Alice | $0 / $0 | Never`
  - `alice-cal | A Alice | $0 / $1 | Never`
  - `alice-laptop | A Alice | $0 / $0 | Never`
  - `alice-nowarn | A Alice | $0 / $0 | Never`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-stream | A Alice | $0 / $0.02 | Never`
  - `alice-warn | A Alice | $0 / $0 | Never`
- **alice** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [068-b12-org-budget-alice-keys.jpg](screens/068-b12-org-budget-alice-keys.jpg)
  - `alice-burst | A Alice | $0 / $0 | Never`
  - `alice-cal | A Alice | $0 / $1 | Never`
  - `alice-laptop | A Alice | $0 / $0 | Never`
  - `alice-nowarn | A Alice | $0 / $0 | Never`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-stream | A Alice | $0 / $0.02 | Never`
  - `alice-warn | A Alice | $0 / $0 | Never`

## b13 — emails, the Budgets tables, Show traces

Done:

- Mailpit inbox and messages
- admin: Budgets → Users → Bob → Show traces
- final Budgets and Gateway keys pages for everyone

Measured:

- 17 emails
- ['admin@example.com'] · Organization "ClickHouse Workshop" reached its budget · []
- ['admin@example.com'] · Gateway user "Bob" reached its budget in "ClickHouse Workshop" · ['Bob']
- ['bob@example.com'] · Gateway user "Bob" reached its budget in "ClickHouse Workshop" · ['Bob']
- ['admin@example.com'] · Gateway key "alice-warn" reached 85% of its budget in "ClickHouse Workshop" · ['alice-warn']
- ['alice@example.com'] · Gateway key "alice-warn" reached 85% of its budget in "ClickHouse Workshop" · ['alice-warn']
- ['admin@example.com'] · Gateway user "Carol" reached its budget in "ClickHouse Workshop" · ['Carol']
- ['carol@example.com'] · Gateway user "Carol" reached its budget in "ClickHouse Workshop" · ['Carol']
- ['carol@example.com'] · Workshop Admin invited you to join the "ClickHouse Workshop" organization on Langfuse · []
- ['admin@example.com'] · Gateway key "checkout-service" reached its budget in "ClickHouse Workshop" · ['checkout-service']
- ['admin@example.com'] · Gateway user "Bob" reached its budget in "ClickHouse Workshop" · ['Bob']
- ['bob@example.com'] · Gateway user "Bob" reached its budget in "ClickHouse Workshop" · ['Bob']
- ['admin@example.com'] · Gateway key "alice-burst" reached its budget in "ClickHouse Workshop" · ['alice-burst']
- ['alice@example.com'] · Gateway key "alice-burst" reached its budget in "ClickHouse Workshop" · ['alice-burst']
- ['alice@example.com'] · Gateway key "alice-laptop" reached its budget in "ClickHouse Workshop" · ['alice-laptop']
- ['admin@example.com'] · Gateway key "alice-laptop" reached its budget in "ClickHouse Workshop" · ['alice-laptop']
- ['bob@example.com'] · Workshop Admin invited you to join the "ClickHouse Workshop" organization on Langfuse · []
- ['alice@example.com'] · Workshop Admin invited you to join the "ClickHouse Workshop" organization on Langfuse · []
- gateway_spend_limit_alerts rows: 5

UI:

- **mailpit** · inbox → [069-b13-mailpit-mailpit-inbox.jpg](screens/069-b13-mailpit-mailpit-inbox.jpg)
- **mailpit** · 01nQveuT2yQx4l66Xj3Tmg → [070-b13-mailpit-mailpit-message-1.jpg](screens/070-b13-mailpit-mailpit-message-1.jpg)
- **mailpit** · 6Ago6h1BLfVCN6VaAcv9Wi → [071-b13-mailpit-mailpit-message-2.jpg](screens/071-b13-mailpit-mailpit-message-2.jpg)
- **mailpit** · 1MwwXXk2z0leX1qOUY4pki → [072-b13-mailpit-mailpit-message-3.jpg](screens/072-b13-mailpit-mailpit-message-3.jpg)
- **admin** · traces · `/project/llm-observability/traces?filter=metadata%3BstringObject%3Blangfuse.gateway.api_key.owner.user_id%3B%3D%3Bcmx21fsds000erx07huzs6hkg` → [073-b13-show-traces-admin-traces.jpg](screens/073-b13-show-traces-admin-traces.jpg)
  - `2026-11-29 16:34:31 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assistant","stop_reason":"`
  - `2026-11-29 16:34:31 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assistant","stop_reason":"`
  - `2026-11-29 16:34:18 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[],"role":"assistant"} | {"langfuse.gateway.user_id_source":"api_k`
  - `2026-11-29 16:34:18 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[],"role":"assistant"} | {"langfuse.gateway.user_id_source":"api_k`
  - `2026-11-29 16:34:18 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[],"role":"assistant"} | {"langfuse.gateway.user_id_source":"api_k`
  - `2026-11-29 16:30:57 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[],"role":"assistant"} | {"langfuse.gateway.user_id_source":"api_k`
  - `2026-11-29 16:30:57 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[],"role":"assistant"} | {"langfuse.gateway.user_id_source":"api_k`
  - `2026-11-29 16:30:56 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[],"role":"assistant"} | {"langfuse.gateway.user_id_source":"api_k`
  - `2026-11-29 16:30:55 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assistant","stop_reason":"`
  - `2026-11-29 16:30:53 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assistant","stop_reason":"`
  - `2026-11-29 16:29:09 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hi","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} | {"langfuse.gateway`
  - `2026-11-29 16:29:09 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hello","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} | {"langfuse.gate`
  - `2026-11-29 16:29:06 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hi","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} | {"langfuse.gateway`
  - `2026-11-29 16:29:06 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hello","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} | {"langfuse.gate`
  - `2026-11-29 16:29:05 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} | {"langfuse.gateway.`
  - `2026-11-29 16:28:05 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} | {"langfuse.gateway.`
  - `2026-11-29 16:25:30 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hello","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} | {"langfuse.gate`
  - `2026-11-29 16:24:31 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hello","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} | {"langfuse.gate`
  - `2026-11-29 16:24:30 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hey","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} | {"langfuse.gatewa`
  - `2026-11-29 16:22:27 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hello","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} | {"langfuse.gate`
  - `2026-11-29 16:22:27 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hello","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} | {"langfuse.gate`
  - `2026-11-29 16:22:26 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hello","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} | {"langfuse.gate`
  - `2026-11-29 16:18:45 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} | {"langfuse.gateway.`
  - `2026-11-29 16:18:44 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} | {"langfuse.gateway.`
  - `2026-11-29 16:17:11 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} | {"langfuse.gateway.`
  - `2026-11-29 16:17:11 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} | {"langfuse.gateway.`
  - `2026-11-29 16:17:11 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hello","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} | {"langfuse.gate`
  - `2026-11-29 16:15:03 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hello","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} | {"langfuse.gate`
  - `2026-11-29 16:15:02 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"Hello","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} | {"langfuse.gate`
  - `2026-11-29 16:13:59 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} | {"langfuse.gateway.`
  - `2026-11-29 16:13:59 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} | {"langfuse.gateway.`
  - `2026-11-29 16:13:59 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Hi"}]} | {"content":[{"text":"#","type":"text"}],"role":"assistant","stop_reason":"max_tokens"} | {"langfuse.gateway.`
  - `2026-11-29 16:13:08 | anthropic.messages | anthropic.messages | {"messages":[{"role":"user","content":"Reply with exactly one word: pong"}]} | {"content":[{"text":"pong","type":"text"}],"role":"assistant","stop_reason":"`
- **admin** · users · `/organization/ch-workshop/ai-gateway/budgets` → [074-b13-end-admin-users.jpg](screens/074-b13-end-admin-users.jpg)
  - `A Alice | Unlimited`
  - `B Bob | $0 / $0 | Never`
  - `C Carol | Unlimited`
  - `WA Workshop Admin | Unlimited`
- **admin** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [075-b13-end-admin-keys.jpg](screens/075-b13-end-admin-keys.jpg)
  - `alice-burst | A Alice | $0 / $0 | Never`
  - `alice-cal | A Alice | $0 / $1 | Never`
  - `alice-laptop | A Alice | $0 / $0 | Never`
  - `alice-nowarn | A Alice | $0 / $0 | Never`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-stream | A Alice | $0 / $0.02 | Never`
  - `alice-warn | A Alice | $0 / $0 | Never`
- **admin** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [076-b13-end-admin-apikeys.jpg](screens/076-b13-end-admin-apikeys.jpg)
  - `2026-11-29 16:33:50 | alice-nowarn | sk-lf-...21eb | A Alice | No expiration | $0 / $0 total | 2 minutes ago | All models | lab: budgets`
  - `2026-11-29 16:33:50 | alice-warn | sk-lf-...c29f | A Alice | No expiration | $0 / $0 total | 2 minutes ago | All models | lab: budgets`
  - `2026-11-29 16:33:46 | alice-cal | sk-lf-...c383 | A Alice | No expiration | $0 / $1 total | 2 minutes ago | All models | lab: budgets`
  - `2026-11-29 16:33:23 | no-budget-service | sk-lf-...a55d | Service account | No expiration | No budget | 29 seconds ago | All models | lab: budgets`
  - `2026-11-29 16:31:36 | carol-laptop | sk-lf-...686d | C Carol | No expiration | No budget | 4 minutes ago | All models | lab: budgets`
  - `2026-11-29 16:30:53 | bob-desk | sk-lf-...225f | B Bob | No expiration | No budget | 1 minute ago | All models | lab: budgets`
  - `2026-11-29 16:30:35 | alice-stream | sk-lf-...dd1b | A Alice | No expiration | $0 / $0.02 total | 2 minutes ago | All models | lab: budgets`
  - `2026-11-29 16:30:20 | alice-burst | sk-lf-...5069 | A Alice | No expiration | $0 / $0 total | 5 minutes ago | All models | lab: budgets`
  - `2026-11-29 16:29:09 | bob-laptop | sk-lf-...8b4c | B Bob | No expiration | No budget | 1 minute ago | All models | team: data +1`
  - `2026-11-29 16:28:25 | alice-short | sk-lf-...45fc | A Alice | Expired on 2026-11-29 16:29:05 | No budget | 7 minutes ago | All models | team: platform`
- **alice** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [077-b13-end-alice-keys.jpg](screens/077-b13-end-alice-keys.jpg)
  - `alice-burst | A Alice | $0 / $0 | Never`
  - `alice-cal | A Alice | $0 / $1 | Never`
  - `alice-laptop | A Alice | $0 / $0 | Never`
  - `alice-nowarn | A Alice | $0 / $0 | Never`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-short | A Alice | Unlimited`
  - `alice-stream | A Alice | $0 / $0.02 | Never`
  - `alice-warn | A Alice | $0 / $0 | Never`
- **alice** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [078-b13-end-alice-apikeys.jpg](screens/078-b13-end-alice-apikeys.jpg)
  - `2026-11-29 16:33:50 | alice-nowarn | sk-lf-...21eb | A Alice | No expiration | $0 / $0 total | 2 minutes ago | All models | lab: budgets`
  - `2026-11-29 16:33:50 | alice-warn | sk-lf-...c29f | A Alice | No expiration | $0 / $0 total | 2 minutes ago | All models | lab: budgets`
  - `2026-11-29 16:33:46 | alice-cal | sk-lf-...c383 | A Alice | No expiration | $0 / $1 total | 2 minutes ago | All models | lab: budgets`
  - `2026-11-29 16:30:35 | alice-stream | sk-lf-...dd1b | A Alice | No expiration | $0 / $0.02 total | 2 minutes ago | All models | lab: budgets`
  - `2026-11-29 16:30:20 | alice-burst | sk-lf-...5069 | A Alice | No expiration | $0 / $0 total | 5 minutes ago | All models | lab: budgets`
  - `2026-11-29 16:28:25 | alice-short | sk-lf-...45fc | A Alice | Expired on 2026-11-29 16:29:05 | No budget | 7 minutes ago | All models | team: platform`
  - `2026-11-29 16:21:46 | alice-short | sk-lf-...849a | A Alice | Expired on 2026-11-29 16:22:26 | No budget | 14 minutes ago | All models | team: platform`
  - `2026-11-29 16:16:30 | alice-short | sk-lf-...2c7d | A Alice | Expired on 2026-11-29 16:17:10 | No budget | 19 minutes ago | All models | team: platform`
  - `2026-11-29 16:13:18 | alice-short | sk-lf-...c8e2 | A Alice | Expired on 2026-11-29 16:13:58 | No budget | 22 minutes ago | All models | team: platform`
  - `2026-11-29 16:12:57 | alice-laptop | sk-lf-...6133 | A Alice | No expiration | $0 / $0 total | 59 seconds ago | All models | +2`
- **bob** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [079-b13-end-bob-keys.jpg](screens/079-b13-end-bob-keys.jpg)
  - `bob-desk | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
  - `bob-laptop | B Bob | Unlimited`
- **bob** · apikeys · `/organization/ch-workshop/ai-gateway/api-keys` → [080-b13-end-bob-apikeys.jpg](screens/080-b13-end-bob-apikeys.jpg)
  - `2026-11-29 16:30:53 | bob-desk | sk-lf-...225f | B Bob | No expiration | No budget | 1 minute ago | All models | lab: budgets`
  - `2026-11-29 16:29:09 | bob-laptop | sk-lf-...8b4c | B Bob | No expiration | No budget | 1 minute ago | All models | team: data +1`
  - `2026-11-29 16:24:31 | bob-laptop | sk-lf-...29bb | B Bob | No expiration | No budget | 7 minutes ago | All models | team: data +1`
  - `2026-11-29 16:18:45 | bob-laptop | sk-lf-...8321 | B Bob | No expiration | No budget | 11 minutes ago | All models | team: data +1`
  - `2026-11-29 16:15:03 | bob-laptop | sk-lf-...2b59 | B Bob | No expiration | No budget | 17 minutes ago | All models | team: data +1`
  - `2026-11-29 16:12:57 | bob-laptop | sk-lf-...f6ab | B Bob | No expiration | No budget | 21 minutes ago | All models | team: data +1`
- **carol** · keys · `/organization/ch-workshop/ai-gateway/budgets?tab=apiKeys` → [081-b13-end-carol-keys.jpg](screens/081-b13-end-carol-keys.jpg)
  - `carol-laptop | C Carol | Unlimited`

## after the run — the reset dialog again

The run's captures of the reset dialogs (056, 059) caught them while fading in. After the run, on the same stack, the admin opened Bob's **Reset budget** dialog once more and pressed **Cancel** (nothing was reset); 16-screens.mjs now waits 500 ms for the dialog.

- **admin** · menu → [082-b11-reset-dialog-recaptured-admin-menu.jpg](screens/082-b11-reset-dialog-recaptured-admin-menu.jpg)
- **admin** · dialog → [083-b11-reset-dialog-recaptured-admin-reset-dialog.jpg](screens/083-b11-reset-dialog-recaptured-admin-reset-dialog.jpg)
  - dialog: “Reset user budget? Close Resets Bob's spend to $0 for this period. Their budget limit stays unchanged. Cancel Reset budget”
