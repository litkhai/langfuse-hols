# Chart langfuse 2.4.0 on kind — install, checks, backup and restore (2026-12-14)

One run, from a deleted kind cluster, public registries.

| | |
|---|---|
| Date | 2026-12-14 |
| Chart / app | langfuse 2.4.0 / Langfuse 4.94.0 (`/api/public/health` answered `"version":"4.94.0"`) |
| ClickHouse / Keeper | 26.8.36.3, 3 replicas + 3 Keepers |
| Prerequisites | clickhouse-operator 0.0.8, cert-manager v1.20.2 (unchanged pins; operator v0.0.9 not tried) |
| Values | `values-base.yaml` + `values-kind.yaml` |
| Host | kind 0.33.0, Kubernetes v1.37.0, Docker 29.10.1 (12 CPU / 16 GiB), arm64 nodes |
| Stand-ins | Postgres 17.11, Redis 7.2.16, Azurite 3.37.0 |

## Commands

```bash
CHART_VERSION=2.4.0 ./01-kind-up.sh    # 3 min 0 s  (01-kind-up.txt)
CHART_VERSION=2.4.0 ./02-install.sh    # 3 min 28 s (02-install.txt), staged first install
./03-checks.sh                         # 31 s, 19 of 19 (03-checks.txt)
./08-backup-restore.sh                 # 1 min 45 s (08-backup-restore.txt)
./03-checks.sh                         # 19 of 19 on the restored database (03-checks-after-restore.txt)
./99-down.sh
```

## Results

- **Install:** every pod Running with 0 restarts; web and worker on `langfuse:4.94.0` / `langfuse-worker:4.94.0`.
- **Checks:** placement, wiring, data path and failover (one ClickHouse replica, one Keeper deleted): 19 of 19, before and after the restore.
- **Backup and restore:** 1,303 rows (3 from the checks, then 1,000 and 300 traces). Full backup 1 s (145 blobs, 627,421 B), incremental 2 s (51 blobs, 483,186 B), database dropped on every replica, RESTORE from the incremental 5 s. All 3 replicas back at 1,303 rows; web logged "No pending migrations to apply"; a trace from each phase read back through the API.
- **Render against 2.3.2** (same values, `helm template`, 768 lines each): only the Langfuse tag (4.88.0 → 4.94.0) and `automountServiceAccountToken` (true → false on the web and worker pods and the `langfuse` service account). In the cluster the service account and the web deployment showed `false`, and the checks passed with it.
- **Lab notes:** the Azure SDK path that 01's blob-init pod uses is the same in the 4.94.0 image (`@azure+storage-blob@12.26.0_supports-color@8.1.1`).

## Not run on 2.4.0

- The private registry (05, 06) and images delivered as files (07). [private-registry-images-2.4.0.txt](../../private-registry-images-2.4.0.txt) is the rendered list, not a mirrored one.
- The dev-size install (`values-dev.yaml`), AKS, amd64 nodes, the Enterprise licence features, an upgrade from 2.3.2 in place.
