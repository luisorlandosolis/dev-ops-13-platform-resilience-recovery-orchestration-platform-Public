# Dev-Ops-13: Platform Resilience & Recovery Orchestration Platform

```text
+-------------------+     SSH (BatchMode=yes)     +-------------------------------------------+
|      control-plane      | --------------------------> | L1 Source       (192.0.2.10)           |
|  (evaluator.py)   | --------------------------> | L2 Replication  (192.0.2.20)           |
+-------------------+ --------------------------> | L3 Archive      (192.0.2.30)           |
         |                                        | L4 Offsite Sync (192.0.2.30 / CloudOffsite)  |
         |                                        +-------------------------------------------+
         |
         +---> Atomic SCP (.prom) ---> node_exporter (192.0.2.20:9100) ---> Prometheus (:9090) ---> Grafana (grafana.example.local:3000)
         |
         +---> Multi-Doc YAML -------> Git Repository -----------------------> ArgoCD (192.0.2.40 / recovery-readiness-dev-ops-08)
```

## Overview

Dev-Ops-13 integrates existing data-protection, Kubernetes, application, cloud, and governed GitOps capabilities into a cohesive platform resilience and recovery architecture.

The project is not intended to create another backup platform. Instead, it establishes recovery responsibilities across data, infrastructure, configuration, and application layers and provides a framework for validating restoration to a known-good operational state without installing agents on target hosts.

## Portfolio Relationship

Dev-Ops-13 builds upon capabilities established by previous portfolio projects:

- **Dev-Ops-08** provides data resilience, backup, replication, archive, and recovery capabilities (`windowsimagebackup` and `proxmox` chains).
- **Dev-Ops-10.5** provides the Weather/Azure application platform and its hybrid application dependencies.
- **Dev-Ops-12** provides governed GitOps, ArgoCD, Kubernetes desired-state management, RBAC, PKI/TLS (`certs.prom`), and network governance.

Dev-Ops-13 integrates these existing capabilities rather than rebuilding them.

## Project Origin

Previous portfolio projects established individual resilience capabilities across data protection, Kubernetes, application delivery, and configuration governance.

Dev-Ops-13 was created to connect these capabilities into a unified recovery architecture capable of determining recovery ownership, coordinating restoration activities, reconciling desired configuration, validating application health, and proving that the platform has returned to an operationally known-good state.

## Objectives

- Document the existing recovery capabilities inherited from previous portfolio projects.
- Define ownership boundaries for data, infrastructure, configuration, and application recovery.
- Establish a measurable known-good operational state (`RECOVERABLE` vs. `DEGRADED / AT RISK`).
- Integrate GitOps reconciliation into the broader recovery architecture via ArgoCD stage-level `ConfigMap` trees.
- Detect and recover from controlled configuration drift.
- Validate Kubernetes platform readiness following recovery.
- Validate application health and functionality following recovery.
- Coordinate data restoration and configuration reconciliation without duplicating existing platforms.
- Develop repeatable recovery validation procedures and runbooks.
- Produce sanitized technical evidence suitable for portfolio documentation.

## Environment

Dev-Ops-13 operates within a self-managed hybrid Platform Engineering environment orchestrated from `control-plane`:

- **Control Plane (`control-plane`):** Executes `recovery-engine/evaluator.py` using passwordless SSH (`BatchMode=yes`).
- **Source Staging (`192.0.2.10`):** Windows host staging `WindowsImageBackup` (`F:\BackupReplication`) and Proxmox dumps (`Drive A (10)`).
- **Storage & Observability (`192.0.2.20`):** Replicated storage (`/srv/storage`), `node_exporter` textfile collector (`/var/lib/node_exporter/textfile/dev_ops_13_readiness.prom`), and Prometheus (`http://192.0.2.20:9090`).
- **Archive & Offsite (`192.0.2.30`):** Windows archive host (`F:\Archive`) running `offsite-sync-svc` for offsite cloud replication.
- **GitOps Cluster (`192.0.2.40`):** Kubernetes cluster running ArgoCD (`argocd` namespace, application `recovery-readiness-dev-ops-08`).
- **Visualization (`http://grafana.example.local:3000`):** Grafana dashboard `Dev-Ops-13: Platform Resilience & Recovery Readiness` (`uid: dev-ops-13-readiness`).

## Technology Stack

- **Orchestration & Probing:** Python 3 (`recovery-engine/evaluator.py`, `checks/`), OpenSSH (`BatchMode=yes`)
- **Configuration & Policy:** Declarative YAML (`domains/dev-ops-08.yaml`)
- **GitOps & Control Plane:** Kubernetes (`192.0.2.40`), ArgoCD (`recovery-readiness-dev-ops-08`)
- **Observability & Metrics:** Prometheus (`192.0.2.20:9090`), `node_exporter` textfile collector, Grafana (`grafana.example.local:3000`)
- **Platforms & Storage:** Linux (Ubuntu/Debian), Windows Server/Workstation, Proxmox VE, Microsoft Azure, CloudOffsite

