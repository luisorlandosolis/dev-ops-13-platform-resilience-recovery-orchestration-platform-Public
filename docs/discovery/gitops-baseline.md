# GitOps, Observability & Identity Baseline

- **`dev-ops-12-configuration` (`gitops_governance`):** Checks local repository `HEAD`, remote `origin/HEAD` parity, ArgoCD readiness, and application `Healthy` / `Synced` status.
- **`dev-ops-13-5-observability` (`otel_pipeline`):** Checks OpenTelemetry Operator readiness, foundation and instrumentation resources, collector gateway readiness, and OTLP ingestion health.
- **`dev-ops-15-identity` (`enterprise_sso`):** Checks directory services (LDAP/DNS and replica availability), identity broker realm endpoints, metadata availability, and federated service providers.
