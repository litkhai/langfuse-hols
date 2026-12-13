# search-bench v2 — the full report

[English](#english) | [한국어](#한국어)

## English

> Run `v2`, 2026-12-13, issue [#140](https://github.com/litkhai/langfuse-hols/issues/140). Langfuse v4.56.0 (`events_only`, OSS) /
> Python SDK 4.17.0 / ClickHouse 26.8.22.13 / `anthropic` 1.12.1, local Docker Compose on a laptop in Seoul.
> Agent model `claude-haiku-5-5`, judge `claude-sonnet-4-6`. Every number below comes from Langfuse's ClickHouse tables
> or the run log, through [09-stats.py](09-stats.py) and [11-report.py](11-report.py); the raw tables are in
> [results/summary-v2.md](results/summary-v2.md) and [results/report-v2.md](results/report-v2.md).

### Contents

1. [Why a second run](#1-why-a-second-run) · 2. [What ran](#2-what-ran) · 3. [Answer in one table](#3-answer-in-one-table) ·
4. [Paired tests](#4-paired-tests) · 5. [Where the cost goes](#5-where-the-cost-goes) · 6. [Latency](#6-latency) ·
7. [Accuracy in detail](#7-accuracy-in-detail) · 8. [The dynamic-filtering tool (C2)](#8-the-dynamic-filtering-tool-c2) ·
9. [Checks on the numbers](#9-checks-on-the-numbers) · 10. [Vendor dashboards](#10-vendor-dashboards) ·
11. [Reading it in Langfuse](#11-reading-it-in-langfuse) · 12. [What to take from it](#12-what-to-take-from-it) ·
13. [What was not checked](#13-what-was-not-checked) · 14. [Reproduce](#14-reproduce) · 15. [Spend](#15-spend)

### 1. Why a second run

v1 ([#138](https://github.com/litkhai/langfuse-hols/issues/138), run `bench`) compared Exa with Claude's built-in web search
on 60 questions and found Exa cheaper per correct answer, slightly slower, and no accuracy difference it could detect.
Read again, that design had five weaknesses:

| v1 weakness | Why it matters | v2 change |
|---|---|---|
| The baseline changed two things at once: the engine (Exa vs Anthropic's index) and the integration (client tool vs server tool) | A cost or latency gap could come from either | **B1 Brave** uses the exact client loop of A1, so A1 vs B1 isolates the engine; two client-tool engines against C1 show what the integration changes (B1 vs C1 still differs in the engine too) |
| The 60 questions were written by Claude agents that used Claude's own web search | Selection bias toward what that search finds; accuracy near the ceiling (0.95–0.98) | **300 SimpleQA questions** from an external benchmark (OpenAI simple-evals, MIT) added to the 60 |
| 3 vs 1 discordant questions | "No significant difference" was read as "the same"; the test could not detect a difference that size | 360 questions × 2 repetitions; wording now "no difference detected" |
| C1 used `web_search_20250305` | The newer tool versions filter results with code before they enter the context | **C2** `web_search_20260318` (dynamic filtering) added |
| `claude-haiku-4-5` at $1 / $5 per million tokens | The cost verdict depends on the token price | `claude-haiku-5-5` at $0.10 / $0.50 for every arm (dynamic filtering needs a 4.6+ model) |

### 2. What ran

| Arm | Engine | Integration | What the model sees |
|---|---|---|---|
| **A1** exa-highlights | Exa `/search`, `type: auto`, 5 results, highlights | client tool `search(query)`, the agent loop calls the model again | highlights per result (median 4,423 characters per search) |
| **B1** brave-snippet | Brave Web Search API, 5 results (10 requested, blocked domains removed) | the same client tool and loop as A1 | title, URL, description and extra snippets (median 1,105 characters) |
| **C1** claude-web | Anthropic server tool `web_search_20250305` | server tool, one model call | result pages the API injects; the run log keeps only cited text (median 315 characters) |
| **C2** claude-web-dynamic | Anthropic server tool `web_search_20260318` | server tool with code execution that can filter results | the same, after optional filtering (median 117 characters cited) |

Common to all arms: `claude-haiku-5-5` (adaptive thinking on by default), `max_tokens` 4096, at most 3 searches, the
same system prompt (answer ends with `ANSWER:` and `SOURCES:` lines), 5 results per search, and the same blocked domains
(`huggingface.co`, `kaggle.com`, `openaipublic.blob.core.windows.net`) so no arm can read the benchmark's answer file.

**Workload.** Dataset `search-bench-v2` in Langfuse, 360 items: the 60 v1 questions (buckets F, M, R, K, 15 each) and a
seeded sample of 300 SimpleQA questions (bucket S, seed 140, row indices in [simpleqa-sample.json](simpleqa-sample.json);
the CSV is downloaded and checked by sha256 in [03b-dataset-v2.py](03b-dataset-v2.py), the questions are not committed).
SimpleQA topics in the sample: Science and technology 58, Politics 40, Other 40, Art 33, Music 30, Geography 29, Sports 25,
TV shows 23, History 12, Video games 10.

**Run.** 360 questions × 4 arms × 2 repetitions = **2,880 traces**, 2026-12-13 12:31:38–13:26:26 UTC, 4 in parallel,
arm order shuffled per question (seed 140). A 12-trace smoke run (`v2smoke`) ran first and is excluded. **0 runs failed**;
one C1 run (S-235, repetition 1) returned no text.

**Scoring** (13:26:35–13:46:40 UTC): `correct` (code: answer or alias, numbers within tolerance), `judge_correct`
(`claude-sonnet-4-6`, sees question, reference and answer, not the arm; 0 / 0.5 / 1), `citation_valid` (cited URLs load
and contain the answer), `grounded` (`claude-haiku-4-5`: is the answer supported by what that run retrieved). Accuracy is
mean `judge_correct`; a question counts as right when its mean over the two repetitions is above 0.5.

### 3. Answer in one table

| Arm | Accuracy (95% CI) | Cost / question | Cost / correct | p50 / p95 latency | Input tokens / q | Searches / q |
|---|---|---|---|---|---|---|
| **A1** Exa | **0.978** (0.964–0.986) | $0.00777 | $0.00795 | 3.4 s / 5.4 s | 3,882 | 1.02 |
| **B1** Brave | 0.948 (0.929–0.962) | **$0.00600** | **$0.00633** | **3.2 s** / 7.0 s | 2,063 | 1.12 |
| **C1** web search 20250305 | 0.973 (0.958–0.982) | $0.01203 | $0.01236 | 3.6 s / 5.7 s | 15,669 | 1.01 |
| **C2** web search 20260318 | 0.901 (0.877–0.920) | $0.01571 | $0.01744 | 4.9 s / 9.1 s | 25,234 | 1.28 |

![Cost per question against accuracy, four arms](results/pareto-v2.png)

In one line each:

- **Exa vs Brave, engine only:** Exa was more accurate (+0.042, p = 0.0015); Brave was cheaper (Exa costs 1.26× per
  correct answer) and 0.23 s faster.
- **Exa vs Claude web search 20250305:** no accuracy difference detected (6 vs 4 discordant, p = 0.75); Exa was
  0.16 s faster and cost 36% less per correct answer.
- **Brave vs Claude web search 20250305 (integration and engine):** Brave was 0.38 s faster and cost half per correct answer,
  but less accurate (−0.036, p = 0.007).
- **Web search 20260318 vs 20250305:** the newer tool was worse on all three on this workload: −0.122 accuracy,
  +1.16 s, 1.41× cost per correct answer.

### 4. Paired tests

Per question (pairs present in both arms), accuracy by McNemar on the question-level majority and by Wilcoxon on the
mean judge score, latency and cost by Wilcoxon on per-question means, cost per correct answer by bootstrap.

| Test arm vs baseline | Accuracy Δ (discordant) | McNemar p | Latency Δ (median) | p | Cost / q Δ | p | Cost / correct ratio (95% CI) |
|---|---|---|---|---|---|---|---|
| A1 vs B1 | +0.042 (18 vs 3) | 0.0015 | +0.23 s | 7.3e-07 | +$0.00214 | 5.1e-37 | 1.26 (1.20–1.31) |
| A1 vs C1 | +0.006 (6 vs 4) | 0.75 | −0.16 s | 1.5e-05 | −$0.00426 | 5.9e-51 | 0.64 (0.63–0.66) |
| A1 vs C2 | +0.128 (50 vs 4) | 3.8e-11 | −1.44 s | 7.1e-56 | −$0.00575 | 7.5e-57 | 0.46 (0.44–0.48) |
| B1 vs C1 | −0.036 (4 vs 17) | 0.0072 | −0.38 s | 2.9e-14 | −$0.00638 | 1.6e-58 | 0.51 (0.49–0.54) |
| C2 vs C1 | −0.122 (4 vs 48) | 1.3e-10 | +1.16 s | 1.5e-55 | +$0.00135 | 7.0e-29 | 1.41 (1.35–1.47) |

Subsets ([results/summary-v2-*.md](results/)):

| Subset | A1 | B1 | C1 | C2 | A1 vs C1 accuracy |
|---|---|---|---|---|---|
| SimpleQA only (300 q) | 0.978 | 0.943 | 0.976 | 0.894 | 4 vs 4 discordant, p = 1 |
| v1 questions only (60 q) | 0.979 | 0.975 | 0.958 | 0.933 | 2 vs 0, p = 0.5 |
| Without the 2 leaked questions (358 q) | 0.978 | 0.948 | 0.973 | 0.902 | 6 vs 4, p = 0.75 |

On the v1 questions alone the accuracy differences between A1, B1 and C1 stay undetectable even with 120 runs per arm;
the SimpleQA sample is what separates Brave and C2 from the others.

### 5. Where the cost goes

| Arm | Input tokens / q | Output tokens / q | Search fees / q | Total / q | Search share |
|---|---|---|---|---|---|
| A1 | $0.00039 | $0.00021 | $0.00718 | $0.00777 | 92% |
| B1 | $0.00021 | $0.00021 | $0.00558 | $0.00600 | 93% |
| C1 | $0.00157 | $0.00032 | $0.01014 | $0.01203 | 84% |
| C2 | $0.00252 | $0.00040 | $0.01279 | $0.01571 | 81% |

Token parts = tokens × the `claude-haiku-5-5` list price in Langfuse's built-in model definition ($0.10 / $0.50 per
million); output includes thinking. Fees: Exa $7, Brave $5, Anthropic web search $10 per 1,000 searches.

![Cost per question by part](results/report-v2-cost.png)

**The model's price changes which cost matters.** The same comparison on `claude-haiku-4-5` (v1, $1 / $5) and
`claude-haiku-5-5` (v2, $0.10 / $0.50):

| | v1, haiku-4-5 | v2, haiku-5-5 |
|---|---|---|
| A1 cost / question | $0.01521 (search fee 60%) | $0.00777 (search fee 92%) |
| C1 cost / question | $0.02661 (search fee 44%) | $0.01203 (search fee 84%) |
| A1 / C1 cost per correct answer | 0.56 | 0.64 |

With a $1-per-million model the tokens a search pours into the context decide the bill, and a compact result format
(highlights, snippets) is the lever. With a $0.10-per-million model the per-search fee is most of the bill, so the
engine's price per 1,000 searches and the number of searches per question decide it. Brave's lower fee ($5 vs $7)
is why B1 is the cheapest arm even though it searched 10% more often than A1.

**Failed searches are not billed.** C2 issued 1,297 search calls in Langfuse; 371 came back as errors and the
`usage.server_tool_use.web_search_requests` the API billed was 926 (the search-fee generations price exactly that).

### 6. Latency

| Arm | p50 | p90 | p99 | max | LLM time p50 | client search p50 | LLM turns / q |
|---|---|---|---|---|---|---|---|
| A1 | 3.44 s | 4.69 s | 8.29 s | 17.8 s | 2.25 s | 1.10 s | 2.01 |
| B1 | 3.17 s | 5.22 s | 9.35 s | 16.7 s | 2.16 s | 0.94 s | 2.10 |
| C1 | 3.60 s | 5.05 s | 7.60 s | 19.8 s | 3.54 s | (inside the call) | 1.00 |
| C2 | 4.88 s | 7.85 s | 98.1 s | 102.3 s | 4.83 s | (inside the call) | 1.00 |

![Latency per question](results/report-v2-latency.png)

- The engines themselves, measured around the HTTP call from Seoul: Exa 1,150 ms average (p95 1,898 ms), Brave 935 ms
  (p95 1,129 ms). Brave's call is about 0.2 s faster, and that is the A1–B1 latency gap.
- A client tool costs a second model call (about 2 turns per question); a server tool does the search inside one call.
  With `claude-haiku-5-5` that second call is short enough that A1 and B1 still finished ahead of C1 at the median.
- C2 has a long tail: 14 of its 720 runs took more than 30 s (none in the other arms), the slowest 102 s.

### 7. Accuracy in detail

By bucket (F single-hop long-tail facts, K Korean, M two-hop, R 2026 facts, S SimpleQA):

| Arm | F | K | M | R | S |
|---|---|---|---|---|---|
| A1 | 0.93 | 1.00 | 0.98 | 1.00 | 0.98 |
| B1 | 0.93 | 0.97 | 1.00 | 1.00 | 0.94 |
| C1 | 0.90 | 1.00 | 0.95 | 0.98 | 0.98 |
| C2 | 0.88 | 0.95 | 0.95 | 0.95 | 0.89 |

![Accuracy by bucket](results/report-v2-buckets.png)

SimpleQA by answer type — Brave's weak spot is numbers:

| Answer type | n | A1 | B1 | C1 | C2 |
|---|---|---|---|---|---|
| Date | 103 | 0.983 | 0.971 | 0.983 | 0.917 |
| Person | 67 | 0.963 | 0.944 | 0.981 | 0.899 |
| Other | 59 | 0.979 | 0.924 | 0.953 | 0.847 |
| Number | 40 | 0.981 | **0.863** | 0.981 | 0.881 |
| Place | 31 | 0.984 | 0.984 | 0.976 | 0.911 |

SimpleQA by topic:

| Topic | n | A1 | B1 | C1 | C2 |
|---|---|---|---|---|---|
| Science and technology | 58 | 0.974 | 0.953 | 0.974 | 0.944 |
| Politics | 40 | 0.981 | 0.994 | 0.994 | 0.963 |
| Other | 40 | 0.981 | 0.963 | 0.975 | 0.838 |
| Art | 33 | 0.962 | 0.924 | 0.932 | 0.818 |
| Music | 30 | 1.000 | 0.933 | 0.983 | 0.958 |
| Geography | 29 | 0.991 | 0.966 | 0.991 | 0.871 |
| Sports | 25 | 0.990 | 0.900 | 0.980 | 0.890 |
| TV shows | 23 | 0.935 | 0.935 | 0.989 | 0.848 |
| History | 12 | 0.958 | 0.875 | 0.979 | 0.792 |
| Video games | 10 | 1.000 | 0.825 | 0.950 | 0.925 |

**Repeatability** (same verdict in both repetitions): A1 96.9%, B1 96.4%, C1 94.4%, C2 82.8% (62 of 360 questions flipped).

**Where the arms disagree** (question level): all four right on 286 questions, all four wrong on 3. Only one arm wrong:
A1 3, B1 13, C1 3, C2 44. Only one arm right: A1 2, B1 0, C1 1, C2 1.

**Why Brave misses more.** Brave returns a page description and a few extra snippets per result; a long-tail number or
date is often not in them. B1 searched again more often than A1 (72 vs 18 runs with more than one search) and still
missed 13 questions that every other arm answered.

**Evidence scores, with a caveat.** `grounded`: A1 0.947, B1 0.914, C1 0.575, C2 0.386. `citation_valid`: 0.43–0.49 for
all arms. For A1 and B1 the grounded judge sees everything the model saw; for C1 and C2 it sees only the text the API
returns as citations, because the server-side result pages are encrypted. The low C1/C2 grounded scores therefore say
"the cited snippets alone do not support the answer", not "the model made it up". `citation_valid` is a lower bound for
everyone (many cited pages state the answer in a different format from the reference).

### 8. The dynamic-filtering tool (C2)

`web_search_20260318` lets the model run code over results before they enter the context. On this workload with
`claude-haiku-5-5`:

| Measure | Value |
|---|---|
| Searches the model called directly | 959 |
| Searches called from code execution | 331 |
| Runs with at least one code-execution search | 184 of 720 (26%) |
| Code-execution runs | 462 |
| Runs with a failed search call | 245 (34%) |
| `invalid_tool_input` errors | 360 — a direct call with an empty query (`""`) |
| `max_uses_exceeded` errors | 9 |
| Input tokens per question | 25,234 (C1: 15,669) |

| C2 subset | Runs | Accuracy | Cost / q | Input tokens / q | p50 latency |
|---|---|---|---|---|---|
| with a code-execution search | 184 | 0.924 | $0.02081 | 24,291 | 7.08 s |
| direct searches only | 536 | 0.893 | $0.01396 | 25,558 | 4.50 s |

So dynamic filtering did not lower the input tokens here; each run searched more (1.28 vs 1.01), and the runs that did
filter took longer and cost more. A typical failed run: the model first calls the search directly with an empty query,
gets `invalid_tool_input` back (not billed), then searches again from code. The probe earlier in the day had already
shown the model calling the search directly, not from code, under the default `allowed_callers`. This is one model on one workload; the docs describe the tool as aimed at
larger result sets and research-style questions, which this benchmark does not have.

### 9. Checks on the numbers

- **Benchmark leak.** The answer file's domains were blocked for every arm, and no run cited them. A mirror was not
  blocked: in 2 SimpleQA questions (S-086, S-252, both repetitions) Exa returned a `benchmarks.wiki` page that lists
  SimpleQA tasks. No other arm's results contained such a page. Dropping the 2 questions changes no verdict
  (section 4, last subset row).
- **Cost against the vendors.** Exa reports its own cost in each response (`costDollars.total`, kept in the search
  tool's metadata): $5.166 for the 738 A1 searches = $5.166 priced by Langfuse. Brave's dashboard showed 808 requests
  and $4.04 for the month; Langfuse priced 807 Brave searches at $4.035 (the 808th was the key check before the run,
  not traced). Anthropic's fee is the API's `web_search_requests` × $0.01.
- **Judge vs code.** The code evaluator and the judge agree on most runs; code-match accuracy is A1 0.875, B1 0.847,
  C1 0.876, C2 0.804, lower than the judge because SimpleQA answers come in many formats (full dates, names with
  titles). The judge's verdict is the one used.
- **Missing scores.** One C1 run had no answer and got no judge call (2,879 judge calls); `grounded` ran where the run
  log had evidence (2,327 calls).

### 10. Vendor dashboards

Captured in the vendors' own consoles after the run (2026-12-13, about 14:00 UTC); account names hidden. All
screens and captions: [captures/v2/README.md](captures/v2/README.md#vendor-dashboards).

Exa Request History: every `/search` call with its cost ($0.0070, `auto`, 5 results) and duration.

![Exa request history](captures/v2/vendor/exa-3-request-history.png)

Exa Usage: 1,269 requests and $8.88 at capture time. Exa notes that usage "can take a few hours to show up", so the
monthly totals lagged the run; the per-request page and the per-response `costDollars` are the ones to reconcile against.

![Exa usage](captures/v2/vendor/exa-1-usage-volume.png)

Brave dashboard: 808 requests and $4.04 this month, out of the $5 monthly credit.

![Brave dashboard](captures/v2/vendor/brave-1-home.png)

### 11. Reading it in Langfuse

The 38 Langfuse screens are in [captures/v2/README.md](captures/v2/README.md). The ones that carry the argument:

The experiment comparison, A1 baseline against B1, C1 and C2, per question with score deltas:

![Experiment comparison](captures/v2/08-experiment-compare.png)

A1 (Exa): LLM turn, search tool, the `search-fee` generation that carries the $0.007, second LLM turn.

![A1 trace timeline](captures/v2/17-trace-A1-timeline.png)

C2: one LLM call holding two searches, both called from code execution (root metadata `search_callers`):

![C2 trace](captures/v2/27-trace-C2.png)

A C2 run where the first, direct search failed with `invalid_tool_input`:

![C2 trace with a failed search](captures/v2/32-trace-C2-error.png)

How the cost gets into Langfuse at all: a `tool` observation drops cost and usage (checked by
[04-probe.py](04-probe.py)), so each search also writes a small `search-fee` **generation** whose model is a custom
model definition priced per request ([02-models.py](02-models.py)). The Cost Dashboard and the Experiments view then
include search fees next to token cost without any extra query.

### 12. What to take from it

Measured on this workload only:

- **Choose the integration first, then the engine.** Client tools (A1, B1) cost one extra model call but let you pick
  a cheap engine and a compact result format; server tools save the call but put more tokens in the context and charge
  $10 per 1,000 searches.
- **On a cheap model, the per-search fee is the bill.** Compare price per 1,000 searches and searches per question;
  token-saving result formats matter less than they did at $1 per million.
- **Brave is the cheapest and fastest; Exa is the most accurate of the client-tool engines.** The gap is in long-tail
  numbers and dates.
- **Do not assume a newer tool version is better.** `web_search_20260318` with `claude-haiku-5-5` was worse than
  `web_search_20250305` on accuracy, latency and cost here, with a third of runs carrying a failed call.
- **Measure it in your own traces.** All of the above came from putting the search fee on a generation and running
  the arms as Langfuse experiments over one dataset; the same setup answers the question for another workload.

### 13. What was not checked

- **Other models.** Only `claude-haiku-5-5` (v2) and `claude-haiku-4-5` (v1); a larger model may use the tools, and
  dynamic filtering in particular, differently.
- **Other engines and modes.** No Google or Bing API, no Exa `deep` or `/answer`, no Brave summarizer or page fetch
  (B2), no `web_search_20260209`, no `response_inclusion` setting.
- **Human grading.** No human sample; the judge is one model.
- **One day, one place.** 2026-12-13 from Seoul; absolute latency depends on the distance to each API.
- **The bill.** Exa and Brave ran inside their free credits, so no invoice was compared; the checks are against the
  vendors' per-request costs and dashboards.
- **C1/C2 grounding.** Server-side result pages are not visible to the client, so their `grounded` scores use cited
  text only.

### 14. Reproduce

```bash
cd labs/v4/search-bench
set -a; . ./v2.env; set +a                     # model, dataset, max_tokens, blocked domains
python 02-models.py                            # fee model definitions (Exa, Brave, Anthropic)
python 03b-dataset-v2.py                       # search-bench-v2: v1's 60 + SimpleQA 300 (downloads the CSV)
python 05-run.py --run-id v2 --arms A1,B1,C1,C2 --reps 2 --concurrency 4 --seed 140   # 2,880 traces, ~55 min
python 06-evaluate.py --run-id v2 --concurrency 8                                      # ~20 min
python 09-stats.py --run-id v2 --exa A1 --baselines B1,C1,C2 --majority mean
python 09-stats.py --run-id v2 --exa C2 --baselines C1 --majority mean --tag=-c2
python 09-stats.py --run-id v2 --exa B1 --baselines C1 --majority mean --tag=-b1
python 11-report.py --run-id v2
PLAYWRIGHT=/path/to/playwright/index.mjs python 10-captures.py --run-id v2 --variant v2
```

`--tag` values that start with `-` need the `=` form.

### 15. Spend

Langfuse-priced, 2026-12-13: the four arms $29.88 (2,880 traces), grading $5.07 (`judge_correct` $2.63, `grounded`
$2.44), smoke run and probes about $0.2. Of the arms' total, search fees were Exa $5.17 (738 searches), Brave $4.02 (804) and
Anthropic web search $16.51 (1,651 billed). Project total on the Langfuse home screen at capture time: $35.12.

## 한국어

> 실행 `v2`, 2026-12-13, 이슈 [#140](https://github.com/litkhai/langfuse-hols/issues/140). Langfuse v4.56.0(`events_only`, OSS) /
> Python SDK 4.17.0 / ClickHouse 26.8.22.13 / `anthropic` 1.12.1, 서울의 노트북에서 로컬 Docker Compose로 돌렸습니다.
> 답하는 모델은 `claude-haiku-5-5`, 채점 모델은 `claude-sonnet-4-6`입니다. 아래 숫자는 모두 Langfuse의 ClickHouse 테이블이나
> 실행 로그에서 [09-stats.py](09-stats.py)와 [11-report.py](11-report.py)로 뽑았습니다. 원본 표는
> [results/summary-v2.md](results/summary-v2.md)와 [results/report-v2.md](results/report-v2.md)에 있습니다.

### 1. 왜 다시 돌렸나

v1([#138](https://github.com/litkhai/langfuse-hols/issues/138), 실행 `bench`)은 질문 60개로 Exa와 Claude 내장 웹 검색을 비교했고,
Exa가 정답당 비용이 낮고 조금 느리며 정확도 차이는 검출하지 못했다는 결과를 냈습니다. 다시 읽어 보니 설계에 약점이 다섯 있었습니다.

| v1의 약점 | 왜 문제인가 | v2에서 바꾼 것 |
|---|---|---|
| 기준선이 두 가지를 한꺼번에 바꿨습니다. 엔진(Exa 대 Anthropic 색인)과 통합 방식(클라이언트 도구 대 서버 도구) | 비용·지연 차이가 어느 쪽에서 왔는지 가를 수 없습니다 | **B1 Brave**를 A1과 똑같은 클라이언트 루프에 붙였습니다. A1 대 B1은 엔진만 다릅니다. 엔진이 다른 클라이언트 arm 두 개를 C1과 비교하면 통합 방식이 바꾸는 것을 가늠할 수 있습니다(B1 대 C1도 엔진은 다름) |
| 질문 60개를 Claude 웹 검색을 쓰는 Claude 에이전트가 만들었습니다 | 그 검색이 잘 찾는 질문으로 치우치고, 정확도가 천장(0.95–0.98)에 붙습니다 | 외부 벤치마크 **SimpleQA 300문항**(OpenAI simple-evals, MIT)을 60문항에 더했습니다 |
| 결과가 갈린 문항이 3 대 1뿐이었습니다 | "유의한 차이 없음"을 "같다"로 읽었지만, 그 크기의 차이는 애초에 검출할 수 없었습니다 | 360문항 × 2회. 표현도 "차이를 검출하지 못했다"로 고쳤습니다 |
| C1이 `web_search_20250305`였습니다 | 새 도구 버전은 결과가 컨텍스트에 들어가기 전에 코드로 거릅니다 | **C2** `web_search_20260318`(dynamic filtering)을 더했습니다 |
| 토큰 가격이 100만 개당 $1 / $5인 `claude-haiku-4-5` | 비용 결론이 토큰 가격에 따라 달라집니다 | 모든 arm을 $0.10 / $0.50인 `claude-haiku-5-5`로 돌렸습니다(dynamic filtering은 4.6 이상 모델이 필요합니다) |

### 2. 무엇을 돌렸나

| Arm | 엔진 | 통합 방식 | 모델이 보는 내용 |
|---|---|---|---|
| **A1** exa-highlights | Exa `/search`, `type: auto`, 결과 5건, highlights | 클라이언트 도구 `search(query)`. 검색 뒤 루프가 모델을 다시 부릅니다 | 결과별 highlights(검색 1회 중앙값 4,423자) |
| **B1** brave-snippet | Brave Web Search API, 결과 5건(10건을 받아 차단 도메인을 뺌) | A1과 같은 도구와 루프 | 제목, URL, 설명, 추가 스니펫(중앙값 1,105자) |
| **C1** claude-web | Anthropic 서버 도구 `web_search_20250305` | 서버 도구, 모델 호출 한 번 | API가 넣어 주는 결과 페이지. 실행 로그에는 인용된 텍스트만 남습니다(중앙값 315자) |
| **C2** claude-web-dynamic | Anthropic 서버 도구 `web_search_20260318` | 결과를 코드로 거를 수 있는 서버 도구 | C1과 같고, 필요하면 거른 뒤의 내용(인용 중앙값 117자) |

모든 arm에 같게 둔 것: `claude-haiku-5-5`(adaptive thinking 기본 켜짐), `max_tokens` 4096, 검색 최대 3회, 같은 시스템
프롬프트(답 끝에 `ANSWER:`와 `SOURCES:` 줄), 검색당 결과 5건, 같은 차단 도메인(`huggingface.co`, `kaggle.com`,
`openaipublic.blob.core.windows.net`). 차단 도메인은 어떤 arm도 벤치마크의 정답 파일을 읽지 못하게 하려고 넣었습니다.

**워크로드.** Langfuse 데이터셋 `search-bench-v2`, item 360개입니다. v1의 60문항(bucket F, M, R, K 각 15개)에 SimpleQA에서
시드로 뽑은 300문항(bucket S, 시드 140, 행 번호는 [simpleqa-sample.json](simpleqa-sample.json))을 더했습니다. CSV는
[03b-dataset-v2.py](03b-dataset-v2.py)가 내려받아 sha256으로 확인하고, 질문 자체는 커밋하지 않았습니다. 표본의 주제 분포는
과학·기술 58, 정치 40, 기타 40, 미술 33, 음악 30, 지리 29, 스포츠 25, TV 23, 역사 12, 비디오 게임 10입니다.

**실행.** 360문항 × arm 4개 × 2회 = **trace 2,880개**. 2026-12-13 12:31:38–13:26:26 UTC에 4개씩 병렬로 돌렸고, arm 순서는
문항마다 섞었습니다(시드 140). 먼저 돌린 12개짜리 스모크 실행(`v2smoke`)은 결과에서 뺐습니다. **실패한 실행은 0건**이고,
C1 한 건(S-235, 1회차)만 빈 답을 냈습니다.

**채점**(13:26:35–13:46:40 UTC): `correct`(코드로 정답·별칭 일치, 숫자는 허용 오차 안), `judge_correct`(`claude-sonnet-4-6`이
질문, 정답, 답을 보고 0 / 0.5 / 1로 채점, arm은 모름), `citation_valid`(인용 URL이 열리고 정답이 들어 있는가), `grounded`
(`claude-haiku-4-5`가 그 실행이 가져온 내용으로 답이 뒷받침되는지 판정). 정확도는 `judge_correct` 평균이고, 문항 단위로는
2회 평균이 0.5를 넘으면 맞은 것으로 셉니다.

### 3. 결과를 표 하나로

| Arm | 정확도(95% CI) | 문항당 비용 | 정답당 비용 | 지연 p50 / p95 | 문항당 입력 토큰 | 문항당 검색 |
|---|---|---|---|---|---|---|
| **A1** Exa | **0.978**(0.964–0.986) | $0.00777 | $0.00795 | 3.4 s / 5.4 s | 3,882 | 1.02 |
| **B1** Brave | 0.948(0.929–0.962) | **$0.00600** | **$0.00633** | **3.2 s** / 7.0 s | 2,063 | 1.12 |
| **C1** 웹 검색 20250305 | 0.973(0.958–0.982) | $0.01203 | $0.01236 | 3.6 s / 5.7 s | 15,669 | 1.01 |
| **C2** 웹 검색 20260318 | 0.901(0.877–0.920) | $0.01571 | $0.01744 | 4.9 s / 9.1 s | 25,234 | 1.28 |

![arm 4개의 문항당 비용과 정확도](results/pareto-v2.png)

비교마다 한 줄씩 정리하면 이렇습니다.

- **Exa 대 Brave(엔진만 다름):** 정확도는 Exa가 높았고(+0.042, p = 0.0015), 비용과 속도는 Brave가 앞섰습니다(Exa의 정답당 비용이
  1.26배, 지연은 0.23초 더 김).
- **Exa 대 웹 검색 20250305:** 정확도 차이는 검출하지 못했습니다(갈린 문항 6 대 4, p = 0.75). Exa가 0.16초 빨랐고 정답당 비용이
  36% 낮았습니다.
- **Brave 대 웹 검색 20250305(통합 방식과 엔진이 다름):** Brave가 0.38초 빠르고 정답당 비용이 절반이었지만, 정확도는 낮았습니다
  (−0.036, p = 0.007).
- **웹 검색 20260318 대 20250305:** 이 워크로드에서는 새 버전이 세 가지 모두 나빴습니다. 정확도 −0.122, 지연 +1.16초,
  정답당 비용 1.41배입니다.

### 4. 짝지은 검정

문항 단위로 짝을 지었습니다(두 arm 모두에 있는 문항). 정확도는 문항별 다수결에 McNemar 검정, 채점 점수 평균에 Wilcoxon 검정을
썼습니다. 지연과 비용은 문항별 평균에 Wilcoxon 검정, 정답당 비용 비율은 부트스트랩으로 구했습니다.

| 비교 | 정확도 Δ(갈린 문항) | McNemar p | 지연 Δ(중앙값) | p | 문항당 비용 Δ | p | 정답당 비용 비율(95% CI) |
|---|---|---|---|---|---|---|---|
| A1 대 B1 | +0.042(18 대 3) | 0.0015 | +0.23 s | 7.3e-07 | +$0.00214 | 5.1e-37 | 1.26(1.20–1.31) |
| A1 대 C1 | +0.006(6 대 4) | 0.75 | −0.16 s | 1.5e-05 | −$0.00426 | 5.9e-51 | 0.64(0.63–0.66) |
| A1 대 C2 | +0.128(50 대 4) | 3.8e-11 | −1.44 s | 7.1e-56 | −$0.00575 | 7.5e-57 | 0.46(0.44–0.48) |
| B1 대 C1 | −0.036(4 대 17) | 0.0072 | −0.38 s | 2.9e-14 | −$0.00638 | 1.6e-58 | 0.51(0.49–0.54) |
| C2 대 C1 | −0.122(4 대 48) | 1.3e-10 | +1.16 s | 1.5e-55 | +$0.00135 | 7.0e-29 | 1.41(1.35–1.47) |

부분 집합([results/summary-v2-*.md](results/)):

| 부분 집합 | A1 | B1 | C1 | C2 | A1 대 C1 정확도 |
|---|---|---|---|---|---|
| SimpleQA만(300문항) | 0.978 | 0.943 | 0.976 | 0.894 | 갈린 문항 4 대 4, p = 1 |
| v1 질문만(60문항) | 0.979 | 0.975 | 0.958 | 0.933 | 2 대 0, p = 0.5 |
| 유출된 2문항 제외(358문항) | 0.978 | 0.948 | 0.973 | 0.902 | 6 대 4, p = 0.75 |

v1 질문만 보면 arm당 120회를 돌려도 A1, B1, C1 사이의 정확도 차이는 여전히 검출되지 않습니다. Brave와 C2를 다른 arm과
갈라 놓은 것은 SimpleQA 표본이었습니다.

### 5. 비용은 어디서 나오나

| Arm | 입력 토큰 / 문항 | 출력 토큰 / 문항 | 검색 요금 / 문항 | 합계 / 문항 | 검색 요금 비중 |
|---|---|---|---|---|---|
| A1 | $0.00039 | $0.00021 | $0.00718 | $0.00777 | 92% |
| B1 | $0.00021 | $0.00021 | $0.00558 | $0.00600 | 93% |
| C1 | $0.00157 | $0.00032 | $0.01014 | $0.01203 | 84% |
| C2 | $0.00252 | $0.00040 | $0.01279 | $0.01571 | 81% |

토큰 비용은 토큰 수에 Langfuse 기본 모델 정의의 `claude-haiku-5-5` 가격(100만 개당 $0.10 / $0.50)을 곱했고, 출력에는 thinking이
들어 있습니다. 검색 요금은 1,000회당 Exa $7, Brave $5, Anthropic 웹 검색 $10입니다.

![문항당 비용 구성](results/report-v2-cost.png)

**모델 가격이 바뀌면 중요한 비용도 바뀝니다.** 같은 비교를 `claude-haiku-4-5`(v1, $1 / $5)와 `claude-haiku-5-5`(v2, $0.10 / $0.50)로
나란히 놓으면 이렇습니다.

| | v1, haiku-4-5 | v2, haiku-5-5 |
|---|---|---|
| A1 문항당 비용 | $0.01521(검색 요금 60%) | $0.00777(검색 요금 92%) |
| C1 문항당 비용 | $0.02661(검색 요금 44%) | $0.01203(검색 요금 84%) |
| A1 / C1 정답당 비용 | 0.56 | 0.64 |

토큰 가격이 100만 개당 $1인 모델에서는 검색이 컨텍스트에 쏟아 넣는 토큰이 비용을 정합니다. 그래서 highlights나 스니펫처럼
짧은 결과 형식이 비용을 줄이는 수단이 됩니다. $0.10짜리 모델에서는 검색 1회 요금이 비용의 대부분이어서, 1,000회당 요금과
문항당 검색 횟수가 비용을 정합니다. B1이 A1보다 검색을 10% 더 했는데도 가장 싼 arm인 이유가 Brave의 낮은 요금($5 대 $7)입니다.

**실패한 검색은 과금되지 않습니다.** Langfuse에 남은 C2의 검색 호출은 1,297번이고, 그중 371번이 오류였습니다. API가 과금한
`usage.server_tool_use.web_search_requests`는 926번이었고, search-fee generation도 정확히 그만큼만 가격을 매겼습니다.

### 6. 지연

| Arm | p50 | p90 | p99 | 최대 | LLM 시간 p50 | 클라이언트 검색 p50 | 문항당 LLM 턴 |
|---|---|---|---|---|---|---|---|
| A1 | 3.44 s | 4.69 s | 8.29 s | 17.8 s | 2.25 s | 1.10 s | 2.01 |
| B1 | 3.17 s | 5.22 s | 9.35 s | 16.7 s | 2.16 s | 0.94 s | 2.10 |
| C1 | 3.60 s | 5.05 s | 7.60 s | 19.8 s | 3.54 s | (호출 안에 포함) | 1.00 |
| C2 | 4.88 s | 7.85 s | 98.1 s | 102.3 s | 4.83 s | (호출 안에 포함) | 1.00 |

![문항당 지연](results/report-v2-latency.png)

- 서울에서 HTTP 호출 앞뒤로 잰 엔진 자체의 시간은 Exa 평균 1,150 ms(p95 1,898 ms), Brave 935 ms(p95 1,129 ms)였습니다.
  Brave 호출이 약 0.2초 빠르고, 이것이 A1과 B1의 지연 차이입니다.
- 클라이언트 도구는 모델을 한 번 더 불러야 합니다(문항당 약 2턴). 서버 도구는 호출 한 번 안에서 검색을 끝냅니다.
  `claude-haiku-5-5`에서는 두 번째 호출이 짧아서, 중앙값 기준으로 A1과 B1이 C1보다 먼저 끝났습니다.
- C2는 꼬리가 깁니다. 720번 중 14번이 30초를 넘겼고(다른 arm은 0번), 가장 느린 실행은 102초였습니다.

### 7. 정확도 자세히

bucket별(F 단일 홉 롱테일 사실, K 한국어, M 두 단계 추론, R 2026년 사실, S SimpleQA):

| Arm | F | K | M | R | S |
|---|---|---|---|---|---|
| A1 | 0.93 | 1.00 | 0.98 | 1.00 | 0.98 |
| B1 | 0.93 | 0.97 | 1.00 | 1.00 | 0.94 |
| C1 | 0.90 | 1.00 | 0.95 | 0.98 | 0.98 |
| C2 | 0.88 | 0.95 | 0.95 | 0.95 | 0.89 |

![bucket별 정확도](results/report-v2-buckets.png)

SimpleQA 답 유형별로 보면 Brave는 숫자에 약했습니다.

| 답 유형 | 문항 | A1 | B1 | C1 | C2 |
|---|---|---|---|---|---|
| 날짜 | 103 | 0.983 | 0.971 | 0.983 | 0.917 |
| 사람 | 67 | 0.963 | 0.944 | 0.981 | 0.899 |
| 기타 | 59 | 0.979 | 0.924 | 0.953 | 0.847 |
| 숫자 | 40 | 0.981 | **0.863** | 0.981 | 0.881 |
| 장소 | 31 | 0.984 | 0.984 | 0.976 | 0.911 |

SimpleQA 주제별:

| 주제 | 문항 | A1 | B1 | C1 | C2 |
|---|---|---|---|---|---|
| 과학·기술 | 58 | 0.974 | 0.953 | 0.974 | 0.944 |
| 정치 | 40 | 0.981 | 0.994 | 0.994 | 0.963 |
| 기타 | 40 | 0.981 | 0.963 | 0.975 | 0.838 |
| 미술 | 33 | 0.962 | 0.924 | 0.932 | 0.818 |
| 음악 | 30 | 1.000 | 0.933 | 0.983 | 0.958 |
| 지리 | 29 | 0.991 | 0.966 | 0.991 | 0.871 |
| 스포츠 | 25 | 0.990 | 0.900 | 0.980 | 0.890 |
| TV | 23 | 0.935 | 0.935 | 0.989 | 0.848 |
| 역사 | 12 | 0.958 | 0.875 | 0.979 | 0.792 |
| 비디오 게임 | 10 | 1.000 | 0.825 | 0.950 | 0.925 |

**반복 간 일관성**(두 회차의 판정이 같은 비율): A1 96.9%, B1 96.4%, C1 94.4%, C2 82.8%(360문항 중 62개가 회차마다 달랐음).

**arm끼리 갈린 곳**(문항 단위): 네 arm이 모두 맞힌 문항 286개, 모두 틀린 문항 3개. 혼자만 틀린 문항은 A1 3, B1 13, C1 3, C2 44개,
혼자만 맞힌 문항은 A1 2, B1 0, C1 1, C2 1개였습니다.

**Brave가 더 많이 틀린 이유.** Brave는 결과마다 페이지 설명과 짧은 스니펫 몇 개를 돌려줍니다. 롱테일 숫자나 날짜는 거기에
없는 경우가 많습니다. B1은 A1보다 다시 검색한 경우가 많았는데도(검색을 두 번 이상 한 실행 72 대 18) 다른 arm이 모두 맞힌
13문항을 놓쳤습니다.

**근거 점수와 주의할 점.** `grounded`는 A1 0.947, B1 0.914, C1 0.575, C2 0.386이고, `citation_valid`는 모든 arm이 0.43–0.49입니다.
A1과 B1의 grounded 채점은 모델이 본 내용을 모두 보고 판정합니다. C1과 C2는 서버 쪽 결과 페이지가 암호화되어 있어서, API가
인용으로 돌려준 텍스트만 보고 판정합니다. 그래서 C1·C2의 낮은 grounded 점수는 "모델이 지어냈다"가 아니라 "인용된 조각만으로는
답이 뒷받침되지 않는다"는 뜻입니다. `citation_valid`는 모든 arm에서 하한값입니다(인용 페이지가 정답을 다른 형식으로 쓰는 경우가 많음).

### 8. Dynamic filtering 도구(C2)

`web_search_20260318`은 결과가 컨텍스트에 들어가기 전에 모델이 코드로 거를 수 있게 합니다. 이 워크로드와 `claude-haiku-5-5`에서
본 결과입니다.

| 항목 | 값 |
|---|---|
| 모델이 직접 부른 검색 | 959 |
| 코드 실행에서 부른 검색 | 331 |
| 코드 실행 검색이 한 번 이상 있었던 실행 | 720 중 184(26%) |
| 코드 실행 횟수 | 462 |
| 실패한 검색 호출이 있었던 실행 | 245(34%) |
| `invalid_tool_input` 오류 | 360. 빈 질의(`""`)로 직접 부른 호출 |
| `max_uses_exceeded` 오류 | 9 |
| 문항당 입력 토큰 | 25,234(C1 15,669) |

| C2 부분 집합 | 실행 | 정확도 | 문항당 비용 | 문항당 입력 토큰 | 지연 p50 |
|---|---|---|---|---|---|
| 코드 실행 검색이 있었던 실행 | 184 | 0.924 | $0.02081 | 24,291 | 7.08 s |
| 직접 검색만 한 실행 | 536 | 0.893 | $0.01396 | 25,558 | 4.50 s |

정리하면 이 워크로드에서 dynamic filtering은 입력 토큰을 줄이지 못했습니다. 실행마다 검색을 더 했고(1.28 대 1.01), 실제로
거른 실행은 더 오래 걸리고 더 비쌌습니다. 실패한 실행은 대개 이런 순서였습니다. 모델이 먼저 빈 질의로 검색을 직접 부르고,
`invalid_tool_input`(과금 없음)을 받은 뒤 코드에서 다시 검색합니다. 그날 앞서 돌린 probe에서도 기본 `allowed_callers` 설정에서
모델이 코드가 아니라 직접 검색을 부르는 경우가 많았습니다. 모델 하나, 워크로드 하나의 결과입니다. 문서는 이 도구를 결과가 많은 리서치형 질문용으로 설명하는데,
이 벤치마크에는 그런 질문이 없습니다.

### 9. 숫자 점검

- **벤치마크 유출.** 정답 파일이 있는 도메인은 모든 arm에서 막았고, 그 도메인을 인용한 실행은 없었습니다. 다만 미러 사이트는
  막지 못했습니다. SimpleQA 2문항(S-086, S-252, 두 회차 모두)에서 Exa가 SimpleQA 문제를 옮겨 둔 `benchmarks.wiki` 페이지를
  돌려줬습니다. 다른 arm의 결과에는 그런 페이지가 없었습니다. 두 문항을 빼도 결론은 하나도 바뀌지 않습니다(4절 마지막 표 마지막 행).
- **업체 기록과 비용 대조.** Exa는 응답마다 자기 비용(`costDollars.total`)을 돌려주고, 이 값을 search tool 메타데이터에 남겼습니다.
  A1 검색 738번에 $5.166으로, Langfuse가 매긴 $5.166과 같습니다. Brave 대시보드는 이번 달 808건, $4.04를 보여 줬고, Langfuse는
  Brave 검색 807건에 $4.035를 매겼습니다(808번째는 실행 전에 키를 확인한 호출이라 trace가 없음). Anthropic 요금은 API의
  `web_search_requests` × $0.01입니다.
- **채점 모델과 코드 채점.** 코드 일치 정확도는 A1 0.875, B1 0.847, C1 0.876, C2 0.804로 채점 모델보다 낮습니다. SimpleQA 답은
  형식이 다양하기 때문입니다(전체 날짜, 직함이 붙은 이름 등). 결과에는 채점 모델의 판정을 썼습니다.
- **빠진 점수.** 답이 없던 C1 1건은 채점 모델을 부르지 않았습니다(채점 호출 2,879번). `grounded`는 실행 로그에 근거가 있는
  경우에만 돌렸습니다(2,327번).

### 10. 업체 대시보드

실행이 끝난 뒤 각 업체 콘솔에서 캡처했습니다(2026-12-13, 약 14:00 UTC). 계정 이름은 가렸습니다. 전체 화면과 설명은
[captures/v2/README.md](captures/v2/README.md#vendor-dashboards)에 있습니다.

Exa Request History: `/search` 호출마다 비용($0.0070, `auto`, 결과 5건)과 걸린 시간이 나옵니다.

![Exa request history](captures/v2/vendor/exa-3-request-history.png)

Exa Usage: 캡처 시점에 요청 1,269건, $8.88이었습니다. Exa는 사용량이 반영되는 데 몇 시간 걸릴 수 있다고 안내하고 있어서,
월 합계는 실행보다 늦게 따라왔습니다. 대조할 기준은 요청별 화면과 응답마다 오는 `costDollars`입니다.

![Exa usage](captures/v2/vendor/exa-1-usage-volume.png)

Brave 대시보드: 이번 달 808건, $4.04로 월 $5 크레딧 안에서 썼습니다.

![Brave dashboard](captures/v2/vendor/brave-1-home.png)

### 11. Langfuse에서 읽기

Langfuse 화면 38장은 [captures/v2/README.md](captures/v2/README.md)에 있습니다. 주장을 받치는 화면은 아래와 같습니다.

실험 비교: A1을 baseline으로 두고 B1, C1, C2를 문항별 점수 차이와 함께 봅니다.

![실험 비교](captures/v2/08-experiment-compare.png)

A1(Exa): LLM 턴, search tool, $0.007을 싣는 `search-fee` generation, 두 번째 LLM 턴.

![A1 trace timeline](captures/v2/17-trace-A1-timeline.png)

C2: LLM 호출 하나 안에 검색 두 번이 있고, 둘 다 코드 실행에서 불렀습니다(root 메타데이터 `search_callers`).

![C2 trace](captures/v2/27-trace-C2.png)

첫 번째 직접 검색이 `invalid_tool_input`으로 실패한 C2 실행:

![검색 하나가 실패한 C2 trace](captures/v2/32-trace-C2-error.png)

검색 비용을 Langfuse에 싣는 방법: `tool` observation은 비용과 usage를 버립니다([04-probe.py](04-probe.py)로 확인). 그래서
검색마다 작은 `search-fee` **generation**을 하나 더 쓰고, 그 모델을 요청당 가격을 매긴 사용자 모델 정의로 둡니다
([02-models.py](02-models.py)). 이렇게 하면 Cost Dashboard와 Experiments 화면이 별도 쿼리 없이 토큰 비용 옆에 검색 요금을
같이 보여 줍니다.

### 12. 무엇을 가져갈까

이 워크로드에서 잰 결과만 근거로 정리합니다.

- **통합 방식을 먼저 정하고, 엔진은 그다음에 고릅니다.** 클라이언트 도구(A1, B1)는 모델 호출이 한 번 늘지만, 싼 엔진과 짧은
  결과 형식을 고를 수 있습니다. 서버 도구는 호출을 아끼는 대신 컨텍스트에 토큰을 더 넣고, 1,000회당 $10을 받습니다.
- **싼 모델에서는 검색 1회 요금이 곧 비용입니다.** 1,000회당 요금과 문항당 검색 횟수를 비교하면 됩니다. 토큰을 아끼는 결과
  형식은 100만 개당 $1이던 때만큼 중요하지 않습니다.
- **Brave가 가장 싸고 빠르고, 클라이언트 도구 엔진 중에서는 Exa가 가장 정확했습니다.** 차이는 롱테일 숫자와 날짜에서 났습니다.
- **새 도구 버전이 더 낫다고 가정하지 않습니다.** 이번 측정에서 `claude-haiku-5-5`의 `web_search_20260318`은 정확도, 지연,
  비용 모두 `web_search_20250305`보다 나빴고, 실행 세 번 중 한 번꼴로 실패한 호출이 있었습니다.
- **자기 trace로 재 봅니다.** 위 결과는 모두 검색 요금을 generation에 싣고, 데이터셋 하나 위에서 arm을 Langfuse 실험으로
  돌려서 얻었습니다. 다른 워크로드도 같은 구성으로 답을 낼 수 있습니다.

### 13. 확인하지 않은 것

- **다른 모델.** `claude-haiku-5-5`(v2)와 `claude-haiku-4-5`(v1)만 썼습니다. 큰 모델은 도구를, 특히 dynamic filtering을 다르게
  쓸 수 있습니다.
- **다른 엔진과 모드.** Google·Bing API, Exa `deep`이나 `/answer`, Brave 요약이나 페이지 가져오기(B2), `web_search_20260209`,
  `response_inclusion` 설정은 돌리지 않았습니다.
- **사람 채점.** 사람이 채점한 표본은 없고, 채점 모델은 하나입니다.
- **하루, 한 곳.** 2026-12-13, 서울에서 쟀습니다. 절대 지연은 각 API까지의 거리에 따라 다릅니다.
- **청구서.** Exa와 Brave는 무료 크레딧 안에서 돌아서 청구서와 대조하지 못했습니다. 대조는 업체의 요청별 비용과 대시보드로 했습니다.
- **C1/C2의 근거 판정.** 서버 쪽 결과 페이지는 클라이언트가 볼 수 없어서, `grounded` 점수는 인용 텍스트만으로 매겼습니다.

### 14. 다시 돌리기

명령은 [영어 절](#14-reproduce)과 같습니다. `--tag` 값이 `-`로 시작하면 `--tag=-c2`처럼 `=`를 붙여야 합니다.

### 15. 쓴 돈

Langfuse가 매긴 가격으로 2026-12-13 기준입니다. arm 4개 $29.88(trace 2,880개), 채점 $5.07(`judge_correct` $2.63, `grounded` $2.44),
스모크 실행과 probe 약 $0.2입니다. arm 합계 중 검색 요금은 Exa $5.17(738회), Brave $4.02(804회), Anthropic 웹 검색 $16.51(과금 1,651회)이었습니다. 캡처
시점의 Langfuse 홈 화면 프로젝트 합계는 $35.12입니다.
