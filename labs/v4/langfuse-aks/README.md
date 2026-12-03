# Langfuse on AKS with Azure managed services, from images delivered as files

[English](#english) | [한국어](#한국어)

---

## English

**Verified end to end on Azure on 2026-12-03** (Korea Central): chart **langfuse 2.3.2** (Langfuse 4.88.0, OSS) with ClickHouse 26.8.36.3 (clickhouse-operator 0.0.8, 1 shard × 3 replicas, Keeper × 3) and cert-manager v1.20.2, on a **private AKS cluster** (Kubernetes 1.36.5, Azure CNI overlay) that pulls only from **ACR Premium over a private endpoint**, against **Azure Database for PostgreSQL Flexible Server 17** (zone-redundant HA, VNet-integrated), **Azure Managed Redis** (Balanced B5, TLS on 10000, NoCluster, NoEviction, private endpoint) and **Blob Storage** (ZRS, private endpoint). Every image and chart arrived as a file: exported with skopeo on a workstation, copied to a jump VM in the VNet, checked against SHA256SUMS, `docker load`-ed and pushed to ACR. [jump/03-checks.sh](jump/03-checks.sh) passed **29 of 29 checks twice** (54 s and 1 min 3 s). The resource group was deleted afterwards.

What this run adds to [langfuse-k8s](../langfuse-k8s/README.md), which was verified on kind with stand-ins:

- **The app pool in `values-base.yaml`'s README is too small.** With 3 × 4 vCPU nodes, one of the four web/worker pods at the HPA minimum stayed Pending. 3 × 8 vCPU fits all four, and 9 of the 10 pods at the HPA maximum ([below](#app-pool-3--4-vcpu-is-too-small)).
- **The staged first install has to wait for all three ClickHouse replicas**, not for `condition=Ready`. If it doesn't, the migrations fail with "Dirty database version 5" ([below](#the-first-install-wait-for-3-replicas-not-ready)).
- **Images delivered as files get new digests in ACR.** Integrity is checked on the files (SHA256SUMS) and on the image ID, not on the source digest ([below](#images-as-files-sizes-and-digests)).

### What was built

![Resource list and node pools of the lab resource group](results/aks-run/screens/81-resource-list.jpg)

| Resource | This run | Notes |
|---|---|---|
| VNet `10.40.0.0/16` | `snet-aks` /20, `snet-pe` /24, `snet-jump` /24, `snet-pg` /24 (delegated to PostgreSQL) | one VNet; private DNS zones linked to it |
| AKS | private cluster, Azure CNI overlay, 1.36.5, `--attach-acr`, app routing add-on (nginx **Internal**) | pools: `system` 1 × D2s_v5 (`CriticalAddonsOnly`), `app` 3 × **D8s_v5** (`workload=app`), `clickhouse` 3 × D8s_v5 (`workload=clickhouse`, taint `dedicated=clickhouse:NoSchedule`), zones 1, 2, 3 |
| ACR | Premium, private endpoint; public access limited to one admin IP for the portal | AKS pulls through the private endpoint (kubelet identity AcrPull) |
| PostgreSQL | Flexible Server 17.11, General Purpose D2ds_v5 (2 vCPU / 8 GiB), 128 GiB, zone-redundant HA (primary zone 1, standby zone 2), private access (VNet integration) | zone `privatelink.postgres.database.azure.com`, database `langfuse` |
| Redis | Azure Managed Redis Balanced B5 (6 GB), Redis 7.4, port 10000, TLS only, NoCluster, NoEviction, access keys, public access off | private endpoint, zone `privatelink.redis.azure.net` |
| Blob | Storage account Standard ZRS, container `langfuse`, private endpoint | access key in the `langfuse` Secret |
| Jump VM | Ubuntu 24.04, D2s_v5, system-assigned identity with AcrPush (ACR) and Azure Kubernetes Service Cluster Admin Role (AKS) | SSH from one admin IP only; the only place that reaches the cluster API |

Lab only, not production: one system node (use 2+), Blob and ACR reachable from an admin IP for the screenshots, ClickHouse 256 GiB per replica instead of the 1,850 GiB that 30 days at 4,000 traces/min need ([langfuse-k8s](../langfuse-k8s/README.md#clickhouse-disk)), no Enterprise licence, a headless first user.

### Run it

Workstation (macOS, az 2.94.0, skopeo 1.24.1, helm 3.x), signed in with `az login`:

```bash
cd labs/v4/langfuse-aks
./01-infra.sh        # VNet, ACR, Blob, Redis, PostgreSQL, jump VM, private AKS + pools, VM roles (idempotent)
./02-export.sh       # the sender: images.txt → .state/bundle (10 images as .tar.gz, 3 charts, SHA256SUMS)
./03-to-jump.sh      # carry the bundle to the jump VM, install tools there, load → tag → push to ACR
az aks approuting update -g rg-langfuse-aks-lab -n aks-langfuse --nginx Internal   # 2 min 40 s
ssh -i .state/id_ed25519 azureuser@<vm> 'bash ~/delivery/02-install.sh'           # cert-manager, operator, Secret, chart
ssh -i .state/id_ed25519 azureuser@<vm> 'bash ~/delivery/03-checks.sh'            # 29 checks
az group delete -n rg-langfuse-aks-lab --yes                                       # everything goes with the group
```

The step log with each command's result is [results/aks-run/steps.md](results/aks-run/steps.md).

### Step by step

**1. Network, ACR and Blob with private endpoints** ([01-infra.sh](01-infra.sh), steps 1–3). Each service gets a private endpoint in `snet-pe` and a private DNS zone linked to the VNet, so its public name resolves to a 10.40.16.x address inside the VNet.

![VNet and its four subnets](results/aks-run/screens/01-vnet-subnets.jpg)
![ACR Premium overview](results/aks-run/screens/02-acr-overview.jpg)
![ACR public network access limited to one IP](results/aks-run/screens/03-acr-public-access.jpg)
![ACR private endpoint](results/aks-run/screens/04-acr-private-endpoint.jpg)
![Storage account, ZRS](results/aks-run/screens/05-storage-overview.jpg)
![Blob container langfuse](results/aks-run/screens/06-storage-container.jpg)
![Blob private endpoint](results/aks-run/screens/07-storage-private-endpoint.jpg)

**2. PostgreSQL Flexible Server** (step 5). Private access in the delegated `snet-pg`, zone-redundant HA, TLS enforced (Langfuse connects with `sslmode=require`).

![PostgreSQL overview: 17.11, D2ds_v5, HA enabled](results/aks-run/screens/30-pg-overview.jpg)
![PostgreSQL networking: private access, VNet integration](results/aks-run/screens/31-pg-networking.jpg)
![PostgreSQL private DNS zone privatelink.postgres.database.azure.com](results/aks-run/screens/32-pg-private-dns.jpg)
![PostgreSQL high availability: zone redundant, healthy, zones 1 and 2](results/aks-run/screens/33-pg-high-availability.jpg)

**3. Azure Managed Redis** (step 4 and the wait). Non-clustered policy and `noeviction`, as Langfuse requires (BullMQ queues); TLS only on port 10000; access-key auth (the key goes to `redis-password` in the Secret).

![Redis overview: Balanced B5, endpoint port 10000, non-TLS disabled](results/aks-run/screens/40-redis-overview.jpg)
![Redis properties: NoCluster, public access disabled, one private endpoint](results/aks-run/screens/41-redis-properties.jpg)
![Redis advanced settings: No Eviction](results/aks-run/screens/42-redis-advanced.jpg)
![Redis private endpoint, approved](results/aks-run/screens/43-redis-private-endpoint.jpg)

**4. Private AKS, node pools, jump VM** (steps 6–8). The API server has no public address, so `kubectl` and `helm` run on the jump VM, which signs in with its managed identity (`az login --identity`, `az aks get-credentials --admin`).

![AKS overview: private cluster](results/aks-run/screens/10-aks-overview.jpg)
![AKS node pools as first created, app pool D4s_v5](results/aks-run/screens/11-aks-node-pools.jpg)
![Jump VM overview](results/aks-run/screens/12-vm-jump-overview.jpg)
![Jump VM identity: AcrPush and AKS Cluster Admin role](results/aks-run/screens/13-vm-jump-roles.jpg)

**5. The delivery: images as files** ([02-export.sh](02-export.sh), [images.txt](images.txt)). `skopeo copy --override-os linux --override-arch amd64 docker://<ref> docker-archive:<file>:<ref>` writes the same tar `docker save` would, without a Docker daemon; each tar is gzipped, since `docker load` reads `.tar.gz`.

![The bundle: 10 images, sizes, source digests, SHA256SUMS](results/aks-run/screens/08-export-bundle.jpg)

**6. Into ACR from the jump VM** ([03-to-jump.sh](03-to-jump.sh), [jump/01-load-push.sh](jump/01-load-push.sh)). Files are checked with `sha256sum -c`, ACR's name has to resolve to its private IP, then `docker load` → `docker tag <acr>/<source reference>` → `docker push`; the charts go to `oci://<acr>/charts`.

![Load and push log: sha256 OK, ACR via 10.40.16.5, digests, charts](results/aks-run/screens/22-jump-load-push.jpg)
![ACR repositories after the push](results/aks-run/screens/20-acr-repositories.jpg)
![ACR tag 4.88.0 with the pushed digest](results/aks-run/screens/21-acr-langfuse-tag.jpg)

**7. Install from ACR** ([jump/02-install.sh](jump/02-install.sh)). cert-manager and clickhouse-operator from `oci://<acr>/charts` with registry overrides, the `langfuse` Secret, then the chart in three steps: ClickHouse and Keeper only, one web pod for the migrations, full values. Values: `values-base.yaml` + `values-aks.yaml` (from [langfuse-k8s](../langfuse-k8s/)) + [values-acr.yaml](values-acr.yaml) + [values-lab.yaml](values-lab.yaml), with the hosts from `lab.env`. **2 min 53 s** on the clean run.

![Install log: three steps, pods on their pools](results/aks-run/screens/50-jump-install.jpg)
![Cluster after the install: nodes by zone, pods, disks, internal ingress](results/aks-run/screens/64-cluster-state.jpg)
![Internal load balancer kubernetes-internal, frontend 10.40.0.12](results/aks-run/screens/63-internal-load-balancer.jpg)

**8. Checks** ([jump/03-checks.sh](jump/03-checks.sh)): placement (pools, 3 zones, HPA, PDBs, replicated tables), every pod image from ACR, the Azure wiring (env vars, every service name resolving to a private IP, health through the internal ingress over TLS), the data path (a trace through the OTLP endpoint read back, its row on all 3 replicas, its raw event in Blob, the project in PostgreSQL) and failover (one ClickHouse replica deleted, then one Keeper).

![Checks A to E, all PASS](results/aks-run/screens/60-jump-checks.jpg)
![Checks summary: 29 of 29 passed](results/aks-run/screens/61-jump-checks-summary.jpg)
![Raw OTLP event of the check trace in the Blob container](results/aks-run/screens/62-blob-raw-event.jpg)

**9. The UI** through an SSH tunnel to the jump VM and `kubectl port-forward` (`NEXTAUTH_URL=http://localhost:13001` in this lab; behind the internal ingress in production).

![Sign-in page](results/aks-run/screens/70-ui-sign-in.jpg)
![Projects: aks-lab, v4.88.0 OSS](results/aks-run/screens/71-ui-projects.jpg)
![Tracing: the four check traces](results/aks-run/screens/72-ui-traces.jpg)
![Trace detail of check trace 2f9657add5…](results/aks-run/screens/73-ui-trace-detail.jpg)

### App pool: 3 × 4 vCPU is too small

Measured 2026-12-03 on the clean install. With `app` at 3 × D4s_v5 (allocatable 3,860m CPU, 11.5 GiB each), the second worker stayed **Pending**: `0/7 nodes are available: 3 Insufficient cpu`. Per node: AKS DaemonSets ≈ 335m + one Keeper 500m + one web or worker 2,000m leaves ≈ 1,025m, less than the next 2-CPU pod. So 3 × 4 vCPU holds **3 of the 4 pods at the HPA minimum**, and the HPA can never scale out. The kind run did not show it: its nodes had no such limit, and the check that should have caught it selected no pods (fixed: `app in (web,worker)`, and a new check "4 Running").

A new pool `app8` of 3 × D8s_v5 (allocatable 7,820m, 32 GiB) was added (102 s) and the old pool deleted (158 s; AKS cordons and drains under the PDBs). Health through the internal ingress every 2 s answered **200 to all 79 probes**. Then, with the HPA minimum raised to the maximum (web 4, worker 6) for 150 s: **9 of 10 pods ran**, 1 Pending, each node at 88–89 % of CPU requested.

![Pool swap D4s_v5 to D8s_v5, 79 probes all 200](results/aks-run/screens/65-app-pool-swap.jpg)
![At HPA maximum: 9 of 10 web and worker pods running](results/aks-run/screens/66-app-pool-at-hpa-max.jpg)
![Node pools after the swap](results/aks-run/screens/67-aks-node-pools-after-swap.jpg)

For the sizing table: **app pool 3 × 8 vCPU / 32 GiB** (D8s_v5). To reach the full HPA maximum, either enable the cluster autoscaler on that pool (`--enable-cluster-autoscaler --min-count 3 --max-count 4`, not run) or cap the worker HPA at 5.

### The first install: wait for 3 replicas, not Ready

On the first attempt the web pod crash-looped with `error: Dirty database version 5`. Migration 5 (`ALTER TABLE traces ON CLUSTER default MATERIALIZE INDEX …`) failed on replicas 1 and 2 with `UNKNOWN_TABLE`. Timeline from the ClickHouseCluster conditions and pod status: `Ready=True` at 17:52:29, when **replica 0 alone** was ready; the migrations ran 17:52:53–55; replicas 1 and 2 became ready, and the operator copied the schema to them (`SchemaInSync`), at 17:52:56. clickhouse-operator 0.0.8 sets `Ready` once one replica runs. The fix in [jump/02-install.sh](jump/02-install.sh): wait for `{.status.readyReplicas}=3` on both CRs and for `condition=SchemaInSync`, then start web. The clean run (empty PostgreSQL database, empty ClickHouse volumes) then migrated without error. The same wait was put into [langfuse-k8s/02-install.sh](../langfuse-k8s/02-install.sh) (not re-run on kind).

### Images as files: sizes and digests

| | tar | gzip |
|---|---|---|
| langfuse 4.88.0 | 761 MB | 230 MB |
| langfuse-worker 4.88.0 | 602 MB | 175 MB |
| clickhouse-server 26.8.36.3 | 908 MB | 275 MB |
| clickhouse-keeper 26.8.36.3 | 532 MB | 165 MB |
| clickhouse-operator v0.0.8 | 93 MB | 40 MB |
| cert-manager × 5 (controller, webhook, cainjector, startupapicheck, acmesolver) v1.20.2 | 276 MB | 80 MB |
| **10 images** | **3.0 GB** | **0.95 GB** |

Export 5 min 25 s + gzip 18 s (workstation, 2026-12-03); copy to the jump VM 953 MB in 214 s (one workstation link to Korea Central; the customer's transfer path decides theirs).

**Every pushed digest differs from the source digest** (all 10, [push log](results/aks-run/screens/22-jump-load-push.jpg)): `docker load` unpacks the image and `docker push` writes a new manifest, so `langfuse:4.88.0` linux/amd64 is `sha256:c31fab4a…` at the source and `sha256:44e07eb4…` in ACR; the pushed digest equalled the image ID that `docker load` reported. Consequences: verify the delivery with the file checksums (SHA256SUMS) and the image IDs, not with the source registry's digests, and pin by tag or by the ACR digest. How to keep the source digests was measured on kind the same day ([litkhai/langfuse-hols#132](https://github.com/litkhai/langfuse-hols/pull/132), 14 images): `skopeo copy --preserve-digests` to an `oci-archive` kept 14 of 14, `docker save`/`load`/`push` with the containerd image store on both sides 14 of 14, the classic store or `docker-archive` 0 of 14, which matches this run. Neither digest-keeping path was run against ACR here.

### Things worth knowing

- **`licenseKey: null` breaks the render** in chart 2.3.2 (`nil pointer evaluating interface {}.secretKeyRef`). For OSS, override with `licenseKey: { secretKeyRef: { name: "", key: "" } }` ([values-lab.yaml](values-lab.yaml)).
- **The chart has no global registry key**: web, worker, ClickHouse and Keeper each get a `repository` with the ACR host ([values-acr.yaml](values-acr.yaml)); cert-manager takes `imageRegistry=<acr>/quay.io`, the operator `global.imageRegistry=<acr>`. With `--attach-acr` no pull Secret is needed. `langfuse.image.pullPolicy: IfNotPresent` (default `Always`) keeps pod restarts independent of ACR.
- **App routing nginx is public by default.** `az aks approuting update --nginx Internal` (2 min 40 s) moved it to an internal load balancer (`10.40.0.12`).
- **A private cluster's Kubernetes resources are not visible in the portal** from outside the VNet; the cluster views here are command output from the jump VM. `az aks command invoke` is the alternative without a VM (not used).
- **Raw events in Blob**: `events/otel/<project id>/<yyyy>/<mm>/<dd>/<hh>/<mi>/<uuid>.json`, 428 B per test trace.
- **azure-cli 2.94.0 pitfalls** (all handled in [01-infra.sh](01-infra.sh)): `az redisenterprise create --no-wait` failed with "The cluster is not yet running" when it also created the database: create the cluster with `--no-database`, the database once it runs. `az postgres flexible-server create` has no `--no-wait` (run it in the background) and rejected both `<server>.private.postgres.database.azure.com` and `<name>.private.postgres.database.azure.com` as zone names (`PrivateDnsZoneNameNotValid`): create `privatelink.postgres.database.azure.com`, link it, pass its ID. `db create` takes `-n`, not `-d`.
- **Lab checks to keep**: [jump/03-checks.sh](jump/03-checks.sh) reads the Blob container from the VM with a 2-minute window before the send (a window starting at the send missed the blob once: VM and Storage clocks).

### Not run

The cluster autoscaler; a digest-preserving transfer into ACR; Entra ID (Workload Identity) for Blob and PostgreSQL instead of keys; Azure Firewall egress control; SSO; the production disk size (1,850 GiB per replica); load. Cost is the sum of the resources above for about two hours; no billing data was read.

### Files

| File | What |
|---|---|
| [env.sh](env.sh) | names, sizes, address ranges; `.state/` holds the suffix, secrets, SSH key, bundle (gitignored) |
| [01-infra.sh](01-infra.sh) | every Azure resource, idempotent |
| [images.txt](images.txt) · [02-export.sh](02-export.sh) | what to deliver; the sender's export |
| [03-to-jump.sh](03-to-jump.sh) | copy to the jump VM, tools, load and push |
| [values-acr.yaml](values-acr.yaml) · [values-lab.yaml](values-lab.yaml) | images from ACR; what this lab changes (OSS, ingress, headless init, disk) |
| [jump/00-tools.sh](jump/00-tools.sh) · [jump/01-load-push.sh](jump/01-load-push.sh) · [jump/02-install.sh](jump/02-install.sh) · [jump/03-checks.sh](jump/03-checks.sh) | on the jump VM |
| [results/aks-run/steps.md](results/aks-run/steps.md) · [results/aks-run/screens/](results/aks-run/screens/) | step log; screenshots (portal header cropped, subscription fields blacked out) |

---

## 한국어

**2026-12-03 Azure(Korea Central)에서 처음부터 끝까지 검증**: 차트 **langfuse 2.3.2**(Langfuse 4.88.0, OSS), ClickHouse 26.8.36.3(clickhouse-operator 0.0.8, 1 shard × 3 replica, Keeper × 3), cert-manager v1.20.2. 클러스터는 **사설 AKS**(Kubernetes 1.36.5, Azure CNI overlay)이고 이미지는 **ACR Premium의 private endpoint**에서만 받습니다. 연결 대상은 **Azure Database for PostgreSQL Flexible Server 17**(zone 이중화 HA, VNet 통합), **Azure Managed Redis**(Balanced B5, 10000 포트 TLS, NoCluster, NoEviction, private endpoint), **Blob Storage**(ZRS, private endpoint)입니다. 이미지와 차트는 모두 파일로 반입했습니다. 작업용 PC에서 skopeo로 내보내 VNet 안의 점프 VM으로 복사하고, SHA256SUMS로 확인한 뒤 `docker load`로 올려 ACR에 push했습니다. [jump/03-checks.sh](jump/03-checks.sh)는 **29개 검사를 두 번 모두 통과**했습니다(54초, 1분 3초). 리소스 그룹은 끝난 뒤 삭제했습니다.

stand-in으로 kind에서 검증한 [langfuse-k8s](../langfuse-k8s/README.md)에 이번 실행이 더하는 것:

- **`values-base.yaml` README의 app 풀은 작습니다.** 4 vCPU 노드 3대에서는 HPA 최소치의 web/worker 4개 중 1개가 Pending에 머뭅니다. 8 vCPU 3대에는 4개가 모두 올라가고, HPA 최대치 10개 중 9개까지 올라갑니다([아래](#app-풀-4-vcpu--3대는-작습니다)).
- **단계별 첫 설치는 `condition=Ready`가 아니라 ClickHouse replica 3개가 모두 뜰 때까지 기다려야 합니다.** 그렇지 않으면 migration이 "Dirty database version 5"로 실패합니다([아래](#첫-설치-ready가-아니라-replica-3개를-기다립니다)).
- **파일로 반입한 이미지는 ACR에서 digest가 바뀝니다.** 무결성은 원본 digest가 아니라 파일 체크섬(SHA256SUMS)과 image ID로 확인합니다([아래](#파일로-반입한-이미지-크기와-digest)).

### 만든 것

![랩 리소스 그룹의 리소스와 노드 풀](results/aks-run/screens/81-resource-list.jpg)

| 리소스 | 이번 실행 | 비고 |
|---|---|---|
| VNet `10.40.0.0/16` | `snet-aks` /20, `snet-pe` /24, `snet-jump` /24, `snet-pg` /24(PostgreSQL에 위임) | VNet 하나, private DNS zone을 여기에 연결 |
| AKS | 사설 클러스터, Azure CNI overlay, 1.36.5, `--attach-acr`, app routing 애드온(nginx **Internal**) | 풀: `system` D2s_v5 × 1(`CriticalAddonsOnly`), `app` **D8s_v5** × 3(`workload=app`), `clickhouse` D8s_v5 × 3(`workload=clickhouse`, taint `dedicated=clickhouse:NoSchedule`), zone 1·2·3 |
| ACR | Premium, private endpoint. 포털 화면용으로 관리자 IP 하나만 공용 접근 허용 | AKS는 private endpoint로 pull(kubelet identity AcrPull) |
| PostgreSQL | Flexible Server 17.11, General Purpose D2ds_v5(2 vCPU / 8 GiB), 128 GiB, zone 이중화 HA(primary zone 1, standby zone 2), private access(VNet 통합) | zone `privatelink.postgres.database.azure.com`, DB `langfuse` |
| Redis | Azure Managed Redis Balanced B5(6 GB), Redis 7.4, 10000 포트, TLS 전용, NoCluster, NoEviction, access key, 공용 접근 꺼짐 | private endpoint, zone `privatelink.redis.azure.net` |
| Blob | 스토리지 계정 Standard ZRS, 컨테이너 `langfuse`, private endpoint | access key는 `langfuse` Secret에 |
| 점프 VM | Ubuntu 24.04, D2s_v5, 시스템 할당 identity에 AcrPush(ACR)와 Azure Kubernetes Service Cluster Admin Role(AKS) | 관리자 IP 하나에서만 SSH, 클러스터 API에 닿는 유일한 곳 |

랩 전용이며 운영 구성이 아닙니다. 시스템 노드가 1대(운영은 2대 이상)이고, Blob과 ACR은 화면 캡처를 위해 관리자 IP에 열어 두었습니다. ClickHouse 디스크는 replica당 256 GiB로, 분당 4,000 trace를 30일 보관하는 데 필요한 1,850 GiB가 아닙니다([langfuse-k8s](../langfuse-k8s/README.md#clickhouse-디스크)). Enterprise 라이선스는 없고, 첫 사용자는 headless init으로 만들었습니다.

### 실행

작업용 PC(macOS, az 2.94.0, skopeo 1.24.1, helm 3.x)에서 `az login`으로 로그인한 상태에서 실행합니다.

```bash
cd labs/v4/langfuse-aks
./01-infra.sh        # VNet, ACR, Blob, Redis, PostgreSQL, 점프 VM, 사설 AKS + 풀, VM 역할 (재실행 안전)
./02-export.sh       # 보내는 쪽: images.txt → .state/bundle (이미지 10개 .tar.gz, 차트 3개, SHA256SUMS)
./03-to-jump.sh      # 번들을 점프 VM으로 복사, 도구 설치, load → tag → ACR push
az aks approuting update -g rg-langfuse-aks-lab -n aks-langfuse --nginx Internal   # 2분 40초
ssh -i .state/id_ed25519 azureuser@<vm> 'bash ~/delivery/02-install.sh'           # cert-manager, operator, Secret, 차트
ssh -i .state/id_ed25519 azureuser@<vm> 'bash ~/delivery/03-checks.sh'            # 29개 검사
az group delete -n rg-langfuse-aks-lab --yes                                       # 그룹과 함께 모두 삭제
```

명령마다 결과를 남긴 단계 로그는 [results/aks-run/steps.md](results/aks-run/steps.md)입니다.

### 단계별 화면

**1. 네트워크, private endpoint를 붙인 ACR과 Blob**([01-infra.sh](01-infra.sh) 1–3단계). 서비스마다 `snet-pe`에 private endpoint를 두고 VNet에 연결한 private DNS zone을 만듭니다. 그래서 VNet 안에서는 공용 이름이 10.40.16.x 주소로 풀립니다.

![VNet과 서브넷 4개](results/aks-run/screens/01-vnet-subnets.jpg)
![ACR Premium 개요](results/aks-run/screens/02-acr-overview.jpg)
![ACR 공용 접근을 IP 하나로 제한](results/aks-run/screens/03-acr-public-access.jpg)
![ACR private endpoint](results/aks-run/screens/04-acr-private-endpoint.jpg)
![스토리지 계정 ZRS](results/aks-run/screens/05-storage-overview.jpg)
![Blob 컨테이너 langfuse](results/aks-run/screens/06-storage-container.jpg)
![Blob private endpoint](results/aks-run/screens/07-storage-private-endpoint.jpg)

**2. PostgreSQL Flexible Server**(5단계). 위임한 `snet-pg`에 private access로 두고, zone 이중화 HA를 켜고, TLS를 강제합니다. Langfuse는 `sslmode=require`로 접속합니다.

![PostgreSQL 개요: 17.11, D2ds_v5, HA 켜짐](results/aks-run/screens/30-pg-overview.jpg)
![PostgreSQL 네트워킹: private access, VNet 통합](results/aks-run/screens/31-pg-networking.jpg)
![PostgreSQL private DNS zone privatelink.postgres.database.azure.com](results/aks-run/screens/32-pg-private-dns.jpg)
![PostgreSQL 고가용성: zone 이중화, Healthy, zone 1과 2](results/aks-run/screens/33-pg-high-availability.jpg)

**3. Azure Managed Redis**(4단계와 대기 단계). Langfuse가 요구하는 대로(BullMQ 큐) 비클러스터 정책에 `noeviction`, 10000 포트 TLS 전용, access key 인증입니다. 키는 Secret의 `redis-password`에 들어갑니다.

![Redis 개요: Balanced B5, 엔드포인트 10000, non-TLS 꺼짐](results/aks-run/screens/40-redis-overview.jpg)
![Redis 속성: NoCluster, 공용 접근 꺼짐, private endpoint 1개](results/aks-run/screens/41-redis-properties.jpg)
![Redis 고급 설정: No Eviction](results/aks-run/screens/42-redis-advanced.jpg)
![Redis private endpoint 승인됨](results/aks-run/screens/43-redis-private-endpoint.jpg)

**4. 사설 AKS, 노드 풀, 점프 VM**(6–8단계). API 서버에 공용 주소가 없으므로 `kubectl`과 `helm`은 점프 VM에서 실행합니다. VM은 managed identity로 로그인합니다(`az login --identity`, `az aks get-credentials --admin`).

![AKS 개요: 사설 클러스터](results/aks-run/screens/10-aks-overview.jpg)
![처음 만든 노드 풀, app 풀 D4s_v5](results/aks-run/screens/11-aks-node-pools.jpg)
![점프 VM 개요](results/aks-run/screens/12-vm-jump-overview.jpg)
![점프 VM identity: AcrPush와 AKS Cluster Admin 역할](results/aks-run/screens/13-vm-jump-roles.jpg)

**5. 반입물: 파일로 만든 이미지**([02-export.sh](02-export.sh), [images.txt](images.txt)). `skopeo copy --override-os linux --override-arch amd64 docker://<ref> docker-archive:<file>:<ref>`는 Docker 데몬 없이 `docker save`와 같은 tar를 만듭니다. `docker load`가 `.tar.gz`를 읽으므로 tar마다 gzip합니다.

![번들: 이미지 10개, 크기, 원본 digest, SHA256SUMS](results/aks-run/screens/08-export-bundle.jpg)

**6. 점프 VM에서 ACR로**([03-to-jump.sh](03-to-jump.sh), [jump/01-load-push.sh](jump/01-load-push.sh)). `sha256sum -c`로 파일을 확인하고, ACR 이름이 private IP로 풀리는지 본 뒤 `docker load` → `docker tag <acr>/<원본 참조>` → `docker push`로 올립니다. 차트는 `oci://<acr>/charts`로 올립니다.

![load·push 로그: sha256 OK, 10.40.16.5로 ACR 접속, digest, 차트](results/aks-run/screens/22-jump-load-push.jpg)
![push 후 ACR 저장소](results/aks-run/screens/20-acr-repositories.jpg)
![push한 digest가 붙은 ACR 태그 4.88.0](results/aks-run/screens/21-acr-langfuse-tag.jpg)

**7. ACR에서 설치**([jump/02-install.sh](jump/02-install.sh)). cert-manager와 clickhouse-operator를 `oci://<acr>/charts`에서 레지스트리만 바꿔 설치하고, `langfuse` Secret을 만든 뒤, 차트를 세 단계로 설치합니다. ClickHouse와 Keeper만, 이어서 migration용 web pod 하나, 마지막으로 전체 값입니다. values는 [langfuse-k8s](../langfuse-k8s/)의 `values-base.yaml`와 `values-aks.yaml`, 이 랩의 [values-acr.yaml](values-acr.yaml)와 [values-lab.yaml](values-lab.yaml)을 겹치고, 호스트는 `lab.env`에서 넣습니다. 깨끗한 상태에서 **2분 53초** 걸렸습니다.

![설치 로그: 세 단계, 풀별 pod](results/aks-run/screens/50-jump-install.jpg)
![설치 후 클러스터: zone별 노드, pod, 디스크, 내부 ingress](results/aks-run/screens/64-cluster-state.jpg)
![내부 로드 밸런서 kubernetes-internal, frontend 10.40.0.12](results/aks-run/screens/63-internal-load-balancer.jpg)

**8. 검사**([jump/03-checks.sh](jump/03-checks.sh)). 다섯 가지를 봅니다.
- 배치: 풀, zone 3개, HPA, PDB, 복제 테이블.
- 이미지: 모든 pod 이미지가 ACR에서 왔는지.
- Azure 연결: 환경 변수, 모든 서비스 이름이 private IP로 풀리는지, 내부 ingress를 거친 TLS health.
- 데이터 경로: OTLP 엔드포인트로 보낸 trace를 다시 읽고, 그 row가 replica 3개 모두에 있는지, 원본 이벤트가 Blob에 있는지, 프로젝트가 PostgreSQL에 있는지.
- 장애 조치: ClickHouse replica 하나, 이어서 Keeper 하나를 삭제.

![검사 A–E 모두 PASS](results/aks-run/screens/60-jump-checks.jpg)
![검사 요약: 29개 중 29개 통과](results/aks-run/screens/61-jump-checks-summary.jpg)
![검사 trace의 원본 OTLP 이벤트가 Blob 컨테이너에](results/aks-run/screens/62-blob-raw-event.jpg)

**9. UI**. 점프 VM으로 SSH 터널을 열고 `kubectl port-forward`로 접속했습니다. 이 랩의 `NEXTAUTH_URL`은 `http://localhost:13001`이고, 운영에서는 내부 ingress 뒤에 둡니다.

![로그인 화면](results/aks-run/screens/70-ui-sign-in.jpg)
![프로젝트: aks-lab, v4.88.0 OSS](results/aks-run/screens/71-ui-projects.jpg)
![Tracing: 검사 trace 4개](results/aks-run/screens/72-ui-traces.jpg)
![검사 trace 2f9657add5…의 상세](results/aks-run/screens/73-ui-trace-detail.jpg)

### app 풀: 4 vCPU × 3대는 작습니다

2026-12-03 깨끗한 설치에서 측정했습니다. `app` 풀이 D4s_v5 × 3대(대당 allocatable CPU 3,860m, 메모리 11.5 GiB)일 때 두 번째 worker가 **Pending**에 머물렀습니다(`0/7 nodes are available: 3 Insufficient cpu`). 노드 한 대에 AKS DaemonSet ≈ 335m, Keeper 500m, web 또는 worker 하나 2,000m가 올라가면 ≈ 1,025m가 남아 다음 2 CPU pod가 들어가지 않습니다. 즉 4 vCPU × 3대에는 **HPA 최소치 4개 중 3개만** 올라가고 HPA는 늘어날 수 없습니다. kind 실행에서는 드러나지 않았습니다. kind 노드에는 이런 제한이 없었고, 이를 잡아야 할 검사는 pod를 하나도 고르지 못하고 있었습니다. 이 검사는 `app in (web,worker)`로 고쳤고, "4 Running" 검사를 새로 넣었습니다.

D8s_v5 × 3대(allocatable 7,820m, 32 GiB)짜리 새 풀 `app8`을 추가하고(102초) 기존 풀을 삭제했습니다(158초, AKS가 PDB를 지키며 cordon·drain). 그동안 2초마다 내부 ingress로 health를 확인했는데 **79번 모두 200**이었습니다. 이어서 HPA 최소치를 최대치(web 4, worker 6)로 올려 150초를 두었더니 **10개 중 9개가 실행**되고 1개가 Pending이었습니다. 노드마다 CPU 요청은 88–89 %였습니다.

![D4s_v5에서 D8s_v5로 풀 교체, 79번 모두 200](results/aks-run/screens/65-app-pool-swap.jpg)
![HPA 최대치: web·worker 10개 중 9개 실행](results/aks-run/screens/66-app-pool-at-hpa-max.jpg)
![교체 후 노드 풀](results/aks-run/screens/67-aks-node-pools-after-swap.jpg)

사이징 표에는 **app 풀 8 vCPU / 32 GiB × 3대**(D8s_v5)를 씁니다. HPA 최대치까지 쓰려면 이 풀에 cluster autoscaler를 켜거나(`--enable-cluster-autoscaler --min-count 3 --max-count 4`, 실행 안 함) worker HPA 최대를 5로 둡니다.

### 첫 설치: Ready가 아니라 replica 3개를 기다립니다

첫 시도에서 web pod가 `error: Dirty database version 5`로 재시작을 반복했습니다. migration 5(`ALTER TABLE traces ON CLUSTER default MATERIALIZE INDEX …`)가 replica 1과 2에서 `UNKNOWN_TABLE`로 실패했습니다. ClickHouseCluster 조건과 pod 상태로 시간순을 맞춰 보면 다음과 같습니다.
- 17:52:29: **replica 0 하나만** 준비된 시점에 `Ready=True`가 됨.
- 17:52:53–55: migration 실행.
- 17:52:56: replica 1과 2가 준비되고, operator가 그쪽으로 스키마를 복사함(`SchemaInSync`).

clickhouse-operator 0.0.8은 replica 하나가 뜨면 `Ready`를 켭니다. 그래서 [jump/02-install.sh](jump/02-install.sh)는 두 CR 모두 `{.status.readyReplicas}=3`과 `condition=SchemaInSync`를 기다린 뒤 web을 띄우도록 고쳤습니다. PostgreSQL DB와 ClickHouse 볼륨을 비운 깨끗한 실행에서는 오류 없이 migration이 끝났습니다. 같은 대기는 [langfuse-k8s/02-install.sh](../langfuse-k8s/02-install.sh)에도 넣었습니다(kind에서 다시 실행하지는 않음).

### 파일로 반입한 이미지: 크기와 digest

| | tar | gzip |
|---|---|---|
| langfuse 4.88.0 | 761 MB | 230 MB |
| langfuse-worker 4.88.0 | 602 MB | 175 MB |
| clickhouse-server 26.8.36.3 | 908 MB | 275 MB |
| clickhouse-keeper 26.8.36.3 | 532 MB | 165 MB |
| clickhouse-operator v0.0.8 | 93 MB | 40 MB |
| cert-manager × 5(controller, webhook, cainjector, startupapicheck, acmesolver) v1.20.2 | 276 MB | 80 MB |
| **이미지 10개** | **3.0 GB** | **0.95 GB** |

내보내기 5분 25초, gzip 18초가 걸렸습니다(작업용 PC, 2026-12-03). 점프 VM 복사는 953 MB에 214초였습니다. 작업용 PC에서 Korea Central까지 회선 하나로 잰 값이고, 고객 환경의 반입 경로가 고객의 시간을 정합니다.

**push한 digest는 10개 모두 원본 digest와 다릅니다**([push 로그](results/aks-run/screens/22-jump-load-push.jpg)). `docker load`가 이미지를 풀고 `docker push`가 manifest를 새로 쓰기 때문입니다. 예를 들어 `langfuse:4.88.0` linux/amd64는 원본에서 `sha256:c31fab4a…`, ACR에서 `sha256:44e07eb4…`이고, push한 digest는 `docker load`가 보고한 image ID와 같았습니다. 그래서 반입물은 원본 레지스트리 digest가 아니라 파일 체크섬(SHA256SUMS)과 image ID로 확인하고, 고정은 태그나 ACR digest로 합니다. 원본 digest를 지키는 방법은 같은 날 kind에서 측정했습니다([litkhai/langfuse-hols#132](https://github.com/litkhai/langfuse-hols/pull/132), 이미지 14개). `skopeo copy --preserve-digests`로 만든 `oci-archive`는 14개 중 14개, 양쪽 모두 containerd image store인 `docker save`/`load`/`push`도 14개 중 14개를 지켰습니다. classic store나 `docker-archive`는 0개로, 이번 실행과 같습니다. digest를 지키는 두 경로 모두 여기서 ACR로는 실행하지 않았습니다.

### 알아 둘 것

- **`licenseKey: null`은 차트 2.3.2 렌더를 깨뜨립니다**(`nil pointer evaluating interface {}.secretKeyRef`). OSS로 쓰려면 `licenseKey: { secretKeyRef: { name: "", key: "" } }`로 덮어씁니다([values-lab.yaml](values-lab.yaml)).
- **차트에 전역 레지스트리 키가 없습니다.** web, worker, ClickHouse, Keeper에 ACR 호스트를 넣은 `repository`를 각각 줍니다([values-acr.yaml](values-acr.yaml)). cert-manager는 `imageRegistry=<acr>/quay.io`, operator는 `global.imageRegistry=<acr>`입니다. `--attach-acr`이면 pull Secret이 필요 없습니다. `langfuse.image.pullPolicy: IfNotPresent`(기본값 `Always`)로 두면 pod 재시작이 ACR 상태에 묶이지 않습니다.
- **app routing nginx는 기본이 공용입니다.** `az aks approuting update --nginx Internal`(2분 40초)로 내부 로드 밸런서(`10.40.0.12`)로 옮겼습니다.
- **사설 클러스터의 Kubernetes 리소스는 VNet 밖 포털에서 보이지 않습니다.** 이 문서의 클러스터 화면은 점프 VM의 명령 출력입니다. VM 없이 하려면 `az aks command invoke`가 있습니다(사용 안 함).
- **Blob의 원본 이벤트**는 `events/otel/<project id>/<yyyy>/<mm>/<dd>/<hh>/<mi>/<uuid>.json` 경로에 테스트 trace당 428 B로 쌓입니다.
- **azure-cli 2.94.0에서 걸린 것**(모두 [01-infra.sh](01-infra.sh)에 반영):
  - `az redisenterprise create --no-wait`로 DB까지 함께 만들면 "The cluster is not yet running"으로 실패합니다. 클러스터는 `--no-database`로 만들고, DB는 클러스터가 실행된 뒤에 만듭니다.
  - `az postgres flexible-server create`에는 `--no-wait`가 없습니다(백그라운드로 실행).
  - 같은 명령이 zone 이름 `<server>.private.postgres.database.azure.com`과 `<name>.private.postgres.database.azure.com`을 모두 `PrivateDnsZoneNameNotValid`로 거부했습니다. `privatelink.postgres.database.azure.com`을 만들어 VNet에 연결하고 그 ID를 넘깁니다.
  - `db create`는 `-d`가 아니라 `-n`을 받습니다.
- **랩 검사 참고**: [jump/03-checks.sh](jump/03-checks.sh)는 VM에서 Blob 컨테이너를 읽을 때 전송 2분 전부터를 범위로 잡습니다. 범위를 전송 시점부터 잡았을 때 한 번 blob을 놓쳤습니다(VM과 Storage의 시계 차이).

### 실행하지 않은 것

cluster autoscaler, digest를 지키는 ACR 반입, 키 대신 Entra ID(Workload Identity)로 Blob·PostgreSQL 접속, Azure Firewall egress 통제, SSO, 운영 디스크 크기(replica당 1,850 GiB), 부하. 비용은 위 리소스를 약 두 시간 쓴 합이며, 청구 데이터는 보지 않았습니다.

### 파일

| 파일 | 내용 |
|---|---|
| [env.sh](env.sh) | 이름, 크기, 주소 대역. `.state/`에 suffix, 시크릿, SSH 키, 번들(gitignore) |
| [01-infra.sh](01-infra.sh) | 모든 Azure 리소스, 재실행 안전 |
| [images.txt](images.txt) · [02-export.sh](02-export.sh) | 반입 대상, 보내는 쪽 내보내기 |
| [03-to-jump.sh](03-to-jump.sh) | 점프 VM 복사, 도구, load·push |
| [values-acr.yaml](values-acr.yaml) · [values-lab.yaml](values-lab.yaml) | ACR 이미지, 이 랩이 바꾸는 것(OSS, ingress, headless init, 디스크) |
| [jump/00-tools.sh](jump/00-tools.sh) · [jump/01-load-push.sh](jump/01-load-push.sh) · [jump/02-install.sh](jump/02-install.sh) · [jump/03-checks.sh](jump/03-checks.sh) | 점프 VM에서 실행 |
| [results/aks-run/steps.md](results/aks-run/steps.md) · [results/aks-run/screens/](results/aks-run/screens/) | 단계 로그, 화면(포털 헤더 잘라냄, 구독 필드 가림) |
