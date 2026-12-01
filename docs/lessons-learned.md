# Dev-Ops-13 Lessons Learned

- **Upstream Gating Prevents False Confidence:** Sequential `L1`–`L4` gating with `SKIP` propagation immediately marks an asset `0` (`DEGRADED / AT RISK`) when upstream backup, control-plane, or identity checks fail—even if downstream components look healthy.
- **Host & Dependency Reachability Varies Independently:** Isolating checks across backup storage, GitOps control plane, telemetry ingestion, application nodes, and directory services clarifies where recovery readiness breaks down.
- **Small EOF Chunks Avoid Terminal Paste Truncation:** Writing documentation in focused single-repo `cat <<'EOF'` steps prevents terminal buffer drops and keeps private/sanitized mirror parity easy to verify.
