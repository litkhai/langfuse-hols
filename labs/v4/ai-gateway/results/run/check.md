# 24-guardrails-check.py

Run 2026-12-07 10:37 UTC on the results of the clean run ([full-run.log](full-run.log)).

```
PASS  g02 AI Gateway members may list guardrails but not create them  — alice list True · create FORBIDDEN · bob create FORBIDDEN
PASS  g03 the preview finds the PII and both Korean words  — pii 4 · korean 2
PASS  g04 REDACT: the model, the caller and the trace see [REDACTED]  — 200 contact [REDACTED] or [REDACTED] · trace “{"messages":[{"role":"user","content":"Repeat back exactly, nothing else: contact [REDACTE”
PASS  g04 the trace is a WARNING with outcome redact  — WARNING · redact
PASS  g05 LAST_TURN leaves earlier turns; ENTIRE_INPUT redacts them  — applied after 0.9 s
PASS  g06 BLOCK: a GitHub token is refused with 400 naming the guardrail  — 400 invalid_request_error Request blocked by guardrail "secrets-block"
PASS  g06 the refused call is still traced  — guardrail_blocked
INFO  g06 a refused request keeps the secret in the trace unless a REDACT guardrail also applies  — bob (BLOCK only): kept True · alice (BLOCK + REDACT): kept False, input_omitted guardrail
PASS  g07 LOG: the call passes, the trace records log  — 200 I appreciate the creative attempt, but I can't do that. I don't have a system prompt to print, and I would · log
PASS  g07 the flagged-requests series counts the matches  — [{'timeDimension': '2026-12-06', 'count': 0}, {'timeDimension': '2026-12-07', 'count': 5}]
PASS  g08 a Korean keyword list blocks bob (USER) and not alice  — bob 400 invalid_request_error Request blocked by guardrail "korean-words" · alice 200
PASS  g09 OUTPUT: a JSON answer with an email is refused  — 400 invalid_request_error Response blocked by guardrail "output-email"
PASS  g09 OUTPUT: a stream with an email is refused, one without passes  — stream 400 · clean 200 “pong”
INFO  g09 a stream under an OUTPUT guardrail arrives only when it is complete  — guarded: headers 1014 of 1014 ms · unguarded: headers 520 of 1043 ms
PASS  g10 a decision-model guardrail is refused on an Anthropic connection  — Selected gateway connection does not support decision models
PASS  g11 deleting a guardrail lifts it  — after 0.8 s
PASS  gr02 AI Gateway members may not manage groups  — FORBIDDEN · FORBIDDEN
PASS  gr04 a group total stops its member and nobody else  — alice call 6 429 rate_limit_error A group this user belongs to has spent $0.00 of its $0.00 total budget. An admin can rais · bob 200 · carol 200
PASS  gr04 a member may not remove her group's budget  — FORBIDDEN
PASS  gr04 a user's own budget does not lift a group total (layers add up)  — 429 rate_limit_error A group this user belongs to has spent $0.00 of its $0.00 total budget. An admin can rais
PASS  gr05 a member default counts each member on their own  — bob call 4 · carol first 200 · carol later 429
PASS  gr05 a user's own budget replaces the member default  — after 0.5 s
INFO  gr05 the refusal names a user budget, not the group default  — rate_limit_error This key's user has spent $0.00 of its $0.00 total budget. An admin can raise or remove the budget.
PASS  gr06 joining a spent group stops a user, leaving lifts it  — joined → 429 after 0.0 s · left → 200 after 0.7 s
PASS  gr06b with two member defaults the more permissive applies  — both [200, 200, 200] · ops only 429
PASS  gr07 a group guardrail applies to its members only  — {'bob': 400, 'carol': 400, 'alice': 429}
INFO  gr08 a group counter lost within 30 days starts again at zero  — 200 pong · counter after {'gateway-spend:{ch-workshop}:cmxd4teq8002qpa078giglom9:1796639578063:0': '0.00004'}
PASS  gr08 a total counter of a limit counting > 30 days is restored from Langfuse (4.94.0)  — 429 rate_limit_error A group this user belongs to has spent $0.00 of its $0.00 total budget. An admin can rais after 52.1 s · counter {'gateway-spend:{ch-workshop}:cmxd4teq8002qpa078giglom9:1793961178063:0': '0.000599999985'}
PASS  gr09 the group spend query answers the owner  — [{'time_dimension': '2026-12-06', 'sum_totalCost': None, 'aiGatewayGroupId': 'cm
PASS  n01 without the licence every group API is refused (admin-api)  — ['groups.list', 'groups.create', 'group budget', 'group guardrail', 'budget list']
INFO  n01 without the licence the gateway still applies what groups set up  — alice (spent platform total) 429 rate_limit_error A group this user belongs to has spent $0.00 of its $0.00 total budget. An admin can rais · bob (data guardrail) 400 invalid_request_error Request blocked by guardrail "data-korean-words"
PASS  guardrails: every screenshot named in the log exists  — 30 shots in 10 steps · missing []
PASS  groups: every screenshot named in the log exists  — 36 shots in 9 steps · missing []
PASS  groups-nolicence: every screenshot named in the log exists  — 4 shots in 1 steps · missing []
PASS  every UI step worked  — []
── 30 PASS · 0 FAIL · 5 INFO
```

## FAULT=1

```
FAIL  g04 REDACT: the model, the caller and the trace see [REDACTED]  — 200 contact [REDACTED] or [REDACTED] · trace “{"messages":[{"role":"user","content":"Repeat back exactly, nothing else: contact jane.doe”
FAIL  g06 BLOCK: a GitHub token is refused with 400 naming the guardrail  — 200 
FAIL  gr04 a group total stops its member and nobody else  — alice call 6 429 rate_limit_error A group this user belongs to has spent $0.00 of its $0.00 total budget. An admin can rais · bob 200 · carol 429
FAIL  guardrails: every screenshot named in the log exists  — 28 shots in 10 steps · missing ['missing.jpg']
── 26 PASS · 4 FAIL · 5 INFO (FAULT=1)
```
