# Architecture

This project models a security operations command system with one root agent
and five specialist agents. The root agent delegates over A2A so the same
architecture can run in a single service or as separate deployable units.

## Agent Topology
- `secops_command`: orchestrates the full workflow and keeps the operator-facing plan coherent.
- `intake_triage`: opens the incident, sets severity, assigns commander, and records the response route.
- `evidence_retrieval`: uses MCP plus local tools to gather alerts, asset context, and playbooks.
- `policy_guardian`: checks whether actions are safe, compliant, and properly approved.
- `remediation_controller`: runs guarded remediation tools, including long-running containment playbooks.
- `stakeholder_comms`: drafts executive and customer-safe updates.

## Runtime Model
- ADK app entrypoints live in `agents/`, and each agent directory owns its own `common.py`, `tools/`, `a2a/`, `governance/`, and `skills/`.
- There is no separate shared runtime package; each deployable agent is self-contained for official `adk deploy`.
- The root agent declares its five `RemoteA2aAgent` specialists directly in [agent.py](/Users/amit/Desktop/Code%201_pers/PersonalProjects/AgenticAI/ADK/enterprise-secops-adk/agents/secops_command/agent.py), matching the simpler style used in the official ADK A2A samples.
- `agent.json` stays next to the owning agent, which keeps A2A metadata easy to find and edit.

## Tooling Model
- MCP is used for enterprise context discovery through the evidence agent's local [config.py](/Users/amit/Desktop/Code%201_pers/PersonalProjects/AgenticAI/ADK/enterprise-secops-adk/agents/evidence_retrieval/mcp/config.py) and [server.py](/Users/amit/Desktop/Code%201_pers/PersonalProjects/AgenticAI/ADK/enterprise-secops-adk/agents/evidence_retrieval/mcp/server.py).
- Local function tools manage case state, policy decisions, remediation, and communications.
- ADK Skills are stored next to each agent and loaded through `SkillToolset`.
- High-impact actions use either boolean confirmation or structured approval payloads.

## Deployment Shapes
- Single-service: one Cloud Run or GKE service exposes all agents and their A2A endpoints.
- Split-service: specialists can be moved to separate services by overriding per-agent A2A URLs.
- Agent Engine: the root agent is deployed to Agent Engine while specialists remain reachable via A2A endpoints.
