# Validation Framework

- **Gate Outcomes:** Each stage resolves to `PASS`, `FAILED`, `DRIFT`, or `SKIP`, rolling up into an asset recoverability score (`1` healthy/recoverable or `0` `DEGRADED / AT RISK`).
- **Downstream Handoff:** Structured results and `repair_action` fields feed operator triage, Grafana dashboards, and `Dev-Ops-14` remediation workflows.
