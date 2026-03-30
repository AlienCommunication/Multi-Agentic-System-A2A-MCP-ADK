# Deployment

The project is pre-wired for your GCP project `classdemo-425210`.

## Cloud Run
- Deploy each agent with the official ADK CLI:

```bash
adk deploy cloud_run --project=classdemo-425210 --region=us-central1 --a2a agents/intake_triage
adk deploy cloud_run --project=classdemo-425210 --region=us-central1 --a2a agents/evidence_retrieval
adk deploy cloud_run --project=classdemo-425210 --region=us-central1 --a2a agents/policy_guardian
adk deploy cloud_run --project=classdemo-425210 --region=us-central1 --a2a agents/remediation_controller
adk deploy cloud_run --project=classdemo-425210 --region=us-central1 --a2a agents/stakeholder_comms
adk deploy cloud_run --project=classdemo-425210 --region=us-central1 --a2a agents/secops_command
```

- Deploy specialists first, then set the root agent env vars such as `SECOPS_INTAKE_TRIAGE_URL`.
- Update each deployed agent's `agent.json` `url` field to the real Cloud Run service URL if you want strict A2A card accuracy.

## GKE
- Use the official ADK GKE deployment command per agent:

```bash
adk deploy gke --project=classdemo-425210 --region=us-central1 --cluster_name=YOUR_CLUSTER agents/secops_command
```

- Repeat for each specialist agent.
- If you expose services with ingress, update the corresponding `agent.json` URLs to those public endpoints.

## Agent Engine
- Use the official ADK Agent Engine deployment command for the root agent:

```bash
adk deploy agent_engine --project=classdemo-425210 --region=us-central1 agents/secops_command
```

- Keep specialist agents deployed separately on Cloud Run or GKE and point the root agent to them with env vars.

## Local ADK Modes
- `adk web --a2a agents` for local UI exploration with root-to-specialist A2A enabled
- `adk api_server --a2a agents` for local API + A2A mode
- `python -m evidence_retrieval.mcp.server` when you want a standalone MCP surface

## Endpoint Strategy
- `agent.json` always needs the real externally reachable A2A URL.
- Local development uses `http://localhost:8000`.
- Cloud Run and GKE should use the actual deployed HTTPS or ingress URL.
- The root agent can also use per-specialist env vars like `SECOPS_EVIDENCE_RETRIEVAL_URL` if specialists are split across services.
- MCP can stay on `stdio` in production when the MCP process should remain private to the ADK service.
