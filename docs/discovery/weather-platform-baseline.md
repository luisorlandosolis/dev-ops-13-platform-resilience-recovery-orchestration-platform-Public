# Weather Platform Recovery Baseline

- **Asset Evaluated:** `weather_service` across `L1 -> L2 -> L3 -> L4`.
- **Targets Checked:** Primary and secondary application nodes, reverse-proxy upstream routing, and public TLS edge reachability.
- **Gating Behavior:** Any upstream failure or drift sets downstream stages to `SKIP` and reports asset recoverability as `0` (`DEGRADED / AT RISK`).
