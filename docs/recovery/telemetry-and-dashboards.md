# Telemetry & Grafana Dashboards

- **Prometheus Textfile:** Publishes readiness gauges to a `node_exporter` textfile metric file for scrape by Prometheus.
- **OTLP Export:** `otel_bridge.py` forwards readiness metrics to the OTLP metrics endpoint.
- **Dashboards:** Two Grafana dashboards (`grafana-dev-ops-13.json` and `grafana-dev-ops-13-stages.json`) visualize overall asset readiness and per-stage `L1`–`L4` status.
