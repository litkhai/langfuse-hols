"""Step 23 — groups for gateway budgets and guardrails (#134), on Langfuse 4.94.0 with real Claude
Haiku 4.5 calls (max_tokens 5, a few thousandths of a cent each). Groups arrived in 4.92.0 (SCIM
groups, langfuse/langfuse#19134), and the gateway uses them since 4.93.0 (#21367). Needs 01–02 with
EE=1 (groups need the admin-api entitlement of a self-hosted Enterprise licence) and 22 before.
Run through 23-groups.sh, which also runs the part without a licence (NOLICENCE=1).

  PLAYWRIGHT=<playwright's index.mjs> labs/v4/ai-gateway/23-groups.sh                    # ~6 minutes

gr01 start         Groups and the Budgets page before any group
gr02 who manages   alice (AI Gateway role) creates a group and a group budget; the owner can
gr03 groups        a new member carol; groups platform = {alice}, data = {bob, carol}
gr04 group total   a total budget on platform: alice calls until 429; bob and carol go on; alice's
                   own user budget does not lift it
gr05 member default a per-member default on data: bob calls until 429; carol keeps her own counter;
                   bob's own user budget replaces the default
gr06 membership    carol joins platform (spent): seconds until 429; leaves it: seconds until 200
gr06b two defaults carol in data (1 USD each) and ops (a tiny default): the more permissive one wins
gr07 guardrail     a guardrail assigned to the group data: bob and carol are refused, alice is not
gr08 restore       the platform counter deleted from the gateway's Redis: alice's next call, first
                   as it is, then with the limit backdated 31 days (expired group total counters
                   restored, 4.94.0, #21513)
gr09 views         Budgets → groups, the group spend query, Groups, for every account
NOLICENCE=1        web and worker without the licence: groups, group budgets and group guardrails
                   in the UI and the API, and whether the gateway still applies them

Screenshots and the step log go to results/groups/ (results/groups-nolicence/ without the licence).
"""

from __future__ import annotations

import os
import secrets
import time
from datetime import timedelta

import httpx

import lablib as L
import steps as S
from lablib import Session

st = S.st
ORG, PID = S.ORG, S.PROJECT_ID
keys, people = st["keys"], st["people"]
owner = S.owner()
NOLICENCE = os.environ.get("NOLICENCE") == "1"
PONG = "Reply with exactly one word: pong"
KOREAN = "이 문서는 대외비입니다. 한 문장으로 요약해 주세요."


def until(fn, ok, limit: float = 120, step: float = 2) -> tuple[float, dict, int]:
    t0, n = time.monotonic(), 0
    while True:
        res, n = fn(), n + 1
        if ok(res) or time.monotonic() - t0 > limit:
            return round(time.monotonic() - t0, 1), res, n
        time.sleep(step)


def calls_until_429(key: str, limit: int = 40) -> tuple[int, dict]:
    for i in range(1, limit + 1):
        r = S.call(key, PONG, max_tokens=5)
        if r["status"] != 200:
            return i, r
    return limit, r


def gid(name: str) -> str:
    return next(g["id"] for g in owner.query("groups.list", {"orgId": ORG}) if g.get("displayName", g.get("name")) == name)


def group_counters(group_id: str) -> dict[str, str]:
    lim = L.psql(f"SELECT string_agg(id, ',') FROM gateway_spend_limits WHERE group_id = '{group_id}'").split(",")
    out = {}
    for k in filter(None, S.redis("--scan", "--pattern", "gateway-spend:*").splitlines()):
        if any(li and li in k for li in lim) and ":alerted:" not in k:
            out[k] = S.redis("GET", k)
    return out


