# RPO & RTO Targets

- **`windowsimagebackup` (`dev-ops-08-data`):** Backup freshness threshold `<= 336.0h` (14 days) across staging, replication, archive, and offsite sync stages.
- **`proxmox` (`dev-ops-08-data`):** Backup freshness threshold `<= 192.0h` (8 days) across dumps/staging and downstream replication, archive, and offsite stages.
- **Control Plane, Observability, SSO & Weather:** Evaluated every 15 minutes via `evaluator.py` against live health, sync, endpoint, and TLS checks.
