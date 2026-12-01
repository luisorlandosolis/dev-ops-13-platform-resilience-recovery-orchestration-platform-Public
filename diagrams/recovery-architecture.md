# Dev-Ops-13 Recovery & Readiness Architecture

~~~mermaid
flowchart TD
    Timer["15m systemd Timer"] --> Eval["recovery-engine/evaluator.py"]
    Eval --> Gates["Sequential L1 -> L2 -> L3 -> L4 Gates (SKIP on upstream drift/fail)"]
    Gates --> Domains["5 Domains / 6 Assets / 24 Stages"]
    Domains --> CM["gitops/readiness/*-stages.yaml"] --> Argo["ArgoCD Readiness Sync"]
    Domains --> Prom["node_exporter -> Prometheus / Grafana"]
    Domains --> OTLP["otel_bridge.py -> OTLP Metrics"]
~~~
