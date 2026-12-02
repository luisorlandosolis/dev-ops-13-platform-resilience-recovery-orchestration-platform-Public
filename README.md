# Dev-Ops-13: Platform Resilience & Recovery Orchestration Platform

![Python](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white) ![Prometheus](https://img.shields.io/badge/Prometheus-Metrics-E6522C?logo=prometheus&logoColor=white) ![Grafana](https://img.shields.io/badge/Grafana-Dashboards-F46800?logo=grafana&logoColor=white) ![OpenTelemetry](https://img.shields.io/badge/OpenTelemetry-OTLP-425CC7?logo=opentelemetry&logoColor=white) ![Kubernetes](https://img.shields.io/badge/Kubernetes-Control%20Plane-326CE5?logo=kubernetes&logoColor=white) ![ArgoCD](https://img.shields.io/badge/ArgoCD-GitOps-EF7B4D?logo=argo&logoColor=white) ![Keycloak](https://img.shields.io/badge/Keycloak-OIDC%2FSAML-4D4D4D?logo=keycloak&logoColor=white) ![Active Directory](https://img.shields.io/badge/Active%20Directory-LDAP%2FDNS-0078D6?logo=windows&logoColor=white) ![Proxmox](https://img.shields.io/badge/Proxmox-VE-E57000?logo=proxmox&logoColor=white)


    +-----------------------------------+     L1-L4 Checks & Probes     +---------------------------------------+
    |             jumpbox               | ------------------------------> | Data, Governance, Identity & Weather  |
    | (evaluator.py, 15m systemd timer) |                                 | (<backup-host> / <metrics-host> / <archive-host> / <k8s-control-plane>,  |
    +-----------------------------------+                                 |  <node-1> / <node-2> / <edge-endpoint>)         |
             |                                                             +---------------------------------------+
             +---> JSON snapshots (results/<domain>.json — private repo only)
             +---> Stage ConfigMaps (gitops/readiness/<domain>-stages.yaml) ---> ArgoCD (recovery-readiness-dev-ops-08)
             +---> Prometheus textfile push (<metrics-host>:9100) ---> Prometheus (:9090) ---> Grafana (:3000)
             +---> OTLP metrics (<otel-endpoint> -> <k8s-control-plane>/v1/metrics)

![Dev-Ops-13 Architecture](screenshots/devops13_Diagram.jpg)

## Overview

`Dev-Ops-13` checks whether infrastructure can actually recover, not just whether a service looks alive. Every 15 minutes on `jumpbox`, a `systemd` timer runs `recovery-engine/evaluator.py` across four ordered dependency stages (`L1` through `L4`) for each monitored asset. If an upstream stage drifts or fails, downstream stages are marked `SKIP` so a broken foundation isn't hidden by a healthy-looking step downstream.

### Scope & Repo Rules
- **What belongs in `Dev-Ops-13`:** Multi-domain `L1`–`L4` checks (`evaluator.py`), domain YAML specs and check scripts, `gitops/readiness/*-stages.yaml` ConfigMaps, the two Grafana dashboards (`grafana-dev-ops-13.json` and `grafana-dev-ops-13-stages.json`), and the 15-minute `systemd` timer.
- **Kept in `Dev-Ops-13.5` docs:** OpenTelemetry Operator, Foundation CRDs, and Collector Gateway internals have their own documentation under `Dev-Ops-13.5` (`dev-ops-13-5-observability` is watched here as a readiness domain).
  ![ArgoCD OTel Operator Tree](screenshots/argocd-otel-operator-tree.png)
  ![ArgoCD OTel Foundation Tree](screenshots/argocd-otel-foundation-tree.png)
  ![ArgoCD OTel Collectors Tree](screenshots/argocd-otel-collectors-tree.png)
- **Private vs. `-Public` mirror:** Write and verify updates in the private repo first, then mirror to the sanitized `-Public` repo while excluding `recovery-engine/results/*` and `docs/operations/*`.

## Footprint & Hosts
- **Scale:** 5 domains (`dev-ops-08-data`, `dev-ops-12-configuration`, `dev-ops-13-5-observability`, `dev-ops-15-identity`, `weather-platform`), 6 assets (`windowsimagebackup`, `proxmox`, `gitops_governance`, `otel_pipeline`, `enterprise_sso`, `weather_service`), and 24 `L1`–`L4` checks.
- **`jumpbox`:** Runs `evaluator.py` every 15 minutes via `systemd`, handles GitOps updates, and runs NGINX ingress (`weather_cluster`).
- **`<k8s-control-plane>`:** Kubernetes control plane hosting ArgoCD, Keycloak, and the OpenTelemetry stack.
- **`<metrics-host>`:** Runs Prometheus (`:9090`), `node_exporter` textfile collection (`/var/lib/node_exporter/textfile/dev_ops_13_readiness.prom`), and backup replication storage (`/srv/storage`).
- **`<backup-host>` & `<archive-host>`:** Windows hosts managing `F:\BackupReplication` / Proxmox dumps (`157`) and `F:\Archive` / `iDrive` offsite sync (`138`).
- **`<compute-node-1>`, `<compute-node-2>`, & `<public-edge-endpoint>`:** Weather app compute nodes and public edge endpoint.

## Monitored Domains (5 Domains, 6 Assets, 24 L1-L4 Stages)
- **`dev-ops-08-data` (`windowsimagebackup`, `proxmox`):** Checks primary backup freshness (`<= 336.0h` for Windows image backups and `<= 192.0h` for Proxmox `.vma.zst` dumps on `<backup-host>`), `/srv/storage` replication on `<metrics-host>`, `F:\Archive` on `<archive-host>`, and `iDrive` (`idriveservice`) offsite sync on `<archive-host>`.
- **`dev-ops-12-configuration` (`gitops_governance`):** Checks local Git `HEAD` on `jumpbox`, `origin/HEAD` parity on GitHub, `argocd` controller health on `<k8s-control-plane>`, and all 8 ArgoCD applications (`Healthy` and `Synced`).
  ![ArgoCD Recovery Readiness Tree](screenshots/argocd-recovery-readiness-tree.png)
- **`dev-ops-13-5-observability` (`otel_pipeline`):** Monitors `opentelemetry-operator` (`1/1`), `default-instrumentation` and foundation resources in `observability`, `otel-cluster-gateway` (`1/1`), and OTLP HTTP ingestion (`http://<otel-endpoint>/v1/metrics` with `Host: <otel-endpoint>`).
- **`dev-ops-15-identity` (`enterprise_sso`):** Checks Active Directory LDAP (`:389`) and DNS (`:53`) on `<archive-host>` (plus replica `<backup-host>:389`), Keycloak realm health (`http://<k8s-control-plane>/realms/master`), OIDC/SAML metadata descriptors, and SSO service providers (`<argocd-endpoint>` and `<ci-endpoint>`).
- **`weather-platform` (`weather_service`):** Checks primary (`<compute-node-1>`) and secondary (`<compute-node-2>`) compute nodes, `weather_cluster` NGINX load balancing on `jumpbox`, and public TLS edge reachability (`https://<public-edge-endpoint>/`).

## Recovery Gating, Dashboards & Roadmap
![Grafana L1-L4 Readiness Matrix](screenshots/Grafana.png)

- **Strict `L1 -> L2 -> L3 -> L4` Gating:** States are `PASS`, `DRIFT`, `FAILED`, and `UNKNOWN`. If an upstream stage fails or drifts, downstream stages are marked `SKIP` and asset readiness drops from `RECOVERABLE` (`1`) to `DEGRADED / AT RISK` (`0`).
- **Dual Grafana Dashboards:**
  - `grafana-dev-ops-13.json`: Executive KPI strip (5 domains, 6 assets, 24 stages, 100% readiness), 6-hour trend chart, readiness inventory table, and watchdog banner (`dev_ops_13_step_healthy == 0`).
  - `grafana-dev-ops-13-stages.json`: `$domain` filter and 2x3 per-asset grid showing live `L1`–`L4` step status and target hosts.
- **Connection to `Dev-Ops-13.5` & `Dev-Ops-14`:** Deep OTel architecture lives in `Dev-Ops-13.5`, while `Dev-Ops-13`'s `L1`–`L4` dependency chains, drift signals, and stage `repair_action` specs provide the deterministic context `Dev-Ops-14` (AIOps & RAG Remediation) needs before proposing or verifying fixes.

## Tech Stack
- **Evaluation & Automation:** Python 3 (`evaluator.py`), Bash check scripts, YAML domain specs, and Linux `systemd` timers (`jumpbox`).
- **Observability & Telemetry:** Prometheus (`:9090`), `node_exporter` textfile collector (`:9100`), Grafana (`:3000`), and OpenTelemetry (OTel Operator, Cluster Gateway, OTLP/HTTP).
- **GitOps & Kubernetes:** Kubernetes (`<k8s-control-plane>`), ArgoCD (`ConfigMap` state sync), and GitHub (private-to-public repo mirroring).
- **Identity & Edge:** Windows Server Active Directory (`LDAP :389`, `DNS :53`), Keycloak (OIDC/SAML), and NGINX ingress/load balancer with Let's Encrypt TLS.
- **Backup & Storage:** Windows Server Backup (`WindowsImageBackup`), Proxmox VE (`.vma.zst` dumps), Linux RAID (`/srv/storage`), SMB/CIFS shares, and iDrive offsite replication.

## What This Leads Into: Dev-Ops-13.5, Dev-Ops-14 & The Unified Platform Architecture
**Dev-Ops-13** acts as the central readiness and dependency layer connecting the platform's observability, automation, and identity pillars into a single cohesive architecture:

- **Observability & Telemetry (`Dev-Ops-13.5` OpenTelemetry):** **Dev-Ops-13** both validates the OpenTelemetry stack (`opentelemetry-operator`, foundation CRDs, `otel-cluster-gateway`, and `/v1/metrics` ingestion) as an `L1–L4` readiness domain and feeds unified readiness telemetry into the **Dev-Ops-13.5** OTel pipeline alongside Prometheus and Grafana—ensuring telemetry collection itself is provably healthy before downstream consumers rely on it.
- **Deterministic Control Plane for `Dev-Ops-14` (AIOps & RAG Remediation):** Instead of feeding noisy raw alerts to an LLM, **Dev-Ops-13** supplies structured `L1–L4` dependency chains, exact failure/drift states (`PASS`, `DRIFT`, `FAILED`, `SKIP`), and stage-level `repair_action` specs so **Dev-Ops-14** can isolate root causes, propose safe remediation, and rely on `evaluator.py` for closed-loop post-fix verification (`RECOVERABLE = 1`).
- **Identity & SSO (`Dev-Ops-15`) as the Cohesive Foundation:** Across every layer of the platform—from Active Directory (`LDAP`/`DNS`) and Keycloak (`OIDC`/`SAML`) to GitOps (`ArgoCD`), CI/CD (`Jenkins`), Observability (`Grafana`), and future **Dev-Ops-14** remediation workflows—centralized identity underpins authentication, role-based access control, and auditability so recovery actions and platform access remain unified and zero-trust end to end.
