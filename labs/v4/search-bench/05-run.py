#!/usr/bin/env python3
"""05-run.py — run the workload: every question x arm x repetition, one Langfuse trace each.

Arms run interleaved: for each (repetition, question) the arm order is shuffled with a fixed
seed, so drift in API latency over the run does not land on one arm. Each trace is an item of
the dataset run (experiment) `sb-<run_id>-<arm>-r<rep>`, which makes Langfuse's dataset-run comparison view line the
arms up question by question.

Local record: results/raw/<run_id>.jsonl (git-ignored: it holds page text from the web). A
re-run with the same --run-id skips jobs already recorded, so an interrupted run resumes.

  python 05-run.py --run-id main --reps 3 --concurrency 3      # arms A0,A1,A2,C1
  python 05-run.py --run-id warmup --limit 5 --reps 1      # warm-up, excluded from analysis
"""
import argparse
import json
import os
import random
import threading
import time
from contextlib import nullcontext
from concurrent.futures import ThreadPoolExecutor, as_completed

from lablib import ARMS, DATASET, DEFAULT_ARMS, HERE, MODEL, have_keys, langfuse, run_agent
RAW = os.path.join(HERE, "results", "raw")
_lock = threading.Lock()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--arms", default=",".join(DEFAULT_ARMS))
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--concurrency", type=int, default=3)
    ap.add_argument("--limit", type=int, default=0, help="first N questions only")
    ap.add_argument("--qids", default="", help="comma list of qids")
    ap.add_argument("--seed", type=int, default=138)
    a = ap.parse_args()

    arms = [x for x in a.arms.split(",") if x]
    missing = [x for x in arms if not have_keys(x)]
    if missing:
        print("skipping arms without keys:", ",".join(missing))
        arms = [x for x in arms if x not in missing]

    lf = langfuse()
    items = lf.get_dataset(DATASET).items
    items.sort(key=lambda it: it.metadata["qid"])
    if a.qids:
        want = set(a.qids.split(","))
        items = [it for it in items if it.metadata["qid"] in want]
    if a.limit:
        items = items[: a.limit]

    os.makedirs(RAW, exist_ok=True)
    out_path = os.path.join(RAW, f"{a.run_id}.jsonl")
    done = set()
    if os.path.exists(out_path):
        with open(out_path) as fh:
            for l in fh:
                r = json.loads(l)
                if not r.get("fatal"):
                    done.add((r["qid"], r["arm"], r["rep"]))

    rng = random.Random(a.seed)
    jobs = []
    for rep in range(1, a.reps + 1):
        for it in items:
            order = arms[:]
            rng.shuffle(order)
            jobs += [(it, arm, rep) for arm in order
                     if (it.metadata["qid"], arm, rep) not in done]
    print(f"{len(jobs)} jobs ({len(done)} already done) -> {out_path}")

    t_start = time.time()
    with ThreadPoolExecutor(max_workers=a.concurrency) as ex, open(out_path, "a") as out:
        futs = [ex.submit(one, lf, it, arm, rep, a.run_id) for it, arm, rep in jobs]
        for i, f in enumerate(as_completed(futs), 1):
            rec = f.result()
            with _lock:
                out.write(json.dumps(rec, ensure_ascii=False) + "\n")
                out.flush()
            if i % 20 == 0 or i == len(futs):
                el = time.time() - t_start
                print(f"  {i}/{len(futs)}  {el/60:.1f} min  last: {rec['arm']} {rec['qid']} "
                      f"{rec['e2e_ms']:.0f} ms {'ERR' if rec['errors'] else ''}", flush=True)
                lf.flush()
    lf.flush()


