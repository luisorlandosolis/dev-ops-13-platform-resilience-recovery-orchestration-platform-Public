# Dev-Ops-13: Platform Resilience & Recovery Orchestration Platform

    +-----------------------------------+     L1-L4 Checks & Probes     +---------------------------------------+
    |        Orchestration Host         | ------------------------------> | Data, Governance, Identity & Weather  |
    | (evaluator.py, 15m systemd timer) |                                 | (Source, Replication, Archive, K8s,  |
    +-----------------------------------+                                 |  Compute & Public Edge Tiers)         |
             |                                                             +---------------------------------------+
             +---> Local JSON evaluation output (excluded from public repo)
             +---> Stage ConfigMaps (gitops/readiness/<domain>-stages.yaml) ---> ArgoCD (recovery-readiness-dev-ops-08)
             +---> Prometheus textfile push (node_exporter) ---> Prometheus ---> Grafana
             +---> OTLP metrics export (OTel Collector endpoint)

## Overview

`Dev-Ops-13` checks whether infrastructure can actually recover, not just whether a service looks alive. Every 15 minutes via a `systemd` timer, `recovery-engine/evaluator.py` evaluates four ordered dependency stages (`L1` through `L4`) for each monitored asset. If an upstream stage drifts or fails, downstream stages are marked `SKIP` so a broken foundation isn't hidden by a healthy-looking step downstream.

### Scope & Repo Rules
- **What belongs in `Dev-Ops-13`:** Multi-domain `L1`–`L4` checks (`evaluator.py`), domain YAML specs and check scripts, `gitops/readiness/*-stages.yaml` ConfigMaps, Grafana readiness and stage dashboards, and the 15-minute `systemd` timer.
- **Kept in `Dev-Ops-13.5` docs:** OpenTelemetry Operator, Foundation CRDs, and Collector Gateway internals have their own documentation under `Dev-Ops-13.5` (the telemetry pipeline is also watched here as a readiness domain).
- **Private vs. `-Public` mirror:** Changes are authored in the private source-of-truth repo and mirrored to this sanitized public repo with `recovery-engine/results/*` and `docs/operations/*` excluded.

## Footprint & Hosts
- **Scale:** 5 resilience domains (`dev-ops-08-data`, `dev-ops-12-configuration`, `dev-ops-13-5-observability`, `dev-ops-15-identity`, `weather-platform`), 6 assets (`windowsimagebackup`, `proxmox`, `gitops_governance`, `otel_pipeline`, `enterprise_sso`, `weather_service`), and 24 `L1`–`L4` gates.
- **Orchestration & Edge Host:** Runs `evaluator.py` on a 15-minute `systemd` timer, syncs GitOps manifests, and fronts application traffic via reverse proxy.
- **Kubernetes Control Plane:** Hosts ArgoCD, Keycloak, and the OpenTelemetry stack.
- **Metrics & Replication Target:** Collects Prometheus textfile gauges, stores time-series metrics, and receives replicated backup artifacts.
- **Backup & Archive Tier:** Stages primary backups/dumps, maintains local archive storage, and runs offsite sync.
- **Application & Edge Tier:** Runs multi-node application workloads behind a public TLS edge endpoint.

## Monitored Domains (5 Domains, 6 Assets, 24 L1-L4 Stages)
- **`dev-ops-08-data` (`windowsimagebackup`, `proxmox`):** Validates primary backup freshness (`<= 336.0h` for image backups and `<= 192.0h` for VM dumps on the source host), replication tier storage, local archive storage, and offsite sync service health.
- **`dev-ops-12-configuration` (`gitops_governance`):** Validates local Git `HEAD`, `origin/HEAD` parity on GitHub, ArgoCD control-plane health, and application sync/health across tracked GitOps apps.
- **`dev-ops-13-5-observability` (`otel_pipeline`):** Monitors OpenTelemetry Operator readiness, foundation resources and instrumentation configuration, collector gateway readiness, and OTLP HTTP ingestion health.
- **`dev-ops-15-identity` (`enterprise_sso`):** Validates directory service availability (LDAP/DNS and replica reachability), identity broker realm health, OIDC/SAML metadata endpoints, and federated service provider responses.
- **`weather-platform` (`weather_service`):** Validates primary and secondary compute nodes, reverse-proxy upstream load balancing, and public TLS edge reachability.

