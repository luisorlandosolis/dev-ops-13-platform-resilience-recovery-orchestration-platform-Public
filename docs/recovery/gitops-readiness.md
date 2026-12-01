# GitOps Readiness Tracking

- **Manifests:** `recovery-engine/evaluator.py` generates multi-document Kubernetes `ConfigMap` manifests in `gitops/readiness/<domain>-stages.yaml`.
- **Reconciliation:** ArgoCD reconciles the readiness manifests and tracks application sync/health alongside `dev-ops-12-configuration` checks.
