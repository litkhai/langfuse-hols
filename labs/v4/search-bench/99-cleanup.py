#!/usr/bin/env python3
"""99-cleanup.py — remove what this lab created in Langfuse; the shared stack keeps running.

Deletes: traces tagged lab:search-bench (runs, probes, judge calls) — scores go with them —,
the dataset search-bench-v1 (its runs first), and the fee model definitions of 02-models.py.
Local results/raw/ is left alone (git-ignored); delete it by hand if you want.
"""
import urllib.parse

from lablib import FEE_MODELS, lf_api

DATASET = "search-bench-v1"


def main() -> None:
    n = 0
    while True:
        d = lf_api("GET", "/api/public/traces?" + urllib.parse.urlencode(
            {"tags": "lab:search-bench", "limit": 100, "page": 1}))
        ids = [t["id"] for t in d.get("data", [])]
        if not ids:
            break
        lf_api("DELETE", "/api/public/traces", {"traceIds": ids})
        n += len(ids)
    print(f"traces deleted: {n} (deletion is asynchronous in Langfuse)")
    try:
        runs = lf_api("GET", f"/api/public/datasets/{DATASET}/runs?limit=100")
        for r in runs.get("data", []):
            lf_api("DELETE", f"/api/public/datasets/{DATASET}/runs/{urllib.parse.quote(r['name'])}")
        print(f"dataset runs deleted: {len(runs.get('data', []))}")
    except Exception as e:  # noqa: BLE001
        print("dataset runs:", e)
    print("dataset items stay (the public API has no dataset delete); archive", DATASET, "in the UI if wanted")
    page = 1
    models = []
    while True:
        d = lf_api("GET", f"/api/public/models?limit=100&page={page}")
        models += [m for m in d["data"] if m["modelName"] in FEE_MODELS and not m.get("isLangfuseManaged")]
        if page >= d["meta"]["totalPages"]:
            break
        page += 1
    for m in models:
        lf_api("DELETE", f"/api/public/models/{m['id']}")
    print(f"fee models deleted: {len(models)}")


if __name__ == "__main__":
    main()
