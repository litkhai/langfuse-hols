# Dev-size install: what it used (kind, 2026-12-10)

values-base.yaml + values-kind.yaml + values-dev.yaml, chart langfuse 2.3.2 (Langfuse 4.88.0), ClickHouse 26.8.36.3,
clickhouse-operator 0.0.8. kind 0.33.0 on Docker 29.10.1 (12 CPU / 16 GiB VM, arm64 nodes, no per-node CPU limit),
metrics-server v0.7.2 (`--kubelet-insecure-tls`). All five pods on the one `app` node.

Install from an empty ClickHouse and Postgres: ClickHouse + Keeper ready after 52 s, web and worker after 107 s.

Requests: web 1 CPU / 2 GiB, worker 1 / 2, ClickHouse 1 / 4, Keeper 0.25 / 0.5 → 3.25 CPU / 8.5 GiB.

`kubectl top`, sampled every 10 s while 4,000 traces (40 requests × 100 spans, ~3 KB each) went in (all 200):

| pod | CPU (max seen) | memory (max seen) |
|---|---|---|
| web | 686m (just after the 08 run), 59m during the burst | 1,292 Mi |
| worker | 81m | 918 Mi |
| ClickHouse | 98m | 1,187 Mi |
| Keeper | 25m | 209 Mi |

Sum of memory ≈ 3.6 GiB. The burst took about 10 s, so 10 s samples catch little CPU.

Stand-ins after ~9,300 traces: Postgres database 16 MB, 10 connections (one web, one worker); Redis used_memory
peak 7.9 MB; ClickHouse active parts 1.46 MiB in `default`.

08-backup-restore-dev.txt: the "replica 1" lines are from a replica-count bug (system.clusters lists each replica
twice; `count()` → 2), fixed to `uniqExact(replica_num)` before the 3-replica run.
