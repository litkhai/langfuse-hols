# Evaluator preview on self-hosted 4.94.0 — step log

Run 2026-12-07 10:38 UTC · Langfuse web 4.94.0 with the Enterprise licence (the stack of 22/23, project `llm-observability`, 66 gateway generations) · signed in as the admin · Playwright 1.63.0, Chromium, 1440 × 900, light, UTC. A one-off check for [#134](https://github.com/litkhai/langfuse-hols/issues/134); no evaluator was saved and no model was called.

## e01 — New evaluator

Time: 10:38:18 UTC

- Opened **Evaluators → New evaluator** (`/project/llm-observability/evals/new`).
- Methods offered: **LLM-as-a-judge**, **Code evaluator**, **Decision model**.
- Below the form: **Test with sample observations** → *Filter observations* (query `isRootObservation:true`, presets Root spans · Generations · Experiments · Tools) → **Matching observations: 66 matches** “Select an observation to test the evaluator and verify the variable mapping.”
- No trace target among the presets: trace-level evaluations are gated on Langfuse Cloud (`web/src/features/evals/transcriptEvalsAccess.ts` at v4.94.0 requires `NEXT_PUBLIC_LANGFUSE_CLOUD_REGION`).

→ [01-new-evaluator.jpg](screens/01-new-evaluator.jpg) · [02-matching-observations.jpg](screens/02-matching-observations.jpg)

## e02 — a matching observation clicked

Time: 10:38:22 UTC

- Clicked the first generation in *Matching observations* (bob's call refused by `data-korean-words` in gr07).
- The URL gained `peek=<observation>&observation=<observation>&traceId=<trace>`; the trace opened in a side panel next to the form, with the observation selected in its tree (Preview: the error *Request blocked by guardrail "data-korean-words"* and the user turn).
- The gateway's traces hold one generation each, so the tint of matching spans in a larger tree (4.91.0, langfuse/langfuse#21222) was not seen here.

→ [03-sample-selected.jpg](screens/03-sample-selected.jpg)
