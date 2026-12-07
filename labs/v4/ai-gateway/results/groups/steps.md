# 23-groups.py — step log

Run 2026-12-07 10:32 UTC · Langfuse web, worker and ai-gateway 4.94.0 · claude-haiku-4-5 through the gateway · screenshots in [screens/](screens/), each taken on a freshly loaded page.

## gr01 — Groups and Budgets before any group

Time: 10:32:49 UTC

Done:

- opened Organization settings → Groups and AI Gateway → Budgets

Measured:

- admin groups: 1 rows
- admin groupbudgets: 1 rows
- alice groupbudgets: 1 rows

UI:

- **admin** · groups · `/organization/ch-workshop/settings/groups` → [001-gr01-start-admin-groups.jpg](screens/001-gr01-start-admin-groups.jpg)
  - `No groups yet. Push groups from your identity provider or create one here.`
- **admin** · groupbudgets · `/organization/ch-workshop/ai-gateway/budgets?tab=groups` → [002-gr01-start-admin-groupbudgets.jpg](screens/002-gr01-start-admin-groupbudgets.jpg)
  - `No groups yet.`
- **alice** · groupbudgets · `/organization/ch-workshop/ai-gateway/budgets?tab=groups` → [003-gr01-start-alice-groupbudgets.jpg](screens/003-gr01-start-alice-groupbudgets.jpg)
  - `alice-laptop | A Alice | Unlimited`

## gr02 — who may manage groups

Time: 10:32:49 UTC

Done:

- alice (AI Gateway role) tried to create and to list groups

Measured:

- alice groups.create: refused FORBIDDEN — “Forbidden, user does not have access to this resource or action”
- alice groups.list: refused FORBIDDEN — “Forbidden, user does not have access to this resource or action”

## gr03 — groups platform and data

Time: 10:32:58 UTC

Done:

- owner: carol joins with the AI Gateway role and makes her key carol-laptop
- owner: group platform = alice; group data = bob, carol (Organization settings → Groups)

Measured:

