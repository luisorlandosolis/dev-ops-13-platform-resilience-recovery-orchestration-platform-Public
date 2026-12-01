# Dev-Ops-13 Changelog

## Unreleased (Documentation & Mirror Sync)
- Synchronized `README.md`, `docs/architecture.md`, and `docs/decisions.md` across private and `-Public` repositories.
- Added architecture diagram notes in `diagrams/recovery-architecture.md` across both repositories.
- Populating remaining skeleton baseline, recovery, runbook, and lessons-learned documentation.

## Platform Baseline
- Implemented `recovery-engine/evaluator.py` on a 15-minute `systemd` timer across 5 domains, 6 assets, and 24 sequential `L1`–`L4` recovery stages.
- Added stage `ConfigMap` manifests (`gitops/readiness/*-stages.yaml`), Prometheus textfile metrics, Grafana dashboards, and OTLP metric export via `otel_bridge.py`.
