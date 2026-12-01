# Configuration & GitOps Recovery

- **Scope:** Covers `dev-ops-12-configuration` (`gitops_governance`), `dev-ops-13-5-observability` (`otel_pipeline`), and `dev-ops-15-identity` (`enterprise_sso`).
- **Verification Checks:** Validates local repository `HEAD` and `origin/HEAD` parity, ArgoCD and managed applications (`Healthy` / `Synced`), OpenTelemetry Operator and collector gateway readiness plus OTLP ingestion, and directory/LDAP/DNS plus identity broker realm endpoints.
