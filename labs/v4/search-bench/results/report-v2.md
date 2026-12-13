# search-bench — detailed breakdown, run `v2`

Generated 2026-12-13 by `11-report.py` from Langfuse 4.56.0 (events_only) ClickHouse tables and the run log. Agent model `claude-haiku-5-5`; 2880 traces; arms A1, B1, C1, C2. Accuracy = mean judge_correct (claude-sonnet-4-6 judge) over all traces of the arm; cost = Langfuse total_cost (LLM generations + search-fee generations), USD per question.

## 1. Per arm

| Arm | Engine | n | Accuracy | 95% CI | Cost/q mean | median | p90 | Cost/correct | Searches/q | LLM turns/q | In tok/q | Out tok/q |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A1 | exa-highlights | 720 | 0.978 | 0.964–0.986 | $0.00777 | $0.00753 | $0.00785 | $0.00795 | 1.02 | 2.01 | 3,882 | 412 |
| B1 | brave-snippet | 720 | 0.948 | 0.929–0.962 | $0.00600 | $0.00535 | $0.00656 | $0.00633 | 1.12 | 2.10 | 2,063 | 420 |
| C1 | claude-web | 720 | 0.973 | 0.958–0.982 | $0.01203 | $0.01180 | $0.01255 | $0.01236 | 1.01 | 1.00 | 15,669 | 642 |
| C2 | claude-web-dynamic | 720 | 0.901 | 0.877–0.920 | $0.01571 | $0.01303 | $0.02355 | $0.01744 | 1.28 | 1.00 | 25,234 | 791 |

## 2. Where the cost goes

