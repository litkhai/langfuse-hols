#!/usr/bin/env python3
"""03-dataset.py — load questions.jsonl into the Langfuse dataset `search-bench-v1` (idempotent).

Item ids are fixed (`sb1-<qid>`), so a re-run updates items instead of adding copies.
Only the question goes to `input`; answer, aliases and tolerance go to `expected_output`;
sources and dates to `metadata`.
"""
import json
import os

from lablib import HERE, langfuse

DATASET = "search-bench-v1"


def load_questions(path: str = os.path.join(HERE, "questions.jsonl")) -> list[dict]:
    with open(path) as fh:
        return [json.loads(l) for l in fh if l.strip()]


def main() -> None:
    lf = langfuse()
    qs = load_questions()
    lf.create_dataset(name=DATASET, description="search-bench (#138): 60 questions, buckets "
                      "F factual, M multi-hop, R recent (2026), K Korean",
                      metadata={"as_of": "2026-12-13"})
    for q in qs:
        lf.create_dataset_item(
            dataset_name=DATASET, id=f"sb1-{q['qid']}",
            input={"question": q["question"], "lang": q["lang"], "bucket": q["bucket"]},
            expected_output={"answer": q["answer"], "aliases": q.get("aliases") or [],
                             "numeric_tolerance": q.get("numeric_tolerance")},
            metadata={"qid": q["qid"], "source_urls": q.get("source_urls"), "as_of": q.get("as_of"),
                      "published": q.get("published")})
    lf.flush()
    by = {}
    for q in qs:
        by[q["bucket"]] = by.get(q["bucket"], 0) + 1
    print(f"{DATASET}: {len(qs)} items {by}")


if __name__ == "__main__":
    main()
