#!/usr/bin/env python3
"""Read-only probe for Dev-Ops-08 recovery chain via host 20 and exporter 30:9182."""

import subprocess
import time
import urllib.request

HOST_148 = "192.0.2.20"
EXPORTER_138_URL = "http://192.0.2.30:9182/metrics"

WIN_L1_MOUNT = "/mnt/backupreplication"
WIN_L1_DIR = "/mnt/backupreplication/WindowsImageBackup/WIN-SOURCE-01"
WIN_L2_DIR = "/srv/storage/WindowsImageBackup/WIN-SOURCE-01"
WIN_L3_MOUNT = "/mnt/archive-test"
WIN_L3_DIR = "/mnt/archive-test/WindowsImageBackup/WIN-SOURCE-01"

PVE_L1_MOUNT = "/mnt/externalbackup"
PVE_L1_DIR = "/mnt/externalbackup/dump"
PVE_L2_DIR = "/srv/storage/ProxmoxBackups/dump"
PVE_L3_DIR = "/mnt/archive-test/ProxmoxBackups/dump"


def run_ssh(cmd: str) -> tuple[int, str]:
    try:
        res = subprocess.run(
            ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=5", HOST_148, cmd],
            capture_output=True,
            text=True,
            timeout=15,
        )
        return res.returncode, res.stdout.strip()
    except Exception:
        return 255, ""


def is_mounted(mount_path: str) -> bool:
    rc, _ = run_ssh(f"mountpoint -q {mount_path}")
    return rc == 0


def check_offsite_sync_service() -> tuple[str, str]:
    try:
        with urllib.request.urlopen(EXPORTER_138_URL, timeout=5) as resp:
            body = resp.read().decode("utf-8", errors="ignore")
        for line in body.splitlines():
            if 'windows_service_state{name="offsite-sync-svc",state="running"}' in line:
                val = float(line.split()[-1])
                return ("PASS", "offsite-sync-svc=running") if val == 1.0 else ("FAILED", "offsite-sync-svc=not_running")
        return "UNKNOWN", "offsite-sync-svc_metric_missing"
    except Exception as exc:
        return "UNKNOWN", f"exporter_unreachable:{type(exc).__name__}"


def newest_win_backup(base_dir: str) -> tuple[str, float | None]:
    rc, out = run_ssh(f"ls -1dt '{base_dir}'/'Backup '* 2>/dev/null | head -n 1")
    if rc != 0 or not out:
        return "", None
    name = out.split("/")[-1]
    rc_ts, ts_out = run_ssh(f"stat -c %Y '{out}' 2>/dev/null")
    age_hours = round((time.time() - float(ts_out)) / 3600, 1) if (rc_ts == 0 and ts_out.isdigit()) else None
    return name, age_hours


def newest_pve_dumps(dump_dir: str) -> tuple[list[str], float | None]:
    rc, out = run_ssh(f"ls -1t '{dump_dir}'/*.vma.zst 2>/dev/null | head -n 5")
    if rc != 0 or not out:
        return [], None
    paths = [line.strip() for line in out.splitlines() if line.strip()]
    names = sorted(p.split("/")[-1] for p in paths)
    rc_ts, ts_out = run_ssh(f"stat -c %Y '{paths[0]}' 2>/dev/null")
    age_hours = round((time.time() - float(ts_out)) / 3600, 1) if (rc_ts == 0 and ts_out.isdigit()) else None
    return names, age_hours


