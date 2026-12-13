# search-bench results — run `v2`

Subset: buckets R,K,M,F; excluded questions none.

Generated 2026-12-13 by `09-stats.py` from Langfuse's ClickHouse tables. Answer model `claude-haiku-5-5`, judge `claude-sonnet-4-6`. Accuracy = mean `judge_correct` (0 / 0.5 / 1) over runs; cost = Langfuse-priced LLM tokens + search fees (02-models.py prices).

## Per arm

| Arm | Runs | Accuracy (95% CI) | Code match | p50 / p95 e2e | Cost / question | of which search | Cost / correct | Input tok / q | Searches / q | Runs with error |
|---|---|---|---|---|---|---|---|---|---|---|
| A1 exa-highlights | 120 | 0.979 (0.935–0.994) | 0.983 | 3.4 s / 5.7 s | $0.00823 | $0.00758 | $0.00840 | 4,333 | 1.08 | 0.000 |
| B1 brave-snippet | 120 | 0.975 (0.929–0.991) | 0.992 | 3.3 s / 5.4 s | $0.00586 | $0.00546 | $0.00601 | 1,964 | 1.09 | 0.000 |
| C1 claude-web | 120 | 0.958 (0.906–0.982) | 0.958 | 3.6 s / 6.0 s | $0.01197 | $0.00992 | $0.01249 | 17,362 | 0.99 | 0.000 |
| C2 claude-web-dynamic | 120 | 0.933 (0.874–0.966) | 0.958 | 5.1 s / 10.0 s | $0.01572 | $0.01258 | $0.01685 | 27,412 | 1.26 | 0.358 |

## Accuracy by bucket

| Arm | F | K | M | R |
|---|---|---|---|---|
| A1 | 0.93 | 1.00 | 0.98 | 1.00 |
| B1 | 0.93 | 0.97 | 1.00 | 1.00 |
| C1 | 0.90 | 1.00 | 0.95 | 0.98 |
| C2 | 0.88 | 0.95 | 0.95 | 0.95 |

## Latency breakdown (mean per question)

| Arm | e2e | LLM turns | client-side search (B2: incl. fetch) | LLM turns / q | fetch failures |
|---|---|---|---|---|---|
| A1 | 3.69 s | 2.54 s | 1.11 s | 2.02 | 0.000 |
| B1 | 3.61 s | 2.50 s | 1.06 s | 2.03 | 0.000 |
| C1 | 3.73 s | 3.68 s | 0.00 s | 1.00 | 0.000 |
| C2 | 9.24 s | 9.19 s | 0.00 s | 1.00 | 0.000 |

## Evidence quality

| Arm | citation_valid | grounded |
|---|---|---|
| A1 | 0.678 (n=120) | 0.958 (n=120) |
| B1 | 0.742 (n=120) | 0.925 (n=120) |
| C1 | 0.665 (n=99) | 0.600 (n=120) |
| C2 | 0.704 (n=102) | 0.358 (n=120) |

## Paired tests and verdict

Test arm `A1` against each baseline; per-question pairs (questions present in both arms); majority rule `mean`.

| Baseline | Accuracy Δ (majority) | McNemar p | Score Δ (mean judge) | Wilcoxon p | e2e Δ (median of per-q diff) | Wilcoxon p | Cost/q Δ | Wilcoxon p | Cost/correct ratio (95% CI) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| B1 brave-snippet | +0.017 (1 vs 0 discordant) | 1 | +0.004 | 0.705 | +0.11 s | 0.16 | +0.00219 $ | 2.7e-11 | 1.40 (1.34–1.46) | trade-off: better on none (p < 0.05) |
| C1 claude-web | +0.033 (2 vs 0 discordant) | 0.5 | +0.021 | 0.197 | -0.02 s | 0.713 | -0.00446 $ | 5.77e-06 | 0.67 (0.61–0.75) | trade-off: better on cost (p < 0.05) |
| C2 claude-web-dynamic | +0.067 (4 vs 0 discordant) | 0.125 | +0.046 | 0.0176 | -1.53 s | 5.68e-11 | -0.00580 $ | 9.95e-10 | 0.50 (0.45–0.56) | trade-off: better on latency, cost (p < 0.05) |

## One line

- `A1` (exa-highlights) vs `B1` (brave-snippet): **trade-off: better on none (p < 0.05)**.
- `A1` (exa-highlights) vs `C1` (claude-web): **trade-off: better on cost (p < 0.05)**.
- `A1` (exa-highlights) vs `C2` (claude-web-dynamic): **trade-off: better on latency, cost (p < 0.05)**.
