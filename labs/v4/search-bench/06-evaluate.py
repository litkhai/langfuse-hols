#!/usr/bin/env python3
"""06-evaluate.py — score every run of a run id and write the scores to Langfuse.

  correct         code    ANSWER line vs answer + aliases (numbers within tolerance)
  judge_correct   LLM     judge model sees question, reference answer, the answer; not the arm
  citation_valid  code    share of cited URLs that load (HTTP < 400) and contain the answer
  grounded        LLM     is the answer supported by what this run's search returned (all search arms)

Judge calls are traced too (trace name search-bench-judge, no arm tag), so evaluation cost is
visible in Langfuse but stays out of the per-arm numbers. Results are cached in
results/raw/<run_id>.scores.jsonl, so a re-run only scores what is missing.

  python 06-evaluate.py --run-id main --concurrency 6
"""
import argparse
import json
import os
import re
import threading
from concurrent.futures import ThreadPoolExecutor

from lablib import (DATASET, HERE, JUDGE_MODEL, MODEL, anthropic_client, code_correct, fetch_extract,
                    langfuse, norm, _usage)

RAW = os.path.join(HERE, "results", "raw")
EVIDENCE_CHARS = 12000
# The grounded judge stays claude-haiku-4-5 in v1 and v2 (v2 answers with claude-haiku-5-5, which
# thinks by default and could spend the 150-token judge budget before writing the verdict).
GROUNDED_MODEL = os.environ.get("SB_GROUNDED_MODEL", "claude-haiku-4-5")
_lock = threading.Lock()
_page_cache: dict = {}

JUDGE = """You grade answers to factual questions against a reference answer.
Question: {q}
Reference answer: {ref} (also acceptable: {aliases}){tol}
Answer to grade: {ans}

Reply with one line: GRADE: 1 if the answer states the reference fact (format and wording may
differ, extra correct detail is fine), 0.5 if it is partly right or hedges between options that
include the reference, 0 if it is wrong, missing or refuses. Then one short reason."""

GROUNDED = """Below is evidence an assistant retrieved from the web, then its final answer.
Is the answer's key fact stated in or directly supported by the evidence?
Evidence:
{ev}

Answer: {ans}

Reply with one line: GROUNDED: 1 (supported) or 0 (not supported / not in evidence), then one short reason."""


def ask(lf, name: str, model: str, prompt: str, meta: dict) -> tuple[float | None, str]:
    from langfuse import propagate_attributes
    with propagate_attributes(tags=["lab:search-bench", "judge", f"judge:{name}"],
                              trace_name="search-bench-judge", metadata=meta):
        with lf.start_as_current_observation(name=name, as_type="evaluator") as ev:
            with ev.start_as_current_observation(name=f"{name}-llm", as_type="generation",
                                                 model=model, input=prompt[:4000]) as g:
                resp = anthropic_client().messages.create(
                    model=model, max_tokens=150, messages=[{"role": "user", "content": prompt}])
                text = "".join(b.text for b in resp.content if b.type == "text")
                g.update(output=text, usage_details=_usage(resp.usage))
    m = re.search(r"(GRADE|GROUNDED):\s*([01](?:\.5)?)", text)
    return (float(m.group(2)) if m else None), text.strip()[:300]


def page_has(url: str, cands: list[str]) -> bool:
    if url not in _page_cache:
        _page_cache[url] = fetch_extract(url)
    rec = _page_cache[url]
    if rec["error"] and not rec["text"]:
        return False
    page = norm(rec["text"])
    return any(norm(c) and norm(c) in page for c in cands)


def score_one(lf, rec: dict, exp: dict, question: str) -> dict:
    out = {"trace_id": rec["trace_id"], "qid": rec["qid"], "arm": rec["arm"], "rep": rec["rep"]}
    out["correct"] = code_correct(rec["answer"], exp)
    tol = exp.get("numeric_tolerance")
    meta = {"qid": rec["qid"], "graded_trace": rec["trace_id"]}
    if rec["answer"]:
        out["judge_correct"], out["judge_reason"] = ask(
            lf, "judge_correct", JUDGE_MODEL,
            JUDGE.format(q=question, ref=exp["answer"], aliases=", ".join(exp.get("aliases") or []) or "-",
                         tol=f" (numeric tolerance ±{tol})" if tol else "", ans=rec["answer"]), meta)
    else:
        out["judge_correct"], out["judge_reason"] = 0.0, "no ANSWER line"
    cands = [exp["answer"]] + list(exp.get("aliases") or [])
    if rec["sources"]:
        ok = [page_has(u, cands) for u in rec["sources"][:3]]
        out["citation_valid"] = sum(ok) / len(ok)
    if rec["arm"] != "A0" and rec["answer"]:
        ev = "\n---\n".join(f"[{e['url']}]\n{e['content']}" for e in rec.get("evidence") or [])
        if ev.strip():
            out["grounded"], out["grounded_reason"] = ask(
                lf, "grounded", GROUNDED_MODEL, GROUNDED.format(ev=ev[:EVIDENCE_CHARS], ans=rec["answer"]), meta)
        else:
            out["grounded"], out["grounded_reason"] = 0.0, "no evidence retrieved"
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--concurrency", type=int, default=6)
    a = ap.parse_args()
    lf = langfuse()
    items = {it.metadata["qid"]: it for it in lf.get_dataset(DATASET).items}
    runs = [json.loads(l) for l in open(os.path.join(RAW, f"{a.run_id}.jsonl"))]
    runs = [r for r in runs if not r.get("fatal")]
    sp = os.path.join(RAW, f"{a.run_id}.scores.jsonl")
    done = set()
    if os.path.exists(sp):
        done = {json.loads(l)["trace_id"] for l in open(sp)}
    todo = [r for r in runs if r["trace_id"] not in done]
    print(f"{len(todo)} to score ({len(done)} cached)")

    def work(rec):
        it = items[rec["qid"]]
        s = score_one(lf, rec, it.expected_output, it.input["question"])
        for name in ("correct", "judge_correct", "citation_valid", "grounded"):
            if s.get(name) is not None:
                lf.create_score(trace_id=rec["trace_id"], name=name, value=float(s[name]),
                                data_type="NUMERIC", comment=s.get(f"{name.split('_')[0]}_reason"))
        with _lock, open(sp, "a") as fh:
            fh.write(json.dumps(s, ensure_ascii=False) + "\n")

    with ThreadPoolExecutor(max_workers=a.concurrency) as ex:
        for i, _ in enumerate(ex.map(work, todo), 1):
            if i % 50 == 0:
                print(f"  {i}/{len(todo)}", flush=True)
                lf.flush()
    lf.flush()
    print("done")


if __name__ == "__main__":
    main()
