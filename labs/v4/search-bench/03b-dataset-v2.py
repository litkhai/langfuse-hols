#!/usr/bin/env python3
"""03b-dataset-v2.py — build the Langfuse dataset `search-bench-v2` (v2, #140; idempotent).

v2 = the 60 questions of v1 (questions.jsonl, ids `sb2-<qid>`) + 300 questions sampled from
OpenAI's SimpleQA test set (bucket S, ids `sb2-S-###`). SimpleQA was written by other people
against a different model, so these 300 are not shaped by the search engine that built v1's
questions (a Claude-family web search; README "Design limits of v1").

SimpleQA: github.com/openai/simple-evals, MIT licence (read 2026-12-13). The CSV is downloaded
to results/raw/ (git-ignored) and checked against SHA256 below; the questions themselves are not
committed. simpleqa-sample.json records which rows were drawn (seed 140), so the sample is
reproducible without copying the benchmark into this repository.

  python 03b-dataset-v2.py
"""
import ast
import csv
import hashlib
import json
import os
import random
import re
import urllib.request

from lablib import HERE, langfuse

DATASET = "search-bench-v2"
CSV_URL = "https://openaipublic.blob.core.windows.net/simple-evals/simple_qa_test_set.csv"
CSV_SHA256 = "feee3f7e7db3617e94e8fcf1977b756ec420ef8568f4e0fcbbe0e92e9d5fc032"  # 2026-12-13
CSV_PATH = os.path.join(HERE, "results", "raw", "simple_qa_test_set.csv")
SAMPLE_PATH = os.path.join(HERE, "simpleqa-sample.json")
N_SAMPLE, SEED = 300, 140


def load_csv() -> list[dict]:
    os.makedirs(os.path.dirname(CSV_PATH), exist_ok=True)
    if not os.path.exists(CSV_PATH):
        urllib.request.urlretrieve(CSV_URL, CSV_PATH)
    digest = hashlib.sha256(open(CSV_PATH, "rb").read()).hexdigest()
    if digest != CSV_SHA256:
        raise SystemExit(f"SimpleQA CSV changed upstream: sha256 {digest} != {CSV_SHA256}")
    with open(CSV_PATH, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def main() -> None:
    rows = load_csv()
    if os.path.exists(SAMPLE_PATH):
        picked = json.load(open(SAMPLE_PATH))["rows"]
    else:
        picked = sorted(random.Random(SEED).sample(range(len(rows)), N_SAMPLE))
        json.dump({"source": CSV_URL, "sha256": CSV_SHA256, "seed": SEED, "rows_in_csv": len(rows),
                   "rows": picked, "note": "0-based data-row indices (header excluded)"},
                  open(SAMPLE_PATH, "w"), indent=1)
    v1 = [json.loads(l) for l in open(os.path.join(HERE, "questions.jsonl")) if l.strip()]

    lf = langfuse()
    lf.create_dataset(name=DATASET, description="search-bench v2 (#140): the 60 v1 questions "
                      "(F, M, R, K) + 300 SimpleQA questions (S)", metadata={"as_of": "2026-12-13"})
    for q in v1:
        lf.create_dataset_item(
            dataset_name=DATASET, id=f"sb2-{q['qid']}",
            input={"question": q["question"], "lang": q["lang"], "bucket": q["bucket"]},
            expected_output={"answer": q["answer"], "aliases": q.get("aliases") or [],
                             "numeric_tolerance": q.get("numeric_tolerance")},
            metadata={"qid": q["qid"], "source": "v1", "source_urls": q.get("source_urls")})
    topics: dict[str, int] = {}
    for n, i in enumerate(picked, 1):
        r = rows[i]
        meta = ast.literal_eval(r["metadata"])
        qid = f"S-{n:03d}"
        ans = r["answer"].strip()
        tol = 0 if re.fullmatch(r"-?\d+", ans.replace(",", "")) else None
        topics[meta.get("topic", "?")] = topics.get(meta.get("topic", "?"), 0) + 1
        lf.create_dataset_item(
            dataset_name=DATASET, id=f"sb2-{qid}",
            input={"question": r["problem"].strip(), "lang": "en", "bucket": "S"},
            expected_output={"answer": ans, "aliases": [], "numeric_tolerance": tol},
            metadata={"qid": qid, "source": "simpleqa", "simpleqa_row": i,
                      "topic": meta.get("topic"), "answer_type": meta.get("answer_type"),
                      "source_urls": meta.get("urls")})
    lf.flush()
    print(f"{DATASET}: {len(v1)} v1 items + {len(picked)} SimpleQA items; topics {topics}")


if __name__ == "__main__":
    main()
