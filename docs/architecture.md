# Dev-Ops-13 Architecture

## Execution Model
- **Orchestrator:** `recovery-engine/evaluator.py` runs every 15 minutes via a `systemd` timer on the orchestration host.
- **Sequential Gating:** Evaluates `L1 -> L2 -> L3 -> L4` per asset (`PASS`, `DRIFT`, `FAILED`, `UNKNOWN`). Upstream failures or drift set downstream stages to `SKIP` and mark the asset `DEGRADED / AT RISK` (`0`).
- **Outputs:**
  - Local JSON evaluation files (excluded from the public mirror).
  - Multi-document Kubernetes `ConfigMap` manifests in `gitops/readiness/<domain>-stages.yaml` reconciled via ArgoCD.
  - Prometheus textfile gauges scraped via `node_exporter` into Prometheus and visualized in Grafana.
  - OTLP metric export via `otel_bridge.py` to the OpenTelemetry ingestion endpoint.

## Domain & Asset Topology (5 Domains, 6 Assets, 24 Stages)
- **`dev-ops-08-data`:** `windowsimagebackup` (`<= 336.0h`) and `proxmox` (`<= 192.0h`) across primary staging, replication storage, local archive storage, and offsite sync service checks.
- **`dev-ops-12-configuration`:** `gitops_governance` checking local repository `HEAD`, remote `origin/HEAD` parity, ArgoCD controller readiness, and application sync/health states.
- **`dev-ops-13-5-observability`:** `otel_pipeline` checking OpenTelemetry Operator readiness, foundation/instrumentation resources, collector gateway readiness, and OTLP metric ingestion.
- **`dev-ops-15-identity`:** `enterprise_sso` checking directory services (LDAP/DNS and replica health), identity broker realm availability, metadata endpoints, and federated service providers.
- **`weather-platform`:** `weather_service` checking primary and secondary application nodes, reverse-proxy upstream balancing, and public TLS edge reachability.
