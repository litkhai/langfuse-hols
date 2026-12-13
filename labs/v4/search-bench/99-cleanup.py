#!/usr/bin/env python3
"""99-cleanup.py — remove what this lab created in Langfuse; the shared stack keeps running.

Deletes the traces tagged lab:search-bench (runs, probes, judge calls; their scores go with them) and
the fee model definitions of 02-models.py. Trace ids come from ClickHouse: in Langfuse v4 events-only
mode GET /api/public/traces is not available (404, checked on 4.56.0), DELETE /api/public/traces is.
Deletion is asynchronous. The dataset search-bench-v1 stays (archive it in the UI if wanted);
results/raw/ stays on disk (git-ignored).
"""
from lablib import FEE_MODELS, ch, lf_api


def main() -> None:
    ids = [r["trace_id"] for r in ch(
        "SELECT DISTINCT trace_id FROM events_core WHERE has(tags, 'lab:search-bench') AND is_deleted = 0")]
    for i in range(0, len(ids), 500):
        lf_api("DELETE", "/api/public/traces", {"traceIds": ids[i:i + 500]})
    print(f"traces deleted: {len(ids)} (asynchronous)")
    models, page = [], 1
    while True:
        d = lf_api("GET", f"/api/public/models?limit=100&page={page}")
        models += [m for m in d["data"] if m["modelName"] in FEE_MODELS and not m.get("isLangfuseManaged")]
        if page >= d["meta"]["totalPages"]:
            break
        page += 1
    for m in models:
        lf_api("DELETE", f"/api/public/models/{m['id']}")
    print(f"fee models deleted: {len(models)}")
    print("kept: dataset search-bench-v1 (no delete in the public API), results/raw/ on disk")


if __name__ == "__main__":
    main()