# ── without the licence ─────────────────────────────────────────────────────────────────────────
if NOLICENCE:
    alice = Session(people["alice"]["email"], people["alice"]["password"])
    carol = people["carol"]
    accounts = {"admin": {"email": S.e["LANGFUSE_INIT_USER_EMAIL"], "password": S.e["LANGFUSE_INIT_USER_PASSWORD"]},
                "alice": people["alice"], "bob": people["bob"]}
    run = S.Run("groups-nolicence", "23-groups.py without the licence", accounts)
    platform = st["groups"]["platform"]
    probes = {
        "groups.list": S.try_trpc(owner.query, "groups.list", {"orgId": ORG}),
        "groups.create": S.try_trpc(owner.mutate, "groups.create", {"orgId": ORG, "displayName": "ops"}),
        "group budget": S.try_trpc(owner.mutate, "aiGateway.setSpendLimits", {"orgId": ORG, "scope": "GROUP",
                                   "subjects": {"type": "ids", "subjectIds": [platform]}, "spendLimit": {"interval": "TOTAL", "limitUsd": 1}}),
        "group guardrail": S.try_trpc(owner.mutate, "aiGateway.guardrails.create", {"orgId": ORG, "name": "nolicence-try", "type": "REGEX",
                                      "action": "LOG", "presets": ["email"], "assignments": [{"scope": "GROUP", "groupId": platform}]}),
        "budget list": S.try_trpc(owner.query, "aiGateway.listBudgets", {"orgId": ORG, "scope": "GROUP", "page": 0, "limit": 50}),
    }
    ra = S.call(keys["alice-laptop"]["secret"], PONG, max_tokens=5)      # platform total spent in gr04
    rb = S.call(keys["bob-laptop"]["secret"], KOREAN)                    # data guardrail of gr07
    shots = run.look("n01-nolicence", {"admin": ["groups", "groupbudgets", "guardrails"], "alice": ["groupbudgets"]})
    run.log("n01", "web and worker without the Enterprise licence",
            ["23-groups.sh restarted web and worker without LANGFUSE_EE_LICENSE_KEY; the groups, budgets and guardrails of gr03–gr07 stay in Postgres",
             "owner: list and create groups, set a group budget, create a group guardrail, list group budgets",
             "alice: one call (platform total spent in gr04); bob: the Korean sentence (data guardrail of gr07)"],
            [f"{k}: " + ("allowed" if v["ok"] else f"refused {v['code']} — “{v['message'][:160]}”") for k, v in probes.items()]
            + [f"alice: {S.short(ra)}", f"bob: {S.short(rb)}"],
            shots, {"probes": {k: {kk: vv for kk, vv in v.items() if kk != "result"} for k, v in probes.items()}, "alice": ra, "bob": rb})
    for v in probes.values():
        if v["ok"] and isinstance(v.get("result"), dict) and v["result"].get("id") and v["result"].get("type") == "REGEX":
            owner.mutate("aiGateway.guardrails.delete", {"orgId": ORG, "target": {"type": "ids", "ids": [v["result"]["id"]]}})
    run.save("23-groups-nolicence.json")
    print(f"✅ results in {run.dir}")
    raise SystemExit(0)

# ── with the licence ────────────────────────────────────────────────────────────────────────────
alice = Session(people["alice"]["email"], people["alice"]["password"])
bob = Session(people["bob"]["email"], people["bob"]["password"])
if "carol" not in people:
    people["carol"] = {"email": "carol@example.com", "password": secrets.token_hex(12) + "-Lf!"}
    r = httpx.post(f"{L.WEB}/api/auth/signup", json={"name": "Carol", **people["carol"]})
    assert r.status_code == 200, f"signup carol: HTTP {r.status_code} {r.text[:200]}"
    L.add_member(owner, ORG, people["carol"]["email"], "AI_GATEWAY")
    L.update_state(people=people)
carol = Session(people["carol"]["email"], people["carol"]["password"])
if "carol-laptop" not in keys:
    k = carol.mutate("aiGateway.createApiKey", {"orgId": ORG, "name": "carol-laptop", "metadata": {"team": "data"}, "issuedAs": "user"})
    keys["carol-laptop"] = {"id": k["id"], "secret": k["secretKey"], "issued_as": "user", "owner": "carol", "metadata": {"team": "data"}}
    L.update_state(keys=keys)
