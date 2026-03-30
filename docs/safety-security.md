# Safety And Security

This project treats safety and security as first-class implementation concerns.

## Controls Included
- Role-aware authorization in each agent's local [common.py](/Users/amit/Desktop/Code%201_pers/PersonalProjects/AgenticAI/ADK/enterprise-secops-adk/agents/secops_command/common.py)
- Sensitive text redaction in each agent's local [common.py](/Users/amit/Desktop/Code%201_pers/PersonalProjects/AgenticAI/ADK/enterprise-secops-adk/agents/secops_command/common.py)
- Audit logging in each agent's local [common.py](/Users/amit/Desktop/Code%201_pers/PersonalProjects/AgenticAI/ADK/enterprise-secops-adk/agents/secops_command/common.py)
- Tool callbacks that audit calls and convert errors into structured tool responses
- Per-agent `governance/` directories so local guardrail wiring sits next to the owning agent
- App-wide `ContextFilterPlugin` to keep recent invocations while avoiding broken tool-call context
- App-wide `ReflectAndRetryToolPlugin` to help the model recover from tool failures
- Approval gates for `disable_identity`, `execute_containment_playbook`, and `publish_external_notice`

## Approval Patterns Used
- Boolean approval: `disable_identity` uses ADK `FunctionTool(require_confirmation=...)`
- Structured approval: `execute_containment_playbook` and `publish_external_notice` request a payload such as change ticket, legal ticket, or approver before continuing

## Recommended Hardening For Real Production
- Replace the demo policy map with your IAM or identity provider claims
- Back `session_service`, `artifact_service`, and `memory_service` with managed stores
- Route audit events to Cloud Logging, BigQuery, or SIEM instead of session state
- Lock down A2A ingress with IAP, mTLS, or service-to-service identity
- Restrict MCP servers to read-only data planes unless explicit write paths are required
