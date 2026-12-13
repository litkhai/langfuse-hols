#!/usr/bin/env python3
"""09-stats.py — the verdict: per-arm table, per-bucket accuracy, paired tests, figure.

Reads Langfuse's ClickHouse tables (the 08-compare.sql per-trace query + scores), so every
number in results/summary.md can be traced back to observations in Langfuse.

Verdict rule (fixed in DESIGN.md before the run), for Exa (A1) against each baseline
(C1 general web search; A0 closed-book for what search adds; B2 only if it was run):
  accuracy  question-level majority correct (judge_correct = 1 in >= 2 of 3 reps), exact McNemar
  latency   per-question mean e2e ms, Wilcoxon signed-rank
  cost      per-question mean USD, Wilcoxon signed-rank; cost per correct answer, bootstrap 95% CI
  "better on all" = all three favour A1 with p < 0.05 (cost: both tests). Otherwise: trade-off.

  python 09-stats.py --run-id main
  python 09-stats.py --run-id v2 --exa A1 --baselines B1,C1,C2 --majority mean      # v2 (#140)
  python 09-stats.py --run-id v2 --exa C2 --baselines C1 --majority mean --tag -c2  # tool versions
  python 09-stats.py --run-id v2 --exa A1 --baselines B1,C1,C2 --majority mean --buckets S --tag -S
  python 09-stats.py --run-id v2 ... --exclude-qids S-086,S-252 --tag -noleak     # leak sensitivity

--majority strict (v1): a question counts as correct when judge_correct = 1 in more than half
of its repetitions. --majority mean (v2, 2 repetitions): when its mean judge_correct is above 0.5.
The accuracy row also reports a Wilcoxon test on the per-question mean judge_correct, which needs
no such cut.
"""
import argparse
import math
import os
import random
from collections import defaultdict
from datetime import date

from lablib import ARMS, HERE, MODEL, JUDGE_MODEL, ch

PER_TRACE = """
SELECT trace_id,
       arrayFirst(x -> startsWith(x, 'arm:'), anyIf(tags, parent_span_id = '')) AS arm,
       arrayFirst(x -> startsWith(x, 'bucket:'), anyIf(tags, parent_span_id = '')) AS bucket,
       arrayFirst(x -> startsWith(x, 'rep:'), anyIf(tags, parent_span_id = '')) AS rep,
       anyIf(metadata_values[indexOf(metadata_names, 'qid')], parent_span_id = '') AS qid,
       maxIf(dateDiff('millisecond', start_time, end_time), parent_span_id = '') AS e2e_ms,
       sumIf(dateDiff('millisecond', start_time, end_time), name LIKE 'llm-turn-%') AS llm_ms,
       sumIf(dateDiff('millisecond', start_time, end_time), type = 'TOOL' AND name = 'search') AS search_ms,
       toFloat64(sumIf(total_cost, name LIKE 'llm-turn-%')) AS llm_usd,
       toFloat64(sumIf(total_cost, name = 'search-fee')) AS search_usd,
       sumIf(usage_details['input'], name LIKE 'llm-turn-%') AS in_tok,
       sumIf(usage_details['output'], name LIKE 'llm-turn-%') AS out_tok,
       sumIf(usage_details['requests'], name = 'search-fee') AS billed_searches,
       countIf(name LIKE 'llm-turn-%') AS turns,
       countIf(level = 'ERROR') AS errors,
       countIf(level = 'ERROR' AND name = 'fetch') AS fetch_errors,
       countIf(name = 'fetch') AS fetches
FROM default.events_core FINAL
WHERE is_deleted = 0 AND trace_name = 'search-bench'
  AND has(tags, 'lab:search-bench') AND has(tags, 'run:{run}')
GROUP BY trace_id
"""
SCORES = """
SELECT trace_id, name, avg(value) AS v FROM default.scores FINAL
WHERE is_deleted = 0 AND name IN ('correct','judge_correct','citation_valid','grounded')
  AND trace_id IN (SELECT DISTINCT trace_id FROM default.events_core
                   WHERE trace_name = 'search-bench' AND has(tags, 'run:{run}'))
GROUP BY trace_id, name
"""