def check_windowsimagebackup(max_age_hours: float) -> dict:
    rc, _ = run_ssh("true")
    if rc != 0:
        return {k: "UNKNOWN" for k in ("l1_source", "l2_replication", "l3_archive", "l4_offsite")}

    l1_mounted = is_mounted(WIN_L1_MOUNT)
    l1_latest, l1_age = newest_win_backup(WIN_L1_DIR) if l1_mounted else ("", None)
    l2_latest, _ = newest_win_backup(WIN_L2_DIR)

    if not l1_mounted:
        l1_state = "UNKNOWN"
    elif not l1_latest:
        l1_state = "FAILED"
    elif l1_age is not None and l1_age > max_age_hours:
        l1_state = "DRIFT"
    else:
        l1_state = "PASS"

    l2_state = "PASS" if (l1_latest and l2_latest == l1_latest) else ("FAILED" if not l2_latest else "DRIFT")

    l3_mounted = is_mounted(WIN_L3_MOUNT)
    l3_latest, _ = newest_win_backup(WIN_L3_DIR) if l3_mounted else ("", None)
    if not l3_mounted:
        l3_state = "UNKNOWN"
    elif l2_latest and l3_latest == l2_latest:
        l3_state = "PASS"
    else:
        l3_state = "DRIFT"

    l4_state, l4_detail = check_offsite_sync_service()

    return {
        "l1_source": l1_state,
        "l2_replication": l2_state,
        "l3_archive": l3_state,
        "l4_offsite": l4_state,
        "_meta": {
            "l1_latest": l1_latest or ("UNMOUNTED" if not l1_mounted else "NONE"),
            "l1_age_hours": l1_age,
            "max_age_hours": max_age_hours,
            "l2_latest": l2_latest or "NONE",
            "l3_latest": l3_latest or ("UNMOUNTED" if not l3_mounted else "NONE"),
            "l4_signal": l4_detail,
        },
    }


def check_proxmox(max_age_hours: float) -> dict:
    rc, _ = run_ssh("true")
    if rc != 0:
        return {k: "UNKNOWN" for k in ("l1_source", "l2_replication", "l3_archive", "l4_offsite")}

    l1_mounted = is_mounted(PVE_L1_MOUNT)
    l1_dumps, l1_age = newest_pve_dumps(PVE_L1_DIR) if l1_mounted else ([], None)
    l2_dumps, _ = newest_pve_dumps(PVE_L2_DIR)

    if not l1_mounted:
        l1_state = "UNKNOWN"
    elif not l1_dumps:
        l1_state = "FAILED"
    elif l1_age is not None and l1_age > max_age_hours:
        l1_state = "DRIFT"
    else:
        l1_state = "PASS"

    l2_state = "PASS" if (l1_dumps and l2_dumps == l1_dumps) else ("FAILED" if not l2_dumps else "DRIFT")

    l3_mounted = is_mounted(WIN_L3_MOUNT)
    l3_dumps, _ = newest_pve_dumps(PVE_L3_DIR) if l3_mounted else ([], None)
    if not l3_mounted:
        l3_state = "UNKNOWN"
    elif l2_dumps and l3_dumps == l2_dumps:
        l3_state = "PASS"
    else:
        l3_state = "DRIFT"

    l4_state, l4_detail = check_offsite_sync_service()

    return {
        "l1_source": l1_state,
        "l2_replication": l2_state,
        "l3_archive": l3_state,
        "l4_offsite": l4_state,
        "_meta": {
            "l1_newest": l1_dumps[-1] if l1_dumps else ("UNMOUNTED" if not l1_mounted else "NONE"),
            "l1_age_hours": l1_age,
            "max_age_hours": max_age_hours,
            "l2_newest": l2_dumps[-1] if l2_dumps else "NONE",
            "l3_newest": l3_dumps[-1] if l3_dumps else ("UNMOUNTED" if not l3_mounted else "NONE"),
            "l4_signal": l4_detail,
        },
    }


def collect_signals(domain_assets: dict) -> dict:
    win_rpo = float(domain_assets.get("windowsimagebackup", {}).get("max_age_hours", 192))
    pve_rpo = float(domain_assets.get("proxmox", {}).get("max_age_hours", 192))
    return {
        "windowsimagebackup": check_windowsimagebackup(win_rpo),
        "proxmox": check_proxmox(pve_rpo),
    }
