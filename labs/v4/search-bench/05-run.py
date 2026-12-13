#!/usr/bin/env python3
"""05-run.py — run the workload: every question x arm x repetition, one Langfuse trace each.

Arms run interleaved: for each (repetition, question) the arm order is shuffled with a fixed
seed, so drift in API latency over the run does not land on one arm. Each trace is linked to
the dataset run `sb-<arm>-r<rep>`, which makes Langfuse's dataset-run comparison view line the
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
from concurrent.futures import ThreadPoolExecutor, as_completed

from lablib import ARMS, DEFAULT_ARMS, HERE, have_keys, langfuse, run_agent

DATASET = "search-bench-v1"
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


def one(lf, it, arm: str, rep: int, run_id: str) -> dict:
    from langfuse import propagate_attributes
    qid, bucket = it.metadata["qid"], it.input["bucket"]
    rec = {"run_id": run_id, "qid": qid, "bucket": bucket, "arm": arm, "rep": rep}
    tags = ["lab:search-bench", f"arm:{arm}", f"bucket:{bucket}", f"rep:{rep}", f"run:{run_id}"]
    with propagate_attributes(tags=tags, trace_name="search-bench",
                              metadata={"qid": qid, "arm": arm, "engine": ARMS[arm],
                                        "rep": str(rep), "run_id": run_id}):
        with lf.start_as_current_observation(name="search-bench", as_type="agent",
                                             input={"question": it.input["question"]}) as root:
            t0 = time.perf_counter()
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
            rec["trace_id"], rec["observation_id"] = root.trace_id, root.id
    try:
        lf.api.dataset_run_items.create(run_name=f"sb-{arm}-r{rep}" + ("" if run_id == "main" else f"-{run_id}"),
                                        dataset_item_id=it.id, trace_id=rec["trace_id"],
                                        observation_id=rec["observation_id"])
    except Exception as e:  # noqa: BLE001
        rec["errors"] = rec["errors"] + [f"dataset-run link: {e}"]
    return rec


if __name__ == "__main__":
    main()
