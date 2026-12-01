# Recovery Model & Gating Semantics

- **Sequential Stages (`L1` -> `L4`):** Each of the 6 assets is evaluated in strict dependency order; passing stages emit `PASS`, while `FAILED` or `DRIFT` halts further progression and sets downstream stages to `SKIP`.
- **Asset Readiness Score:** An asset is considered recoverable (`1`) only when its gating chain completes without blocking failure or drift; any failure or drift sets recoverability to `0` (`DEGRADED / AT RISK`).
- **Handoff Payload:** Evaluation outputs expose stage status, timestamps, and `repair_action` context for downstream triage and `Dev-Ops-14` remediation workflows.