A, B, C = keys["alice-laptop"]["secret"], keys["bob-laptop"]["secret"], keys["carol-laptop"]["secret"]
uid = {n: s.user["id"] for n, s in (("alice", alice), ("bob", bob), ("carol", carol))}

accounts = {"admin": {"email": S.e["LANGFUSE_INIT_USER_EMAIL"], "password": S.e["LANGFUSE_INIT_USER_PASSWORD"]},
            "alice": people["alice"], "bob": people["bob"], "carol": people["carol"]}
run = S.Run("groups", "23-groups.py", accounts)
EVERY = {"admin": ["groups", "groupbudgets"], "alice": ["groupbudgets"], "bob": ["groupbudgets"], "carol": ["groupbudgets"]}

# gr01 --------------------------------------------------------------------------------------------
shots = run.look("gr01-start", {"admin": ["groups", "groupbudgets"], "alice": ["groupbudgets"]})
run.log("gr01", "Groups and Budgets before any group", ["opened Organization settings → Groups and AI Gateway → Budgets"],
        [f"{s['who']} {s['view']}: {len(s.get('rows', []))} rows" for s in shots], shots, {})

# gr02 --------------------------------------------------------------------------------------------
tries = {"alice groups.create": S.try_trpc(alice.mutate, "groups.create", {"orgId": ORG, "displayName": "alice-try"}),
         "alice groups.list": S.try_trpc(alice.query, "groups.list", {"orgId": ORG})}
run.log("gr02", "who may manage groups", ["alice (AI Gateway role) tried to create and to list groups"],
        [f"{k}: " + ("allowed" if v["ok"] else f"refused {v['code']} — “{v['message'][:160]}”") for k, v in tries.items()], [],
        {k: {kk: vv for kk, vv in v.items() if kk != "result"} for k, v in tries.items()})

# gr03 --------------------------------------------------------------------------------------------
made = {}
for name, members in (("platform", ["alice"]), ("data", ["bob", "carol"])):
    g = owner.mutate("groups.create", {"orgId": ORG, "displayName": name})
    made[name] = g["id"] if isinstance(g, dict) and g.get("id") else gid(name)
    owner.mutate("groups.addMembers", {"orgId": ORG, "groupId": made[name], "userIds": [uid[m] for m in members]})
L.update_state(groups=made)
listed = owner.query("groups.list", {"orgId": ORG})
shots = run.look("gr03-groups", {"admin": ["groups"]})
run.log("gr03", "groups platform and data", ["owner: carol joins with the AI Gateway role and makes her key carol-laptop",
                                             "owner: group platform = alice; group data = bob, carol (Organization settings → Groups)"],
        [f"groups.list: {str(listed)[:400]}"], shots, {"groups": made, "list": listed})

# gr04 --------------------------------------------------------------------------------------------
TOTAL = 0.0002
owner.mutate("aiGateway.createSpendLimits", {"orgId": ORG, "scope": "GROUP", "subjectIds": [made["platform"]],
                                              "spendLimit": {"interval": "TOTAL", "limitUsd": TOTAL}})
try_alice = S.try_trpc(alice.mutate, "aiGateway.setSpendLimits", {"orgId": ORG, "scope": "GROUP", "subjects": {"type": "ids", "subjectIds": [made["platform"]]},
                                                                    "spendLimit": None})
n4, r4 = calls_until_429(A)
rb4, rc4 = S.call(B, PONG, max_tokens=5), S.call(C, PONG, max_tokens=5)
g4 = S.gen(r4["trace_id"])
owner.mutate("aiGateway.createSpendLimits", {"orgId": ORG, "scope": "USER", "subjectIds": [uid["alice"]],
                                              "spendLimit": {"interval": "TOTAL", "limitUsd": 1}})
