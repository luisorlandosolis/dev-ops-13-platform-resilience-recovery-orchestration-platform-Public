# Runbook: known-good-validation

- **Trigger:** Detected failure or drift in an `L1`–`L4` gate for `known-good-validation` or related assets during the 15-minute `systemd` timer run or manual `evaluator.py` check.
- **Immediate Triage:** Inspect the failing stage, check upstream `SKIP` propagation, verify reachability across relevant infrastructure layers, and review `repair_action` output.
- **Recovery & Verification:** Remediate the underlying drift or outage, re-run `recovery-engine/evaluator.py`, and confirm `gitops/readiness/*-stages.yaml`, Prometheus/Grafana dashboards, and OTLP metric export return to healthy state.
