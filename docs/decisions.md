# Dev-Ops-13 Architecture Decision Records

## ADR-001 - Private Operational Git and Sanitized Public Portfolio Git

**Status:** Accepted

### Context

Dev-Ops-13 operates against real infrastructure while also serving as a portfolio engineering project.

Operational GitOps configuration and publicly presented portfolio material have different security and publication requirements.

### Decision

Dev-Ops-13 will separate operational Git from public portfolio Git.

The private operational repository will contain the deployable desired-state configuration used by the live GitOps architecture where appropriate.

A separate sanitized public portfolio repository will document the engineering without functioning as the live operational source of truth.

### Public Portfolio Content

The sanitized repository may contain:

- Architecture documentation
- Sanitized Kubernetes examples
- Sanitized ArgoCD examples
- Recovery workflows
- Automation examples
- Diagrams
- Sanitized screenshots
- Validation evidence
- Architecture decisions
- Lessons learned

### Sanitization Standard

Public-facing material must not intentionally expose:

- Credentials
- Tokens
- Private keys
- Real internal IP addresses
- Internal hostnames
- Usernames
- Internal URLs
- Sensitive infrastructure paths
- Unnecessary environment identifiers
- Unsanitized screenshots

Portfolio-facing material should instead use:

- Logical component names
- Variables
- Placeholders
- Secret references
- Synthetic validation values
- Sanitized screenshots
- Sanitized diagrams

### Architectural Boundary

- **Dev-Ops-08** owns backup and data resilience.
- **Dev-Ops-10.5** provides the Weather/Azure workload.
- **Dev-Ops-12** provides governed GitOps and ArgoCD capabilities.
- **Dev-Ops-13** integrates these capabilities into a cohesive resilience and recovery architecture.

### Consequences

The operational source of truth can remain private and appropriate for the real environment.

The public portfolio can demonstrate the engineering without exposing environment-specific operational information.

Preparing the public release must not require modifying the live operational source of truth.
