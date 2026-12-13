# search-bench results — run `v2`

Subset: buckets S; excluded questions none.

Generated 2026-12-13 by `09-stats.py` from Langfuse's ClickHouse tables. Answer model `claude-haiku-5-5`, judge `claude-sonnet-4-6`. Accuracy = mean `judge_correct` (0 / 0.5 / 1) over runs; cost = Langfuse-priced LLM tokens + search fees (02-models.py prices).

## Per arm

| Arm | Runs | Accuracy (95% CI) | Code match | p50 / p95 e2e | Cost / question | of which search | Cost / correct | Input tok / q | Searches / q | Runs with error |
|---|---|---|---|---|---|---|---|---|---|---|
| A1 exa-highlights | 600 | 0.978 (0.962–0.987) | 0.853 | 3.5 s / 5.4 s | $0.00768 | $0.00709 | $0.00785 | 3,792 | 1.01 | 0.000 |
| B1 brave-snippet | 600 | 0.943 (0.921–0.958) | 0.818 | 3.1 s / 7.0 s | $0.00603 | $0.00561 | $0.00640 | 2,083 | 1.12 | 0.000 |
| C1 claude-web | 600 | 0.976 (0.960–0.985) | 0.860 | 3.6 s / 5.7 s | $0.01204 | $0.01018 | $0.01234 | 15,330 | 1.02 | 0.000 |
| C2 claude-web-dynamic | 600 | 0.894 (0.867–0.916) | 0.773 | 4.8 s / 8.9 s | $0.01571 | $0.01283 | $0.01757 | 24,799 | 1.28 | 0.337 |

## Accuracy by bucket

| Arm | S |
|---|---|
| A1 | 0.98 |
| B1 | 0.94 |
| C1 | 0.98 |
| C2 | 0.89 |

## Latency breakdown (mean per question)

| Arm | e2e | LLM turns | client-side search (B2: incl. fetch) | LLM turns / q | fetch failures |
|---|---|---|---|---|---|
| A1 | 3.68 s | 2.42 s | 1.20 s | 2.00 | 0.000 |
| B1 | 3.65 s | 2.55 s | 1.04 s | 2.11 | 0.000 |
| C1 | 3.85 s | 3.79 s | 0.00 s | 1.00 | 0.000 |
| C2 | 6.66 s | 6.61 s | 0.00 s | 1.00 | 0.000 |

## Evidence quality

| Arm | citation_valid | grounded |
|---|---|---|
| A1 | 0.409 (n=596) | 0.945 (n=599) |
| B1 | 0.436 (n=595) | 0.912 (n=600) |
| C1 | 0.391 (n=582) | 0.570 (n=597) |
| C2 | 0.384 (n=538) | 0.392 (n=600) |

## Paired tests and verdict

Test arm `A1` against each baseline; per-question pairs (questions present in both arms); majority rule `mean`.

| Baseline | Accuracy Δ (majority) | McNemar p | Score Δ (mean judge) | Wilcoxon p | e2e Δ (median of per-q diff) | Wilcoxon p | Cost/q Δ | Wilcoxon p | Cost/correct ratio (95% CI) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| B1 brave-snippet | +0.047 (17 vs 3 discordant) | 0.00258 | +0.035 | 0.00226 | +0.24 s | 1.92e-06 | +0.00214 $ | 7.26e-28 | 1.23 (1.16–1.29) | trade-off: better on accuracy (p < 0.05) |
| C1 claude-web | +0.000 (4 vs 4 discordant) | 1 | +0.002 | 0.717 | -0.20 s | 1.97e-06 | -0.00424 $ | 3.69e-47 | 0.64 (0.62–0.65) | trade-off: better on latency, cost (p < 0.05) |
| C2 claude-web-dynamic | +0.140 (46 vs 4 discordant) | 4.46e-10 | +0.083 | 4.45e-09 | -1.41 s | 1.31e-46 | -0.00573 $ | 9.56e-49 | 0.45 (0.43–0.47) | better on all three |

## One line

- `A1` (exa-highlights) vs `B1` (brave-snippet): **trade-off: better on accuracy (p < 0.05)**.
- `A1` (exa-highlights) vs `C1` (claude-web): **trade-off: better on latency, cost (p < 0.05)**.
- `A1` (exa-highlights) vs `C2` (claude-web-dynamic): **better on all three**.