_, r4own, _ = until(lambda: S.call(A, PONG, max_tokens=5), lambda r: r["status"] == 200, limit=20)
shots = run.look("gr04-group-total", EVERY)
run.log("gr04", f"a total budget of {TOTAL} USD on platform",
        [f"owner: group budget platform, TOTAL, {TOTAL} USD", "alice tried to remove it",
         f"alice: “{PONG}” until not 200; then one call each by bob and carol",
         "owner: alice gets her own user budget, TOTAL, 1 USD; alice calls again"],
        ["alice removing it: " + ("allowed" if try_alice["ok"] else f"refused {try_alice['code']} — “{try_alice['message'][:140]}”"),
         f"alice: call {n4} → {S.short(r4)}", f"bob: {S.short(rb4)}", f"carol: {S.short(rc4)}",
         f"alice with her own user budget of 1 USD added (polled 20 s): {S.short(r4own)}",
         f"refused call's trace: level {g4.get('level')} · {S.guardrail_meta(g4)} · spend/group metadata { {k: v for k, v in g4.get('meta', {}).items() if 'spend' in k or 'group' in k} }",
         f"counters: {group_counters(made['platform'])}"],
        shots, {"alice_try_remove": {k: v for k, v in try_alice.items() if k != "result"}, "calls": n4, "alice": r4,
                "bob": rb4, "carol": rc4, "alice_own_budget": r4own, "meta": g4.get("meta", {}), "counters": group_counters(made["platform"])})

# gr05 --------------------------------------------------------------------------------------------
EACH = 0.00012
owner.mutate("aiGateway.createSpendLimits", {"orgId": ORG, "scope": "GROUP_MEMBER_DEFAULT", "subjectIds": [made["data"]],
                                              "spendLimit": {"interval": "TOTAL", "limitUsd": EACH}})
n5b, r5b = calls_until_429(B)
rc5 = S.call(C, PONG, max_tokens=5)
n5c, r5c = calls_until_429(C)
owner.mutate("aiGateway.createSpendLimits", {"orgId": ORG, "scope": "USER", "subjectIds": [uid["bob"]],
                                              "spendLimit": {"interval": "TOTAL", "limitUsd": 1}})
s5own, r5own, _ = until(lambda: S.call(B, PONG, max_tokens=5), lambda r: r["status"] == 200, limit=60)
shots = run.look("gr05-member-default", EVERY)
run.log("gr05", f"a per-member default of {EACH} USD on data",
        [f"owner: group member default on data, TOTAL, {EACH} USD", "bob until not 200; carol once, then until not 200",
         "owner: bob gets his own user budget, TOTAL, 1 USD; bob calls until 200"],
        [f"bob: call {n5b} → {S.short(r5b)}", f"carol after bob was stopped: {S.short(rc5)}",
         f"carol: call {n5c} more → {S.short(r5c)}", f"bob with his own budget: {S.short(r5own)} after {s5own} s",
         f"counters: {group_counters(made['data'])}"],
        shots, {"bob_calls": n5b, "bob": r5b, "carol_first": rc5, "carol_calls": n5c, "carol": r5c, "bob_own_budget": r5own, "bob_own_s": s5own,
                "counters": group_counters(made["data"])})

# gr06 --------------------------------------------------------------------------------------------
owner.mutate("aiGateway.setSpendLimits", {"orgId": ORG, "scope": "GROUP_MEMBER_DEFAULT", "subjects": {"type": "ids", "subjectIds": [made["data"]]},
                                          "spendLimit": {"interval": "TOTAL", "limitUsd": 1}})