## Recovery Gating, Dashboards & Roadmap
- **Strict `L1 -> L2 -> L3 -> L4` Gating:** States are `PASS`, `DRIFT`, `FAILED`, and `UNKNOWN`. Upstream failures or drift mark downstream stages `SKIP` and shift asset readiness from `RECOVERABLE` (`1`) to `DEGRADED / AT RISK` (`0`).
- **Dual Grafana Dashboards:**
  - Executive readiness dashboard: Top-level KPIs (5 domains, 6 assets, 24 stages, 100% readiness), trend history, asset readiness table, and failure watchdog (`dev_ops_13_step_healthy == 0`).
  - Stage matrix dashboard: Domain filter and 2x3 per-asset grid showing live `L1`–`L4` step status and target roles.
- **Connection to `Dev-Ops-13.5` & `Dev-Ops-14`:** Detailed OpenTelemetry architecture is maintained in `Dev-Ops-13.5`, while `Dev-Ops-13`'s `L1`–`L4` chains, drift signals, and stage `repair_action` definitions provide deterministic inputs for `Dev-Ops-14` (AIOps & RAG Remediation).

## Monitored Domains (5 Domains, 6 Assets, 24 L1-L4 Stages)
- **`dev-ops-08-data` (`windowsimagebackup`, `proxmox`):** Validates primary backup freshness (`<= 336.0h` for image backups and `<= 192.0h` for VM dumps on the source host), replication tier storage, local archive storage, and offsite sync service health.
- **`dev-ops-12-configuration` (`gitops_governance`):** Validates local Git `HEAD`, `origin/HEAD` parity on GitHub, ArgoCD control-plane health, and application sync/health across tracked GitOps apps.
- **`dev-ops-13-5-observability` (`otel_pipeline`):** Monitors OpenTelemetry Operator readiness, foundation resources and instrumentation configuration, collector gateway readiness, and OTLP HTTP ingestion health.
- **`dev-ops-15-identity` (`enterprise_sso`):** Validates directory service availability (LDAP/DNS and replica reachability), identity broker realm health, OIDC/SAML metadata endpoints, and federated service provider responses.
- **`weather-platform` (`weather_service`):** Validates primary and secondary compute nodes, reverse-proxy upstream load balancing, and public TLS edge reachability.

## Recovery Gating, Dashboards & Roadmap
- **Strict `L1 -> L2 -> L3 -> L4` Gating:** States are `PASS`, `DRIFT`, `FAILED`, and `UNKNOWN`. Upstream failures or drift mark downstream stages `SKIP` and shift asset readiness from `RECOVERABLE` (`1`) to `DEGRADED / AT RISK` (`0`).
- **Dual Grafana Dashboards:**
  - Executive readiness dashboard: Top-level KPIs (5 domains, 6 assets, 24 stages, 100% readiness), trend history, asset readiness table, and failure watchdog (`dev_ops_13_step_healthy == 0`).
  - Stage matrix dashboard: Domain filter and 2x3 per-asset grid showing live `L1`–`L4` step status and target roles.
- **Connection to `Dev-Ops-13.5` & `Dev-Ops-14`:** Detailed OpenTelemetry architecture is maintained in `Dev-Ops-13.5`, while `Dev-Ops-13`'s `L1`–`L4` chains, drift signals, and stage `repair_action` definitions provide deterministic inputs for `Dev-Ops-14` (AIOps & RAG Remediation).
