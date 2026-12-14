# Langfuse on managed Kubernetes (AKS, EKS, GKE): Helm values with room to spare, verified on kind

[English](#english) | [한국어](#한국어)

---

## English

**Verified end to end on 2026-11-04** with the official chart **langfuse 2.2.1** (Langfuse 4.70.1, ClickHouse 26.8.36.3), clickhouse-operator 0.0.8 and cert-manager v1.20.2, from a deleted kind cluster with a staged first install (kind 0.33.0, Kubernetes v1.37.0; Docker 29.9.2 with 12 CPU / 16 GiB): [03-checks.sh](03-checks.sh) passed 19 checks on `values-base.yaml` + the kind overlay, and [04-render-clouds.sh](04-render-clouds.sh) 42 (14 per cloud) on `values-base.yaml` + each cloud file. On 2026-11-03 an injected fault (ClickHouse replicas 3 → 2) failed the render check. **Not run on AKS, EKS or GKE**, nor against their managed services (no spending): each cloud file is rendered and validated against a real Kubernetes API. The same day the install also ran entirely from a private registry that needs a login, with the nodes cut off from public registries ([below](#install-from-a-private-registry-a-regulated-customer-on-aks--acr)).

**2026-12-03:** chart **langfuse 2.3.2** (Langfuse 4.88.0) installed the same way, with every image delivered as a file and pushed from a jump host with no internet. 03-checks.sh passed 19, 06-private-registry-checks.sh 7. Digests survive `docker save`/`load` only when both Dockers use the containerd image store, and skopeo `oci-archive` keeps them only with `--preserve-digests` ([Images delivered as files](#images-delivered-as-files)).

**2026-12-14:** chart **langfuse 2.4.0** (Langfuse 4.94.0) installed from the public registries with the same values and pins (ClickHouse 26.8.36.3, clickhouse-operator 0.0.8, cert-manager v1.20.2; kind 0.33.0, Kubernetes v1.37.0, Docker 29.10.1 with 12 CPU / 16 GiB, arm64 nodes). The staged first install took 3 min 28 s. 03-checks.sh passed 19, [08-backup-restore.sh](08-backup-restore.sh) restored 1,303 rows on all 3 replicas, and 03-checks.sh passed 19 again on the restored database. Against 2.3.2 the render differs only in the Langfuse tag and in `automountServiceAccountToken: false` on web, worker and their service account. **Not run on 2.4.0:** the private registry (05, 06), images delivered as files (07), the dev-size install and AKS ([results/chart-2.4.0/](results/chart-2.4.0/run.md)).

**Run on AKS on 2026-12-03** (later, chart 2.3.2): `values-base.yaml` + `values-aks.yaml` on a private AKS cluster with Azure Database for PostgreSQL, Azure Managed Redis and Blob over private endpoints, every image from ACR after a delivery as files; 29 of 29 checks. It changed the app pool to 3 × 8 vCPU and the first-install wait ([langfuse-aks](../langfuse-aks/README.md)). EKS and GKE remain render-only.

AKS, EKS and GKE differ only in a few places: the storage class, the ingress, the managed Postgres, Redis and object storage, and how pods get cloud credentials. So the sizing lives in one file and each cloud adds a short one:

```
values-base.yaml    sizing, node placement, HPA/PDB, ClickHouse 1 shard × 3 replicas + Keeper 3
values-aks.yaml     managed-csi-premium · app routing ingress · Flexible Server · Azure Managed Redis · Blob
values-eks.yaml     gp3 (storageclass-eks.yaml) · ALB · RDS · ElastiCache · S3 via IAM role
values-gke.yaml     premium-rwo · GKE Ingress · Cloud SQL · Memorystore · GCS via Workload Identity
```

### Sizing (values-base.yaml)

| Component | Count | Each (requests) | Where | Documented minimum |
|---|---|---|---|---|
| Langfuse web | 2 (HPA 2–4) | 2 CPU / 4 GiB | `workload=app` | 2 CPU / 4 GiB |
| Langfuse worker | 2 (HPA 2–6) | 2 CPU / 4 GiB | `workload=app` | 2 CPU / 4 GiB |
| ClickHouse | 1 shard × 3 replicas | 6 CPU / 24 GiB (limit 26 GiB), 1,850 GiB SSD (30 days, [below](#clickhouse-disk)) | `workload=clickhouse`, 1 per node | 2 CPU / 8 GiB; 16 GiB+ for larger deployments |
| ClickHouse Keeper | 3 | 0.5 CPU / 1 GiB, 20 GiB | `workload=app`, spread | — |
| PostgreSQL | managed, HA | 2 vCPU / 8 GiB | cloud service | 2 CPU / 4 GiB |
| Redis | managed, non-clustered, `noeviction` | ~4 GiB | cloud service | 1 CPU / 1.5 GiB |
| Object storage | one bucket / container | — | cloud service | — |

Node pools, the same on every cloud: `workload=app`, 3 × 8 vCPU / 32 GiB (changed 2026-12-03, below); `workload=clickhouse`, 3 × 8 vCPU / 32 GiB with the taint `dedicated=clickhouse:NoSchedule`, one ClickHouse replica each (required anti-affinity). Each cloud's built-in pool label is different, so the values use this custom label; set it and the taint when creating the pools (AKS `az aks nodepool add --labels --node-taints`, EKS managed node group labels and taints, GKE node pool label and `--node-taints`).

**The app pool was 3 × 4 vCPU / 16 GiB until 2026-12-03; on AKS that was too small** ([langfuse-aks](../langfuse-aks/README.md#app-pool-3--4-vcpu-is-too-small), measured): a 4 vCPU node has ~3.86 CPU allocatable, and after the DaemonSets (~0.34), one Keeper (0.5) and one 2-CPU web or worker pod, no second 2-CPU pod fits. Three such nodes hold 3 of the 4 pods at the HPA minimum; one stays Pending and the HPA cannot scale out. 3 × D8s_v5 holds all four, and 9 of the 10 at the HPA maximum. kind did not show it: its nodes had no CPU limit, and the placement check in [03-checks.sh](03-checks.sh) selected no web/worker pods (fixed to `app in (web,worker)`; kind not re-run).

Why these numbers:
- **The room goes to ClickHouse.** UI queries, dashboards and evaluations all land there, and the Langfuse docs say ClickHouse scales vertically: more memory gives faster answers.
- **Web and worker stay at the documented minimum and scale out.** The docs scale workers when a 2-CPU container passes 50% CPU (or on the ingestion queue depth). The HPA needs metrics-server; on kind, which has none, it shows `<unknown>`.
- **One shard, three replicas.** Langfuse does not support a multi-shard cluster ("Today, Langfuse does not support a multi-shard cluster"), and recommends at least 3 replicas for production. The replica count is hard to change later. Every replica holds a full copy: total disk = 3 × per-replica size.
- **Postgres and Redis are small.** Traces go to ClickHouse; Postgres holds users, settings, prompts and the audit log, Redis the queue and cache.

### ClickHouse disk

Disk is sized by retention, not by load. Test 07 of [langfuse-ops-checks](../langfuse-ops-checks/README.md#07--clickhouse-resources-per-tier) (2026-11-04, laptop, Langfuse 4.56.0, ClickHouse 26.8.22.13; 4 observations per trace of 10 KB in + 1 KB out) measured **~2.0 KB on disk per observation, per replica**: 10.6 / 21.7 / 43.1 GiB per day at 1,000 / 2,000 / 4,000 traces/min. CPU and memory of the sizes above held with room in the same test; the disk did not: the earlier default of 512 GiB holds ~8 days at 4,000 traces/min.

Per replica = GiB per day × retention days ÷ 0.7 (30 % kept free for merges). `values-base.yaml` sets **30 days at 4,000 traces/min: 1,850 GiB**. Total = 3 × per replica.

| Traces/min | GiB per day | 7 days | 30 days | 90 days |
|---|---|---|---|---|
| 1,000 | 10.6 | 106 GiB | 454 GiB | 1,363 GiB |
| 2,000 | 21.7 | 217 GiB | 930 GiB | 2,790 GiB |
| 4,000 | 43.1 | 431 GiB | 1,847 GiB | 5,541 GiB |

- **Another retention or rate:** set `clickhouse.cluster.storage.size` in a file layered after `values-base.yaml`, from the table or the formula.
- **Payload changes it:** 2.0 KB is for 11 KB observations; smaller prompts need proportionally less. Re-measure GiB per day on PoC data.
- **Growing after install was not tested.** The EKS class here sets `allowVolumeExpansion: true`; check the AKS and GKE built-in classes with `kubectl get storageclass`. Whether clickhouse-operator 0.0.8 resizes existing PVCs when the value changes was not checked; volumes cannot shrink.
- **Blob storage** keeps the raw OTLP JSON in addition and is not sized here.

### What each cloud file sets

| | AKS | EKS | GKE |
|---|---|---|---|
| Storage class | `managed-csi-premium` (built-in) | `langfuse-gp3`, from [storageclass-eks.yaml](storageclass-eks.yaml) (EBS CSI driver; Auto Mode uses `ebs.csi.eks.amazonaws.com`) | `premium-rwo` (built-in SSD PD) |
| Ingress | `ingressClassName: webapprouting.kubernetes.azure.com` (app routing add-on) | annotation `kubernetes.io/ingress.class: alb`, IP targets, TLS at the ALB (ACM) | annotation `kubernetes.io/ingress.class: gce`; GKE does not accept `ingressClassName` |
| Postgres | Flexible Server, `sslmode=require` | RDS / Aurora PostgreSQL, `sslmode=require` | Cloud SQL private IP, `sslmode=require` |
| Redis | Azure Managed Redis, TLS on 10000 | ElastiCache, in-transit encryption, 6379 (Langfuse's ElastiCache example) | Memorystore, in-transit encryption on 6378 with the instance's server CA mounted |
| Objects | Blob Storage, storage account key; create the container first | S3, IAM role on the service account (IRSA or Pod Identity), no keys | GCS, Workload Identity (the chart falls back to the pod's service account) |

Vendor facts read on 2026-11-04 from the AKS, EKS, GKE and Memorystore docs; the ElastiCache port is from the Langfuse docs' example, not an AWS page.

### Install (any of the three)

Once per cluster: cert-manager and the ClickHouse operator.

```bash
helm install cert-manager oci://quay.io/jetstack/charts/cert-manager --version v1.20.2 \
  --namespace cert-manager --create-namespace --set crds.enabled=true
helm install clickhouse-operator oci://ghcr.io/clickhouse/clickhouse-operator-helm --version 0.0.8 \
  --namespace clickhouse-operator --create-namespace
```

Then the two node pools, the managed services, the `langfuse` Secret ([secret-example.yaml](secret-example.yaml)), on EKS `kubectl apply -f storageclass-eks.yaml`, on GKE the `memorystore-ca` Secret, and the chart in three steps the first time (later upgrades are one `helm upgrade`):

```bash
CLOUD=aks   # or eks, gke
H="helm upgrade --install langfuse langfuse/langfuse --version 2.2.1 -n langfuse -f values-base.yaml -f values-$CLOUD.yaml"
ZERO="--set langfuse.web.replicas=null --set langfuse.worker.replicas=null --set langfuse.web.hpa.enabled=false --set langfuse.worker.hpa.enabled=false"
$H $ZERO --set langfuse.replicas=0      # 1. ClickHouse and Keeper only
kubectl -n langfuse wait --for=condition=Ready keepercluster/langfuse clickhousecluster/langfuse --timeout=15m
$H $ZERO --set langfuse.replicas=1      # 2. one web pod runs the ClickHouse migrations
kubectl -n langfuse rollout status deploy/langfuse-web --timeout=15m
$H                                      # 3. full values
```

### Run the local verification

```bash
cd labs/v4/langfuse-k8s
./01-kind-up.sh         # kind cluster shaped like the node pools, cert-manager, operator, stand-ins, Secrets
./02-install.sh         # values-base.yaml + values-kind.yaml, staged first install
./03-checks.sh          # placement, wiring, data path, failover (19 checks)
./04-render-clouds.sh   # base + each cloud file: render, server-side dry run, field checks (42 checks)
./99-down.sh            # delete the kind cluster
```

Needs `kind`, `kubectl`, `helm`, `jq`, `openssl`, `uv`. The langfuse-hols compose stack uses ports and memory too; stop it first. Stand-ins on kind ([standins.yaml](standins.yaml)): Postgres 17.11, Redis 7.2.16, and Azurite 3.37.0 for object storage through the chart's Azure Blob path, with the account key generated per run.

### What the checks found

`03-checks.sh` (2026-11-04): 19 PASS
- **Placement:** the three ClickHouse replicas on three different `clickhouse` nodes; web, worker and Keeper on `app`; ClickHouseCluster and KeeperCluster 3/3 ready; HPA 2–4 and 2–6; four PDBs (web and worker from the chart, ClickHouse and Keeper from the operator).
- **Cluster:** `default` is 1 shard, 3 replicas; `events_full`, `events_core` and `scores` are `ReplicatedReplacingMergeTree`.
- **Wiring:** `CLICKHOUSE_CLUSTER_ENABLED=true`, Postgres and Redis at the stand-ins, object storage through the Azure Blob interface.
- **Data path:** a trace sent through the public API is read back, its row is on all three replicas, its raw event in the Blob container, the project in Postgres.
- **Failover:** with one ClickHouse replica deleted, a new trace is ingested and read back, and the replica returns with that row. With one Keeper deleted, the same.

`04-render-clouds.sh` (2026-11-05, re-run after the disk change; the 2026-11-04 run with 512 GiB also passed 42): 42 PASS, 14 per cloud. For each of AKS, EKS and GKE the rendered objects are accepted by the kind API in a server-side dry run (the EKS run includes the gp3 StorageClass), the base values come through unchanged (web and worker 2 CPU / 4 GiB on `app` with replicas owned by the HPA, liveness delay 300 s, ClickHouse 3 replicas × 6 CPU / 24 GiB / 1,850 GiB on the tainted pool, Keeper 3, cluster mode on), and the cloud file's choices land as intended: storage class, ingress class or annotation, `rediss://` port (10000, 6379, 6378 with the CA path on GKE), object storage interface with a static key only on AKS, and the workload identity annotation on EKS and GKE.

### Things worth knowing

- **Create the bucket or container beforehand.** The chart docs say Langfuse attempts to create a missing container; Langfuse 4.70.1 did not (Azure Blob path, 2026-11-03): every event PUT got 404 and OTLP ingestion answered HTTP 500 (`Failed to upload JSON to Azure Blob Storage`). [01-kind-up.sh](01-kind-up.sh) creates it, as IaC would.
- **Give the first start time to migrate.** Two first installs ended with `Dirty database version 5`: the migration state was left half-applied, and web restarted forever. The pod events show why: `Container langfuse-web failed liveness probe, will be restarted`. A first start applies 461 Postgres migrations and then the ClickHouse ones on three replicas, longer than the chart's default liveness window (20 s + 3 × 10 s, and no startup probe for web). `values-base.yaml` sets `livenessProbe.initialDelaySeconds: 300`, and [02-install.sh](02-install.sh) stages a first install: data stores first until the `ClickHouseCluster` and `KeeperCluster` Ready conditions (ClickHouse restarts a few times with a Keeper coordination error, exit 231, until Keeper is up), then one web pod for the migrations, then the full values.
- **Anti-affinity needs the operator's label.** clickhouse-operator 0.0.8 labels pods `clickhouse.com/role=clickhouse-server` (and `clickhouse-keeper`); the values use it.
- **With HPA on, the chart omits `spec.replicas`.** The HPA minimum (2) is the floor.
- **On EKS the Redis user is `default`.** The chart builds `rediss://default:…@…:6379` from the base; ElastiCache AUTH-token mode takes it. Azure Managed Redis and Memorystore use the key alone (`username: null`).
- **Azurite only:** in-cluster hostnames need `--disableProductStyleUrl`, or Azurite reads `azurite.standins…` as `<account>.<host>` and answers 400.
- **Langfuse version:** the chart runs Langfuse 4.70.1, newer than the compose labs' pin (4.56.0).

### Not run

- AKS, EKS and GKE clusters and their managed services, ingress controllers, load balancers and disks (checked only as rendered fields against the Kubernetes API).
- Workload identity (IRSA, Pod Identity, GKE Workload Identity) against real cloud IAM, and Memorystore's CA.
- Load: no throughput or latency measured; the sizing follows the docs' minimums plus room, not a benchmark.
- Disk on a cloud: 1,850 GiB rests on 07's laptop measurement with 11 KB observations ([ClickHouse disk](#clickhouse-disk)); re-measure GiB per day on PoC data.
- Private registry: ACR, `az acr import`, `az aks update --attach-acr`, ACR anonymous-pull settings, ACR cache rules, Azure Firewall egress and network-isolated AKS (described from the docs); the bundled sub-charts behind a private registry (render only); finishing an image bump after mirroring it (Docker Hub limit); a fault injected into 06-private-registry-checks.sh (a public-image pod among the lab's pods): the kind API stopped answering (etcd timeouts) once other projects' containers started on the same Docker VM, at about 14:40 UTC. Its negatives so far are the three pull controls in 05 and the stalled 4.71.0 rollout.

### Install from a private registry (a regulated customer on AKS + ACR)

**Verified on kind on 2026-11-04:** the same install, with every image and every chart from a private registry that needs a login, and nodes that cannot pull from anywhere else. [05-private-registry.sh](05-private-registry.sh) passed 6 checks, [03-checks.sh](03-checks.sh) 19, [06-private-registry-checks.sh](06-private-registry-checks.sh) 7. Conditions: chart langfuse 2.2.1, cert-manager v1.20.2, clickhouse-operator-helm 0.0.8; registry `registry:2.8.3` with htpasswd and TLS from a lab CA; crane v0.20.3; kind 0.33.0 (Kubernetes v1.37.0, containerd 2.3.4); Docker 29.9.2 with 12 CPU / 16 GiB, shared with another compose stack and other projects' containers (their CPU use may lengthen the times). Times: 05 12 min 23 s (mostly mirroring 4.0 GB, every platform), 01 3 min 16 s, 02 4 min 26 s, 03 36 s. **Azure itself was not run** (no spending): ACR, `az acr import` and `--attach-acr` are described from the Azure docs below.

```bash
cd labs/v4/langfuse-k8s
./05-private-registry.sh                 # CA, registry, mirror, kind cluster with locked nodes, pull Secret, controls
PRIVATE_REGISTRY=1 ./01-kind-up.sh       # cert-manager, operator, stand-ins: charts and images from the registry
PRIVATE_REGISTRY=1 ./02-install.sh       # oci://…/charts/langfuse + values-private-registry.yaml
./03-checks.sh                           # the same 19 checks
./06-private-registry-checks.sh          # nothing came from outside the registry
./99-down.sh; docker rm -f langfuse-k8s-registry; docker volume rm langfuse-k8s-registry-data
```

**How it is shaped.** `registry:2` stands for ACR: it runs on the kind Docker network as `privreg.lab.test:443` (the helm client reaches it as `localhost:5443`), answers 401 without the htpasswd user, and its certificate is signed by a CA made per run. Images are mirrored to `<registry>/<source reference>`, the source host kept as the first path segment (`privreg.lab.test/docker.io/clickhouse/clickhouse-server:26.8.36.3`), with every platform, so the digest stays the source's. On every node containerd reads `/etc/containerd/certs.d`: `_default` and docker.io, ghcr.io, quay.io, registry.k8s.io, mcr.microsoft.com, docker.langfuse.com and gcr.io point at a dead endpoint (`127.0.0.1:9`); only `privreg.lab.test` has a real host, trusted through the lab CA. A missed image therefore fails with ImagePullBackOff instead of coming from the internet. The pull Secret `regcred` (`kubernetes.io/dockerconfigjson`) is created in every namespace that pulls.

**The image list (14 images, 3 charts).** From `helm template` with this lab's values, the two prerequisite charts, [standins.yaml](standins.yaml) and [01-kind-up.sh](01-kind-up.sh); the list with its sources is [private-registry-images.txt](private-registry-images.txt). Digests are the index (multi-platform) digests on 2026-11-04, the same in the source and the mirror:

| Source reference (image unless marked) | Used by | Digest (source = mirror) |
|---|---|---|
| `docker.langfuse.com/langfuse/langfuse:4.70.1` | langfuse-web (chart); blob-init pod (01-kind-up.sh) | `sha256:71b04842ecff8fe0dd15c7bbb1acd6e0555735e393a8108c43feb4b8d0adf9e6` |
| `docker.langfuse.com/langfuse/langfuse-worker:4.70.1` | langfuse-worker (chart) | `sha256:3976a73de84a29999ff4573398e240127b8a92012421ce5eec61cd57f087d8ca` |
| `docker.io/clickhouse/clickhouse-server:26.8.36.3` | ClickHouseCluster CR (chart) → operator → StatefulSets, version-probe Job | `sha256:d426d2f612e1e189c90f9a3f8dcd85a03c6851273833817a296bb327e63aa7a7` |
| `docker.io/clickhouse/clickhouse-keeper:26.8.36.3` | KeeperCluster CR (chart) → operator → StatefulSets | `sha256:a847f2f30ac6950828d6f2413828adeeee4c9d261cb88f88eb6f1606a5f5a062` |
| `ghcr.io/clickhouse/clickhouse-operator:v0.0.8` | clickhouse-operator chart | `sha256:80ff894a42fbc34fc40016776a5ba340b126b2ff408011a0af375d18c0dc8e44` |
| `quay.io/jetstack/cert-manager-controller:v1.20.2` | cert-manager chart | `sha256:fe0623d7d04a382c888f03343a3a2da716e0d96ad3d5d790c0ebcbcb2a4329a5` |
| `quay.io/jetstack/cert-manager-webhook:v1.20.2` | cert-manager chart | `sha256:baf651128b9f05c426cbd5e60e2036bf382c99ca270f49d0757d6f7d2452f4e5` |
| `quay.io/jetstack/cert-manager-cainjector:v1.20.2` | cert-manager chart | `sha256:6f5a644135887b2aa7d5cc145072fa56421560e3586ff1f184358022d490f4e1` |
| `quay.io/jetstack/cert-manager-startupapicheck:v1.20.2` | cert-manager chart, post-install hook Job | `sha256:4e2a69b4a0cc9627905bbeecf720f95d5153ca39cacdab923d2748e73556792b` |
| `quay.io/jetstack/cert-manager-acmesolver:v1.20.2` | cert-manager controller argument (pulled only for ACME HTTP-01) | `sha256:cfa55e9c3dcfc6a3cba97575748c1549b04a30fd14d88a2fcb9e2dddef415e2f` |
| `docker.io/postgres:17.11` | stand-in (standins.yaml) | `sha256:3b0cda93be7c8dba2ed484d19393d93845dc3dafb88973e248ba8e6d99d784e1` |
| `docker.io/redis:7.2.16` | stand-in (standins.yaml) | `sha256:1009f15ccd9ed271996d1c65745a1ab1dadedea188feb3f1ab938602a32e50a3` |
| `mcr.microsoft.com/azure-storage/azurite:3.37.0` | stand-in (standins.yaml) | `sha256:830430c1da1a2d537e08f3e6764dd1f5ae00cf0346bcaf625b968ec3f0971fd5` |
| `docker.io/library/busybox:1.37.0` | pull controls in 05-private-registry.sh only | `sha256:a7dbc319b1438115a207e11930dc4bb3e643dcb3ec0bdd694bb36cd8fad289ec` |
| chart `oci://quay.io/jetstack/charts/cert-manager:v1.20.2` | 01-kind-up.sh | `sha256:294a761ca972ea11ae79b9219960ca13a5337a1cbb550604c151586d266159eb` |
| chart `oci://ghcr.io/clickhouse/clickhouse-operator-helm:0.0.8` | 01-kind-up.sh | `sha256:61d97bb43a16859f485af1099251fc591b527a4c01013e6de355be11a80fbc9c` |
| langfuse chart 2.2.1 (classic Helm repository) | 02-install.sh: pushed as `oci://<registry>/charts/langfuse`; new OCI digest | `sha256:94bdf57a8f4c24db0b173c837be7c56c498ed4dfe1fdb6b1de79b255a0c49bff` (tgz `sha256:9ddb410ffe22a2cba3fc95c9e8fa7e0e85e3467fe5d4cd9386f8d5b7c32a12c3`) |

The langfuse chart renders no init containers and no hooks for these values; cert-manager renders one hook Job (startupapicheck). kind's own system images (kube-*, etcd, coredns, kindnetd, local-path-provisioner, pause) are preloaded in the node image and never pulled; on AKS the platform pulls its system images itself (see below).

**The values keys that were needed.**

| Chart | Keys | Notes |
|---|---|---|
| langfuse 2.2.1 ([values-private-registry.yaml](values-private-registry.yaml)) | `langfuse.web.image.repository`, `langfuse.worker.image.repository`, `clickhouse.cluster.image.repository`, `clickhouse.keeper.image.repository`; `langfuse.image.pullSecrets`, `clickhouse.cluster.image.pullSecrets`, `clickhouse.keeper.image.pullSecrets` | four repositories with the registry host in them, three pull-Secret keys |
| cert-manager v1.20.2 | `imageRegistry=privreg.lab.test/quay.io` (with the default `imageNamespace: jetstack`), `global.imagePullSecrets[0].name=regcred` | covers controller, webhook, cainjector, the startupapicheck hook and the acmesolver argument |
| clickhouse-operator-helm 0.0.8 | `global.imageRegistry=privreg.lab.test`, `manager.imagePullSecrets[0].name=regcred` | the prefix goes before the whole repository: `…/ghcr.io/clickhouse/clickhouse-operator` |
| stand-ins, blob-init pod | the image prefix, and `imagePullSecrets` on the namespace's default ServiceAccount | not charts |

**Where a global setting was not honoured, and the workaround.**

- **The langfuse chart has no `global.imageRegistry` and no global pull Secret.** In 2.2.1 the only `global` values are the sub-charts'. Set alone, `global.imageRegistry` leaves web, worker, ClickHouse and Keeper on their public references (render, 2026-11-04). Workaround: the four `repository` keys with the registry host in them, and the three `pullSecrets` keys ([values-private-registry.yaml](values-private-registry.yaml)).
- **ClickHouse and Keeper default to a repository with no host** (`clickhouse/clickhouse-server`), which containerd reads as Docker Hub. The operator takes the repository as given: with `privreg.lab.test/docker.io/clickhouse/clickhouse-server` the three servers, the three Keepers and the operator's own `langfuse-clickhouse-version-probe-*` Job all pulled from the registry with the CR's pull Secret. That Job is created by the operator at run time, so `helm template` does not show it; it reuses the CR's image and `imagePullSecrets`.
- **The sub-charts disagree** (off in this lab; render only). valkey and seaweedfs honour `global.imageRegistry` and `global.imagePullSecrets`, the seaweedfs bucket hook too. The postgres sub-chart (groundhog2k 1.6.3) ignores both: use `postgresql.image.registry` and `postgresql.imagePullSecrets`. valkey's `helm test` pod has no `imagePullSecrets`, so `helm test` cannot pull behind a pull Secret (it can with `--attach-acr`).
- **No Bitnami images.** Chart 2.2.1 has no Bitnami sub-chart (postgres is groundhog2k, Redis is valkey, object storage is seaweedfs, ClickHouse comes from the operator), so the Bitnami catalog move to `bitnamilegacy` does not affect it.
- **The prerequisites prefix differently.** cert-manager's `imageRegistry` replaces `quay.io` (a path is allowed); clickhouse-operator's `global.imageRegistry` is put in front of the whole `ghcr.io/clickhouse/clickhouse-operator`. Mirroring under the source host serves both; a flat layout would need `manager.image.repository` for the operator.
- **Web and worker pull with `imagePullPolicy: Always` by default.** Every pod start (restart, HPA scale-out, node drain) asks the registry, so a registry outage stops new pods. `langfuse.image.pullPolicy: IfNotPresent` with tags you never overwrite avoids that; the lab keeps the default.
- **Docker Hub limits the mirror step, not the cluster.** Mirroring one more tag at 14:33 UTC (after this run's copies) got `429 TOOMANYREQUESTS` from docker.langfuse.com, which serves from Docker Hub. Mirror with a Docker Hub login (`crane auth login`, `az acr import --username/--password`).
- **kind only: containerd reads `certs.d` only if the cluster was created with `config_path`.** The kind 0.33 node image leaves it empty, so 05-private-registry.sh creates the cluster with that patch and refuses an existing cluster without it.

**Upgrade path (an image or chart bump; a CVE patch is the same).**

1. Render the new version with your values and list its images: `helm template … | grep -E 'image:|repository:|tag:'`, plus the operator CRs' `repository`/`tag`. Compare with [private-registry-images.txt](private-registry-images.txt); only new references need mirroring. A patch that changes one tag (say ClickHouse 26.8.36.3 → a newer 26.8 build) is one line.
2. Mirror the new references, keeping digests: `crane cp <src> <registry>/<src>`, or on ACR `az acr import --name <acr> --source <src> --image <src path>:<tag>` (not run). A new chart version: `helm pull` + `helm push` for langfuse (a classic repository), `crane cp`/`az acr import` for the OCI charts.
3. Change the pin: `--version` of the chart, or the tag key (`langfuse.image.tag`, `clickhouse.cluster.image.tag`, `clickhouse.keeper.image.tag`), and `helm upgrade` with the same values.
4. Run `06-private-registry-checks.sh` (or its idea: every `imageID` from the registry and equal to the source digest). A reference you missed does not slip through: the nodes cannot reach the source, so the pod stays in ImagePullBackOff and the rollout stops with the old pods still serving.
5. Keep the old tags in the registry until the rollback window is over.

Measured 2026-11-04 (same conditions): `langfuse.worker.image.tag=4.71.0` set without mirroring that tag. The new worker pod stayed in ErrImagePull (`NotFound` from `privreg.lab.test`, nothing tried elsewhere), the rollout stopped at 1 of 2 updated, and the two 4.70.1 workers kept serving; `helm rollback` restored the release. The second half (mirror 4.71.0, the rollout finishes) was **not run**: that mirror hit the Docker Hub limit (below).

**On AKS + ACR (from the Azure docs, not run).**
- `az acr import --name <acr> --source docker.io/clickhouse/clickhouse-server:26.8.36.3 --image docker.io/clickhouse/clickhouse-server:26.8.36.3` copies a multi-arch image server side, keeping the digest; Docker Hub sources take `--username/--password` against rate limits. ACR cache rules (pull-through cache) are the alternative to importing.
- `az aks update -n <aks> -g <rg> --attach-acr <acr>` gives the kubelet identity AcrPull; the nodes then pull without any `imagePullSecrets`, and the pullSecrets lines in the values can go. With a token or service principal instead, they stay, as on kind.
- ACR does not allow anonymous pull unless `az acr update --anonymous-pull-enabled true` is set (Standard and Premium); off is the default, which is what `registry:2` with htpasswd stands for here.
- Helm charts in ACR are OCI artifacts: `helm registry login <acr>.azurecr.io` (token from `az acr login --name <acr> --expose-token`), `helm push langfuse-2.2.1.tgz oci://<acr>.azurecr.io/charts`, `helm install langfuse oci://<acr>.azurecr.io/charts/langfuse --version 2.2.1`.
- Blocking public registries on AKS is egress control (Azure Firewall or a UDR), not containerd config. AKS still needs `mcr.microsoft.com` for its own system images, unless the cluster is network isolated, where they come from a private ACR cache.

### Images delivered as files

**Measured on kind on 2026-12-03.** This is the case where nobody on the customer side can pull from a public registry. Images reach a jump host as files; someone loads them there and pushes them to the private registry (ACR). Versions: chart **langfuse 2.3.2** (Langfuse 4.88.0, the chart's default), ClickHouse 26.8.36.3, clickhouse-operator-helm 0.0.8 and cert-manager v1.20.2. The images are the 14 of [private-registry-images-2.3.2.txt](private-registry-images-2.3.2.txt), **linux/amd64 only**.

[07-offline-files.sh](07-offline-files.sh) runs both sides. On a sender with internet it exports the images five ways. On the receiver (`05-private-registry.sh` with `OFFLINE_FILES=1` calls it) it checks each file's sha256, loads and pushes from a jump host with no internet, and compares digests. The install then ran from those pushed images with the nodes locked:
- 05: 6 PASS, including 07's receive half: 10 PASS
- [03-checks.sh](03-checks.sh): 19 PASS
- [06-private-registry-checks.sh](06-private-registry-checks.sh): 7 PASS

Every pod's imageID is `privreg.lab.test/…@<source amd64 digest>`. The step log, with one screenshot per step, is [results/offline-files/steps.md](results/offline-files/steps.md).

Conditions:
- **Host:** Docker Desktop 29.10.1 (12 CPU / 16 GiB) on an Apple-silicon Mac.
- **Senders and jump hosts:** each an empty `docker:29-dind` daemon (29.10.1). One runs the containerd image store, the other the classic overlay2 store.
- **Tools:** skopeo 1.24.1; `registry:2.8.3` with htpasswd and TLS; kind 0.33.0 (Kubernetes v1.37.0, containerd 2.3.4).
- **No internet on the jump hosts:** they sit on an `--internal` Docker network whose only other member is the registry. DNS for registry-1.docker.io fails, 1.1.1.1 is unreachable, and the registry answers 401.
- **Emulation:** the kind nodes are arm64, so the amd64 images ran through Docker Desktop's x86-64 emulation (`uname -m` is `x86_64` in the pods). AKS amd64 nodes need none.

Times:
- Export: 18 min 25 s for four sets, plus 4 min 59 s for the fifth. These follow this connection's download speed.
- Receive: 4 min 28 s for the whole 05 run.
- Install: 01 took 43 s, 02 1 min 40 s, 03 58 s.

```bash
cd labs/v4/langfuse-k8s
./07-offline-files.sh export                                  # sender (internet): files + SHA256SUMS in .offline-files/
OFFLINE_FILES=1 CHART_VERSION=2.3.2 ./05-private-registry.sh  # receiver: sha256, load/copy + push from a jump host; charts; locked nodes
PRIVATE_REGISTRY=1 CHART_VERSION=2.3.2 ./01-kind-up.sh
PRIVATE_REGISTRY=1 CHART_VERSION=2.3.2 ./02-install.sh
./03-checks.sh; ./06-private-registry-checks.sh
./99-down.sh; ./07-offline-files.sh clean; docker rm -f langfuse-k8s-registry; docker volume rm langfuse-k8s-registry-data
```

**Digests per method.** The comparison is against the source's linux/amd64 **platform manifest** digest. That is not the index digest: it is the linux/amd64 entry of `skopeo inspect --raw` on the index. Each method moved the same 14 images.

| Method | Sender → jump host | Manifest digest kept | Config digest same | `rootfs.diff_ids` same | Pushed manifest |
|---|---|---|---|---|---|
| `docker pull --platform linux/amd64` + `docker save --platform linux/amd64` → `docker load` + `docker tag` + `docker push` | containerd store → containerd store | **14 / 14** | 14 / 14 | 14 / 14 | as the source (8 Docker v2, 6 OCI) |
| the same | containerd → classic | 0 / 14 | 14 / 14 | 14 / 14 | 14 Docker v2, layers recompressed |
| the same | classic → containerd | 0 / 14 | 14 / 14 | 14 / 14 | 14 OCI |
| the same | classic → classic | 0 / 14 | 14 / 14 | 14 / 14 | 14 Docker v2, layers recompressed |
| `skopeo copy --override-os linux --override-arch amd64 docker://… oci-archive:…`, then `skopeo copy oci-archive:… docker://…` | no daemon | 6 / 14 | 6 / 14 | 14 / 14 | 14 OCI: the 8 Docker v2 sources were converted |
| the same with **`--preserve-digests`** on both copies | no daemon | **14 / 14** | 14 / 14 | 14 / 14 | as the source |
| `skopeo copy … docker-archive:…`, then `skopeo copy docker-archive:… docker://…` | no daemon | 0 / 14 | 14 / 14 | 14 / 14 | 14 Docker v2, layers recompressed |

**`docker save` / `load` keeps digests only when both Dockers use the containerd image store.** That store is the default on fresh Docker Engine 29 installs. A host upgraded from an older release usually keeps the classic store: look for `io.containerd.snapshotter.v1` in `docker info -f '{{.DriverStatus}}'`. With the classic store on either side, the push writes new manifests and new layer blobs, because the classic store keeps layers uncompressed and compresses them again on push. The image still runs the same: its config and layer contents are unchanged.

Plain `oci-archive` depends on the source manifest type. Langfuse web and worker, the five cert-manager images and Azurite are Docker v2 schema 2 on their registries, and skopeo writes them as OCI unless told `--preserve-digests`. The ClickHouse images, the operator, Postgres, Redis and busybox were OCI already and kept their digests.

On the sender, `docker image inspect .Id` shows the source index digest on the containerd store and the config digest on the classic store ([sender-image-ids.tsv](results/offline-files/sender-image-ids.tsv)). Neither is the platform digest the nodes pull.

**Sizes, MB (10⁶ bytes)**, per image: the amd64 download (config + compressed layers), then the file each method wrote. The skopeo oci-archive files are the same size with and without `--preserve-digests`. On the containerd store, `docker save` writes an OCI layout with the original compressed layers, plus the attestation manifest that some Docker Hub images carry. The classic store and docker-archive write uncompressed layers, about 3.2× bigger. File sha256s: [files.tsv](results/offline-files/files.tsv).

| Image (linux/amd64) | Source manifest | linux/amd64 platform digest | amd64 MB | docker save, containerd store | docker save, classic store | skopeo oci-archive | skopeo docker-archive |
|---|---|---|--:|--:|--:|--:|--:|
| `docker.langfuse.com/langfuse/langfuse:4.88.0` | Docker v2 | `sha256:c31fab4a6e27b6263ca6ae77b9644e95c2546ecaa53bcbc2dc5a79aa89f72c97` | 234.3 | 234.3 | 761.1 | 234.3 | 761.1 |
| `docker.langfuse.com/langfuse/langfuse-worker:4.88.0` | Docker v2 | `sha256:904542f18910625d2adcee1dfab1115853da030284cc085eae1ca419f6df4eb7` | 178.5 | 178.5 | 601.9 | 178.5 | 601.9 |
| `docker.io/clickhouse/clickhouse-server:26.8.36.3` | OCI | `sha256:0805f9f529673d2a68d1fb50dfef90f30f1710bb1b62d4c3f1d1a99d37459ecc` | 279.9 | 283.1 | 908.4 | 279.9 | 908.4 |
| `docker.io/clickhouse/clickhouse-keeper:26.8.36.3` | OCI | `sha256:13ffbc02f13166efb9168d0ae441b1d13c39b7a286027e9b83d59c31abf82cec` | 168.2 | 168.8 | 532.4 | 168.2 | 532.4 |
| `ghcr.io/clickhouse/clickhouse-operator:v0.0.8` | OCI | `sha256:5315c81a6570f4046f8651cc04b4851f6849d7bf12d6dd9759433b95124137c9` | 40.8 | 40.9 | 92.9 | 40.9 | 92.9 |
| `quay.io/jetstack/cert-manager-controller:v1.20.2` | Docker v2 | `sha256:b8ba5a5d5cd1d9fd8276e900e0a9173b5b8a57bb30a147cffb34b1d33c9b9ab0` | 23.6 | 23.6 | 82.6 | 23.6 | 82.6 |
| `quay.io/jetstack/cert-manager-webhook:v1.20.2` | Docker v2 | `sha256:2efc99557cf53745f06d9485d64974ab798339a4f08fce68453fff86f4f62792` | 19.5 | 19.5 | 67.2 | 19.5 | 67.2 |
| `quay.io/jetstack/cert-manager-cainjector:v1.20.2` | Docker v2 | `sha256:9459fdf3a31d38b8f482c3975babec3d6150e320998208052a0a751763f64dc7` | 16.4 | 16.4 | 57.5 | 16.4 | 57.5 |
| `quay.io/jetstack/cert-manager-startupapicheck:v1.20.2` | Docker v2 | `sha256:0839111a33ea8da166017acad85b15404197bb7e8f791e977474413f8c96cd5e` | 14.5 | 14.5 | 44.3 | 14.5 | 44.3 |
| `quay.io/jetstack/cert-manager-acmesolver:v1.20.2` | Docker v2 | `sha256:c391aa61f7fc5cef0315c30dbc9e228c92a75a8dc3d28d5f8bdfef3ea558196a` | 8.2 | 8.2 | 24.1 | 8.2 | 24.1 |
| `docker.io/postgres:17.11` | OCI | `sha256:996e9dc583ba9f0265a2c75547a9c95fb22c251e394749cab205a0a00e1856a1` | 161.4 | 167.2 | 461.2 | 161.4 | 461.2 |
| `docker.io/redis:7.2.16` | OCI | `sha256:7cd025cf5b832cc4780477f5bb22df4c90fc6c0e0aab775593c5147b7aed3fc1` | 43.2 | 45.6 | 115.6 | 43.2 | 115.6 |
| `mcr.microsoft.com/azure-storage/azurite:3.37.0` | Docker v2 | `sha256:f9791d0a0613e93057c06ae31f7ac0c0222f0530590e67e020b0986c66a36fa6` | 113.8 | 113.8 | 382.1 | 113.8 | 382.1 |
| `docker.io/library/busybox:1.37.0` | OCI | `sha256:66a6306db78bf2dbf3487f293aa8d6990d8e506fdffab9cc43fe422becf886e4` | 2.2 | 2.2 | 4.7 | 2.2 | 4.7 |
| **14 images** | 8 Docker v2, 6 OCI | | **1,304** | **1,317** | **4,136** | **1,305** | **4,136** |

**Recommendation for "deliver images by email, push from a jump host".**
1. **Sender:** for each image, `skopeo copy --preserve-digests --override-os linux --override-arch amd64 docker://<src> oci-archive:<file>.tar:<src>`. Then `shasum -a 256 *.tar > SHA256SUMS`, plus a list of the source platform digests (the linux/amd64 entry of `skopeo inspect --raw docker://<src>`). For this lab's 14 images the files total 1.3 GB, the largest 280 MB (clickhouse-server). That is far above usual mail attachment limits, so plan a file transfer, or `split` and `cat` (not tested here). Check the sha256 on the reassembled file.
2. **Jump host:** `shasum -a 256 -c SHA256SUMS`, then `skopeo copy --preserve-digests oci-archive:<file>.tar docker://<acr>.azurecr.io/<path>:<tag>`. It needs no Docker daemon, and the result does not depend on an image store. Log in to ACR with a token (`az acr login --name <acr> --expose-token`) or a repository-scoped token (not run).
3. **Check:** the pushed digest (`skopeo inspect --raw docker://<acr>…`, or the ACR manifest list) must equal the listed platform digest. After the install, every pod's `imageID` must be that digest (06's check B).

If the customer has to use Docker, put both sides on the containerd image store and run `docker save --platform linux/amd64`, `docker load`, `docker push`, with the same digest check.

If digests change anyway (classic store, docker-archive, a converted manifest), check these instead:
- the file's sha256 against SHA256SUMS before loading
- after the push, the config digest: `.config.digest` of the pushed manifest, or `docker image inspect .Id` on a classic-store host
- the layer `rootfs.diff_ids` in the config

The config digest was unchanged on every docker path and on docker-archive. The `rootfs.diff_ids` were unchanged on every path. Plain oci-archive rewrote the config of the 8 converted images, and their diff_ids still matched. Then pin by the new digest, or by tag.

**What chart 2.3.2 changes from 2.2.1 behind a private registry** (rendered on 2026-12-03, and in this install):
- **Image list:** only the Langfuse tag moves, 4.70.1 → 4.88.0 (the chart's appVersion). These values still render no hooks and no init containers. The new AI gateway (`docker.langfuse.com/langfuse/ai-gateway`, beta) is off by default; mirror it only if you enable it.
- **`global.imageRegistry` and per-image `registry` keys:** web and worker now default to `repository: langfuse/langfuse` with `registry: docker.langfuse.com`. `global.imageRegistry=privreg.lab.test` alone renders `privreg.lab.test/langfuse/langfuse:4.88.0` and `privreg.lab.test/clickhouse/clickhouse-server`: a flat layout, one prefix for every source host. A repository that already starts with a host is used as is, so [values-private-registry.yaml](values-private-registry.yaml) works unchanged (rendered and installed). There is still no global pull Secret for Langfuse and ClickHouse; keep the three `pullSecrets` keys.
- **`clickhouse.crdCheck`** (default true) makes `helm template` fail unless the cluster has the ClickHouse CRDs. The validation is the same as in 2.2.1. Offline, render with `--set clickhouse.crdCheck=false`, or with `--api-versions clickhouse.com/v1alpha1/ClickHouseCluster --api-versions clickhouse.com/v1alpha1/KeeperCluster`. The install against a cluster with the operator passed it.
- **Probes and environment:** worker gets a readiness probe (`/api/ready`, which checks Postgres and Redis). Web gets `LANGFUSE_AI_GATEWAY_DEPLOYED=false`. New optional keys, checked by rendering only: `terminationGracePeriodSeconds`; ClickHouse and Keeper `annotations`, `labels`, probes and security contexts; `serviceAccountName`; `externalSecret`.
- **Lab changes:**
  - `CHART_VERSION=2.3.2` picks the chart in 02 and 05, and the blob-init image in 01 (4.88.0). The Azure SDK path in the 4.88.0 image is the same as in 4.70.1.
  - [values-kind.yaml](values-kind.yaml) adds a UI user through `LANGFUSE_INIT_USER_*` (password generated by 01) for the screenshots.
  - 03-checks.sh prints the first trace ID.

**Not run:** ACR itself, logging in to ACR with skopeo, splitting files, a Windows or Podman jump host, and the Enterprise licence (the UI showed `v4.88.0 OSS`; image delivery does not depend on it).

### Backup and restore to Azure Blob (ClickHouse's own BACKUP)

**Measured on kind on 2026-12-10**, chart langfuse 2.3.2 (Langfuse 4.88.0), ClickHouse 26.8.36.3, clickhouse-operator 0.0.8, Azurite 3.37.0 for Azure Blob; kind 0.33.0 on Docker 29.10.1 (12 CPU / 16 GiB). Run once on the production shape (1 shard × 3 replicas, values-base.yaml) and once on the dev shape (one replica, [values-dev.yaml](values-dev.yaml) below).

It is built in: no extra tool, no pipeline. ClickHouse writes a backup straight to a Blob container with SQL, and an incremental backup is the same command with `base_backup`:

```sql
-- once; the operator keeps named collections in Keeper (named_collections_storage.type = keeper_encrypted),
-- so it is created without ON CLUSTER and every replica sees it
CREATE NAMED COLLECTION azbk AS connection_string = '<storage account connection string>', container = 'chbackup';

BACKUP DATABASE default ON CLUSTER 'default' TO AzureBlobStorage(azbk, blob_path = 'lf-full');
BACKUP DATABASE default ON CLUSTER 'default' TO AzureBlobStorage(azbk, blob_path = 'lf-inc')
  SETTINGS base_backup = AzureBlobStorage(azbk, blob_path = 'lf-full');

-- after a loss, with web and worker stopped
RESTORE DATABASE default ON CLUSTER 'default' FROM AzureBlobStorage(azbk, blob_path = 'lf-inc');
```

[08-backup-restore.sh](08-backup-restore.sh) does this end to end: 1,000 traces, full backup, 300 more, incremental backup, web and worker scaled to 0, `DROP DATABASE default ON CLUSTER … SYNC`, restore from the incremental backup, web and worker back. Logs: [results/blob-backup/](results/blob-backup/).

- **3 replicas:** after the restore every replica held 1,300 rows in `events_full` and `events_core` and all 25 tables, the same as at the incremental backup. Web logged `No pending migrations to apply` (schema_migrations is restored too), a trace from before the full backup and one from before the incremental were read back through the public API, and [03-checks.sh](03-checks.sh) then passed 19 of 19 (new ingestion, a row on all three replicas, replica and Keeper failover). Full backup 2 s, incremental 1 s, restore 4 s.
- **Incremental size:** in Blob the full backup was 164 blobs / 773,404 bytes and the incremental 54 blobs / 603,506 bytes for 300 more traces after 1,000. An incremental backup stores the data parts the base lacks, and parts merged after the base are new parts, so it can be close to a full one on small, busy tables. Measure it on real volume.
- **One replica (dev shape):** the same script, also restored to 1,300 rows; full 140 blobs / 470,058 bytes, incremental 34 / 193,274.
- **The key:** ClickHouse 26.8 masks `AccountKey` in a literal connection string, as `[HIDDEN]` in `system.backups` and `system.query_log`. The named collection keeps it out of the commands as well.
- **Restoring next to the live database does not work here:** `RESTORE DATABASE default AS restore_check ON CLUSTER …` failed with `REPLICA_ALREADY_EXISTS`. The database is `Replicated` (the operator creates it) and the copy would take the same Keeper path. Test a restore on another cluster instead.
- **Private Endpoint (not run):** ClickHouse only needs the storage account's blob URL. Behind a Private Endpoint with its Private DNS zone that name resolves to a private IP, so nothing changes in ClickHouse. A backup container next to Langfuse's own, or in another account, works the same way.
- **Not run:** a real storage account, Private Endpoint, managed identity instead of the key, large data, a schedule (ClickHouse OSS has none: a Kubernetes CronJob that runs the SQL is the usual way), restore onto a new cluster. Postgres (Flexible Server keeps its own backups) and Langfuse's Blob container (raw events) are outside this backup.

### Smallest install for a dev network (values-dev.yaml)

**Measured on kind on 2026-12-10** (same versions). [values-dev.yaml](values-dev.yaml), layered last (`-f values-base.yaml -f values-aks.yaml -f values-dev.yaml` on AKS): one web, one worker, one ClickHouse replica and one Keeper, no HPA, no PDB, everything on the `app` pool. ClickHouse stays in cluster mode with one replica, so the schema and the DDL are the production ones; Keeper is still needed (the chart's ClickHouseCluster requires a `keeperClusterRef` even for one replica).

- From an empty ClickHouse and Postgres: ClickHouse and Keeper ready after 52 s, web and worker after 107 s, all five pods on one node.
- Requests 3.25 CPU / 8.5 GiB. A D4s_v5 (4 vCPU / 16 GiB) allocates 3,860m CPU and 11.5 GiB and its DaemonSets take about 335m ([langfuse-aks](../langfuse-aks/README.md#app-pool-3--4-vcpu-is-too-small)), which leaves about 3,525m: it fits on one such node (computed; not installed on AKS in this shape).
- Used, sampled every 10 s while 4,000 traces went in: memory about 3.6 GiB in all (web 1.29 GiB, worker 0.92, ClickHouse 1.19, Keeper 0.21), CPU under 0.1 per pod during the burst. Postgres 16 MB and 10 connections, Redis peak 7.9 MB. Details: [results/blob-backup/dev-usage.md](results/blob-backup/dev-usage.md).
- Going from one replica to three later is a new install, not an upgrade. Install production with the production values.

### Files

| File | What |
|---|---|
| [values-base.yaml](values-base.yaml) | sizing and placement, the same on every cloud |
| [values-aks.yaml](values-aks.yaml) · [values-eks.yaml](values-eks.yaml) · [values-gke.yaml](values-gke.yaml) | what each cloud adds |
| [storageclass-eks.yaml](storageclass-eks.yaml) | gp3 StorageClass for EKS |
| [values-kind.yaml](values-kind.yaml) | overlay for kind: sizes, stand-in addresses, storage class, headless init |
| [secret-example.yaml](secret-example.yaml) | the keys of the `langfuse` Secret |
| [kind-config.yaml](kind-config.yaml) · [standins.yaml](standins.yaml) | kind cluster shaped like the node pools; Postgres, Redis, Azurite |
| [values-private-registry.yaml](values-private-registry.yaml) | every image of the chart from a private registry, with its pull Secret |
| [private-registry-images.txt](private-registry-images.txt) · [private-registry.inc.sh](private-registry.inc.sh) | the images and charts to mirror; the registry's names for the scripts |
| `01`–`04`, `99` | setup, install, checks, cloud render checks, teardown |
| `05`, `06` | private registry: registry, mirror, locked nodes, pull controls; checks that nothing came from elsewhere |
| `07` · [private-registry-images-2.3.2.txt](private-registry-images-2.3.2.txt) | images delivered as files (2026-12-03): export five ways, receive on a jump host with no internet, digest comparison (`OFFLINE_FILES=1 ./05-private-registry.sh`); the chart 2.3.2 image list |
| [results/offline-files/](results/offline-files/steps.md) | that run's step log, screenshots, logs and digest tables |
| [private-registry-images-2.4.0.txt](private-registry-images-2.4.0.txt) · [results/chart-2.4.0/](results/chart-2.4.0/run.md) | the chart 2.4.0 image list (rendered; not mirrored or delivered as files) and the 2026-12-14 install, checks and backup run on 2.4.0 |
| `08` · [values-dev.yaml](values-dev.yaml) | ClickHouse BACKUP / incremental / RESTORE to Azure Blob (2026-12-10); the smallest dev-network install |
| [results/blob-backup/](results/blob-backup/) | those runs' logs and the dev usage samples |

---

## 한국어

**2026-11-04에 처음부터 끝까지 검증**했습니다. 공식 차트 **langfuse 2.2.1**(Langfuse 4.70.1, ClickHouse 26.8.36.3), clickhouse-operator 0.0.8, cert-manager v1.20.2 기준입니다. kind 클러스터를 지우고 첫 설치를 단계로 나눠 진행했습니다(kind 0.33.0, Kubernetes v1.37.0, Docker 29.9.2에 12 CPU / 16 GiB). [03-checks.sh](03-checks.sh)는 `values-base.yaml` + kind overlay로 확인 19개, [04-render-clouds.sh](04-render-clouds.sh)는 `values-base.yaml` + 클라우드 파일마다 14개씩 모두 42개를 통과했습니다. 2026-11-03에는 일부러 넣은 결함(ClickHouse replica 3 → 2)을 렌더 검사가 잡았습니다. **AKS, EKS, GKE와 그 관리형 서비스에서는 실행하지 않았습니다**(비용 없음). 클라우드 파일마다 렌더링해서 실제 Kubernetes API로 검증했습니다. 같은 날, 로그인이 필요한 사설 레지스트리에서만 받고 노드는 공개 레지스트리에 닿지 못하게 한 설치도 진행했습니다([아래](#사설-레지스트리에서-설치-aks--acr을-쓰는-규제-업종-고객)).

**2026-12-03:** 차트 **langfuse 2.3.2**(Langfuse 4.88.0)를 같은 방식으로 설치했습니다. 이번에는 모든 이미지를 파일로 전달해 인터넷이 없는 점프 호스트에서 push했습니다. 03-checks.sh는 19개, 06-private-registry-checks.sh는 7개를 통과했습니다. `docker save`/`load`는 양쪽 Docker가 모두 containerd image store를 쓸 때만 digest가 유지되고, skopeo `oci-archive`는 `--preserve-digests`를 줄 때만 유지됩니다([파일로 전달한 이미지](#파일로-전달한-이미지)).

**2026-12-14:** 차트 **langfuse 2.4.0**(Langfuse 4.94.0)을 같은 값과 같은 버전 고정으로 공개 레지스트리에서 설치했습니다(ClickHouse 26.8.36.3, clickhouse-operator 0.0.8, cert-manager v1.20.2, kind 0.33.0, Kubernetes v1.37.0, Docker 29.10.1에 12 CPU / 16 GiB, arm64 노드). 단계로 나눈 첫 설치는 3분 28초 걸렸습니다. 03-checks.sh는 19개를 통과했고, [08-backup-restore.sh](08-backup-restore.sh)는 replica 3개 모두에 1,303건을 복원했으며, 복원한 데이터베이스에서 03-checks.sh가 다시 19개를 통과했습니다. 2.3.2와 비교하면 렌더링 결과는 Langfuse tag와, web·worker 및 그 service account의 `automountServiceAccountToken: false`만 다릅니다. **2.4.0으로 실행하지 않은 것:** 사설 레지스트리(05, 06), 파일로 전달한 이미지(07), 개발망 크기 설치, AKS([results/chart-2.4.0/](results/chart-2.4.0/run.md)).

**2026-12-03에 AKS에서 실행**했습니다(이후, 차트 2.3.2). 사설 AKS 클러스터에 `values-base.yaml` + `values-aks.yaml`을 쓰고, Azure Database for PostgreSQL, Azure Managed Redis, Blob은 private endpoint로 연결했습니다. 이미지는 모두 파일로 반입해 ACR에서 받았고, 확인 29개를 통과했습니다. 이 실행으로 app 풀을 8 vCPU × 3대로 바꾸고 첫 설치의 대기 조건을 고쳤습니다([langfuse-aks](../langfuse-aks/README.md)). EKS와 GKE는 여전히 렌더 검증만 했습니다.

AKS, EKS, GKE는 몇 군데만 다릅니다. 스토리지 클래스, ingress, 관리형 Postgres·Redis·오브젝트 스토리지, 그리고 pod가 클라우드 자격 증명을 얻는 방식입니다. 그래서 사이징은 파일 하나에 두고, 클라우드마다 짧은 파일을 더합니다.

```
values-base.yaml    사이징, 노드 배치, HPA/PDB, ClickHouse 1 shard × 3 replica + Keeper 3
values-aks.yaml     managed-csi-premium · app routing ingress · Flexible Server · Azure Managed Redis · Blob
values-eks.yaml     gp3 (storageclass-eks.yaml) · ALB · RDS · ElastiCache · IAM 역할로 S3
values-gke.yaml     premium-rwo · GKE Ingress · Cloud SQL · Memorystore · Workload Identity로 GCS
```

### 사이징 (values-base.yaml)

| 구성 요소 | 대수 | 대당(requests) | 위치 | 문서 최소치 |
|---|---|---|---|---|
| Langfuse web | 2 (HPA 2–4) | 2 CPU / 4 GiB | `workload=app` | 2 CPU / 4 GiB |
| Langfuse worker | 2 (HPA 2–6) | 2 CPU / 4 GiB | `workload=app` | 2 CPU / 4 GiB |
| ClickHouse | 1 shard × 3 replica | 6 CPU / 24 GiB(limit 26 GiB), SSD 1,850 GiB(30일, [아래](#clickhouse-디스크)) | `workload=clickhouse`, 노드당 1개 | 2 CPU / 8 GiB, 큰 배포는 16 GiB 이상 |
| ClickHouse Keeper | 3 | 0.5 CPU / 1 GiB, 20 GiB | `workload=app`, 분산 | — |
| PostgreSQL | 관리형, HA | 2 vCPU / 8 GiB | 클라우드 서비스 | 2 CPU / 4 GiB |
| Redis | 관리형, 비클러스터, `noeviction` | 4 GiB 안팎 | 클라우드 서비스 | 1 CPU / 1.5 GiB |
| 오브젝트 스토리지 | 버킷 / 컨테이너 1개 | — | 클라우드 서비스 | — |

노드 풀은 클라우드와 상관없이 같습니다. `workload=app`은 8 vCPU / 32 GiB 3대(2026-12-03 변경, 아래), `workload=clickhouse`는 8 vCPU / 32 GiB 3대로 `dedicated=clickhouse:NoSchedule` taint를 걸고 노드마다 ClickHouse replica 하나를 둡니다(required anti-affinity). 클라우드마다 기본 노드 풀 라벨이 달라서 values는 이 사용자 라벨을 씁니다. 풀을 만들 때 라벨과 taint를 함께 지정합니다(AKS `az aks nodepool add --labels --node-taints`, EKS 관리형 노드 그룹의 labels와 taints, GKE 노드 풀 라벨과 `--node-taints`).

**app 풀은 2026-12-03까지 4 vCPU / 16 GiB 3대였고, AKS에서는 작았습니다**([langfuse-aks](../langfuse-aks/README.md#app-풀-4-vcpu--3대는-작습니다), 측정). 4 vCPU 노드의 allocatable CPU는 약 3.86입니다. DaemonSet(약 0.34), Keeper 하나(0.5), 2 CPU짜리 web 또는 worker 하나를 올리면 두 번째 2 CPU pod는 들어가지 않습니다. 이런 노드 3대에는 HPA 최소치 4개 중 3개만 올라가 1개는 Pending에 머물고, HPA는 늘어날 수 없습니다. D8s_v5 3대에는 4개가 모두 올라가고, HPA 최대치 10개 중 9개까지 올라갑니다. kind에서는 드러나지 않았습니다. kind 노드에는 CPU 제한이 없었고, [03-checks.sh](03-checks.sh)의 배치 검사는 web/worker pod를 하나도 고르지 못했습니다(`app in (web,worker)`로 고침, kind 재실행 안 함).

이렇게 잡은 이유:
- **여유는 ClickHouse에 둡니다.** 화면 조회, 대시보드, 평가가 모두 여기로 몰리고, Langfuse 문서도 ClickHouse는 메모리를 늘릴수록 빨라진다고 합니다.
- **web·worker는 문서 최소치로 두고 대수로 늘립니다.** 문서는 2 CPU 컨테이너가 CPU 50%를 넘거나 수집 큐가 쌓이면 worker를 늘립니다. HPA에는 metrics-server가 필요하고, metrics-server가 없는 kind에서는 `<unknown>`으로 보입니다.
- **shard는 하나, replica는 셋.** Langfuse는 멀티 샤드를 지원하지 않고("Today, Langfuse does not support a multi-shard cluster"), 운영에는 replica 3개 이상을 권합니다. replica 수는 나중에 바꾸기 어렵습니다. replica마다 전체 사본이 있으므로 총 디스크는 replica 하나의 3배입니다.
- **Postgres와 Redis는 작게.** trace는 ClickHouse로 가고, Postgres에는 사용자, 설정, 프롬프트, 감사 로그, Redis에는 큐와 캐시만 있습니다.

### ClickHouse 디스크

디스크는 부하가 아니라 보관 기간으로 정합니다. [langfuse-ops-checks](../langfuse-ops-checks/README.md#07--티어별-clickhouse-자원)의 07(2026-11-04, 노트북, Langfuse 4.56.0, ClickHouse 26.8.22.13, trace당 관측치 4개, 각 입력 10 KB + 출력 1 KB)에서 **관측치당 디스크는 replica마다 약 2.0 KB**였고, 분당 1,000 / 2,000 / 4,000 trace에서 하루 10.6 / 21.7 / 43.1 GiB였습니다. 같은 시험에서 위 사양의 CPU와 메모리는 여유가 있었지만 디스크는 아니었습니다. 이전 기본값 512 GiB는 분당 4,000 trace에서 약 8일 분입니다.

replica당 = 하루 GiB × 보관 일수 ÷ 0.7(merge용 30 % 여유). `values-base.yaml`은 **분당 4,000 trace로 30일, 1,850 GiB**로 잡습니다. 총량 = replica당 × 3.

| 분당 trace | 하루 GiB | 7일 | 30일 | 90일 |
|---|---|---|---|---|
| 1,000 | 10.6 | 106 GiB | 454 GiB | 1,363 GiB |
| 2,000 | 21.7 | 217 GiB | 930 GiB | 2,790 GiB |
| 4,000 | 43.1 | 431 GiB | 1,847 GiB | 5,541 GiB |

- **다른 보관 기간이나 부하:** 표나 식으로 구한 값을 `values-base.yaml` 뒤에 겹치는 파일에서 `clickhouse.cluster.storage.size`로 지정합니다.
- **payload에 따라 달라집니다:** 2.0 KB는 11 KB 관측치 기준이고 prompt가 작으면 그만큼 덜 듭니다. 하루 GiB는 PoC 데이터로 다시 재세요.
- **설치 후 늘리기는 시험하지 않았습니다.** 여기 EKS 클래스는 `allowVolumeExpansion: true`입니다. AKS와 GKE 기본 클래스는 `kubectl get storageclass`로 확인하세요. 값을 바꿨을 때 clickhouse-operator 0.0.8이 기존 PVC를 늘리는지는 확인하지 않았고, 볼륨은 줄일 수 없습니다.
- **blob storage**는 원본 OTLP JSON을 따로 보관하며 여기서 크기를 잡지 않았습니다.

### 클라우드 파일이 정하는 것

| | AKS | EKS | GKE |
|---|---|---|---|
| 스토리지 클래스 | `managed-csi-premium`(기본 제공) | [storageclass-eks.yaml](storageclass-eks.yaml)의 `langfuse-gp3`(EBS CSI 드라이버, Auto Mode는 `ebs.csi.eks.amazonaws.com`) | `premium-rwo`(기본 제공 SSD PD) |
| Ingress | `ingressClassName: webapprouting.kubernetes.azure.com`(app routing 애드온) | 어노테이션 `kubernetes.io/ingress.class: alb`, IP 타깃, TLS는 ALB(ACM)에서 | 어노테이션 `kubernetes.io/ingress.class: gce`, GKE는 `ingressClassName`을 받지 않음 |
| Postgres | Flexible Server, `sslmode=require` | RDS / Aurora PostgreSQL, `sslmode=require` | Cloud SQL 사설 IP, `sslmode=require` |
| Redis | Azure Managed Redis, TLS 10000 | ElastiCache, 전송 중 암호화, 6379(Langfuse의 ElastiCache 예시) | Memorystore, 전송 중 암호화 6378, 인스턴스 서버 CA 마운트 |
| 오브젝트 | Blob Storage, 스토리지 계정 키, 컨테이너를 미리 생성 | S3, 서비스 계정의 IAM 역할(IRSA 또는 Pod Identity), 키 없음 | GCS, Workload Identity(차트가 pod의 서비스 계정으로 대체) |

클라우드 쪽 사실은 2026-11-04에 AKS, EKS, GKE, Memorystore 문서에서 확인했습니다. ElastiCache 포트는 AWS 문서가 아니라 Langfuse 문서의 예시입니다.

### 설치 (세 클라우드 공통)

클러스터마다 한 번: cert-manager와 ClickHouse operator.

```bash
helm install cert-manager oci://quay.io/jetstack/charts/cert-manager --version v1.20.2 \
  --namespace cert-manager --create-namespace --set crds.enabled=true
helm install clickhouse-operator oci://ghcr.io/clickhouse/clickhouse-operator-helm --version 0.0.8 \
  --namespace clickhouse-operator --create-namespace
```

그다음 노드 풀 두 개, 관리형 서비스, `langfuse` Secret([secret-example.yaml](secret-example.yaml))을 준비합니다. EKS에서는 `kubectl apply -f storageclass-eks.yaml`, GKE에서는 `memorystore-ca` Secret도 만듭니다. 차트는 처음에 세 단계로 설치합니다(이후 업그레이드는 `helm upgrade` 한 번).

```bash
CLOUD=aks   # 또는 eks, gke
H="helm upgrade --install langfuse langfuse/langfuse --version 2.2.1 -n langfuse -f values-base.yaml -f values-$CLOUD.yaml"
ZERO="--set langfuse.web.replicas=null --set langfuse.worker.replicas=null --set langfuse.web.hpa.enabled=false --set langfuse.worker.hpa.enabled=false"
$H $ZERO --set langfuse.replicas=0      # 1. ClickHouse와 Keeper만
kubectl -n langfuse wait --for=condition=Ready keepercluster/langfuse clickhousecluster/langfuse --timeout=15m
$H $ZERO --set langfuse.replicas=1      # 2. web pod 하나가 ClickHouse 마이그레이션 실행
kubectl -n langfuse rollout status deploy/langfuse-web --timeout=15m
$H                                      # 3. 전체 values
```

### 로컬 검증 실행

```bash
cd labs/v4/langfuse-k8s
./01-kind-up.sh         # 노드 풀 모양의 kind 클러스터, cert-manager, operator, 대체 서비스, Secret
./02-install.sh         # values-base.yaml + values-kind.yaml, 첫 설치는 단계로
./03-checks.sh          # 배치, 연결, 데이터 경로, 장애 조치 (확인 19개)
./04-render-clouds.sh   # base + 클라우드 파일마다: 렌더, server-side dry run, 필드 확인 (확인 42개)
./99-down.sh            # kind 클러스터 삭제
```

`kind`, `kubectl`, `helm`, `jq`, `openssl`, `uv`가 필요합니다. langfuse-hols compose 스택도 포트와 메모리를 쓰므로 먼저 멈춥니다. kind의 대체 서비스([standins.yaml](standins.yaml))는 Postgres 17.11, Redis 7.2.16, 오브젝트 스토리지 대신 Azurite 3.37.0입니다. Azurite는 차트의 Azure Blob 경로를 타고, 계정 키는 실행할 때마다 만듭니다.

### 확인한 것

`03-checks.sh`(2026-11-04): 19개 PASS
- **배치:** ClickHouse replica 3개가 서로 다른 `clickhouse` 노드 3대에 있고, web, worker, Keeper는 `app`에 있습니다. ClickHouseCluster와 KeeperCluster는 3/3 준비, HPA는 2–4와 2–6, PDB는 4개입니다(web·worker는 차트, ClickHouse·Keeper는 operator가 만듦).
- **클러스터:** `default`는 1 shard, 3 replica이고, `events_full`, `events_core`, `scores`는 `ReplicatedReplacingMergeTree`입니다.
- **연결:** `CLICKHOUSE_CLUSTER_ENABLED=true`, Postgres와 Redis는 대체 서비스, 오브젝트 스토리지는 Azure Blob 인터페이스입니다.
- **데이터 경로:** public API로 보낸 trace가 다시 읽히고, 그 행이 replica 3개 모두에 있고, 원본 이벤트는 Blob 컨테이너에, 프로젝트는 Postgres에 있습니다.
- **장애 조치:** ClickHouse replica 하나를 지운 상태에서도 새 trace가 수집되고 읽혔으며, 돌아온 replica에 그 행이 있었습니다. Keeper 하나를 지웠을 때도 같았습니다.

`04-render-clouds.sh`(2026-11-05, 디스크 변경 후 다시 실행. 512 GiB였던 2026-11-04 실행도 42개 통과): 42개 PASS, 클라우드마다 14개. AKS, EKS, GKE 각각에서 렌더된 객체를 kind API가 server-side dry run으로 받아들였습니다(EKS는 gp3 StorageClass 포함). base 값은 그대로 들어갔습니다. web·worker는 `app`에 2 CPU / 4 GiB이고 대수는 HPA가 정하며, liveness 대기 300초, ClickHouse는 taint 걸린 풀에 3 replica × 6 CPU / 24 GiB / 1,850 GiB, Keeper 3, 클러스터 모드입니다. 클라우드 파일이 정한 값도 의도대로였습니다. 스토리지 클래스, ingress 클래스나 어노테이션, `rediss://` 포트(10000, 6379, GKE는 CA 경로와 함께 6378), 오브젝트 스토리지 인터페이스(정적 키는 AKS만), EKS와 GKE의 워크로드 아이덴티티 어노테이션입니다.

### 알아 둘 것

- **버킷이나 컨테이너는 미리 만듭니다.** 차트 문서는 없는 컨테이너를 Langfuse가 만들려고 시도한다고 하지만, Langfuse 4.70.1은 만들지 않았습니다(Azure Blob 경로, 2026-11-03). 이벤트 PUT이 모두 404였고, OTLP 수집은 HTTP 500(`Failed to upload JSON to Azure Blob Storage`)이었습니다. IaC로 하듯, [01-kind-up.sh](01-kind-up.sh)가 미리 만듭니다.
- **첫 기동에는 마이그레이션할 시간을 줍니다.** 첫 설치 두 번이 `Dirty database version 5`로 끝났습니다. 마이그레이션 상태가 중간에 멈춘 채 남았고, web은 계속 재시작했습니다. pod 이벤트에 이유가 있었습니다. `Container langfuse-web failed liveness probe, will be restarted`. 첫 기동은 Postgres 마이그레이션 461개와 replica 3개의 ClickHouse 마이그레이션을 적용하는데, 이것이 차트 기본 liveness 여유(20초 + 10초 × 3, web에는 startup probe 없음)보다 오래 걸립니다. `values-base.yaml`은 `livenessProbe.initialDelaySeconds: 300`을 두고, [02-install.sh](02-install.sh)는 첫 설치를 단계로 나눕니다. 데이터 저장소부터 띄워 `ClickHouseCluster`와 `KeeperCluster`의 Ready를 기다리고(Keeper가 뜰 때까지 ClickHouse가 Keeper 연결 오류 exit 231로 몇 번 재시작함), web pod 하나로 마이그레이션한 뒤 전체 values를 적용합니다.
- **anti-affinity에는 operator의 라벨이 필요합니다.** clickhouse-operator 0.0.8은 pod에 `clickhouse.com/role=clickhouse-server`(Keeper는 `clickhouse-keeper`)를 붙이고, values가 이 라벨을 씁니다.
- **HPA를 켜면 차트가 `spec.replicas`를 빼고 렌더링합니다.** HPA 최소값(2)이 하한입니다.
- **EKS의 Redis 사용자는 `default`입니다.** 차트가 base 값으로 `rediss://default:…@…:6379`를 만들고, ElastiCache AUTH 토큰 방식은 이를 받습니다. Azure Managed Redis와 Memorystore는 키만 씁니다(`username: null`).
- **Azurite에서만:** 클러스터 내부 hostname에는 `--disableProductStyleUrl`이 필요합니다. 없으면 Azurite가 `azurite.standins…`를 `<account>.<host>`로 읽어 400을 돌려줍니다.
- **Langfuse 버전:** 차트는 Langfuse 4.70.1을 띄웁니다. compose 실습의 고정 버전(4.56.0)보다 새 버전입니다.

### 실행하지 않은 것

- AKS, EKS, GKE 클러스터와 관리형 서비스, ingress 컨트롤러, 로드밸런서, 디스크(렌더된 필드를 Kubernetes API로만 확인)
- 실제 클라우드 IAM에서의 워크로드 아이덴티티(IRSA, Pod Identity, GKE Workload Identity), Memorystore CA
- 부하: 처리량이나 지연은 측정하지 않았습니다. 사이징은 벤치마크가 아니라 문서 최소치에 여유를 더한 값입니다.
- 클라우드의 디스크: 1,850 GiB는 11 KB 관측치로 잰 07의 노트북 측정에 근거합니다([ClickHouse 디스크](#clickhouse-디스크)). 하루 GiB는 PoC 데이터로 다시 재세요.
- 사설 레지스트리: ACR, `az acr import`, `az aks update --attach-acr`, ACR 익명 pull 설정, ACR 캐시 규칙, Azure Firewall egress, network isolated AKS(문서 기준으로 적음). 사설 레지스트리 뒤의 내장 sub-chart(렌더만). 이미지 버전 올리기를 미러링 후 끝까지 진행(Docker Hub 제한). 06-private-registry-checks.sh에 결함 넣기(실습 pod 사이에 공개 이미지 pod 하나): 같은 Docker VM에서 다른 프로젝트 컨테이너가 뜬 14:40 UTC쯤부터 kind API가 응답하지 않았습니다(etcd timeout). 지금까지의 음성 대조는 05의 pull 대조 실험 3개와 멈춘 4.71.0 rollout입니다.

### 사설 레지스트리에서 설치 (AKS + ACR을 쓰는 규제 업종 고객)

**2026-11-04 kind에서 검증:** 같은 설치를, 모든 이미지와 차트를 로그인이 필요한 사설 레지스트리에서 받고, 노드는 다른 곳에서 받을 수 없게 해서 진행했습니다. [05-private-registry.sh](05-private-registry.sh)는 확인 6개, [03-checks.sh](03-checks.sh)는 19개, [06-private-registry-checks.sh](06-private-registry-checks.sh)는 7개를 통과했습니다. 조건: 차트 langfuse 2.2.1, cert-manager v1.20.2, clickhouse-operator-helm 0.0.8, 레지스트리 `registry:2.8.3`(htpasswd, 실습용 CA로 서명한 TLS), crane v0.20.3, kind 0.33.0(Kubernetes v1.37.0, containerd 2.3.4), Docker 29.9.2에 12 CPU / 16 GiB(다른 compose 스택, 다른 프로젝트 컨테이너와 함께 사용. 이들의 CPU 사용으로 시간이 늘었을 수 있음). 걸린 시간: 05는 12분 23초(대부분 모든 플랫폼 4.0 GB 미러링), 01은 3분 16초, 02는 4분 26초, 03은 36초. **Azure에서는 실행하지 않았습니다**(비용 없음). ACR, `az acr import`, `--attach-acr`은 아래에 Azure 문서 기준으로 적었습니다.

```bash
cd labs/v4/langfuse-k8s
./05-private-registry.sh                 # CA, 레지스트리, 미러링, 노드를 잠근 kind 클러스터, pull Secret, 대조 실험
PRIVATE_REGISTRY=1 ./01-kind-up.sh       # cert-manager, operator, 대체 서비스: 차트와 이미지를 레지스트리에서
PRIVATE_REGISTRY=1 ./02-install.sh       # oci://…/charts/langfuse + values-private-registry.yaml
./03-checks.sh                           # 같은 확인 19개
./06-private-registry-checks.sh          # 레지스트리 밖에서 받은 것이 없는지
./99-down.sh; docker rm -f langfuse-k8s-registry; docker volume rm langfuse-k8s-registry-data
```

**구성.** `registry:2`가 ACR 역할을 합니다. kind Docker 네트워크에서 `privreg.lab.test:443`으로 뜨고(helm 클라이언트는 `localhost:5443`으로 접근), htpasswd 사용자 없이는 401을 돌려주며, 인증서는 실행할 때마다 만드는 CA가 서명합니다. 이미지는 `<registry>/<원본 참조>`로 미러링합니다. 원본 호스트를 경로 첫 부분으로 남기고(`privreg.lab.test/docker.io/clickhouse/clickhouse-server:26.8.36.3`), 모든 플랫폼을 복사하므로 digest가 원본과 같습니다. 모든 노드의 containerd는 `/etc/containerd/certs.d`를 읽습니다. `_default`와 docker.io, ghcr.io, quay.io, registry.k8s.io, mcr.microsoft.com, docker.langfuse.com, gcr.io는 죽은 엔드포인트(`127.0.0.1:9`)를 가리키고, 실제 호스트가 있는 곳은 실습 CA를 신뢰하는 `privreg.lab.test`뿐입니다. 그래서 빠뜨린 이미지는 인터넷에서 조용히 받아지지 않고 ImagePullBackOff로 실패합니다. pull Secret `regcred`(`kubernetes.io/dockerconfigjson`)는 이미지를 받는 모든 namespace에 만듭니다.

**이미지 목록(이미지 14개, 차트 3개).** 이 실습의 values로 `helm template`한 결과, 선행 차트 두 개, [standins.yaml](standins.yaml), [01-kind-up.sh](01-kind-up.sh)에서 뽑았습니다. 출처와 함께 [private-registry-images.txt](private-registry-images.txt)에 있습니다. digest는 2026-11-04의 index(멀티 플랫폼) digest이고, 원본과 미러가 같습니다.

| 원본 참조(표시 없으면 이미지) | 쓰는 곳 | Digest(원본 = 미러) |
|---|---|---|
| `docker.langfuse.com/langfuse/langfuse:4.70.1` | langfuse-web(차트), blob-init pod(01-kind-up.sh) | `sha256:71b04842ecff8fe0dd15c7bbb1acd6e0555735e393a8108c43feb4b8d0adf9e6` |
| `docker.langfuse.com/langfuse/langfuse-worker:4.70.1` | langfuse-worker(차트) | `sha256:3976a73de84a29999ff4573398e240127b8a92012421ce5eec61cd57f087d8ca` |
| `docker.io/clickhouse/clickhouse-server:26.8.36.3` | ClickHouseCluster CR(차트) → operator → StatefulSet, version-probe Job | `sha256:d426d2f612e1e189c90f9a3f8dcd85a03c6851273833817a296bb327e63aa7a7` |
| `docker.io/clickhouse/clickhouse-keeper:26.8.36.3` | KeeperCluster CR(차트) → operator → StatefulSet | `sha256:a847f2f30ac6950828d6f2413828adeeee4c9d261cb88f88eb6f1606a5f5a062` |
| `ghcr.io/clickhouse/clickhouse-operator:v0.0.8` | clickhouse-operator 차트 | `sha256:80ff894a42fbc34fc40016776a5ba340b126b2ff408011a0af375d18c0dc8e44` |
| `quay.io/jetstack/cert-manager-controller:v1.20.2` | cert-manager 차트 | `sha256:fe0623d7d04a382c888f03343a3a2da716e0d96ad3d5d790c0ebcbcb2a4329a5` |
| `quay.io/jetstack/cert-manager-webhook:v1.20.2` | cert-manager 차트 | `sha256:baf651128b9f05c426cbd5e60e2036bf382c99ca270f49d0757d6f7d2452f4e5` |
| `quay.io/jetstack/cert-manager-cainjector:v1.20.2` | cert-manager 차트 | `sha256:6f5a644135887b2aa7d5cc145072fa56421560e3586ff1f184358022d490f4e1` |
| `quay.io/jetstack/cert-manager-startupapicheck:v1.20.2` | cert-manager 차트, post-install hook Job | `sha256:4e2a69b4a0cc9627905bbeecf720f95d5153ca39cacdab923d2748e73556792b` |
| `quay.io/jetstack/cert-manager-acmesolver:v1.20.2` | cert-manager controller 인자(ACME HTTP-01에서만 받음) | `sha256:cfa55e9c3dcfc6a3cba97575748c1549b04a30fd14d88a2fcb9e2dddef415e2f` |
| `docker.io/postgres:17.11` | 대체 서비스(standins.yaml) | `sha256:3b0cda93be7c8dba2ed484d19393d93845dc3dafb88973e248ba8e6d99d784e1` |
| `docker.io/redis:7.2.16` | 대체 서비스(standins.yaml) | `sha256:1009f15ccd9ed271996d1c65745a1ab1dadedea188feb3f1ab938602a32e50a3` |
| `mcr.microsoft.com/azure-storage/azurite:3.37.0` | 대체 서비스(standins.yaml) | `sha256:830430c1da1a2d537e08f3e6764dd1f5ae00cf0346bcaf625b968ec3f0971fd5` |
| `docker.io/library/busybox:1.37.0` | 05-private-registry.sh의 대조 실험만 | `sha256:a7dbc319b1438115a207e11930dc4bb3e643dcb3ec0bdd694bb36cd8fad289ec` |
| 차트 `oci://quay.io/jetstack/charts/cert-manager:v1.20.2` | 01-kind-up.sh | `sha256:294a761ca972ea11ae79b9219960ca13a5337a1cbb550604c151586d266159eb` |
| 차트 `oci://ghcr.io/clickhouse/clickhouse-operator-helm:0.0.8` | 01-kind-up.sh | `sha256:61d97bb43a16859f485af1099251fc591b527a4c01013e6de355be11a80fbc9c` |
| langfuse 차트 2.2.1(일반 Helm 저장소) | 02-install.sh: `oci://<registry>/charts/langfuse`로 push, 새 OCI digest | `sha256:94bdf57a8f4c24db0b173c837be7c56c498ed4dfe1fdb6b1de79b255a0c49bff` (tgz `sha256:9ddb410ffe22a2cba3fc95c9e8fa7e0e85e3467fe5d4cd9386f8d5b7c32a12c3`) |

이 values에서 langfuse 차트는 init container도 hook도 렌더링하지 않습니다. cert-manager는 hook Job 하나(startupapicheck)를 렌더링합니다. kind 자체의 시스템 이미지(kube-*, etcd, coredns, kindnetd, local-path-provisioner, pause)는 노드 이미지에 미리 들어 있어 받지 않습니다. AKS에서는 플랫폼이 시스템 이미지를 직접 받습니다(아래).

**필요했던 values 키.**

| 차트 | 키 | 비고 |
|---|---|---|
| langfuse 2.2.1 ([values-private-registry.yaml](values-private-registry.yaml)) | `langfuse.web.image.repository`, `langfuse.worker.image.repository`, `clickhouse.cluster.image.repository`, `clickhouse.keeper.image.repository`; `langfuse.image.pullSecrets`, `clickhouse.cluster.image.pullSecrets`, `clickhouse.keeper.image.pullSecrets` | 레지스트리 호스트를 넣은 repository 4개, pull Secret 키 3개 |
| cert-manager v1.20.2 | `imageRegistry=privreg.lab.test/quay.io`(기본 `imageNamespace: jetstack`과 함께), `global.imagePullSecrets[0].name=regcred` | controller, webhook, cainjector, startupapicheck hook, acmesolver 인자까지 |
| clickhouse-operator-helm 0.0.8 | `global.imageRegistry=privreg.lab.test`, `manager.imagePullSecrets[0].name=regcred` | 접두사가 repository 전체 앞에 붙음: `…/ghcr.io/clickhouse/clickhouse-operator` |
| 대체 서비스, blob-init pod | 이미지 접두사, namespace 기본 ServiceAccount의 `imagePullSecrets` | 차트 아님 |

**전역 설정이 통하지 않은 곳과 우회 방법.**

- **langfuse 차트에는 `global.imageRegistry`도 전역 pull Secret도 없습니다.** 2.2.1에서 `global` 값은 sub-chart의 것뿐입니다. `global.imageRegistry`만 넣으면 web, worker, ClickHouse, Keeper는 공개 참조 그대로입니다(렌더, 2026-11-04). 우회: 레지스트리 호스트를 넣은 `repository` 키 4개와 `pullSecrets` 키 3개([values-private-registry.yaml](values-private-registry.yaml)).
- **ClickHouse와 Keeper의 기본 repository에는 호스트가 없습니다**(`clickhouse/clickhouse-server`). containerd는 이를 Docker Hub로 읽습니다. operator는 repository를 그대로 씁니다. `privreg.lab.test/docker.io/clickhouse/clickhouse-server`로 주자 서버 3개, Keeper 3개, operator가 만드는 `langfuse-clickhouse-version-probe-*` Job까지 CR의 pull Secret으로 레지스트리에서 받았습니다. 이 Job은 실행 중에 operator가 만들기 때문에 `helm template`에는 나오지 않고, CR의 이미지와 `imagePullSecrets`를 그대로 씁니다.
- **sub-chart끼리 다릅니다**(이 실습에서는 꺼짐, 렌더만). valkey와 seaweedfs는 `global.imageRegistry`와 `global.imagePullSecrets`를 따르고, seaweedfs의 버킷 hook도 따릅니다. postgres sub-chart(groundhog2k 1.6.3)는 둘 다 무시하므로 `postgresql.image.registry`와 `postgresql.imagePullSecrets`를 씁니다. valkey의 `helm test` pod에는 `imagePullSecrets`가 없어서, pull Secret을 쓰는 레지스트리에서는 `helm test`가 이미지를 받지 못합니다(`--attach-acr`이면 받음).
- **Bitnami 이미지는 없습니다.** 차트 2.2.1에는 Bitnami sub-chart가 없습니다(postgres는 groundhog2k, Redis는 valkey, 오브젝트 스토리지는 seaweedfs, ClickHouse는 operator). 그래서 Bitnami 카탈로그의 `bitnamilegacy` 이전과 상관없습니다.
- **선행 차트는 접두사를 붙이는 방식이 다릅니다.** cert-manager의 `imageRegistry`는 `quay.io`를 대체하고(경로 포함 가능), clickhouse-operator의 `global.imageRegistry`는 `ghcr.io/clickhouse/clickhouse-operator` 전체 앞에 붙습니다. 원본 호스트를 경로에 남기는 미러링이면 둘 다 맞고, 평평한 구조라면 operator에 `manager.image.repository`가 필요합니다.
- **web과 worker는 기본이 `imagePullPolicy: Always`입니다.** pod가 뜰 때마다(재시작, HPA 확장, 노드 drain) 레지스트리에 묻기 때문에, 레지스트리가 멈추면 새 pod도 못 뜹니다. 덮어쓰지 않는 태그와 함께 `langfuse.image.pullPolicy: IfNotPresent`를 쓰면 피할 수 있습니다. 실습은 기본값 그대로입니다.
- **Docker Hub 제한은 클러스터가 아니라 미러링 단계에 걸립니다.** 14:33 UTC에 태그 하나를 더 미러링하자(이번 실행의 복사 뒤) Docker Hub를 거치는 docker.langfuse.com이 `429 TOOMANYREQUESTS`를 돌려줬습니다. Docker Hub에 로그인해서 미러링합니다(`crane auth login`, `az acr import --username/--password`).
- **kind에서만: 클러스터를 `config_path`로 만들어야 containerd가 `certs.d`를 읽습니다.** kind 0.33 노드 이미지는 이 값이 비어 있어서, 05-private-registry.sh가 그 패치로 클러스터를 만들고, 패치 없는 기존 클러스터는 거부합니다.

**업그레이드 경로(이미지나 차트 버전 올리기. CVE 패치도 같음).**

1. 새 버전을 쓰는 values로 렌더링해 이미지를 뽑습니다. `helm template … | grep -E 'image:|repository:|tag:'`, operator CR의 `repository`/`tag`도 봅니다. [private-registry-images.txt](private-registry-images.txt)와 비교해 새 참조만 미러링하면 됩니다. 태그 하나가 바뀌는 패치(예: ClickHouse 26.8.36.3 → 더 새 26.8 빌드)라면 한 줄입니다.
2. 새 참조를 digest를 유지해 미러링합니다. `crane cp <src> <registry>/<src>`, ACR에서는 `az acr import --name <acr> --source <src> --image <src 경로>:<tag>`(실행 안 함). 새 차트 버전은 langfuse(일반 저장소)는 `helm pull` + `helm push`, OCI 차트는 `crane cp`/`az acr import`입니다.
3. 고정값을 바꿉니다. 차트의 `--version`이나 태그 키(`langfuse.image.tag`, `clickhouse.cluster.image.tag`, `clickhouse.keeper.image.tag`)를 바꾸고 같은 values로 `helm upgrade`합니다.
4. `06-private-registry-checks.sh`(또는 같은 생각: 모든 `imageID`가 레지스트리에서 왔고 원본 digest와 같은지)를 돌립니다. 빠뜨린 참조는 그냥 지나가지 않습니다. 노드가 원본에 닿지 못하므로 pod는 ImagePullBackOff에 머물고, rollout은 기존 pod가 계속 서비스하는 채로 멈춥니다.
5. 롤백 기간이 끝날 때까지 이전 태그를 레지스트리에 둡니다.

2026-11-04 측정(같은 조건): 미러링하지 않은 채 `langfuse.worker.image.tag=4.71.0`을 넣었습니다. 새 worker pod는 ErrImagePull(`privreg.lab.test`의 `NotFound`, 다른 곳은 시도하지 않음)에 머물렀고, rollout은 2개 중 1개 갱신에서 멈췄으며, 4.70.1 worker 2개는 계속 서비스했습니다. `helm rollback`으로 되돌렸습니다. 뒷부분(4.71.0 미러링 후 rollout 완료)은 **실행하지 못했습니다**. 그 미러링이 Docker Hub 제한에 걸렸습니다(아래).

**AKS + ACR에서는(Azure 문서 기준, 실행 안 함).**
- `az acr import --name <acr> --source docker.io/clickhouse/clickhouse-server:26.8.36.3 --image docker.io/clickhouse/clickhouse-server:26.8.36.3`은 멀티 아키텍처 이미지를 서버 쪽에서 복사하고 digest를 유지합니다. Docker Hub 원본은 rate limit 때문에 `--username/--password`를 줍니다. import 대신 ACR 캐시 규칙(pull-through cache)을 쓸 수도 있습니다.
- `az aks update -n <aks> -g <rg> --attach-acr <acr>`은 kubelet identity에 AcrPull을 줍니다. 그러면 노드가 `imagePullSecrets` 없이 받고, values의 pullSecrets 줄은 빼도 됩니다. 토큰이나 service principal을 쓰면 kind에서처럼 남깁니다.
- ACR은 `az acr update --anonymous-pull-enabled true`(Standard, Premium)를 켜지 않으면 익명 pull을 허용하지 않습니다. 기본은 꺼짐이고, 여기서 htpasswd를 건 `registry:2`가 그 역할입니다.
- ACR의 Helm 차트는 OCI 아티팩트입니다. `helm registry login <acr>.azurecr.io`(토큰은 `az acr login --name <acr> --expose-token`), `helm push langfuse-2.2.1.tgz oci://<acr>.azurecr.io/charts`, `helm install langfuse oci://<acr>.azurecr.io/charts/langfuse --version 2.2.1`.
- AKS에서 공개 레지스트리를 막는 것은 containerd 설정이 아니라 egress 통제(Azure Firewall 또는 UDR)입니다. AKS는 자체 시스템 이미지 때문에 `mcr.microsoft.com`이 계속 필요합니다. network isolated 클러스터라면 시스템 이미지도 사설 ACR 캐시에서 옵니다.

### 파일로 전달한 이미지

**2026-12-03 kind에서 측정.** 고객 쪽에서 누구도 공개 레지스트리에서 받을 수 없는 경우입니다. 이미지는 파일로 점프 호스트에 도착하고, 거기서 누군가 load해서 사설 레지스트리(ACR)에 push합니다. 버전: 차트 **langfuse 2.3.2**(Langfuse 4.88.0, 차트 기본값), ClickHouse 26.8.36.3, clickhouse-operator-helm 0.0.8, cert-manager v1.20.2. 이미지는 [private-registry-images-2.3.2.txt](private-registry-images-2.3.2.txt)의 14개이고 **linux/amd64만** 담았습니다.

[07-offline-files.sh](07-offline-files.sh)가 양쪽을 모두 실행합니다. 인터넷이 되는 송신 측에서는 이미지를 다섯 가지 방법으로 내보냅니다. 수신 측(`OFFLINE_FILES=1`로 실행한 `05-private-registry.sh`가 호출)에서는 파일마다 sha256을 확인하고, 인터넷이 없는 점프 호스트에서 load와 push를 한 뒤 digest를 비교합니다. 그다음 노드를 잠근 채 push된 이미지로 설치했습니다.
- 05: 6개 PASS. 그 안에서 실행된 07 수신 단계는 10개 PASS
- [03-checks.sh](03-checks.sh): 19개 PASS
- [06-private-registry-checks.sh](06-private-registry-checks.sh): 7개 PASS

모든 pod의 imageID는 `privreg.lab.test/…@<원본 amd64 digest>`입니다. 단계마다 스크린샷을 하나씩 남긴 기록은 [results/offline-files/steps.md](results/offline-files/steps.md)에 있습니다.

조건:
- **호스트:** Apple Silicon Mac의 Docker Desktop 29.10.1(12 CPU / 16 GiB).
- **송신 측과 점프 호스트:** 각각 비어 있는 `docker:29-dind` daemon(29.10.1). 하나는 containerd image store, 다른 하나는 classic overlay2 store입니다.
- **도구:** skopeo 1.24.1, `registry:2.8.3`(htpasswd, TLS), kind 0.33.0(Kubernetes v1.37.0, containerd 2.3.4).
- **점프 호스트에는 인터넷이 없음:** 다른 멤버가 레지스트리뿐인 `--internal` Docker 네트워크에 둡니다. registry-1.docker.io는 DNS 조회가 실패하고, 1.1.1.1에는 닿지 않으며, 레지스트리는 401을 돌려줍니다.
- **에뮬레이션:** kind 노드가 arm64라서 amd64 이미지는 Docker Desktop의 x86-64 에뮬레이션으로 실행됐습니다(pod 안의 `uname -m`은 `x86_64`). amd64 노드를 쓰는 AKS에서는 필요 없습니다.

걸린 시간:
- 내보내기: 네 가지 방법에 18분 25초, 다섯 번째에 4분 59초. 이 연결의 다운로드 속도를 따릅니다.
- 받기: 05 전체에 4분 28초.
- 설치: 01은 43초, 02는 1분 40초, 03은 58초.

```bash
cd labs/v4/langfuse-k8s
./07-offline-files.sh export                                  # 송신 측(인터넷): .offline-files/에 파일과 SHA256SUMS
OFFLINE_FILES=1 CHART_VERSION=2.3.2 ./05-private-registry.sh  # 수신 측: sha256, 점프 호스트에서 load/copy와 push, 차트, 노드 잠금
PRIVATE_REGISTRY=1 CHART_VERSION=2.3.2 ./01-kind-up.sh
PRIVATE_REGISTRY=1 CHART_VERSION=2.3.2 ./02-install.sh
./03-checks.sh; ./06-private-registry-checks.sh
./99-down.sh; ./07-offline-files.sh clean; docker rm -f langfuse-k8s-registry; docker volume rm langfuse-k8s-registry-data
```

**방법별 digest.** 비교 기준은 원본의 linux/amd64 **platform manifest** digest입니다. index digest가 아니라, index에 `skopeo inspect --raw`를 실행해서 얻은 linux/amd64 항목입니다. 방법마다 같은 이미지 14개를 옮겼습니다.

| 방법 | 송신 측 → 점프 호스트 | manifest digest 유지 | config digest 같음 | `rootfs.diff_ids` 같음 | push된 manifest |
|---|---|---|---|---|---|
| `docker pull --platform linux/amd64` + `docker save --platform linux/amd64` → `docker load` + `docker tag` + `docker push` | containerd store → containerd store | **14 / 14** | 14 / 14 | 14 / 14 | 원본 그대로(Docker v2 8개, OCI 6개) |
| 같음 | containerd → classic | 0 / 14 | 14 / 14 | 14 / 14 | 14개 Docker v2, 레이어 재압축 |
| 같음 | classic → containerd | 0 / 14 | 14 / 14 | 14 / 14 | 14개 OCI |
| 같음 | classic → classic | 0 / 14 | 14 / 14 | 14 / 14 | 14개 Docker v2, 레이어 재압축 |
| `skopeo copy --override-os linux --override-arch amd64 docker://… oci-archive:…` 다음 `skopeo copy oci-archive:… docker://…` | daemon 없음 | 6 / 14 | 6 / 14 | 14 / 14 | 14개 OCI: Docker v2 원본 8개가 변환됨 |
| 같은 명령 두 번 모두 **`--preserve-digests`** | daemon 없음 | **14 / 14** | 14 / 14 | 14 / 14 | 원본 그대로 |
| `skopeo copy … docker-archive:…` 다음 `skopeo copy docker-archive:… docker://…` | daemon 없음 | 0 / 14 | 14 / 14 | 14 / 14 | 14개 Docker v2, 레이어 재압축 |

**`docker save` / `load`는 양쪽 Docker가 모두 containerd image store를 쓸 때만 digest가 유지됩니다.** 새로 설치한 Docker Engine 29는 이 store가 기본입니다. 예전 버전에서 업그레이드한 호스트는 대개 classic store를 그대로 씁니다. `docker info -f '{{.DriverStatus}}'`에서 `io.containerd.snapshotter.v1`이 보이는지 확인하세요. 어느 한쪽이라도 classic store면 push할 때 manifest와 레이어 blob이 새로 만들어집니다. classic store는 레이어를 압축하지 않고 보관하다가 push할 때 다시 압축하기 때문입니다. 그래도 이미지는 똑같이 실행됩니다. config와 레이어 내용은 바뀌지 않습니다.

`--preserve-digests` 없는 `oci-archive`는 원본 manifest 형식에 따라 결과가 갈립니다. Langfuse web·worker, cert-manager 이미지 5개, Azurite는 레지스트리에 Docker v2 schema 2로 올라가 있고, skopeo는 `--preserve-digests`를 주지 않으면 이를 OCI로 바꿔 씁니다. ClickHouse 이미지, operator, Postgres, Redis, busybox는 원래 OCI라서 digest가 유지됐습니다.

송신 측의 `docker image inspect .Id`는 containerd store에서는 원본 index digest, classic store에서는 config digest입니다([sender-image-ids.tsv](results/offline-files/sender-image-ids.tsv)). 둘 다 노드가 받는 platform digest가 아닙니다.

**크기, MB(10⁶ 바이트).** 이미지마다 amd64 다운로드 크기(config + 압축 레이어)와, 방법별로 만든 파일 크기입니다. skopeo oci-archive 파일은 `--preserve-digests`가 있든 없든 크기가 같습니다. containerd store의 `docker save`는 원래 압축된 레이어를 그대로 담은 OCI layout을 쓰고, 일부 Docker Hub 이미지에 붙은 attestation manifest도 함께 담습니다. classic store와 docker-archive는 레이어를 압축하지 않고 써서 약 3.2배 큽니다. 파일별 sha256: [files.tsv](results/offline-files/files.tsv).

| 이미지(linux/amd64) | 원본 manifest | linux/amd64 platform digest | amd64 MB | docker save, containerd store | docker save, classic store | skopeo oci-archive | skopeo docker-archive |
|---|---|---|--:|--:|--:|--:|--:|
| `docker.langfuse.com/langfuse/langfuse:4.88.0` | Docker v2 | `sha256:c31fab4a6e27b6263ca6ae77b9644e95c2546ecaa53bcbc2dc5a79aa89f72c97` | 234.3 | 234.3 | 761.1 | 234.3 | 761.1 |
| `docker.langfuse.com/langfuse/langfuse-worker:4.88.0` | Docker v2 | `sha256:904542f18910625d2adcee1dfab1115853da030284cc085eae1ca419f6df4eb7` | 178.5 | 178.5 | 601.9 | 178.5 | 601.9 |
| `docker.io/clickhouse/clickhouse-server:26.8.36.3` | OCI | `sha256:0805f9f529673d2a68d1fb50dfef90f30f1710bb1b62d4c3f1d1a99d37459ecc` | 279.9 | 283.1 | 908.4 | 279.9 | 908.4 |
| `docker.io/clickhouse/clickhouse-keeper:26.8.36.3` | OCI | `sha256:13ffbc02f13166efb9168d0ae441b1d13c39b7a286027e9b83d59c31abf82cec` | 168.2 | 168.8 | 532.4 | 168.2 | 532.4 |
| `ghcr.io/clickhouse/clickhouse-operator:v0.0.8` | OCI | `sha256:5315c81a6570f4046f8651cc04b4851f6849d7bf12d6dd9759433b95124137c9` | 40.8 | 40.9 | 92.9 | 40.9 | 92.9 |
| `quay.io/jetstack/cert-manager-controller:v1.20.2` | Docker v2 | `sha256:b8ba5a5d5cd1d9fd8276e900e0a9173b5b8a57bb30a147cffb34b1d33c9b9ab0` | 23.6 | 23.6 | 82.6 | 23.6 | 82.6 |
| `quay.io/jetstack/cert-manager-webhook:v1.20.2` | Docker v2 | `sha256:2efc99557cf53745f06d9485d64974ab798339a4f08fce68453fff86f4f62792` | 19.5 | 19.5 | 67.2 | 19.5 | 67.2 |
| `quay.io/jetstack/cert-manager-cainjector:v1.20.2` | Docker v2 | `sha256:9459fdf3a31d38b8f482c3975babec3d6150e320998208052a0a751763f64dc7` | 16.4 | 16.4 | 57.5 | 16.4 | 57.5 |
| `quay.io/jetstack/cert-manager-startupapicheck:v1.20.2` | Docker v2 | `sha256:0839111a33ea8da166017acad85b15404197bb7e8f791e977474413f8c96cd5e` | 14.5 | 14.5 | 44.3 | 14.5 | 44.3 |
| `quay.io/jetstack/cert-manager-acmesolver:v1.20.2` | Docker v2 | `sha256:c391aa61f7fc5cef0315c30dbc9e228c92a75a8dc3d28d5f8bdfef3ea558196a` | 8.2 | 8.2 | 24.1 | 8.2 | 24.1 |
| `docker.io/postgres:17.11` | OCI | `sha256:996e9dc583ba9f0265a2c75547a9c95fb22c251e394749cab205a0a00e1856a1` | 161.4 | 167.2 | 461.2 | 161.4 | 461.2 |
| `docker.io/redis:7.2.16` | OCI | `sha256:7cd025cf5b832cc4780477f5bb22df4c90fc6c0e0aab775593c5147b7aed3fc1` | 43.2 | 45.6 | 115.6 | 43.2 | 115.6 |
| `mcr.microsoft.com/azure-storage/azurite:3.37.0` | Docker v2 | `sha256:f9791d0a0613e93057c06ae31f7ac0c0222f0530590e67e020b0986c66a36fa6` | 113.8 | 113.8 | 382.1 | 113.8 | 382.1 |
| `docker.io/library/busybox:1.37.0` | OCI | `sha256:66a6306db78bf2dbf3487f293aa8d6990d8e506fdffab9cc43fe422becf886e4` | 2.2 | 2.2 | 4.7 | 2.2 | 4.7 |
| **이미지 14개** | Docker v2 8개, OCI 6개 | | **1,304** | **1,317** | **4,136** | **1,305** | **4,136** |

**"이미지를 메일로 보내고 점프 호스트에서 push"하는 경우의 권장 방법.**
1. **송신 측:** 이미지마다 `skopeo copy --preserve-digests --override-os linux --override-arch amd64 docker://<src> oci-archive:<file>.tar:<src>`. 이어서 `shasum -a 256 *.tar > SHA256SUMS`, 그리고 원본 platform digest 목록(`skopeo inspect --raw docker://<src>`의 linux/amd64 항목)을 함께 보냅니다. 이 실습의 이미지 14개는 파일 합계 1.3 GB, 가장 큰 파일이 280 MB(clickhouse-server)입니다. 보통의 메일 첨부 한도를 훨씬 넘으므로 파일 전송 수단을 준비하거나 `split`과 `cat`으로 나눠 보내세요(여기서는 시험하지 않음). sha256은 다시 합친 파일로 확인합니다.
2. **점프 호스트:** `shasum -a 256 -c SHA256SUMS` 후 `skopeo copy --preserve-digests oci-archive:<file>.tar docker://<acr>.azurecr.io/<path>:<tag>`. Docker daemon이 필요 없고, image store에 따라 결과가 달라지지 않습니다. ACR 로그인은 토큰(`az acr login --name <acr> --expose-token`)이나 저장소 범위 토큰으로 합니다(실행하지 않음).
3. **확인:** push된 digest(`skopeo inspect --raw docker://<acr>…` 또는 ACR의 manifest 목록)가 목록의 platform digest와 같아야 합니다. 설치 후에는 모든 pod의 `imageID`가 그 digest여야 합니다(06의 확인 B).

Docker를 꼭 써야 한다면 양쪽 모두 containerd image store에 두고 `docker save --platform linux/amd64`, `docker load`, `docker push`를 실행한 뒤 같은 digest 확인을 합니다.

그래도 digest가 바뀐다면(classic store, docker-archive, manifest 변환) 대신 다음을 확인합니다.
- load 전에 파일 sha256을 SHA256SUMS와 대조
- push 후 config digest: push된 manifest의 `.config.digest`, 또는 classic store 호스트의 `docker image inspect .Id`
- config 안의 레이어 `rootfs.diff_ids`

config digest는 모든 docker 경로와 docker-archive에서 그대로였습니다. `rootfs.diff_ids`는 모든 경로에서 그대로였습니다. `--preserve-digests` 없는 oci-archive는 변환한 이미지 8개의 config를 다시 썼지만 diff_ids는 같았습니다. 이 경우에는 새 digest나 tag로 고정합니다.

**차트 2.3.2가 사설 레지스트리 설치에서 2.2.1과 달라진 점**(2026-12-03 렌더링과 이번 설치 기준):
- **이미지 목록:** Langfuse tag만 4.70.1 → 4.88.0(차트 appVersion)으로 바뀌었습니다. 이 값으로는 여전히 hook과 init container가 렌더링되지 않습니다. 새 AI gateway(`docker.langfuse.com/langfuse/ai-gateway`, beta)는 기본이 꺼짐이라 켤 때만 미러링하면 됩니다.
- **`global.imageRegistry`와 이미지별 `registry` 키:** web·worker의 기본값이 이제 `repository: langfuse/langfuse`와 `registry: docker.langfuse.com`입니다. `global.imageRegistry=privreg.lab.test`만 주면 `privreg.lab.test/langfuse/langfuse:4.88.0`, `privreg.lab.test/clickhouse/clickhouse-server`로 렌더링됩니다. 원본 호스트와 관계없이 접두사 하나를 쓰는 평평한 구조입니다. repository가 이미 호스트로 시작하면 그대로 쓰므로 [values-private-registry.yaml](values-private-registry.yaml)은 고치지 않고 동작했습니다(렌더링과 설치 모두). Langfuse와 ClickHouse용 전역 pull Secret은 여전히 없으니 `pullSecrets` 키 세 개는 그대로 둡니다.
- **`clickhouse.crdCheck`**(기본 true)는 ClickHouse CRD가 있는 클러스터가 없으면 `helm template`을 실패시킵니다. 2.2.1과 같은 검사입니다. 오프라인에서는 `--set clickhouse.crdCheck=false`나 `--api-versions clickhouse.com/v1alpha1/ClickHouseCluster --api-versions clickhouse.com/v1alpha1/KeeperCluster`로 렌더링합니다. operator가 있는 클러스터에 설치할 때는 통과했습니다.
- **probe와 환경 변수:** worker에 readiness probe(`/api/ready`, Postgres와 Redis 확인)가 생겼습니다. web에는 `LANGFUSE_AI_GATEWAY_DEPLOYED=false`가 붙습니다. 새 선택 키(렌더링으로만 확인): `terminationGracePeriodSeconds`, ClickHouse·Keeper의 `annotations`, `labels`, probe, security context, `serviceAccountName`, `externalSecret`.
- **실습 쪽 변경:**
  - `CHART_VERSION=2.3.2`가 02와 05의 차트, 01의 blob-init 이미지(4.88.0)를 정합니다. 4.88.0 이미지 안의 Azure SDK 경로는 4.70.1과 같습니다.
  - 스크린샷용으로 [values-kind.yaml](values-kind.yaml)에 `LANGFUSE_INIT_USER_*` UI 사용자를 추가했습니다(비밀번호는 01이 생성).
  - 03-checks.sh가 첫 trace ID를 출력합니다.

**실행하지 않은 것:** ACR 자체, skopeo로 ACR 로그인, 파일 나누기, Windows나 Podman 점프 호스트, Enterprise 라이선스(UI에 `v4.88.0 OSS`로 표시. 이미지 전달과는 관계없음).

### Azure Blob으로 백업과 복구 (ClickHouse의 BACKUP)

**2026-12-10 kind에서 측정**, chart langfuse 2.3.2(Langfuse 4.88.0), ClickHouse 26.8.36.3, clickhouse-operator 0.0.8, Azure Blob 대신 Azurite 3.37.0. kind 0.33.0, Docker 29.10.1(12 CPU / 16 GiB). 운영 구성(shard 1 × replica 3, values-base.yaml)과 개발 구성(replica 1, 아래 [values-dev.yaml](values-dev.yaml))에서 한 번씩 돌렸습니다.

기본 기능입니다. 별도 도구나 파이프라인이 필요 없습니다. ClickHouse가 SQL로 Blob 컨테이너에 바로 백업하고, 증분 백업은 같은 명령에 `base_backup`만 붙입니다.

```sql
-- 한 번만. operator가 named collection을 Keeper에 두므로(named_collections_storage.type = keeper_encrypted)
-- ON CLUSTER 없이 만들면 모든 replica에 보입니다
CREATE NAMED COLLECTION azbk AS connection_string = '<스토리지 계정 연결 문자열>', container = 'chbackup';

BACKUP DATABASE default ON CLUSTER 'default' TO AzureBlobStorage(azbk, blob_path = 'lf-full');
BACKUP DATABASE default ON CLUSTER 'default' TO AzureBlobStorage(azbk, blob_path = 'lf-inc')
  SETTINGS base_backup = AzureBlobStorage(azbk, blob_path = 'lf-full');

-- 유실 뒤, web과 worker를 멈춘 상태에서
RESTORE DATABASE default ON CLUSTER 'default' FROM AzureBlobStorage(azbk, blob_path = 'lf-inc');
```

[08-backup-restore.sh](08-backup-restore.sh)가 처음부터 끝까지 돌립니다. trace 1,000개, 전체 백업, trace 300개 더, 증분 백업, web·worker 0으로, `DROP DATABASE default ON CLUSTER … SYNC`, 증분 백업에서 복원, web·worker 다시 올림. 로그는 [results/blob-backup/](results/blob-backup/)에 있습니다.

- **replica 3개:** 복원 뒤 replica마다 `events_full`·`events_core` 1,300행과 테이블 25개로, 증분 백업 시점과 같았습니다. web은 `No pending migrations to apply`를 남겼고(schema_migrations도 복원됨), 전체 백업 전 trace와 증분 백업 전 trace를 public API로 다시 읽었습니다. 이어서 [03-checks.sh](03-checks.sh)가 19개 모두 통과했습니다(새 수집, 세 replica에 행, replica·Keeper 장애). 전체 백업 2초, 증분 1초, 복원 4초.
- **증분 크기:** Blob에 저장된 크기는 전체 164개 / 773,404 bytes, 증분(1,000개 뒤 300개 추가) 54개 / 603,506 bytes였습니다. 증분 백업은 기준 백업에 없는 data part를 담는데, 기준 백업 뒤에 머지된 part도 새 part라서 작고 자주 쓰는 테이블에서는 전체와 크기가 비슷할 수 있습니다. 실제 데이터 양으로 재 봐야 합니다.
- **replica 1개(개발 구성):** 같은 스크립트로 1,300행까지 복원됐습니다. 전체 140개 / 470,058 bytes, 증분 34개 / 193,274 bytes.
- **키:** ClickHouse 26.8은 연결 문자열을 그대로 넣어도 `AccountKey`를 `system.backups`와 `system.query_log`에서 `[HIDDEN]`으로 가립니다. named collection을 쓰면 명령에도 키가 나오지 않습니다.
- **운영 DB 옆에 다른 이름으로 복원하는 것은 안 됐습니다:** `RESTORE DATABASE default AS restore_check ON CLUSTER …`가 `REPLICA_ALREADY_EXISTS`로 실패했습니다. DB 엔진이 `Replicated`(operator가 만듦)라 사본이 같은 Keeper 경로를 쓰려고 하기 때문입니다. 복원 시험은 다른 클러스터에서 하십시오.
- **Private Endpoint(실행하지 않음):** ClickHouse는 스토리지 계정의 blob 주소로 접속할 뿐입니다. Private Endpoint와 Private DNS zone이 있으면 그 이름이 사설 IP로 풀리므로 ClickHouse 쪽은 바뀌는 것이 없습니다. 백업 컨테이너를 Langfuse 컨테이너 옆에 두든 다른 계정에 두든 같습니다.
- **실행하지 않은 것:** 실제 스토리지 계정, Private Endpoint, 키 대신 managed identity, 큰 데이터, 주기 실행(ClickHouse OSS에는 스케줄러가 없어 보통 Kubernetes CronJob으로 SQL을 돌림), 새 클러스터로 복원. Postgres(Flexible Server 자체 백업)와 Langfuse의 Blob 컨테이너(원본 이벤트)는 이 백업에 들어가지 않습니다.

### 개발망용 최소 설치 (values-dev.yaml)

**2026-12-10 kind에서 측정**(버전 같음). [values-dev.yaml](values-dev.yaml)을 마지막에 겹칩니다(AKS에서는 `-f values-base.yaml -f values-aks.yaml -f values-dev.yaml`). web 1, worker 1, ClickHouse replica 1, Keeper 1, HPA·PDB 없음, 모두 `app` 풀에 둡니다. ClickHouse는 replica 하나로도 cluster 모드를 유지해 스키마와 DDL이 운영과 같습니다. Keeper는 여전히 필요합니다(chart의 ClickHouseCluster가 replica 하나여도 `keeperClusterRef`를 요구).

- 빈 ClickHouse·Postgres에서 설치: ClickHouse·Keeper 준비 52초, web·worker 107초, pod 다섯 개가 노드 하나에 올라갔습니다.
- 요청 합계 3.25 CPU / 8.5 GiB. D4s_v5(4 vCPU / 16 GiB)는 할당 가능 CPU 3,860m, 메모리 11.5 GiB이고 DaemonSet이 약 335m를 쓰므로([langfuse-aks](../langfuse-aks/README.md#app-pool-3--4-vcpu-is-too-small)) 약 3,525m가 남아 한 대에 들어갑니다(계산값, 이 구성으로 AKS에 설치하지는 않음).
- 실제 사용(trace 4,000개를 보내는 동안 10초마다 측정): 메모리 합계 약 3.6 GiB(web 1.29 GiB, worker 0.92, ClickHouse 1.19, Keeper 0.21), CPU는 pod마다 0.1 미만. Postgres 16 MB·연결 10개, Redis 최대 7.9 MB. 자세한 것은 [results/blob-backup/dev-usage.md](results/blob-backup/dev-usage.md).
- 나중에 replica를 1개에서 3개로 늘리는 것은 업그레이드가 아니라 새 설치입니다. 운영은 운영 값으로 따로 설치하십시오.

### 파일

| 파일 | 내용 |
|---|---|
| [values-base.yaml](values-base.yaml) | 사이징과 배치, 모든 클라우드 공통 |
| [values-aks.yaml](values-aks.yaml) · [values-eks.yaml](values-eks.yaml) · [values-gke.yaml](values-gke.yaml) | 클라우드마다 더하는 부분 |
| [storageclass-eks.yaml](storageclass-eks.yaml) | EKS용 gp3 StorageClass |
| [values-kind.yaml](values-kind.yaml) | kind용 overlay: 사양, 대체 서비스 주소, 스토리지 클래스, headless init |
| [secret-example.yaml](secret-example.yaml) | `langfuse` Secret의 키 |
| [kind-config.yaml](kind-config.yaml) · [standins.yaml](standins.yaml) | 노드 풀 모양의 kind 클러스터, Postgres, Redis, Azurite |
| [values-private-registry.yaml](values-private-registry.yaml) | 차트의 모든 이미지를 사설 레지스트리에서, pull Secret과 함께 |
| [private-registry-images.txt](private-registry-images.txt) · [private-registry.inc.sh](private-registry.inc.sh) | 미러링할 이미지와 차트, 스크립트가 쓰는 레지스트리 이름 |
| `01`–`04`, `99` | 설정, 설치, 확인, 클라우드 렌더 검사, 정리 |
| `05`, `06` | 사설 레지스트리: 레지스트리, 미러링, 잠근 노드, pull 대조 실험, 다른 곳에서 받은 것이 없는지 확인 |
| `07` · [private-registry-images-2.3.2.txt](private-registry-images-2.3.2.txt) | 파일로 전달한 이미지(2026-12-03): 다섯 가지 방법으로 내보내기, 인터넷 없는 점프 호스트에서 받기, digest 비교(`OFFLINE_FILES=1 ./05-private-registry.sh`). 차트 2.3.2의 이미지 목록 |
| [results/offline-files/](results/offline-files/steps.md) | 그 실행의 단계 기록, 스크린샷, 로그, digest 표 |
| [private-registry-images-2.4.0.txt](private-registry-images-2.4.0.txt) · [results/chart-2.4.0/](results/chart-2.4.0/run.md) | 차트 2.4.0의 이미지 목록(렌더링 기준, 미러링·파일 전달은 하지 않음)과 2026-12-14의 2.4.0 설치·확인·백업 실행 |
| `08` · [values-dev.yaml](values-dev.yaml) | Azure Blob으로 ClickHouse BACKUP·증분·RESTORE(2026-12-10), 개발망 최소 설치 |
| [results/blob-backup/](results/blob-backup/) | 그 실행의 로그와 개발 구성 사용량 |