def experiment_attrs(lf, root, it, arm: str, rep: int, run_name: str):
    """Make the trace an experiment item the way langfuse 4.17.0's run_experiment() does.

    Langfuse v4 in events-only mode builds the Experiments views (and the dataset's
    Experiments tab) from experiment attributes on the observations in ClickHouse, not from
    the dataset-run-item rows alone. run_experiment() cannot interleave arms, so this lab
    repeats its steps: create the dataset run item, then propagate the experiment attributes
    to the root and every child. These are SDK-internal helpers (langfuse._client.*), pinned
    by _base/v4/requirements.txt; checked against client.py _process_experiment_item."""
    from langfuse._client.attributes import (LangfuseOtelSpanAttributes,
                                             _flatten_and_serialize_metadata_values, _serialize)
    from langfuse._client.constants import LANGFUSE_SDK_EXPERIMENT_ENVIRONMENT
    from langfuse._client.propagation import PropagatedExperimentAttributes

    dri = lf.api.dataset_run_items.create(
        run_name=run_name, run_description=f"search-bench arm {arm} ({ARMS[arm]}), repetition {rep}",
        metadata={"arm": arm, "engine": ARMS[arm], "rep": rep}, dataset_item_id=it.id,
        trace_id=root.trace_id, observation_id=root.id)
    root._otel_span.set_attributes({
        LangfuseOtelSpanAttributes.ENVIRONMENT: LANGFUSE_SDK_EXPERIMENT_ENVIRONMENT,
        LangfuseOtelSpanAttributes.EXPERIMENT_ITEM_EXPECTED_OUTPUT: _serialize(it.expected_output)})
    return PropagatedExperimentAttributes(
        experiment_id=dri.dataset_run_id, experiment_name=run_name,
        experiment_metadata=_flatten_and_serialize_metadata_values(
            {"arm": arm, "engine": ARMS[arm], "rep": str(rep)}),
        experiment_dataset_id=it.dataset_id, experiment_item_id=it.id,
        experiment_item_metadata=_flatten_and_serialize_metadata_values(
            {"qid": it.metadata["qid"], "bucket": it.input["bucket"]}),
        experiment_item_root_observation_id=root.id)


def one(lf, it, arm: str, rep: int, run_id: str) -> dict:
    from langfuse import propagate_attributes
    from langfuse._client.propagation import (_get_propagated_attributes_from_context,
                                              _propagate_attributes)
    from opentelemetry import context as otel_context_api

    qid, bucket = it.metadata["qid"], it.input["bucket"]
    rec = {"run_id": run_id, "qid": qid, "bucket": bucket, "arm": arm, "rep": rep}
    tags = ["lab:search-bench", f"arm:{arm}", f"bucket:{bucket}", f"rep:{rep}", f"run:{run_id}"]
    run_name = f"sb-{run_id}-{arm}-r{rep}"
    with propagate_attributes(tags=tags, trace_name="search-bench",
                              metadata={"qid": qid, "arm": arm, "engine": ARMS[arm],
                                        "rep": str(rep), "run_id": run_id, "model": MODEL}):
        with lf.start_as_current_observation(name="search-bench", as_type="agent",
                                             input={"question": it.input["question"]}) as root:
            rec["trace_id"], rec["observation_id"] = root.trace_id, root.id
            try:
                exp = experiment_attrs(lf, root, it, arm, rep, run_name)
            except Exception as e:  # noqa: BLE001
                exp = None
                rec["link_error"] = f"{type(e).__name__}: {str(e)[:200]}"
            t0 = time.perf_counter()
            ctx = _propagate_attributes(experiment=exp) if exp else nullcontext()
            with ctx:
                if exp:
                    root._otel_span.set_attributes(
                        _get_propagated_attributes_from_context(otel_context_api.get_current()))
                try:
                    r = run_agent(arm, it.input["question"], root)
                    root.update(output={"answer": r.answer, "sources": r.sources,
                                        "text": r.answer_text[-2000:]},
                                metadata={"searches": r.searches, "llm_turns": r.llm_turns})
                    rec.update(answer=r.answer, sources=r.sources, text=r.answer_text,
                               searches=r.searches, llm_turns=r.llm_turns, errors=r.errors,
                               evidence=r.evidence)
                except Exception as e:  # noqa: BLE001 — the run continues; the trace says why
                    root.update(level="ERROR", status_message=f"{type(e).__name__}: {str(e)[:200]}")
                    rec.update(answer="", sources=[], text="", searches=0, llm_turns=0,
                               errors=[f"fatal: {type(e).__name__}: {str(e)[:200]}"], evidence=[],
                               fatal=True)
            rec["e2e_ms"] = (time.perf_counter() - t0) * 1000
    if rec.get("link_error"):
        rec["errors"] = rec["errors"] + ["experiment link: " + rec["link_error"]]
    return rec


if __name__ == "__main__":
    main()
