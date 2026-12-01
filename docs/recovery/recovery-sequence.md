# Recovery Execution Sequence

1. Run `recovery-engine/evaluator.py` (every 15 minutes via `systemd` timer or on demand).
2. Evaluate stages `L1` through `L4` sequentially per asset; mark downstream stages `SKIP` upon any failure or drift.
3. Publish stage `ConfigMap` manifests (`gitops/readiness/<domain>-stages.yaml`), Prometheus textfile metrics, OTLP metrics, and evaluation snapshots.