## Architecture

The guiding architecture principle is:

> Dev-Ops-13 integrates existing working platforms rather than unnecessarily rebuilding them.

`evaluator.py` evaluates each domain's `L1`-`L4` recovery dependencies, emits structured JSON (`results/dev-ops-08.json`), generates multi-document Kubernetes `ConfigMap` manifests (`gitops/readiness/dev-ops-08-stages.yaml`) so ArgoCD renders a live resource tree per stage, and atomically pushes Prometheus textfile gauges (`dev_ops_13_asset_recoverable` and `dev_ops_13_step_healthy`) to `192.0.2.20`.

## Implementation

Current phase:

**Phase 2 - Live Recovery Engine, GitOps Tree & Observability Integration (`Dev-Ops-08` Active)**

- [ ] Integrate `Dev-Ops-12` (Identity / RBAC / PKI-TLS certificate readiness)
- [ ] Integrate `Dev-Ops-10.5` (Weather / Azure hybrid application readiness)
- [ ] Automated `systemd` timer scheduling & Grafana alerting rules

## Recovery Architecture

Recovery responsibilities are separated into discrete, verifiable tiers (`L1`-`L4`):

- **L1 (`source`):** Primary backup artifact existence and freshness within SLA (`<= 192.0h`).
- **L2 (`replication`):**
On-premises secondary storage replication verification (`/srv/storage`).
- **L3 (`archive`):** Local archive tier verification (`F:\Archive`).
- **L4 (`offsite`):** Offsite cloud replication daemon verification (`offsite-sync-svc=running`).

## Known-Good State Model

Recovery is not considered successful solely because a backup exists, Kubernetes is running, or GitOps reports synchronized configuration.

An asset evaluates to `RECOVERABLE` (`1`) only when every tier (`L1` through `L4`) passes all freshness, artifact-matching, and service-health checks. Any single stage failure transitions the asset to `DEGRADED / AT RISK` (`0`).

## Validation

Live validation on `dev-ops-08-data` confirms end-to-end readiness across both tracked chains:

- **`windowsimagebackup`:** `RECOVERABLE` (`l1_source` on `10`, `l2_replication` on `20`, `l3_archive` on `30`, `l4_offsite` via `CloudOffsite` all `PASS`; backup age `156.1h / 192.0h`).
- **`proxmox`:**
`RECOVERABLE` (`l1_source` on `10`, `l2_replication` on `20`, `l3_archive` on `30`, `l4_offsite` via `CloudOffsite` all `PASS`; backup age `159.1h / 192.0h`).

## Screenshots

Live operational Grafana dashboard (`dev-ops-13-readiness`) and ArgoCD resource tree (`recovery-readiness-dev-ops-08`) validated in `docs/operations/`.

## Documentation & Logs

- `docs/architecture.md` — Detailed system architecture and data flows
- `docs/build-log.md`- `docs/build-log.md` — Chronological engineering build log
- `docs/decisions.md` — Architectural Decision Records (ADRs)
- `docs/recovery-signal-catalog.md` — Metric and probe signal definitions
- `docs/lessons-learned.md` — Operational lessons learned

## Key Outcomes

- Zero-agent recovery verification across hybrid Windows and Linux infrastructure.
- Unified view of backup freshness, replication integrity, and offsite service health in Prometheus/Grafana and ArgoCD.
- Eliminated manual SSH checks across 3 storage/backup tiers (`10`, `20`, `30`) in favor of declarative YAML policies.

## Future Enhancements

- Integrate `Dev-Ops-12` PKI/TLS (`certs.prom`) and identity/RBAC readiness checks.
- Integrate `Dev-Ops-10.5` Weather/Azure application health probes.
- Add `systemd` timer automation on `control-plane` with auto-commit to GitOps manifests on state transitions.
- Configure Grafana alert rules on `dev_ops_13_asset_recoverable == 0`.

## Example Automation

Run the live evaluation engine and push updated metrics:

    cd ~/dev-ops-13-platform-resilience-recovery-orchestration-platform/recovery-engine
    python3 evaluator.py

---

## Public Portfolio Sanitization Notice

> **Note:** This repository is a **sanitized public mirror** of an active internal Platform Engineering deployment. To preserve operational security while demonstrating real-world architecture, code, and GitOps patterns, all internal IP addresses (replaced with RFC 5737 `192.0.2.0/24` documentation addresses), internal hostnames, local filesystem paths, usernames, and live runtime artifacts have been scrubbed or anonymized.
