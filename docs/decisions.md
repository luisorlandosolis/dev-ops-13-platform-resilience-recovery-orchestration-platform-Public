# Dev-Ops-13 Architecture Decision Records

## ADR-001: Sequential L1 -> L4 Dependency Gating
- **Decision:** Evaluate four ordered stages (`L1` through `L4`) per asset and mark downstream stages `SKIP` when an upstream stage fails or drifts.
- **Rationale:** Prevents downstream checks from masking an upstream recovery failure and sets asset recoverability to `0` (`DEGRADED / AT RISK`) immediately when foundational dependencies degrade.

## ADR-002: Stage ConfigMaps + Dual Telemetry & Dashboards
- **Decision:** Publish stage `ConfigMap` manifests (`gitops/readiness/<domain>-stages.yaml` reconciled via ArgoCD) alongside Prometheus textfile gauges, OTLP metric export via `otel_bridge.py`, and two Grafana dashboards (executive readiness and stage matrix).
- **Rationale:** Provides both GitOps state visibility and time-series readiness views while keeping OpenTelemetry Operator and Collector internals scoped to `Dev-Ops-13.5`.

## ADR-003: Private Source vs. Sanitized -Public Mirror & Dev-Ops-14 Handoff
- **Decision:** Maintain full environment details, runtime evaluation snapshots, and operational maps in the private repository; publish a sanitized mirror to `-Public`; provide structured `L1`–`L4` signals and `repair_action` context for `Dev-Ops-14` (AIOps & RAG Remediation).
- **Rationale:** Keeps internal infrastructure identifiers and sensitive operational data out of public artifacts while preserving deterministic recovery signals for downstream automation.
