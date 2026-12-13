#!/usr/bin/env python3
"""02-models.py — register the search fees as Langfuse model definitions (idempotent).

Each search records a small `search-fee` generation whose model is one of these names and
whose usage is {requests, pages}; Langfuse multiplies usage by these prices, so search fees
show up in trace cost, the dashboards and ClickHouse next to the LLM tokens.
API: POST /api/public/models with pricingTiers (shape from the SDK's CreateModelRequest,
langfuse 4.17.0). Prices: lablib.FEE_MODELS (public pricing pages, 2026-12-13).
"""
from lablib import FEE_MODELS, lf_api


def existing() -> dict:
    out, page = {}, 1
    while True:
        d = lf_api("GET", f"/api/public/models?limit=100&page={page}")
        for m in d["data"]:
            if not m.get("isLangfuseManaged"):
                out[m["modelName"]] = m
        if page >= d["meta"]["totalPages"]:
            return out
        page += 1


def main() -> None:
    have = existing()
    for name, prices in FEE_MODELS.items():
        if name in have:
            tier = (have[name].get("pricingTiers") or [{}])[0].get("prices")
            print(f"= {name:22s} exists  {tier}")
            continue
        lf_api("POST", "/api/public/models", {
            "modelName": name, "matchPattern": f"(?i)^{name}$", "unit": "REQUESTS",
            "pricingTiers": [{"name": "Standard", "isDefault": True, "priority": 0,
                              "conditions": [], "prices": prices}]})
        print(f"+ {name:22s} created {prices}")


if __name__ == "__main__":
    main()
