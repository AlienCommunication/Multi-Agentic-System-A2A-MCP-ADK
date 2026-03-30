# Agent Engine

Deploy the root orchestrator with the official ADK CLI:

```bash
adk deploy agent_engine --project=classdemo-425210 --region=us-central1 agents/secops_command
```

Keep the specialist agents on Cloud Run or GKE and configure the root agent to
call those deployed endpoints through the `SECOPS_*_URL` environment variables.