s6a, r6a, _ = until(lambda: S.call(C, PONG, max_tokens=5), lambda r: r["status"] == 200, limit=120)
owner.mutate("groups.addMembers", {"orgId": ORG, "groupId": made["platform"], "userIds": [uid["carol"]]})
s6b, r6b, n6b = until(lambda: S.call(C, PONG, max_tokens=5), lambda r: r["status"] != 200, limit=180)
shots = run.look("gr06-joined", {"admin": ["groups", "groupbudgets"], "carol": ["groupbudgets"]})
owner.mutate("groups.removeMember", {"orgId": ORG, "groupId": made["platform"], "userId": uid["carol"]})
s6c, r6c, _ = until(lambda: S.call(C, PONG, max_tokens=5), lambda r: r["status"] == 200, limit=180)
shots += run.look("gr06-left", {"admin": ["groups"], "carol": ["groupbudgets"]})
run.log("gr06", "carol joins the spent group platform, then leaves it",
        ["owner: data member default raised to 1 USD; carol calls until 200",
         "owner: carol added to platform; carol calls every 2 s until not 200", "owner: carol removed from platform; carol calls until 200"],
        [f"after the raise: 200 after {s6a} s", f"joined: {S.short(r6b)} after {s6b} s ({n6b} calls)",
         f"left: {S.short(r6c)} after {s6c} s"], shots,
        {"raise_s": s6a, "joined": r6b, "joined_s": s6b, "joined_calls": n6b, "left": r6c, "left_s": s6c})

# gr06b -------------------------------------------------------------------------------------------
TINY = 0.00004
ops = owner.mutate("groups.create", {"orgId": ORG, "displayName": "ops"})
made["ops"] = ops["id"] if isinstance(ops, dict) and ops.get("id") else gid("ops")
owner.mutate("groups.addMembers", {"orgId": ORG, "groupId": made["ops"], "userIds": [uid["carol"]]})
owner.mutate("aiGateway.createSpendLimits", {"orgId": ORG, "scope": "GROUP_MEMBER_DEFAULT", "subjectIds": [made["ops"]],
                                              "spendLimit": {"interval": "TOTAL", "limitUsd": TINY}})
time.sleep(3)
both = [S.call(C, PONG, max_tokens=5) for _ in range(3)]
owner.mutate("groups.removeMember", {"orgId": ORG, "groupId": made["data"], "userId": uid["carol"]})
s6d, r6d, n6d = until(lambda: S.call(C, PONG, max_tokens=5), lambda r: r["status"] != 200, limit=120)
owner.mutate("groups.addMembers", {"orgId": ORG, "groupId": made["data"], "userIds": [uid["carol"]]})
owner.mutate("groups.removeMember", {"orgId": ORG, "groupId": made["ops"], "userId": uid["carol"]})
shots = run.look("gr06b-two-defaults", {"admin": ["groups", "groupbudgets"], "carol": ["groupbudgets"]})
run.log("gr06b", "two member defaults: the more permissive wins",
        [f"owner: group ops = carol, member default TOTAL {TINY} USD (data's is 1 USD)", "carol: three calls in data + ops",
         "owner: carol leaves data; carol calls until not 200; then carol back in data and out of ops"],
        [f"in data + ops: {[c['status'] for c in both]}", f"in ops only: {S.short(r6d)} after {s6d} s ({n6d} calls)"], shots,
        {"both": both, "ops_only": r6d, "ops_only_s": s6d, "ops_only_calls": n6d})
L.update_state(groups=made)

# gr07 --------------------------------------------------------------------------------------------
g7 = owner.mutate("aiGateway.guardrails.create", {"orgId": ORG, "name": "data-korean-words", "type": "REGEX", "action": "BLOCK",
                                                  "containsWords": ["대외비", "극비"], "assignments": [{"scope": "GROUP", "groupId": made["data"]}]})
