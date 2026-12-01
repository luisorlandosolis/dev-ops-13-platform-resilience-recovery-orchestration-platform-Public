# Dev-Ops-08 Data & Backup Recovery Baseline

- **Assets Evaluated:** `windowsimagebackup` (`<= 336.0h`) and `proxmox` (`<= 192.0h`).
- **Storage & Replication Layers:** Primary backup staging, replication storage, local archive storage, and offsite sync service health checks.
- **Gating Behavior:** Sequential `L1 -> L2 -> L3 -> L4` checks; upstream staleness or unreachable storage sets downstream stages to `SKIP` and drops asset recoverability to `0` (`DEGRADED / AT RISK`).
