# Images delivered as files: step log (2026-12-03)

The run behind the README section "Images delivered as files". One screenshot per step. The terminal screenshots are the saved logs next to them (`*.log`), rendered unedited as a terminal window. The UI screenshots come from the Claude desktop app's built-in browser on a `kubectl port-forward` to `localhost:3000`.

Conditions: chart langfuse 2.3.2 (Langfuse 4.88.0), ClickHouse 26.8.36.3, clickhouse-operator-helm 0.0.8, cert-manager v1.20.2. kind 0.33.0 (Kubernetes v1.37.0, containerd 2.3.4) with **arm64** nodes. Docker Desktop 29.10.1 (12 CPU / 16 GiB) on an Apple-silicon Mac. Sender and jump-host daemons were `docker:29-dind` (29.10.1). skopeo 1.24.1 (sender: macOS binary; receiver: `quay.io/skopeo/stable:v1.24.1`). Registry `registry:2.8.3` with htpasswd and TLS. The images are **linux/amd64 only**: on arm64 nodes they ran through Docker Desktop's x86-64 emulation (`uname -m` = `x86_64` in web, worker and ClickHouse pods; [arch.log](arch.log)). AKS amd64 nodes need no emulation. The Enterprise licence was not loaded on this run (the UI shows `v4.88.0 OSS`); image delivery does not depend on it.

| # | Step | Command | Result | Screenshot |
|---|---|---|---|---|
| 1 | Sender: source digests, then 4 file sets (docker save on the containerd store / classic store, skopeo oci-archive, skopeo docker-archive), sizes, sha256 | `./07-offline-files.sh export` | 56 files, 18 min 25 s ([07-export.log](07-export.log)) | ![](term-1-export.png) |
| 2 | Sender: the 5th set, skopeo oci-archive with `--preserve-digests`, added after step 3 found that plain oci-archive converts Docker v2 manifests | `EXPORT_ONLY=skopeo-oci-pd ./07-offline-files.sh export` | 70 files, 4 min 59 s ([07-export-preserve-digests.log](07-export-preserve-digests.log)) | ![](term-2-export-preserve-digests.png) |
| 3 | Receiver: registry, kind with locked nodes; sha256 check; empty jump hosts with no internet; load / copy and push; digest comparison; charts; node lock; pull controls | `OFFLINE_FILES=1 CHART_VERSION=2.3.2 ./05-private-registry.sh` | 07 receive 10 PASS, 05 6 PASS, 4 min 28 s ([05-receive.log](05-receive.log)) | ![](term-3-receive.png) |
| 4 | Prerequisites and stand-ins from the registry; blob-init pod on the 4.88.0 image | `PRIVATE_REGISTRY=1 CHART_VERSION=2.3.2 ./01-kind-up.sh` | ready, 43 s ([01-kind-up.log](01-kind-up.log)) | (log only: no summary table) |
| 5 | Staged first install of chart 2.3.2 from `oci://privreg.lab.test/charts/langfuse` | `PRIVATE_REGISTRY=1 CHART_VERSION=2.3.2 ./02-install.sh` | installed, 1 min 40 s ([02-install.log](02-install.log)) | ![](term-4-install.png) |
| 6 | Placement, wiring, data path, failover | `./03-checks.sh` | 19 PASS, 58 s ([03-checks.log](03-checks.log)) | ![](term-5-checks-03.png) |
| 7 | Nothing came from outside the registry; imageID = source amd64 digest | `./06-private-registry-checks.sh` | 7 PASS ([06-private-registry-checks.log](06-private-registry-checks.log)) | ![](term-6-checks-06.png) |
| 8 | Node architecture, `uname -m` in the pods, imageIDs | `kubectl get nodes …; kubectl exec … uname -m` | arm64 nodes, x86_64 processes, imageIDs = source amd64 digests ([arch.log](arch.log)) | ![](term-7-arch.png) |
| 9 | UI: sign-in page (lab user `admin@kind.lab.test` from `LANGFUSE_INIT_USER_*`) | browser → `http://localhost:3000/auth/sign-in` | sign-in form | ![](ui-1-login.jpg) |
| 10 | UI: project `kind` home after signing in | `/project/kind-project` | 3 traces (the three 03-checks.sh sent), `v4.88.0` in the footer | ![](ui-2-project.jpg) |
| 11 | UI: trace list | `/project/kind-project/traces` | 3 `aks-lab` traces, 09:44–09:45 | ![](ui-3-traces.jpg) |
| 12 | UI: the first trace 03-checks.sh sent (`trace e791bc3f… (input aks-lab-30be78990ad1451c)` in 03-checks.log) | `/project/kind-project/traces/e791bc3f3e6d3348b2c7e59004301c7d` | input `aks-lab-30be78990ad1451c` | ![](ui-4-trace.jpg) |

Data files: [source-digests.tsv](source-digests.tsv) (index and linux/amd64 platform digest, size, config digest per source), [files.tsv](files.tsv) (bytes and sha256 per file and method), [sender-image-ids.tsv](sender-image-ids.tsv) (`docker image inspect .Id` on each sender), [received.tsv](received.tsv) and [pushed-digests.tsv](pushed-digests.tsv) (pushed digest, media type, config digest per image and method), [diff-ids-same.tsv](diff-ids-same.tsv) (`rootfs.diff_ids` per method against the source).

Broke on the way, fixed before the measured run:
- The first receiver run stopped after the first jump host: `docker exec` without `-i` passed no stdin to `docker login --password-stdin`.
- "Jump host reaches the registry" reported nothing: busybox `wget` in `docker:dind` has no `--ca-certificate`. The check now uses `--no-check-certificate` for reachability only. TLS trust through the lab CA is what the `docker login` and pushes show.
- Plain `oci-archive` kept 6 of 14 digests (a finding, kept as a method). `--preserve-digests` became the 5th method and the install method.

Cleaned up afterwards: `./99-down.sh`, the registry container and volume, `./07-offline-files.sh clean` (files, jump hosts, network).