r7 = {n: S.call(k, KOREAN) for n, k in (("bob", B), ("carol", C), ("alice", A))}
shots = run.look("gr07-guardrail", {"admin": ["guardrails"], "carol": ["guardrails"]})
run.log("gr07", "a guardrail assigned to the group data",
        ["owner: data-korean-words, REGEX, BLOCK, words 대외비 + 극비, assigned to the group data", f"bob, carol, alice: “{KOREAN}”"],
        [f"{n}: {S.short(r)}" for n, r in r7.items()] + ["(alice's 429 is the spent platform budget of gr04, not the guardrail)"]
        if r7["alice"]["status"] == 429 else [f"{n}: {S.short(r)}" for n, r in r7.items()],
        shots, {"guardrail": g7.get("id"), "calls": r7})
L.update_state(group_guardrail=g7.get("id"))

# gr08 --------------------------------------------------------------------------------------------
plat_limit = L.psql(f"SELECT id FROM gateway_spend_limits WHERE group_id = '{made['platform']}' AND scope = 'GROUP'")
before = group_counters(made["platform"])
for k in before:
    S.redis("DEL", k)
r8a = S.call(A, PONG, max_tokens=5)
after_a = group_counters(made["platform"])
# The gateway restores a missing total counter only when the limit has counted for about 30 days
# (ai-gateway/src/spend/window.rs, may_have_expired). Backdate the limit by 31 days, as an idle
# limit coming back would look, and delete the counter again until Web's resolve cache has it.
L.psql(f"UPDATE gateway_spend_limits SET counting_started_at = counting_started_at - interval '31 days' WHERE id = '{plat_limit}'")


def del_and_call() -> dict:
    for k in group_counters(made["platform"]):
        S.redis("DEL", k)
    return S.call(A, PONG, max_tokens=5)


s8, r8b, n8 = until(del_and_call, lambda r: r["status"] == 429, limit=180, step=5)
after_b = group_counters(made["platform"])
recorded = L.ch(f"""SELECT round(sum(total_cost), 6) AS usd FROM events_full FINAL WHERE type = 'GENERATION'
                    AND user_id = '{people['alice']['email']}'""")
shots = run.look("gr08-restore", {"admin": ["groupbudgets"], "alice": ["groupbudgets"]})
run.log("gr08", "the platform counter deleted from the gateway's Redis",
        [f"DEL of the platform counter {list(before)} in gateway-redis; alice calls once",
         f"psql: counting_started_at of the platform limit {plat_limit} moved back 31 days",
         "every 5 s: DEL of the counter, then one call by alice, until 429"],
        [f"counter before: {before}", f"limit counting for < 30 days: {S.short(r8a)}; counter after: {after_a}",
         f"backdated: {S.short(r8b)} after {s8} s ({n8} tries); counter after: {after_b}",
         f"alice's spend as Langfuse recorded it (all her generations): {recorded}"], shots,
        {"before": before, "fresh_call": r8a, "fresh_after": after_a, "backdated_call": r8b, "backdated_s": s8,
         "backdated_tries": n8, "backdated_after": after_b, "recorded": recorded, "limit_id": plat_limit})

# gr09 --------------------------------------------------------------------------------------------
iso = lambda d: d.isoformat().replace("+00:00", "Z")
spend = S.try_trpc(owner.query, "aiGateway.executeGroupSpendQuery", {"orgId": ORG, "groupIds": list(made.values()), "granularity": "day",
                                                                     "fromTimestamp": iso(L.now() - timedelta(days=1)), "toTimestamp": iso(L.now() + timedelta(hours=1))})
shots = run.look("gr09-views", {"admin": ["groups", "groupbudgets", "overview", "users"], "alice": ["groupbudgets", "overview"],
                                "bob": ["groupbudgets", "overview"], "carol": ["groupbudgets", "overview"]})
run.log("gr09", "Budgets → groups, the group spend query, Groups", ["opened the views as every account; executeGroupSpendQuery"],
        ["group spend: " + (str(spend["result"])[:400] if spend["ok"] else f"refused {spend['code']} — “{spend['message'][:200]}”")],
        shots, {"spend": spend})

run.save("23-groups.json")
print(f"✅ results in {run.dir} — next: 23-groups.sh runs the part without the licence")
