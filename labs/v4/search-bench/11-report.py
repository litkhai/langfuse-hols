#!/usr/bin/env python3
"""11-report.py — the detailed breakdown behind REPORT.md (v2, #140).

09-stats.py gives the verdict (paired tests). This script answers the questions a reader asks
next, all from Langfuse's ClickHouse tables plus results/raw/<run>.jsonl and <run>.scores.jsonl:

  per arm      accuracy (judge mean, Wilson CI), cost per question (mean, median, p90) and its parts
               (input tokens, output tokens, search fees), tokens, billed searches, LLM turns,
               latency p50 / p90 / p99 split into LLM time and search time
  per bucket   accuracy and cost for R K M F (v1 questions) and S (SimpleQA sample)
  per topic    SimpleQA accuracy by topic and by answer type
  repeatability  rep 1 vs rep 2 agreement per arm
  disagreement   questions only one arm answered right, or only one arm missed
  C2           who called the search (direct / code execution), code-execution runs, tool errors
  errors       tool errors per arm (from the run log)
  leaks        sources or evidence from the blocked domains, or naming the benchmark
  grading      the judge's own cost, kept apart from the arms

Writes results/report-<run>.md and results/report-<run>-*.png.

  python 11-report.py --run-id v2
"""
import argparse
import importlib.util
import json
import math
import os
import re
from collections import Counter, defaultdict
from datetime import date

from lablib import ARMS, BLOCKED_DOMAINS, DATASET, HERE, MODEL, ch, lf_api

_spec = importlib.util.spec_from_file_location("stats", os.path.join(HERE, "09-stats.py"))
stats = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(stats)

# claude-haiku-5-5 list price (USD per token), as Langfuse 4.56.0's built-in model definition has it
PRICE = {"claude-haiku-5-5": (0.10e-6, 0.50e-6), "claude-haiku-4-5": (1.00e-6, 5.00e-6)}
LEAK = re.compile(r"benchmarks\.wiki|simple[-_ ]?qa|simple-evals|openaipublic", re.I)


def pct(xs, q):
    xs = sorted(xs)
    if not xs:
        return float("nan")
    k = (len(xs) - 1) * q
    f = math.floor(k)
    c = min(f + 1, len(xs) - 1)
    return xs[f] + (xs[c] - xs[f]) * (k - f)


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else float("nan")