def wilson(k: float, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - h) / d, (c + h) / d)


def pct(xs: list[float], q: float) -> float:
    xs = sorted(xs)
    if not xs:
        return float("nan")
    i = (len(xs) - 1) * q
    lo, hi = math.floor(i), math.ceil(i)
    return xs[lo] + (xs[hi] - xs[lo]) * (i - lo)


def main() -> None:
    from scipy.stats import binomtest, wilcoxon

    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", default="main")
    ap.add_argument("--exa", default="A1")
    ap.add_argument("--baselines", default="C1,A0")
    ap.add_argument("--majority", choices=["strict", "mean"], default="strict")
    ap.add_argument("--tag", default="", help="suffix for the output file names")
    ap.add_argument("--buckets", default="", help="keep only these buckets, e.g. S or R,K,M,F")
    ap.add_argument("--exclude-qids", default="", help="drop these questions, e.g. a leak sensitivity check")
    a = ap.parse_args()
    out_id = a.run_id + a.tag

    rows = ch(PER_TRACE.format(run=a.run_id))
    sc = defaultdict(dict)
    for r in ch(SCORES.format(run=a.run_id)):
        sc[r["trace_id"]][r["name"]] = r["v"]
    for r in rows:
        for k, v in list(r.items()):
            if v is None:
                r[k] = 0  # sums over Nullable end_time come back NULL when no row matched
        r["arm"] = r["arm"].split(":", 1)[1]
        r["bucket"] = r["bucket"].split(":", 1)[1]
        r["usd"] = r["llm_usd"] + r["search_usd"]
        s = sc.get(r["trace_id"], {})
        r["judge"] = s.get("judge_correct")
        r["code"] = s.get("correct")
        r["cite"] = s.get("citation_valid")
        r["grounded"] = s.get("grounded")
    rows = [r for r in rows if r["judge"] is not None]
    if a.buckets:
        rows = [r for r in rows if r["bucket"] in a.buckets.split(",")]
    if a.exclude_qids:
        rows = [r for r in rows if r["qid"] not in a.exclude_qids.split(",")]
    arms = [x for x in ARMS if any(r["arm"] == x for r in rows)]
    by_arm = {x: [r for r in rows if r["arm"] == x] for x in arms}

    L = []
    w = L.append
    w(f"# search-bench results — run `{a.run_id}`\n")
    if a.buckets or a.exclude_qids:
        w(f"Subset: buckets {a.buckets or 'all'}; excluded questions {a.exclude_qids or 'none'}.\n")
    w(f"Generated {date.today().isoformat()} by `09-stats.py` from Langfuse's ClickHouse tables. "
      f"Answer model `{MODEL}`, judge `{JUDGE_MODEL}`. Accuracy = mean `judge_correct` (0 / 0.5 / 1) "
      "over runs; cost = Langfuse-priced LLM tokens + search fees (02-models.py prices).\n")

    w("## Per arm\n")
    w("| Arm | Runs | Accuracy (95% CI) | Code match | p50 / p95 e2e | Cost / question | of which search | Cost / correct | Input tok / q | Searches / q | Runs with error |")
    w("|---|---|---|---|---|---|---|---|---|---|---|")
    summary = {}
    for x in arms:
        R = by_arm[x]
        n = len(R)
        k = sum(r["judge"] for r in R)
        lo, hi = wilson(k, n)
        cost = sum(r["usd"] for r in R)
        summary[x] = {"acc": k / n, "usd_q": cost / n, "cpc": cost / k if k else float("inf"),
                      "p50": pct([r["e2e_ms"] for r in R], .5)}
        w(f"| {x} {ARMS[x]} | {n} | {k/n:.3f} ({lo:.3f}–{hi:.3f}) | "
          f"{sum(r['code'] or 0 for r in R)/n:.3f} | "
          f"{pct([r['e2e_ms'] for r in R], .5)/1000:.1f} s / {pct([r['e2e_ms'] for r in R], .95)/1000:.1f} s | "
          f"${cost/n:.5f} | ${sum(r['search_usd'] for r in R)/n:.5f} | "
          f"{'$%.5f' % (cost / k) if k else '—'} | {sum(r['in_tok'] for r in R)/n:,.0f} | "
          f"{sum(r['billed_searches'] for r in R)/n:.2f} | {sum(1 for r in R if r['errors'])/n:.3f} |")

    w("\n## Accuracy by bucket\n")
    buckets = sorted({r["bucket"] for r in rows})
    w("| Arm | " + " | ".join(buckets) + " |")
    w("|---|" + "---|" * len(buckets))
    for x in arms:
        cells = []
        for b in buckets:
            R = [r for r in by_arm[x] if r["bucket"] == b]
            cells.append(f"{sum(r['judge'] for r in R)/len(R):.2f}" if R else "—")
        w(f"| {x} | " + " | ".join(cells) + " |")

    w("\n## Latency breakdown (mean per question)\n")
    w("| Arm | e2e | LLM turns | client-side search (B2: incl. fetch) | LLM turns / q | fetch failures |")
    w("|---|---|---|---|---|---|")
    for x in arms:
        R = by_arm[x]
        n = len(R)
        fe = sum(r["fetches"] for r in R)
        w(f"| {x} | {sum(r['e2e_ms'] for r in R)/n/1000:.2f} s | {sum(r['llm_ms'] for r in R)/n/1000:.2f} s | "
          f"{sum(r['search_ms'] for r in R)/n/1000:.2f} s | {sum(r['turns'] for r in R)/n:.2f} | "
          f"{(sum(r['fetch_errors'] for r in R)/fe) if fe else 0:.3f} |")

    w("\n## Evidence quality\n")
    w("| Arm | citation_valid | grounded |")
    w("|---|---|---|")
    for x in arms:
        R = by_arm[x]
        cv = [r["cite"] for r in R if r["cite"] is not None]
        gr = [r["grounded"] for r in R if r["grounded"] is not None]
        w(f"| {x} | {sum(cv)/len(cv):.3f} (n={len(cv)}) | " if cv else f"| {x} | — | ")
        L[-1] += (f"{sum(gr)/len(gr):.3f} (n={len(gr)}) |" if gr else "— |")

    # per-question aggregates for the paired tests
    def per_q(x):
        d = defaultdict(list)
        for r in by_arm[x]:
            d[r["qid"]].append(r)
        return d

    w("\n## Paired tests and verdict\n")
    w(f"Test arm `{a.exa}` against each baseline; per-question pairs (questions present in both arms); "
      f"majority rule `{a.majority}`.\n")
    w("| Baseline | Accuracy Δ (majority) | McNemar p | Score Δ (mean judge) | Wilcoxon p | e2e Δ (median of per-q diff) | Wilcoxon p | Cost/q Δ | Wilcoxon p | Cost/correct ratio (95% CI) | Verdict |")
    w("|---|---|---|---|---|---|---|---|---|---|---|")
    verdicts = []
    ex = per_q(a.exa) if a.exa in by_arm else {}
    for b in [x for x in a.baselines.split(",") if x in by_arm and ex]:
        bq = per_q(b)
        qs = sorted(set(ex) & set(bq))
        if a.majority == "strict":
            maj = lambda R: int(sum(1 for r in R if r["judge"] >= 1) * 2 > len(R))  # noqa: E731
        else:
            maj = lambda R: int(sum(r["judge"] for r in R) / len(R) > 0.5)  # noqa: E731
        ea, ba = [maj(ex[q]) for q in qs], [maj(bq[q]) for q in qs]
        b10 = sum(1 for e, f in zip(ea, ba) if e and not f)
        b01 = sum(1 for e, f in zip(ea, ba) if f and not e)
        p_acc = binomtest(b10, b10 + b01, 0.5).pvalue if b10 + b01 else 1.0
        mean = lambda R, k: sum(r[k] for r in R) / len(R)  # noqa: E731
        dl = [mean(ex[q], "e2e_ms") - mean(bq[q], "e2e_ms") for q in qs]
        dc = [mean(ex[q], "usd") - mean(bq[q], "usd") for q in qs]
        dj = [mean(ex[q], "judge") - mean(bq[q], "judge") for q in qs]
        p_judge = wilcoxon(dj).pvalue if any(dj) else 1.0
        p_lat = wilcoxon(dl).pvalue if any(dl) else 1.0
        p_cost = wilcoxon(dc).pvalue if any(dc) else 1.0
        # cost per correct: bootstrap over questions
        rng = random.Random(138)

        def cpc(sample, d):
            c = sum(r["usd"] for q in sample for r in d[q])
            k = sum(r["judge"] for q in sample for r in d[q])
            return c / k if k else float("inf")
        point = cpc(qs, ex) / cpc(qs, bq)
        boots = []
        for _ in range(10000):
            s = [rng.choice(qs) for _ in qs]
            boots.append(cpc(s, ex) / cpc(s, bq))
        lo, hi = pct(boots, .025), pct(boots, .975)
        acc_better = b10 > b01 and p_acc < .05
        lat_better = pct(dl, .5) < 0 and p_lat < .05
        cost_better = pct(dc, .5) < 0 and p_cost < .05 and hi < 1
        wins = {"accuracy": acc_better, "latency": lat_better, "cost": cost_better}
        verdict = ("better on all three" if all(wins.values()) else
                   "trade-off: better on " + (", ".join(k for k, v in wins.items() if v) or "none")
                   + " (p < 0.05)")
        verdicts.append((b, verdict))
        w(f"| {b} {ARMS[b]} | {(sum(ea)-sum(ba))/len(qs):+.3f} ({b10} vs {b01} discordant) | {p_acc:.3g} | "
          f"{sum(dj)/len(dj):+.3f} | {p_judge:.3g} | "
          f"{pct(dl, .5)/1000:+.2f} s | {p_lat:.3g} | {pct(dc, .5):+.5f} $ | {p_cost:.3g} | "
          f"{point:.2f} ({lo:.2f}–{hi:.2f}) | {verdict} |")

    w("\n## One line\n")
    for b, v in verdicts:
        w(f"- `{a.exa}` ({ARMS[a.exa]}) vs `{b}` ({ARMS[b]}): **{v}**.")

    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    import csv
    cols = ["trace_id", "qid", "bucket", "arm", "rep", "judge", "code", "cite", "grounded", "e2e_ms",
            "llm_ms", "search_ms", "llm_usd", "search_usd", "usd", "in_tok", "out_tok",
            "billed_searches", "turns", "errors"]
    with open(os.path.join(HERE, "results", f"runs-{out_id}.csv"), "w", newline="") as fh:
        wr = csv.writer(fh)
        wr.writerow(cols)
        for r in sorted(rows, key=lambda r: (r["qid"], r["arm"], r["rep"])):
            wr.writerow([r[c] if not isinstance(r[c], float) else round(r[c], 6) for c in cols])
    out = os.path.join(HERE, "results", f"summary-{out_id}.md")
    with open(out, "w") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(6.4, 4.4), dpi=150)
        for x in arms:
            s = summary[x]
            ax.scatter(s["usd_q"] * 1000, s["acc"], s=50)
            ax.annotate(f"{x} {ARMS[x]}", (s["usd_q"] * 1000, s["acc"]), textcoords="offset points",
                        xytext=(6, 4), fontsize=8)
        ax.set_xlabel("cost per question (USD per 1,000 questions)")
        ax.set_ylabel("accuracy (mean judge_correct)")
        ax.set_title(f"search-bench, run {a.run_id}: cost vs accuracy")
        ax.grid(alpha=.3)
        fig.tight_layout()
        fig.savefig(os.path.join(HERE, "results", f"pareto-{out_id}.png"))
        print("figure: results/pareto-%s.png" % out_id)
    except ImportError:
        pass


if __name__ == "__main__":
    main()