Token parts are tokens × the claude-haiku-5-5 list price ($0.10 / $0.50 per million, the price in Langfuse's built-in model definition); output includes thinking tokens. Their sum can differ from Langfuse's LLM cost by rounding and cache pricing.

| Arm | Input tokens $/q | Output tokens $/q | Search fees $/q | Total $/q | Search share |
|---|---:|---:|---:|---:|---:|
| A1 | $0.00039 | $0.00021 | $0.00718 | $0.00777 | 92% |
| B1 | $0.00021 | $0.00021 | $0.00558 | $0.00600 | 93% |
| C1 | $0.00157 | $0.00032 | $0.01014 | $0.01203 | 84% |
| C2 | $0.00252 | $0.00040 | $0.01279 | $0.01571 | 81% |

## 3. Latency

For C1 and C2 the search runs inside the LLM call, so its time sits in LLM time and the search span only records it.

| Arm | e2e p50 s | p90 s | p99 s | LLM time p50 s | Search time p50 s | Search share of e2e |
|---|---:|---:|---:|---:|---:|---:|
| A1 | 3.44 | 4.69 | 8.29 | 2.25 | 1.10 | 32% |
| B1 | 3.17 | 5.22 | 9.35 | 2.16 | 0.94 | 29% |
| C1 | 3.60 | 5.05 | 7.60 | 3.54 | 0.00 | 0% |
| C2 | 4.88 | 7.85 | 98.13 | 4.83 | 0.00 | 0% |

## 4. By bucket

R recent events, K keyword-hard, M multi-hop, F factual (v1's 60 questions); S = SimpleQA sample (300).

| Bucket | n q | A1 acc | B1 acc | C1 acc | C2 acc | A1 $/q | B1 $/q | C1 $/q | C2 $/q |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| R | 15 | 1.000 | 1.000 | 0.983 | 0.950 | $0.00761 | $0.00569 | $0.01223 | $0.01809 |
| K | 15 | 1.000 | 0.967 | 1.000 | 0.950 | $0.00802 | $0.00548 | $0.01174 | $0.01438 |
| M | 15 | 0.983 | 1.000 | 0.950 | 0.950 | $0.00980 | $0.00692 | $0.01380 | $0.01454 |
| F | 15 | 0.933 | 0.933 | 0.900 | 0.883 | $0.00747 | $0.00535 | $0.01009 | $0.01588 |
| S | 300 | 0.978 | 0.943 | 0.976 | 0.894 | $0.00768 | $0.00603 | $0.01204 | $0.01571 |

## 5a. SimpleQA topic

| SimpleQA topic | n q | A1 | B1 | C1 | C2 |
|---|---:|---:|---:|---:|---:|
| Art | 33 | 0.962 | 0.924 | 0.932 | 0.818 |
| Geography | 29 | 0.991 | 0.966 | 0.991 | 0.871 |
| History | 12 | 0.958 | 0.875 | 0.979 | 0.792 |
| Music | 30 | 1.000 | 0.933 | 0.983 | 0.958 |
| Other | 40 | 0.981 | 0.963 | 0.975 | 0.838 |
| Politics | 40 | 0.981 | 0.994 | 0.994 | 0.963 |
| Science and technology | 58 | 0.974 | 0.953 | 0.974 | 0.944 |
| Sports | 25 | 0.990 | 0.900 | 0.980 | 0.890 |
| TV shows | 23 | 0.935 | 0.935 | 0.989 | 0.848 |
| Video games | 10 | 1.000 | 0.825 | 0.950 | 0.925 |

## 5b. SimpleQA answer type

| SimpleQA answer type | n q | A1 | B1 | C1 | C2 |
|---|---:|---:|---:|---:|---:|
| Date | 103 | 0.983 | 0.971 | 0.983 | 0.917 |
| Number | 40 | 0.981 | 0.863 | 0.981 | 0.881 |
| Other | 59 | 0.979 | 0.924 | 0.953 | 0.847 |
| Person | 67 | 0.963 | 0.944 | 0.981 | 0.899 |
| Place | 31 | 0.984 | 0.984 | 0.976 | 0.911 |

## 6. Repeatability (rep 1 vs rep 2)

| Arm | Questions | Same verdict in both reps | Right in one rep only |
|---|---:|---:|---:|
| A1 | 360 | 96.9% | 11 |
| B1 | 360 | 96.4% | 13 |
| C1 | 360 | 94.4% | 20 |
| C2 | 360 | 82.8% | 62 |

## 7. Where the arms disagree (question-level, mean judge > 0.5)

All arms right: 286 questions; all arms wrong: 3.

| Arm | Only arm right | Only arm wrong |
|---|---:|---:|
| A1 | 2 | 3 |
| B1 | 0 | 13 |
| C1 | 1 | 3 |
| C2 | 1 | 44 |

## 8a. C1 server-tool behaviour

| Measure | Value |
|---|---:|
| Searches called directly by the model | 730 |
| Searches called from code execution (dynamic filtering) | 0 |
| Traces with at least one code-execution search | 0 / 720 (0%) |
| Code-execution runs (all traces) | 0 |
| Tool errors | none |

## 8b. C2 server-tool behaviour

| Measure | Value |
|---|---:|
| Searches called directly by the model | 959 |
| Searches called from code execution (dynamic filtering) | 331 |
| Traces with at least one code-execution search | 184 / 720 (26%) |
| Code-execution runs (all traces) | 462 |
| Tool errors | search: invalid_tool_input × 360, search: max_uses_exceeded × 9 |

| Subset | n | Accuracy | Cost/q | In tok/q | e2e p50 s |
|---|---:|---:|---:|---:|---:|
| with code-execution search | 184 | 0.924 | $0.02081 | 24,291 | 7.08 |
| direct searches only | 536 | 0.893 | $0.01396 | 25,558 | 4.50 |

## 9. Tool errors (run log)

| Arm | Traces with a tool error | Errors |
|---|---:|---:|
| A1 | 0 | none |
| B1 | 0 | none |
| C1 | 0 | none |
| C2 | 245 | search: invalid_tool_input × 360, search: max_uses_exceeded × 9 |

## 10. Benchmark-leak check

Blocked domains: huggingface.co, kaggle.com, openaipublic.blob.core.windows.net. Evidence pattern: `benchmarks\.wiki|simple[-_ ]?qa|simple-evals|openaipublic`.

| Arm | Sources on a blocked domain | Evidence naming the benchmark |
|---|---:|---:|
| A1 | 0 | 3 |
| B1 | 0 | 0 |
| C1 | 0 | 0 |
| C2 | 0 | 0 |

## 11. Grading cost (kept apart from the arms)

| Generation | Calls | USD |
|---|---:|---:|
| grounded-llm | 2327 | $2.4391 |
| judge_correct-llm | 2879 | $2.6333 |


Arms total: $29.88 over 2880 traces.


![Cost per question by part](report-v2-cost.png)

![Latency per question](report-v2-latency.png)

![Accuracy by bucket](report-v2-buckets.png)
