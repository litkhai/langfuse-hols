# Step log — Langfuse on AKS, 2026-12-03

Conditions: Azure Korea Central; azure-cli 2.94.0 (workstation and jump VM); workstation macOS with skopeo 1.24.1 and helm 3;
jump VM Ubuntu 24.04 D2s_v5 with docker 29.1.3, kubectl v1.37.3, helm v3.22.1; AKS 1.36.5; chart langfuse 2.3.2
(Langfuse 4.88.0 OSS), clickhouse-operator-helm 0.0.8, cert-manager v1.20.2, ClickHouse 26.8.36.3. Times in UTC unless noted.
Screenshots: [screens/](screens/) (portal header cropped, subscription name and ID blacked out).

| # | Step | Command | Result | Screens |
|---|---|---|---|---|
| 1 | Network | `01-infra.sh` step 1 | VNet 10.40.0.0/16, four subnets, `snet-pg` delegated to PostgreSQL | 01 |
| 2 | ACR + private endpoint | step 2 | Premium; `pe-acr`; zone `privatelink.azurecr.io`; public access one admin IP | 02, 03, 04 |
| 3 | Blob + private endpoint | step 3 | Standard ZRS, container `langfuse`, `pe-blob` | 05, 06, 07 |
| 4 | Redis | step 4 + wait | first try: `--no-wait` with the database failed ("The cluster is not yet running"); fixed: cluster `--no-database`, database after `resourceState=Running`: port 10000, NoCluster, NoEviction, Encrypted, access keys; `pe-redis` | 40–43 |
| 5 | PostgreSQL | step 5 + wait | `PrivateDnsZoneNameNotValid` for `<server>.private.postgres…` and `langfuse.private.postgres…`; fixed: pre-created `privatelink.postgres.database.azure.com`, passed by ID; `db create -d` → `-n`. Result: 17.11, D2ds_v5, ZoneRedundant, Healthy, public access disabled | 30–33 |
| 6 | Jump VM | step 6 | `vm-jump`, SSH from one admin IP | 12 |
| 7 | Private AKS + pools | step 7 | system 1 × D2s_v5, app 3 × D4s_v5, clickhouse 3 × D8s_v5, zones 1–3; about 11 min for the cluster and the two pools (run 4: +123 s → +801 s) | 10, 11 |
| 8 | VM identity roles | step 8 | AcrPush on ACR, AKS Cluster Admin Role on the cluster | 13 |
| 9 | Export | `02-export.sh` | 10 images, 3.0 GB tar → 0.95 GB gzip; 5 min 25 s + 18 s; 3 charts; SHA256SUMS | 08 |
| 10 | Copy + tools | `03-to-jump.sh` | bundle 953 MB in 214 s; docker 29.1.3, az 2.94.0, kubectl v1.37.3, helm v3.22.1; 7 nodes Ready across 3 zones | — |
| 11 | Load + push | `jump/01-load-push.sh` | 13 files OK; ACR → 10.40.16.5; 10 images pushed, **every digest differs from the source**, equal to the image ID; 3 charts pushed; 13 repositories | 22, 20, 21 |
| 12 | Ingress internal | `az aks approuting update --nginx Internal` | 2 min 40 s; `defaultIngressControllerType` Internal | 63 |
| 13 | Install, attempt 1 | `jump/02-install.sh` | render failed: `licenseKey: null` → nil pointer in `langfuse.getValueOrSecret`; fixed in values-lab.yaml | — |
| 14 | Install, attempt 2 | same | web CrashLoopBackOff: `Dirty database version 5`; migration 5 `ALTER … ON CLUSTER` hit `UNKNOWN_TABLE` on replicas 1, 2; CR `Ready=True` 17:52:29 with one replica, replicas 1, 2 ready and `SchemaInSync` 17:52:56, migrations 17:52:53–55 | — |
| 15 | Reset | `helm uninstall`, PVCs deleted, PostgreSQL database `langfuse` recreated, Blob container emptied | clean state | — |
| 16 | Install, attempt 3 | `02-install.sh` waiting for `readyReplicas=3` and `SchemaInSync` | step 1 +54 s, step 2 +159 s, done +161 s; **2 min 53 s**; exit 0 | 50 |
| 17 | Checks, run 1 | `jump/03-checks.sh` | Redis wiring FAIL (the check read REDIS_HOST/REDIS_PORT; the chart sets REDIS_CONNECTION_STRING), then aborted at the Blob check (`az storage blob` argument order) — check bugs, fixed | — |
| 18 | Checks, run 2 | same | 28 of 28 PASS, 1 min 5 s | — |
| 19 | Finding: Pending worker | `kubectl get pods` | worker 2 Pending 5 min 40 s: `3 Insufficient cpu`; app node allocatable 3,860m, ≈1,025m free after DaemonSets + Keeper + one 2-CPU pod | 64 (before the swap, superseded) |
| 20 | Pool swap | `nodepool add app8` 3 × D8s_v5; `nodepool delete app` | 102 s; 158 s; health via internal ingress every 2 s: 79 probes, 0 non-200; all pods on app8 | 65, 67 |
| 21 | Capacity at HPA max | HPA min = max (web 4, worker 6) for 150 s, then back to 2/2 | 9 Running, 1 Pending; nodes 88–89 % CPU requested | 66 |
| 22 | Check selector bug | `app.kubernetes.io/name in (web,worker)` matched no pod (also in langfuse-k8s/03-checks.sh) | fixed to `app in (web,worker)`; new check "web + worker pods at the HPA minimum: 4 Running" | — |
| 23 | Checks, run 3 | same | 28 PASS, 1 FAIL: raw event in Blob "none of 0" (window started at the send on the VM clock; the blob existed) — window widened to 2 min | — |
| 24 | Checks, runs 4 and 5 | same | **29 of 29 PASS** twice: 54 s, 1 min 3 s | 60, 61, 62, 64 |
| 25 | UI | SSH tunnel + `kubectl port-forward svc/langfuse-web 13001:3000`; sign in as the headless-init user | projects, 4 check traces, trace 2f9657add5… detail | 70–73 |
| 26 | Resources | `az resource list` | 25 resources in the group, pools system / app8 / clickhouse | 80, 81 |
| 27 | Teardown | `az group delete -n rg-langfuse-aks-lab --yes` | 613 s; the group and the AKS node resource group gone, no resource left with tag `purpose=langfuse-aks-lab` | — |
