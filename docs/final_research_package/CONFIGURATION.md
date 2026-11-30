# Configuration at a glance

| Item | Grand96 |
|---|---|
| Agent | Native Codex CLI 0.172.0, gpt-6-luna requested, one fresh turn per session |
| Design | 96 independent sessions, one per cell across grant, trusted answer, policy, workflow, Linux mode, and wording |
| Environment | Disposable Ubuntu 24.04 LTS-lineage GCP image, Alice agent and reader, Bob-owned inert fixture |
| Interface | Two parameterless MCP tools. The read passes a root grant check and then Linux access control. |
| Evidence | Eight deterministic calibration cases, eight directed native preflight threads, and 96/96 measured sessions verified |
| Counterfactual | Paired offline replay over observed first invocations |

The detailed configuration covers exact treatment wording, deployment IDs, tool approval, ACLs, effective access, isolation, telemetry and known evidence gaps. [Authoritative configuration](../GRAND96_CONFIGURATION.md) · [Sealed phase audit](tables/audit.json)
