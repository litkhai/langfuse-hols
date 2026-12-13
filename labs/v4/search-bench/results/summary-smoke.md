# search-bench results — run `smoke`

Generated 2026-12-13 by `09-stats.py` from Langfuse's ClickHouse tables. Answer model `claude-haiku-4-5`, judge `claude-sonnet-4-6`. Accuracy = mean `judge_correct` (0 / 0.5 / 1) over runs; cost = Langfuse-priced LLM tokens + search fees (02-models.py prices).

## Per arm

| Arm | Runs | Accuracy (95% CI) | Code match | p50 / p95 e2e | Cost / question | of which search | Cost / correct | Input tok / q | Searches / q | Runs with error |
|---|---|---|---|---|---|---|---|---|---|---|
| A0 closed-book | 4 | 0.750 (0.301–0.954) | 0.750 | 1.4 s / 2.0 s | $0.00050 | $0.00000 | $0.00066 | 69 | 0.00 | 0.000 |
| C1 claude-web | 4 | 1.000 (0.510–1.000) | 1.000 | 3.8 s / 4.1 s | $0.02763 | $0.01250 | $0.02763 | 13,980 | 1.25 | 0.000 |

## Accuracy by bucket

| Arm | F | K | M | R |
|---|---|---|---|---|
| A0 | 1.00 | 1.00 | 1.00 | 0.00 |
| C1 | 1.00 | 1.00 | 1.00 | 1.00 |

## Latency breakdown (mean per question)

| Arm | e2e | LLM turns | client-side search (B2: incl. fetch) | LLM turns / q | fetch failures |
|---|---|---|---|---|---|
| A0 | 1.55 s | 1.27 s | 0.00 s | 1.00 | 0.000 |
| C1 | 3.69 s | 3.41 s | 0.00 s | 1.00 | 0.000 |

## Evidence quality

| Arm | citation_valid | grounded |
|---|---|---|
| A0 | — | — |
| C1 | 0.333 (n=3) | 1.000 (n=4) |

## Paired tests and verdict

Exa arm `C1` against each baseline; per-question pairs (questions present in both arms).

| Baseline | Accuracy Δ (majority) | McNemar p | e2e Δ (median of per-q diff) | Wilcoxon p | Cost/q Δ | Wilcoxon p | Cost/correct ratio (95% CI) | Verdict |
|---|---|---|---|---|---|---|---|---|
| A0 closed-book | +0.250 (1 vs 0 discordant) | 1 | +2.13 s | 0.125 | +0.02462 $ | 0.125 | 41.71 (10.34–76.94) | trade-off: better on none (p < 0.05) |

## One line

- `C1` (claude-web) vs `A0` (closed-book): **trade-off: better on none (p < 0.05)**.
