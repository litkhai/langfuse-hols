#!/usr/bin/env python3
"""04-probe.py — check how cost lands in Langfuse before the full run.

Part 1 (no search keys, no API spend): one trace with three observations, then read back
what Langfuse stored in ClickHouse (events_core) and what the trace API reports:
  tool        + cost_details {total: 0.123}           does a tool keep an ingested cost?
  tool        + model exa-search-auto + usage          does Langfuse price a tool from a model?
  generation  + model exa-search-auto + usage          does Langfuse price a generation? (expect 0.012)
Part 2 (--arms A0,C1,...): one real question per arm, printing tokens, searches and cost.
"""
import argparse
import json
import sys
import time

from lablib import ARMS, have_keys, langfuse, lf_api, ch, run_agent

Q = "Search the web: how many years passed between the initial release of htop and the initial release of the Mosh mobile shell?"


def part1() -> None:
    from langfuse import propagate_attributes
    lf = langfuse()
    with propagate_attributes(tags=["lab:search-bench", "probe"], trace_name="search-bench-probe"):
        with lf.start_as_current_observation(name="search-bench-probe", as_type="agent") as root:
            tid = root.trace_id
            with root.start_as_current_observation(name="probe-tool-cost", as_type="tool",
                                                   cost_details={"total": 0.123}):
                pass
            with root.start_as_current_observation(name="probe-tool-model", as_type="tool",
                                                   model="exa-search-auto",
                                                   usage_details={"requests": 1, "pages": 5}):
                pass
            with root.start_as_current_observation(name="probe-gen-model", as_type="generation",
                                                   model="exa-search-auto",
                                                   usage_details={"requests": 1, "pages": 5}):
                pass
    lf.flush()
    print("trace", tid)
    for _ in range(30):
        rows = ch(f"""SELECT name, type, provided_model_name, toJSONString(usage_details) AS usage,
                      toJSONString(cost_details) AS cost FROM events_core FINAL
                      WHERE trace_id = '{tid}' ORDER BY name""")
        if len(rows) >= 4:
            break
        time.sleep(2)
    for r in rows:
        print(f"  {r['name']:20s} {r['type']:11s} model={r['provided_model_name'] or '-':16s} "
              f"usage={r['usage']} cost={r['cost']}")
    try:
        t = lf_api("GET", f"/api/public/traces/{tid}")
        print("  trace API totalCost =", t.get("totalCost"))
    except Exception as e:  # noqa: BLE001
        print("  trace API:", e)


def part2(arms: list[str]) -> None:
    from langfuse import propagate_attributes
    lf = langfuse()
    for arm in arms:
        if not have_keys(arm):
            print(f"{arm} {ARMS[arm]:15s} skipped: key missing")
            continue
        with propagate_attributes(tags=["lab:search-bench", "probe", f"arm:{arm}"],
                                  trace_name="search-bench-probe"):
            with lf.start_as_current_observation(name="search-bench", as_type="agent",
                                                 input={"question": Q}) as root:
                t0 = time.perf_counter()
                r = run_agent(arm, Q, root)
                root.update(output={"answer": r.answer, "sources": r.sources})
                tid = root.trace_id
        ms = (time.perf_counter() - t0) * 1000
        lf.flush()
        print(f"{arm} {ARMS[arm]:15s} {ms:7.0f} ms searches={r.searches} turns={r.llm_turns} "
              f"answer={r.answer!r} sources={len(r.sources)} errors={r.errors} trace={tid}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--arms", default="", help="comma list, e.g. A0,A1,C1 (part 2)")
    a = ap.parse_args()
    if a.arms:
        part2([x for x in a.arms.split(",") if x])
    else:
        part1()
