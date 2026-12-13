# search-bench results — run `bench`

Generated 2026-12-13 by `09-stats.py` from Langfuse's ClickHouse tables. Answer model `claude-haiku-4-5`, judge `claude-sonnet-4-6`. Accuracy = mean `judge_correct` (0 / 0.5 / 1) over runs; cost = Langfuse-priced LLM tokens + search fees (02-models.py prices).

## Per arm

| Arm | Runs | Accuracy (95% CI) | Code match | p50 / p95 e2e | Cost / question | of which search | Cost / correct | Input tok / q | Searches / q | Runs with error |
|---|---|---|---|---|---|---|---|---|---|---|
| A0 closed-book | 180 | 0.397 (0.329–0.470) | 0.389 | 1.1 s / 2.2 s | $0.00050 | $0.00000 | $0.00126 | 71 | 0.00 | 0.000 |
| A1 exa-highlights | 180 | 0.981 (0.948–0.993) | 0.967 | 3.3 s / 6.3 s | $0.01521 | $0.00918 | $0.01551 | 4,870 | 1.31 | 0.000 |
| A2 exa-text | 180 | 0.972 (0.937–0.988) | 0.972 | 3.9 s / 6.7 s | $0.02122 | $0.00906 | $0.02183 | 10,911 | 1.29 | 0.000 |
| C1 claude-web | 180 | 0.953 (0.911–0.975) | 0.956 | 3.2 s / 4.9 s | $0.02661 | $0.01161 | $0.02793 | 13,891 | 1.16 | 0.000 |

## Accuracy by bucket

| Arm | F | K | M | R |
|---|---|---|---|---|
| A0 | 0.51 | 0.52 | 0.56 | 0.00 |
| A1 | 1.00 | 0.98 | 0.94 | 1.00 |
| A2 | 0.91 | 1.00 | 0.98 | 1.00 |
| C1 | 0.91 | 0.99 | 0.91 | 1.00 |

## Latency breakdown (mean per question)

| Arm | e2e | LLM turns | client-side search (B2: incl. fetch) | LLM turns / q | fetch failures |
|---|---|---|---|---|---|
| A0 | 1.27 s | 1.22 s | 0.00 s | 1.00 | 0.000 |
| A1 | 3.82 s | 2.95 s | 0.84 s | 2.11 | 0.000 |
| A2 | 4.11 s | 3.27 s | 0.79 s | 2.09 | 0.000 |
| C1 | 3.36 s | 3.31 s | 0.00 s | 1.00 | 0.000 |

## Evidence quality

| Arm | citation_valid | grounded |
|---|---|---|
| A0 | — | — |
| A1 | 0.734 (n=179) | 0.917 (n=180) |
| A2 | 0.770 (n=180) | 0.867 (n=180) |
| C1 | 0.728 (n=136) | 0.906 (n=180) |

## Paired tests and verdict

Exa arm `A1` against each baseline; per-question pairs (questions present in both arms).

| Baseline | Accuracy Δ (majority) | McNemar p | e2e Δ (median of per-q diff) | Wilcoxon p | Cost/q Δ | Wilcoxon p | Cost/correct ratio (95% CI) | Verdict |
|---|---|---|---|---|---|---|---|---|
| C1 claude-web | +0.033 (3 vs 1 discordant) | 0.625 | +0.26 s | 0.0208 | -0.01140 $ | 4.9e-11 | 0.56 (0.50–0.62) | trade-off: better on cost (p < 0.05) |
| A0 closed-book | +0.583 (35 vs 0 discordant) | 5.82e-11 | +2.23 s | 1.63e-11 | +0.01150 $ | 1.63e-11 | 12.34 (8.48–16.75) | trade-off: better on accuracy (p < 0.05) |

## One line

- `A1` (exa-highlights) vs `C1` (claude-web): **trade-off: better on cost (p < 0.05)**.
- `A1` (exa-highlights) vs `A0` (closed-book): **trade-off: better on accuracy (p < 0.05)**.