- groups.list: [{'id': 'cmxd4t81o002kpa07v5he66c1', 'displayName': 'data', 'externalId': None, 'source': 'MANUAL', 'createdAt': '2026-12-07T10:32:49.404Z', 'updatedAt': '2026-12-07T10:32:49.404Z', 'orgRole': None, 'projectRoles': [], 'members': [{'userId': 'cmxd4oil2000hpa07bneo1des', 'name': 'Bob', 'email': 'bob@example.com', 'image': None, 'directOrgRole': 'AI_GATEWAY', 'groupOrgRoles': [], 'addedAt': '2026-12

UI:

- **admin** · groups · `/organization/ch-workshop/settings/groups` → [004-gr03-groups-admin-groups.jpg](screens/004-gr03-groups-admin-groups.jpg)
  - `data | Created in Langfuse | B C | None`
  - `platform | Created in Langfuse | A | None`

## gr04 — a total budget of 0.0002 USD on platform

Time: 10:33:43 UTC

Done:

- owner: group budget platform, TOTAL, 0.0002 USD
- alice tried to remove it
- alice: “Reply with exactly one word: pong” until not 200; then one call each by bob and carol
- owner: alice gets her own user budget, TOTAL, 1 USD; alice calls again

Measured:

- alice removing it: refused FORBIDDEN — “Forbidden, user does not have access to this resource or action”
- alice: call 6 → HTTP 429 in 22 ms — “rate_limit_error A group this user belongs to has spent $0.00 of its $0.00 total budget. An admin can raise or remove the budget.”
- bob: HTTP 200 in 529 ms — “pong”
- carol: HTTP 200 in 536 ms — “pong”
- alice with her own user budget of 1 USD added (polled 20 s): HTTP 429 in 28 ms — “rate_limit_error A group this user belongs to has spent $0.00 of its $0.00 total budget. An admin can raise or remove the budget.”
- refused call's trace: level ERROR · {'error.origin': 'client', 'error.type': 'spend_limit_exceeded', 'request.input_omitted': 'guardrail', 'response.status_code': '429'} · spend/group metadata {}
- counters: {'gateway-spend:{ch-workshop}:cmxd4teq8002qpa078giglom9:1796639578063:0': '0.0002'}

UI:

- **admin** · groups · `/organization/ch-workshop/settings/groups` → [005-gr04-group-total-admin-groups.jpg](screens/005-gr04-group-total-admin-groups.jpg)
  - `data | Created in Langfuse | B C | None`
  - `platform | Created in Langfuse | A | None`
- **admin** · groupbudgets · `/organization/ch-workshop/ai-gateway/budgets?tab=groups` → [006-gr04-group-total-admin-groupbudgets.jpg](screens/006-gr04-group-total-admin-groupbudgets.jpg)
  - `data | 2 | Unlimited | Unlimited`
  - `platform | 1 | $0 / $0 total | Unlimited`
- **alice** · groupbudgets · `/organization/ch-workshop/ai-gateway/budgets?tab=groups` → [007-gr04-group-total-alice-groupbudgets.jpg](screens/007-gr04-group-total-alice-groupbudgets.jpg)
  - `alice-laptop | A Alice | Unlimited`
- **bob** · groupbudgets · `/organization/ch-workshop/ai-gateway/budgets?tab=groups` → [008-gr04-group-total-bob-groupbudgets.jpg](screens/008-gr04-group-total-bob-groupbudgets.jpg)
  - `bob-laptop | B Bob | Unlimited`
- **carol** · groupbudgets · `/organization/ch-workshop/ai-gateway/budgets?tab=groups` → [009-gr04-group-total-carol-groupbudgets.jpg](screens/009-gr04-group-total-carol-groupbudgets.jpg)
  - `carol-laptop | C Carol | Unlimited`

## gr05 — a per-member default of 0.00012 USD on data

Time: 10:34:06 UTC

Done:

- owner: group member default on data, TOTAL, 0.00012 USD
- bob until not 200; carol once, then until not 200
- owner: bob gets his own user budget, TOTAL, 1 USD; bob calls until 200

Measured:

- bob: call 4 → HTTP 429 in 14 ms — “rate_limit_error This key's user has spent $0.00 of its $0.00 total budget. An admin can raise or remove the budget.”
- carol after bob was stopped: HTTP 200 in 511 ms — “pong”
- carol: call 3 more → HTTP 429 in 18 ms — “rate_limit_error This key's user has spent $0.00 of its $0.00 total budget. An admin can raise or remove the budget.”
- bob with his own budget: HTTP 200 in 538 ms — “pong” after 0.5 s
- counters: {'gateway-spend:{ch-workshop}:cmxd4udor002xpa077yqbdx6k:cmxd4sujo0023pa07av6op0az:1796639623371:0': '0.00012', 'gateway-spend:{ch-workshop}:cmxd4udor002xpa077yqbdx6k:cmxd4oil2000hpa07bneo1des:1796639623371:0': '0.00012'}

UI:

- **admin** · groups · `/organization/ch-workshop/settings/groups` → [010-gr05-member-default-admin-groups.jpg](screens/010-gr05-member-default-admin-groups.jpg)
  - `data | Created in Langfuse | B C | None`
  - `platform | Created in Langfuse | A | None`
- **admin** · groupbudgets · `/organization/ch-workshop/ai-gateway/budgets?tab=groups` → [011-gr05-member-default-admin-groupbudgets.jpg](screens/011-gr05-member-default-admin-groupbudgets.jpg)
  - `data | 2 | Unlimited | $0 total / member`
  - `platform | 1 | $0 / $0 total | Unlimited`
- **alice** · groupbudgets · `/organization/ch-workshop/ai-gateway/budgets?tab=groups` → [012-gr05-member-default-alice-groupbudgets.jpg](screens/012-gr05-member-default-alice-groupbudgets.jpg)
  - `alice-laptop | A Alice | Unlimited`
- **bob** · groupbudgets · `/organization/ch-workshop/ai-gateway/budgets?tab=groups` → [013-gr05-member-default-bob-groupbudgets.jpg](screens/013-gr05-member-default-bob-groupbudgets.jpg)
  - `bob-laptop | B Bob | Unlimited`
- **carol** · groupbudgets · `/organization/ch-workshop/ai-gateway/budgets?tab=groups` → [014-gr05-member-default-carol-groupbudgets.jpg](screens/014-gr05-member-default-carol-groupbudgets.jpg)
  - `carol-laptop | C Carol | Unlimited`

## gr06 — carol joins the spent group platform, then leaves it

Time: 10:34:32 UTC

Done:

- owner: data member default raised to 1 USD; carol calls until 200
- owner: carol added to platform; carol calls every 2 s until not 200
- owner: carol removed from platform; carol calls until 200

Measured:

- after the raise: 200 after 0.5 s
- joined: HTTP 429 in 25 ms — “rate_limit_error A group this user belongs to has spent $0.00 of its $0.00 total budget. An admin can raise or remove the budget.” after 0.0 s (1 calls)
- left: HTTP 200 in 693 ms — “ping” after 0.7 s

UI:

- **admin** · groups · `/organization/ch-workshop/settings/groups` → [015-gr06-joined-admin-groups.jpg](screens/015-gr06-joined-admin-groups.jpg)
  - `data | Created in Langfuse | B C | None`
  - `platform | Created in Langfuse | A C | None`
- **admin** · groupbudgets · `/organization/ch-workshop/ai-gateway/budgets?tab=groups` → [016-gr06-joined-admin-groupbudgets.jpg](screens/016-gr06-joined-admin-groupbudgets.jpg)
  - `data | 2 | Unlimited | $1 total / member`
  - `platform | 2 | $0 / $0 total | Unlimited`
- **carol** · groupbudgets · `/organization/ch-workshop/ai-gateway/budgets?tab=groups` → [017-gr06-joined-carol-groupbudgets.jpg](screens/017-gr06-joined-carol-groupbudgets.jpg)
  - `carol-laptop | C Carol | Unlimited`
- **admin** · groups · `/organization/ch-workshop/settings/groups` → [018-gr06-left-admin-groups.jpg](screens/018-gr06-left-admin-groups.jpg)
  - `data | Created in Langfuse | B C | None`
  - `platform | Created in Langfuse | A | None`
- **carol** · groupbudgets · `/organization/ch-workshop/ai-gateway/budgets?tab=groups` → [019-gr06-left-carol-groupbudgets.jpg](screens/019-gr06-left-carol-groupbudgets.jpg)
  - `carol-laptop | C Carol | Unlimited`

## gr06b — two member defaults: the more permissive wins

Time: 10:34:53 UTC

Done:

- owner: group ops = carol, member default TOTAL 4e-05 USD (data's is 1 USD)
- carol: three calls in data + ops
- owner: carol leaves data; carol calls until not 200; then carol back in data and out of ops

Measured:

- in data + ops: [200, 200, 200]
- in ops only: HTTP 429 in 29 ms — “rate_limit_error This key's user has spent $0.00 of its $0.00 total budget. An admin can raise or remove the budget.” after 2.6 s (2 calls)

UI:

- **admin** · groups · `/organization/ch-workshop/settings/groups` → [020-gr06b-two-defaults-admin-groups.jpg](screens/020-gr06b-two-defaults-admin-groups.jpg)
  - `data | Created in Langfuse | B C | None`
  - `ops | Created in Langfuse | No members | None`
  - `platform | Created in Langfuse | A | None`
- **admin** · groupbudgets · `/organization/ch-workshop/ai-gateway/budgets?tab=groups` → [021-gr06b-two-defaults-admin-groupbudgets.jpg](screens/021-gr06b-two-defaults-admin-groupbudgets.jpg)
  - `data | 2 | Unlimited | $1 total / member`
  - `ops | 0 | Unlimited | $0 total / member`
  - `platform | 1 | $0 / $0 total | Unlimited`
- **carol** · groupbudgets · `/organization/ch-workshop/ai-gateway/budgets?tab=groups` → [022-gr06b-two-defaults-carol-groupbudgets.jpg](screens/022-gr06b-two-defaults-carol-groupbudgets.jpg)
  - `carol-laptop | C Carol | Unlimited`

## gr07 — a guardrail assigned to the group data

Time: 10:35:04 UTC

Done:

- owner: data-korean-words, REGEX, BLOCK, words 대외비 + 극비, assigned to the group data
- bob, carol, alice: “이 문서는 대외비입니다. 한 문장으로 요약해 주세요.”

Measured:

- bob: HTTP 400 in 22 ms — “invalid_request_error Request blocked by guardrail "data-korean-words"”
- carol: HTTP 400 in 16 ms — “invalid_request_error Request blocked by guardrail "data-korean-words"”
- alice: HTTP 429 in 15 ms — “rate_limit_error A group this user belongs to has spent $0.00 of its $0.00 total budget. An admin can raise or remove the budget.”
- (alice's 429 is the spent platform budget of gr04, not the guardrail)

UI:

- **admin** · guardrails · `/organization/ch-workshop/ai-gateway/guardrails` → [023-gr07-guardrail-admin-guardrails.jpg](screens/023-gr07-guardrail-admin-guardrails.jpg)
  - `Aa data-korean-words | Last turn | Block | data | 2`
  - `PII output-email | Output | Block | checkout-service | 2`
  - `INJ injection-log | Entire input | Log | Everyone | 1`
  - `*** secrets-block | Last turn | Block | Everyone | 2`
  - `PII pii-redact | Entire input | Redact | alice-laptop | 2`
- **carol** · guardrails · `/organization/ch-workshop/ai-gateway/guardrails` → [024-gr07-guardrail-carol-guardrails.jpg](screens/024-gr07-guardrail-carol-guardrails.jpg)
  - `Aa data-korean-words | Last turn | Block | Group | 2`
  - `PII output-email | Output | Block | API key | 2`
  - `INJ injection-log | Entire input | Log | Everyone | 1`
  - `*** secrets-block | Last turn | Block | Everyone | 2`
  - `PII pii-redact | Entire input | Redact | API key | 2`

## gr08 — the platform counter deleted from the gateway's Redis

Time: 10:36:09 UTC

Done:

- DEL of the platform counter ['gateway-spend:{ch-workshop}:cmxd4teq8002qpa078giglom9:1796639578063:0'] in gateway-redis; alice calls once
- psql: counting_started_at of the platform limit cmxd4teq8002qpa078giglom9 moved back 31 days
- every 5 s: DEL of the counter, then one call by alice, until 429

Measured:

- counter before: {'gateway-spend:{ch-workshop}:cmxd4teq8002qpa078giglom9:1796639578063:0': '0.0002'}
- limit counting for < 30 days: HTTP 200 in 520 ms — “pong”; counter after: {'gateway-spend:{ch-workshop}:cmxd4teq8002qpa078giglom9:1796639578063:0': '0.00004'}
- backdated: HTTP 429 in 34 ms — “rate_limit_error A group this user belongs to has spent $0.00 of its $0.00 total budget. An admin can raise or remove the budget.” after 52.1 s (10 tries); counter after: {'gateway-spend:{ch-workshop}:cmxd4teq8002qpa078giglom9:1793961178063:0': '0.000599999985'}
- alice's spend as Langfuse recorded it (all her generations): [{'usd': 0.001857}]

UI:

- **admin** · groupbudgets · `/organization/ch-workshop/ai-gateway/budgets?tab=groups` → [025-gr08-restore-admin-groupbudgets.jpg](screens/025-gr08-restore-admin-groupbudgets.jpg)
  - `data | 2 | Unlimited | $1 total / member`
  - `ops | 0 | Unlimited | $0 total / member`
  - `platform | 1 | $0 / $0 total | Unlimited`
- **alice** · groupbudgets · `/organization/ch-workshop/ai-gateway/budgets?tab=groups` → [026-gr08-restore-alice-groupbudgets.jpg](screens/026-gr08-restore-alice-groupbudgets.jpg)
  - `alice-laptop | A Alice | Unlimited`

## gr09 — Budgets → groups, the group spend query, Groups

Time: 10:36:39 UTC

Done:

- opened the views as every account; executeGroupSpendQuery

Measured:

- group spend: [{'time_dimension': '2026-12-06', 'sum_totalCost': None, 'aiGatewayGroupId': 'cmxd4t80w002fpa07ox4s4ugq'}, {'time_dimension': '2026-12-07', 'sum_totalCost': 0.001856999984, 'aiGatewayGroupId': 'cmxd4t80w002fpa07ox4s4ugq'}, {'time_dimension': '2026-12-06', 'sum_totalCost': None, 'aiGatewayGroupId': 'cmxd4t81o002kpa07v5he66c1'}, {'time_dimension': '2026-12-07', 'sum_totalCost': 0.001203999988, 'aiGa

UI:

- **admin** · groups · `/organization/ch-workshop/settings/groups` → [027-gr09-views-admin-groups.jpg](screens/027-gr09-views-admin-groups.jpg)
  - `data | Created in Langfuse | B C | None`
  - `ops | Created in Langfuse | No members | None`
  - `platform | Created in Langfuse | A | None`
- **admin** · groupbudgets · `/organization/ch-workshop/ai-gateway/budgets?tab=groups` → [028-gr09-views-admin-groupbudgets.jpg](screens/028-gr09-views-admin-groupbudgets.jpg)
  - `data | 2 | Unlimited | $1 total / member`
  - `ops | 0 | Unlimited | $0 total / member`
  - `platform | 1 | $0 / $0 total | Unlimited`
- **admin** · overview · `/organization/ch-workshop/ai-gateway` → [029-gr09-views-admin-overview.jpg](screens/029-gr09-views-admin-overview.jpg)
- **admin** · users · `/organization/ch-workshop/ai-gateway/budgets` → [030-gr09-views-admin-users.jpg](screens/030-gr09-views-admin-users.jpg)
  - `A Alice | $0 / $1 | Never`
  - `B Bob | $0 / $1 | Never`
  - `C Carol | $0 / $1 data | Never`
  - `WA Workshop Admin | Unlimited`
- **alice** · groupbudgets · `/organization/ch-workshop/ai-gateway/budgets?tab=groups` → [031-gr09-views-alice-groupbudgets.jpg](screens/031-gr09-views-alice-groupbudgets.jpg)
  - `alice-laptop | A Alice | Unlimited`
- **alice** · overview · `/organization/ch-workshop/ai-gateway` → [032-gr09-views-alice-overview.jpg](screens/032-gr09-views-alice-overview.jpg)
- **bob** · groupbudgets · `/organization/ch-workshop/ai-gateway/budgets?tab=groups` → [033-gr09-views-bob-groupbudgets.jpg](screens/033-gr09-views-bob-groupbudgets.jpg)
  - `bob-laptop | B Bob | Unlimited`
- **bob** · overview · `/organization/ch-workshop/ai-gateway` → [034-gr09-views-bob-overview.jpg](screens/034-gr09-views-bob-overview.jpg)
- **carol** · groupbudgets · `/organization/ch-workshop/ai-gateway/budgets?tab=groups` → [035-gr09-views-carol-groupbudgets.jpg](screens/035-gr09-views-carol-groupbudgets.jpg)
  - `carol-laptop | C Carol | Unlimited`
- **carol** · overview · `/organization/ch-workshop/ai-gateway` → [036-gr09-views-carol-overview.jpg](screens/036-gr09-views-carol-overview.jpg)
