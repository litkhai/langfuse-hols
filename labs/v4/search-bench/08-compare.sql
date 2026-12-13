-- 08-compare.sql — the per-arm comparison straight from Langfuse's ClickHouse tables.
-- Run: curl -s -u "$CLICKHOUSE_USER:$CLICKHOUSE_PASSWORD" "http://localhost:8123/?default_format=PrettyCompact" --data-binary @08-compare.sql  (stack defaults when unset: see _base/.env)
-- (one statement per run; 09-stats.py runs the same per-trace query and adds the statistics)
--
-- One row per trace (question x arm x repetition) of run `main`:
--   e2e_ms      root observation duration (the whole agent run)
--   llm_ms      sum of LLM turn durations (C1: includes the server-side searches)
--   search_ms   sum of client-side search tool durations (B2: includes the page fetches)
--   llm_usd     Langfuse-priced cost of the LLM turns (built-in claude-haiku-4-5 price)
--   search_usd  Langfuse-priced cost of the search-fee generations (02-models.py prices)
WITH t AS (
  SELECT trace_id,
         arrayFirst(x -> startsWith(x, 'arm:'), anyIf(tags, parent_span_id = '')) AS arm,
         maxIf(dateDiff('millisecond', start_time, end_time), parent_span_id = '') AS e2e_ms,
         sumIf(dateDiff('millisecond', start_time, end_time), name LIKE 'llm-turn-%') AS llm_ms,
         sumIf(dateDiff('millisecond', start_time, end_time), type = 'TOOL' AND name = 'search') AS search_ms,
         toFloat64(sumIf(total_cost, name LIKE 'llm-turn-%')) AS llm_usd,
         toFloat64(sumIf(total_cost, name = 'search-fee')) AS search_usd,
         sumIf(usage_details['input'], name LIKE 'llm-turn-%') AS in_tok,
         sumIf(usage_details['requests'], name = 'search-fee') AS billed_searches,
         countIf(level = 'ERROR') AS errors
  FROM default.events_core FINAL
  WHERE is_deleted = 0 AND trace_name = 'search-bench'
    AND has(tags, 'lab:search-bench') AND has(tags, 'run:main')
  GROUP BY trace_id
),
s AS (
  SELECT trace_id, avgIf(value, name = 'judge_correct') AS judge, avgIf(value, name = 'correct') AS code
  FROM default.scores FINAL WHERE is_deleted = 0 AND name IN ('judge_correct', 'correct')
  GROUP BY trace_id
)
SELECT arm,
       count() AS runs,
       round(avg(s.judge), 3) AS accuracy,
       round(sum(llm_usd + search_usd) / nullIf(sum(s.judge), 0), 5) AS usd_per_correct,
       round(avg(llm_usd + search_usd), 5) AS usd_per_q,
       round(avg(search_usd), 5) AS search_usd_per_q,
       quantile(0.5)(e2e_ms) AS p50_ms,
       quantile(0.95)(e2e_ms) AS p95_ms,
       round(avg(in_tok)) AS in_tok_per_q,
       round(avg(billed_searches), 2) AS searches_per_q,
       round(avg(errors > 0), 3) AS runs_with_error
FROM t LEFT JOIN s USING (trace_id)
GROUP BY arm ORDER BY arm;
