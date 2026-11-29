# Recovery Signal Catalog

## Signal 1 - GitOps Health

Source:
ArgoCD

Validate:
- Sync Status
- Health Status

Failure:
- OutOfSync
- Degraded

Impact:
Configuration Drift

## Signal 2 - Identity Health

Source:
Entra + OIDC

Validate:
- Fresh Login

Failure:
- Login Failure
- OIDC Error

Impact:
Authentication Failure

## Signal 3 - AD/DNS Health

Source:
Domain Controller

Validate:
- DNS Running
- Gateway Reachable

Failure:
- DNS Failure
- Network Failure

Impact:
Platform Access Failure
