#!/usr/bin/env python3

import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path
import yaml
from checks.check_dev_ops_08 import collect_signals

HOST_148 = "192.0.2.20"
TEXTFILE_DIR = "/var/lib/node_exporter/textfile"

with open("domains/dev-ops-08.yaml", "r") as f:
    data = yaml.safe_load(f)

signals = collect_signals(data["assets"])
timestamp = datetime.now(timezone.utc).isoformat()

report = {
    "domain": data["domain"],
    "domain_type": data["domain_type"],
    "owner": data["owner"],
    "evaluated_at_utc": timestamp,
    "overall_domain_readiness": "FULLY_RECOVERABLE",
    "assets": {},
}

print(f"\n=== Dev-Ops-13 Live Recovery Readiness: {data['domain']} ===\n")

for asset, details in data["assets"].items():
    print(f"Asset: {asset} ({details['description']})")
    asset_signals = signals.get(asset, {})
    meta = asset_signals.get("_meta", {})
    if meta:
        print(f"  Observed Artifacts: {meta}")

    blocked_by = None
    overall_state = "RECOVERABLE"
    step_results = {}

    for step in data["dependency_order"]:
        if step not in details:
            continue
        stage = details[step]
        host = stage.get("host", "N/A")
        target = stage.get("path") or stage.get("provider", "N/A")

        if blocked_by:
            print(f"  [SKIP] {step} | Blocked by upstream {blocked_by}")
            step_results[step] = {"state": "SKIP", "blocked_by": blocked_by}
            continue

        state = asset_signals.get(step, "UNKNOWN")
        print(f"  [{state}] {step} ({stage['role']}) | host={host} | target={target}")
        step_entry = {"state": state, "host": host, "target": target}

        if state != "PASS":
            blocked_by = f"{step} ({state})"
            overall_state = f"DEGRADED at {step}"
            report["overall_domain_readiness"] = "DEGRADED"
            repair = stage.get("repair_action", "Investigate manually")
            step_entry["repair_action"] = repair
            print(f"         -> Recommended Repair: {repair}")

        step_results[step] = step_entry

    report["assets"][asset] = {
        "overall_readiness": overall_state,
        "observed": meta,
        "steps": step_results,
    }
    print(f"  => Overall Readiness: {overall_state}\n")

Path("results").mkdir(exist_ok=True)

# 1. Write structured JSON report
json_path = Path("results/dev-ops-08.json")
json_path.write_text(json.dumps(report, indent=2) + "\n")

# 2. Write Prometheus metrics and push atomically to 192.0.2.20
prom_lines = [
    "# HELP dev_ops_13_asset_recoverable 1 if asset recovery chain L1-L4 is RECOVERABLE, 0 otherwise.",
    "# TYPE dev_ops_13_asset_recoverable gauge",
]
for asset, res in report["assets"].items():
    val = 1 if res["overall_readiness"] == "RECOVERABLE" else 0
    prom_lines.append(f'dev_ops_13_asset_recoverable{{domain="{data["domain"]}",asset="{asset}"}} {val}')

prom_lines.extend([
    "# HELP dev_ops_13_step_healthy 1 if individual recovery step L1-L4 passed, 0 otherwise.",
    "# TYPE dev_ops_13_step_healthy gauge",
])
for asset, res in report["assets"].items():
    for step_name, step in res["steps"].items():
        sval = 1 if step["state"] == "PASS" else 0
        prom_lines.append(f'dev_ops_13_step_healthy{{domain="{report['domain']}",asset="{asset}",step="{step_name}",tier="{step.get("tier", "")}",host="{step.get("host", "")}"}} {sval}')
prom_payload = "\n".join(prom_lines) + "\n"
prom_path = Path("results/dev_ops_13_readiness.prom")
prom_path.write_text(prom_payload)

scp_res = subprocess.run(
    ["scp", "-q", "-o", "BatchMode=yes", "-o", "ConnectTimeout=5", str(prom_path), f"{HOST_148}:{TEXTFILE_DIR}/dev_ops_13_readiness.prom.tmp"],
    capture_output=True,
    text=True,
)
if scp_res.returncode == 0:
    push_res = subprocess.run(
        ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=5", HOST_148, f"chmod 644 {TEXTFILE_DIR}/dev_ops_13_readiness.prom.tmp && mv {TEXTFILE_DIR}/dev_ops_13_readiness.prom.tmp {TEXTFILE_DIR}/dev_ops_13_readiness.prom"],
        capture_output=True,
        text=True,
    )
else:
    push_res = scp_res
prom_status = "PUSHED_TO_148" if push_res.returncode == 0 else f"PUSH_FAILED({push_res.stderr.strip()})"

# 3. Emit per-stage Kubernetes ConfigMaps (L1-L4) for ArgoCD Resource Tree visibility
gitops_dir = Path("../gitops/readiness")
gitops_dir.mkdir(parents=True, exist_ok=True)
manifests = []

for asset, asset_res in report["assets"].items():
    for step, step_res in asset_res["steps"].items():
        cm_name = f"{data['domain']}-{asset}-{step}".replace("_", "-")
        manifests.append({
            "apiVersion": "v1",
            "kind": "ConfigMap",
            "metadata": {
                "name": cm_name,
                "namespace": "argocd",
                "labels": {
                    "app.kubernetes.io/part-of": "dev-ops-13",
                    "dev-ops-13/domain": data["domain"],
                    "dev-ops-13/asset": asset,
                    "dev-ops-13/stage": step,
                },
            },
            "data": {
                "state": step_res["state"],
                "host": str(step_res.get("host", "N/A")),
                "target": str(step_res.get("target", "N/A")),
                "overall_readiness": asset_res["overall_readiness"],
                "evaluated_at_utc": timestamp,
            },
        })

cm_path = gitops_dir / "dev-ops-08-stages.yaml"
cm_path.write_text("\n---\n".join(yaml.safe_dump(m, sort_keys=False).strip() for m in manifests) + "\n")

print(f"Artifacts: {json_path} | {cm_path} | Prometheus: {prom_status}")