def wilson(p, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def md_table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "|".join("---" if i == 0 else "---:" for i in range(len(head))) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", default="v2")
    a = ap.parse_args()
    run = a.run_id
    raw = os.path.join(HERE, "results", "raw")
    runs = [json.loads(l) for l in open(os.path.join(raw, f"{run}.jsonl"))]
    log = {r["trace_id"]: r for r in runs}
    sc = {}
    for l in open(os.path.join(raw, f"{run}.scores.jsonl")):
        s = json.loads(l)
        sc[s["trace_id"]] = s
    pt = {r["trace_id"]: r for r in ch(stats.PER_TRACE.replace("{run}", run))}
    meta = {r["trace_id"]: r for r in ch(
        "SELECT trace_id, metadata_values[indexOf(metadata_names, 'search_callers')] AS callers, "
        "metadata_values[indexOf(metadata_names, 'code_execution_runs')] AS cx, "
        "metadata_values[indexOf(metadata_names, 'model')] AS model "
        "FROM default.events_core FINAL WHERE is_deleted = 0 AND trace_name = 'search-bench' AND parent_span_id = '' "
        f"AND has(tags, 'run:{run}')")}
    arms = [x for x in ARMS if any(r["arm"] == x for r in runs)]
    model = MODEL
    pin, pout = PRICE.get(model, (float("nan"), float("nan")))

    rows = []
    for tid, r in log.items():
        p = pt.get(tid, {})
        s = sc.get(tid, {})
        m = meta.get(tid, {})
        rows.append({
            "tid": tid, "qid": r["qid"], "arm": r["arm"], "rep": r["rep"], "bucket": r["bucket"],
            "judge": s.get("judge_correct"), "cit": s.get("citation_valid"), "gr": s.get("grounded"),
            "e2e": float(p.get("e2e_ms") or r.get("e2e_ms") or 0), "llm_ms": float(p.get("llm_ms") or 0),
            "search_ms": float(p.get("search_ms") or 0),
            "llm_usd": float(p.get("llm_usd") or 0), "search_usd": float(p.get("search_usd") or 0),
            "in_tok": int(p.get("in_tok") or 0), "out_tok": int(p.get("out_tok") or 0),
            "billed": int(p.get("billed_searches") or 0), "turns": int(p.get("turns") or 0),
            "errors": r.get("errors") or [], "sources": r.get("sources") or [], "evidence": str(r.get("evidence") or ""),
            "callers": m.get("callers") or "", "cx": m.get("cx") or "",
        })
    by_arm = defaultdict(list)
    for x in rows:
        by_arm[x["arm"]].append(x)

    L = [f"# search-bench — detailed breakdown, run `{run}`\n",
         f"Generated {date.today().isoformat()} by `11-report.py` from Langfuse 4.56.0 (events_only) ClickHouse tables "
         f"and the run log. Agent model `{model}`; {len(rows)} traces; arms {', '.join(arms)}. "
         "Accuracy = mean judge_correct (claude-sonnet-4-6 judge) over all traces of the arm; "
         "cost = Langfuse total_cost (LLM generations + search-fee generations), USD per question.\n"]

    # 1. per-arm overview
    head = ["Arm", "Engine", "n", "Accuracy", "95% CI", "Cost/q mean", "median", "p90", "Cost/correct",
            "Searches/q", "LLM turns/q", "In tok/q", "Out tok/q"]
    body = []
    for arm in arms:
        xs = by_arm[arm]
        acc = mean(x["judge"] for x in xs if x["judge"] is not None)
        n = sum(1 for x in xs if x["judge"] is not None)
        lo, hi = wilson(acc, n)
        cost = [x["llm_usd"] + x["search_usd"] for x in xs]
        body.append([arm, ARMS[arm], len(xs), f"{acc:.3f}", f"{lo:.3f}–{hi:.3f}", f"${mean(cost):.5f}",
                     f"${pct(cost, .5):.5f}", f"${pct(cost, .9):.5f}", f"${sum(cost) / max(acc * n, 1e-9):.5f}",
                     f"{mean(x['billed'] for x in xs):.2f}", f"{mean(x['turns'] for x in xs):.2f}",
                     f"{mean(x['in_tok'] for x in xs):,.0f}", f"{mean(x['out_tok'] for x in xs):,.0f}"])
    L += ["## 1. Per arm\n", md_table(head, body)]

    # 2. cost composition
    head = ["Arm", "Input tokens $/q", "Output tokens $/q", "Search fees $/q", "Total $/q", "Search share"]
    body = []
    comp = {}
    for arm in arms:
        xs = by_arm[arm]
        i = mean(x["in_tok"] for x in xs) * pin
        o = mean(x["out_tok"] for x in xs) * pout
        s = mean(x["search_usd"] for x in xs)
        t = mean(x["llm_usd"] + x["search_usd"] for x in xs)
        comp[arm] = (i, o, s)
        body.append([arm, f"${i:.5f}", f"${o:.5f}", f"${s:.5f}", f"${t:.5f}", f"{s / t:.0%}" if t else "–"])
    L += ["## 2. Where the cost goes\n",
          f"Token parts are tokens × the {model} list price (${pin * 1e6:.2f} / ${pout * 1e6:.2f} per million, the "
          "price in Langfuse's built-in model definition); output includes thinking tokens. Their sum can differ "
          "from Langfuse's LLM cost by rounding and cache pricing.\n", md_table(head, body)]

    # 3. latency
    head = ["Arm", "e2e p50 s", "p90 s", "p99 s", "LLM time p50 s", "Search time p50 s", "Search share of e2e"]
    body = []
    for arm in arms:
        xs = by_arm[arm]
        e = [x["e2e"] / 1000 for x in xs]
        body.append([arm, f"{pct(e, .5):.2f}", f"{pct(e, .9):.2f}", f"{pct(e, .99):.2f}",
                     f"{pct([x['llm_ms'] / 1000 for x in xs], .5):.2f}",
                     f"{pct([x['search_ms'] / 1000 for x in xs], .5):.2f}",
                     f"{mean(x['search_ms'] for x in xs) / max(mean(x['e2e'] for x in xs), 1):.0%}"])
    L += ["## 3. Latency\n",
          "For C1 and C2 the search runs inside the LLM call, so its time sits in LLM time and the search "
          "span only records it.\n", md_table(head, body)]

    # 4. per bucket
    buckets = sorted({x["bucket"] for x in rows}, key=lambda b: "RKMFS".find(b))
    head = ["Bucket", "n q"] + [f"{arm} acc" for arm in arms] + [f"{arm} $/q" for arm in arms]
    body = []
    for b in buckets:
        nq = len({x["qid"] for x in rows if x["bucket"] == b})
        accs = [f"{mean(x['judge'] for x in by_arm[arm] if x['bucket'] == b and x['judge'] is not None):.3f}" for arm in arms]
        costs = [f"${mean(x['llm_usd'] + x['search_usd'] for x in by_arm[arm] if x['bucket'] == b):.5f}" for arm in arms]
        body.append([b, nq] + accs + costs)
    L += ["## 4. By bucket\n",
          "R recent events, K keyword-hard, M multi-hop, F factual (v1's 60 questions); S = SimpleQA sample (300).\n",
          md_table(head, body)]

    # 5. SimpleQA topic / answer type (from dataset item metadata in Langfuse)
    # dataset items live in Langfuse's Postgres, so read their metadata through the public API
    meta_items = {}
    page = 1
    while True:
        res = lf_api("GET", f"/api/public/dataset-items?datasetName={DATASET}&page={page}&limit=100")
        for it in res.get("data", []):
            if it["id"].startswith("sb2-S-"):
                meta_items[it["id"][4:]] = it.get("metadata") or {}
        if page >= res.get("meta", {}).get("totalPages", 1):
            break
        page += 1
    for key, title in (("topic", "SimpleQA topic"), ("answer_type", "SimpleQA answer type")):
        groups = sorted({str(m.get(key, "?")) for m in meta_items.values()})
        head = [title, "n q"] + arms
        body = []
        for g in groups:
            qs = {q for q, m in meta_items.items() if str(m.get(key, "?")) == g}
            body.append([g, len(qs)] + [f"{mean(x['judge'] for x in by_arm[arm] if x['qid'] in qs and x['judge'] is not None):.3f}"
                                        for arm in arms])
        L += [f"## 5{'a' if key == 'topic' else 'b'}. {title}\n", md_table(head, body)]

    # 6. repeatability
    head = ["Arm", "Questions", "Same verdict in both reps", "Right in one rep only"]
    body = []
    for arm in arms:
        per = defaultdict(dict)
        for x in by_arm[arm]:
            if x["judge"] is not None:
                per[x["qid"]][x["rep"]] = x["judge"]
        both = [v for v in per.values() if len(v) == 2]
        same = sum(1 for v in both if v[1] == v[2])
        body.append([arm, len(both), f"{same / max(len(both), 1):.1%}", len(both) - same])
    L += ["## 6. Repeatability (rep 1 vs rep 2)\n", md_table(head, body)]

    # 7. disagreement
    qmean = defaultdict(dict)
    for arm in arms:
        tmp = defaultdict(list)
        for x in by_arm[arm]:
            if x["judge"] is not None:
                tmp[x["qid"]].append(x["judge"])
        for q, v in tmp.items():
            qmean[q][arm] = mean(v) > 0.5
    only_right = Counter()
    only_wrong = Counter()
    all_wrong = 0
    all_right = 0
    for q, d in qmean.items():
        if len(d) != len(arms):
            continue
        r = [arm for arm in arms if d[arm]]
        if len(r) == 1:
            only_right[r[0]] += 1
        if len(r) == len(arms) - 1:
            only_wrong[[arm for arm in arms if not d[arm]][0]] += 1
        all_wrong += len(r) == 0
        all_right += len(r) == len(arms)
    head = ["Arm", "Only arm right", "Only arm wrong"]
    L += ["## 7. Where the arms disagree (question-level, mean judge > 0.5)\n",
          f"All arms right: {all_right} questions; all arms wrong: {all_wrong}.\n",
          md_table(head, [[arm, only_right[arm], only_wrong[arm]] for arm in arms])]

    # 8. C2 / server tool behaviour
    for arm in [x for x in arms if x in ("C1", "C2")]:
        xs = by_arm[arm]
        direct = cx = 0
        any_cx = 0
        runs_cx = 0
        for x in xs:
            try:
                c = json.loads(x["callers"]) if x["callers"] else {}
            except json.JSONDecodeError:
                c = {}
            direct += int(c.get("direct", 0))
            cx += int(c.get("code_execution", 0))
            any_cx += int(c.get("code_execution", 0)) > 0
            try:
                runs_cx += int(x["cx"] or 0)
            except ValueError:
                pass
        err = Counter(e for x in xs for e in x["errors"])
        L += [f"## 8{'a' if arm == 'C1' else 'b'}. {arm} server-tool behaviour\n",
              md_table(["Measure", "Value"], [
                  ["Searches called directly by the model", direct],
                  ["Searches called from code execution (dynamic filtering)", cx],
                  ["Traces with at least one code-execution search", f"{any_cx} / {len(xs)} ({any_cx / max(len(xs), 1):.0%})"],
                  ["Code-execution runs (all traces)", runs_cx],
                  ["Tool errors", ", ".join(f"{k} × {v}" for k, v in err.most_common()) or "none"],
              ])]
        if any_cx:
            with_cx = [x for x in xs if '"code_execution": 0' not in x["callers"] and x["callers"]]
            without = [x for x in xs if '"code_execution": 0' in x["callers"]]
            L.append(md_table(["Subset", "n", "Accuracy", "Cost/q", "In tok/q", "e2e p50 s"], [
                [lab, len(s), f"{mean(x['judge'] for x in s if x['judge'] is not None):.3f}",
                 f"${mean(x['llm_usd'] + x['search_usd'] for x in s):.5f}", f"{mean(x['in_tok'] for x in s):,.0f}",
                 f"{pct([x['e2e'] / 1000 for x in s], .5):.2f}"] for lab, s in (("with code-execution search", with_cx),
                                                                               ("direct searches only", without)) if s]))

    # 9. errors per arm
    head = ["Arm", "Traces with a tool error", "Errors"]
    L += ["## 9. Tool errors (run log)\n", md_table(head, [
        [arm, sum(1 for x in by_arm[arm] if x["errors"]),
         ", ".join(f"{k} × {v}" for k, v in Counter(e for x in by_arm[arm] for e in x["errors"]).most_common(4)) or "none"]
        for arm in arms])]

    # 10. leak check
    blocked = [d for d in BLOCKED_DOMAINS]
    head = ["Arm", "Sources on a blocked domain", "Evidence naming the benchmark"]
    body = []
    for arm in arms:
        src = sum(1 for x in by_arm[arm] for u in x["sources"] if any(d in u for d in blocked))
        ev = sum(1 for x in by_arm[arm] if LEAK.search(x["evidence"]) or any(LEAK.search(u) for u in x["sources"]))
        body.append([arm, src, ev])
    L += ["## 10. Benchmark-leak check\n",
          f"Blocked domains: {', '.join(blocked) or 'none'}. Evidence pattern: `{LEAK.pattern}`.\n", md_table(head, body)]

    # 11. grading cost
    # judge traces carry the graded trace id in metadata, not the run tag
    j = ch("SELECT name, count() AS n, toFloat64(sum(total_cost)) AS usd FROM default.events_core FINAL "
           "WHERE is_deleted = 0 AND trace_name = 'search-bench-judge' AND type = 'GENERATION' AND trace_id IN ("
           "SELECT trace_id FROM default.events_core WHERE trace_name = 'search-bench-judge' AND parent_span_id = '' "
           "AND metadata_values[indexOf(metadata_names, 'graded_trace')] IN (SELECT DISTINCT trace_id FROM "
           f"default.events_core WHERE trace_name = 'search-bench' AND has(tags, 'run:{run}'))) GROUP BY name")
    L += ["## 11. Grading cost (kept apart from the arms)\n",
          md_table(["Generation", "Calls", "USD"], [[r["name"], r["n"], f"${r['usd']:.4f}"] for r in j]) if j else "No judge traces tagged with this run.\n"]

    total = sum(x["llm_usd"] + x["search_usd"] for x in rows)
    L += [f"\nArms total: ${total:.2f} over {len(rows)} traces.\n"]

    # figures
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(7, 4))
        bottom = [0.0] * len(arms)
        for k, lab in enumerate(("input tokens", "output tokens", "search fees")):
            vals = [comp[arm][k] * 1000 for arm in arms]
            ax.bar(arms, vals, bottom=bottom, label=lab)
            bottom = [b + v for b, v in zip(bottom, vals)]
        ax.set_ylabel("USD per 1,000 questions")
        ax.set_title(f"Cost per question by part ({model})")
        ax.legend()
        fig.tight_layout()
        fig.savefig(os.path.join(HERE, "results", f"report-{run}-cost.png"), dpi=150)
        fig, ax = plt.subplots(figsize=(7, 4))
        ax.boxplot([[x["e2e"] / 1000 for x in by_arm[arm]] for arm in arms], showfliers=False)
        ax.set_xticks(range(1, len(arms) + 1), arms)
        ax.set_ylabel("end-to-end seconds")
        ax.set_title("Latency per question (whiskers 1.5 IQR, outliers hidden)")
        fig.tight_layout()
        fig.savefig(os.path.join(HERE, "results", f"report-{run}-latency.png"), dpi=150)
        fig, ax = plt.subplots(figsize=(8, 4))
        w = 0.8 / len(arms)
        for k, arm in enumerate(arms):
            vals = [mean(x["judge"] for x in by_arm[arm] if x["bucket"] == b and x["judge"] is not None) for b in buckets]
            ax.bar([i + k * w for i in range(len(buckets))], vals, w, label=arm)
        ax.set_xticks([i + w * (len(arms) - 1) / 2 for i in range(len(buckets))], buckets)
        ax.set_ylim(0, 1.05)
        ax.set_ylabel("accuracy (mean judge)")
        ax.set_title("Accuracy by bucket")
        ax.legend(ncol=len(arms))
        fig.tight_layout()
        fig.savefig(os.path.join(HERE, "results", f"report-{run}-buckets.png"), dpi=150)
        L += ["\n![Cost per question by part](report-%s-cost.png)\n" % run,
              "![Latency per question](report-%s-latency.png)\n" % run,
              "![Accuracy by bucket](report-%s-buckets.png)\n" % run]
    except ImportError:
        pass

    out = os.path.join(HERE, "results", f"report-{run}.md")
    with open(out, "w") as fh:
        fh.write("\n".join(L))
    print(out)


if __name__ == "__main__":
    main()
