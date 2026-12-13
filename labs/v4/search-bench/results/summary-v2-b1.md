# search-bench results — run `v2`

Generated 2026-12-13 by `09-stats.py` from Langfuse's ClickHouse tables. Answer model `claude-haiku-5-5`, judge `claude-sonnet-4-6`. Accuracy = mean `judge_correct` (0 / 0.5 / 1) over runs; cost = Langfuse-priced LLM tokens + search fees (02-models.py prices).

## Per arm

| Arm | Runs | Accuracy (95% CI) | Code match | p50 / p95 e2e | Cost / question | of which search | Cost / correct | Input tok / q | Searches / q | Runs with error |
|---|---|---|---|---|---|---|---|---|---|---|
| A1 exa-highlights | 720 | 0.978 (0.964–0.986) | 0.875 | 3.4 s / 5.4 s | $0.00777 | $0.00718 | $0.00795 | 3,882 | 1.02 | 0.000 |
| B1 brave-snippet | 720 | 0.948 (0.929–0.962) | 0.847 | 3.2 s / 7.0 s | $0.00600 | $0.00558 | $0.00633 | 2,063 | 1.12 | 0.000 |
| C1 claude-web | 720 | 0.973 (0.958–0.982) | 0.876 | 3.6 s / 5.7 s | $0.01203 | $0.01014 | $0.01236 | 15,669 | 1.01 | 0.000 |
| C2 claude-web-dynamic | 720 | 0.901 (0.877–0.920) | 0.804 | 4.9 s / 9.1 s | $0.01571 | $0.01279 | $0.01744 | 25,234 | 1.28 | 0.340 |

## Accuracy by bucket

| Arm | F | K | M | R | S |
|---|---|---|---|---|---|
| A1 | 0.93 | 1.00 | 0.98 | 1.00 | 0.98 |
| B1 | 0.93 | 0.97 | 1.00 | 1.00 | 0.94 |
| C1 | 0.90 | 1.00 | 0.95 | 0.98 | 0.98 |
| C2 | 0.88 | 0.95 | 0.95 | 0.95 | 0.89 |

## Latency breakdown (mean per question)

| Arm | e2e | LLM turns | client-side search (B2: incl. fetch) | LLM turns / q | fetch failures |
|---|---|---|---|---|---|
| A1 | 3.68 s | 2.44 s | 1.18 s | 2.01 | 0.000 |
| B1 | 3.64 s | 2.54 s | 1.05 s | 2.10 | 0.000 |
| C1 | 3.83 s | 3.77 s | 0.00 s | 1.00 | 0.000 |
| C2 | 7.09 s | 7.04 s | 0.00 s | 1.00 | 0.000 |

## Evidence quality

| Arm | citation_valid | grounded |
|---|---|---|
| A1 | 0.454 (n=716) | 0.947 (n=719) |
| B1 | 0.487 (n=715) | 0.914 (n=720) |
| C1 | 0.430 (n=681) | 0.575 (n=717) |
| C2 | 0.435 (n=640) | 0.386 (n=720) |

## Paired tests and verdict

Test arm `B1` against each baseline; per-question pairs (questions present in both arms); majority rule `mean`.

| Baseline | Accuracy Δ (majority) | McNemar p | Score Δ (mean judge) | Wilcoxon p | e2e Δ (median of per-q diff) | Wilcoxon p | Cost/q Δ | Wilcoxon p | Cost/correct ratio (95% CI) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| C1 claude-web | -0.036 (4 vs 17 discordant) | 0.0072 | -0.025 | 0.00874 | -0.38 s | 2.94e-14 | -0.00638 $ | 1.55e-58 | 0.51 (0.49–0.54) | trade-off: better on latency, cost (p < 0.05) |

## One line

- `B1` (brave-snippet) vs `C1` (claude-web): **trade-off: better on latency, cost (p < 0.05)**.
