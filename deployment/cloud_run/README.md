# Cloud Run

Deploy each agent with the official ADK CLI:

```bash
adk deploy cloud_run --project=classdemo-425210 --region=us-central1 --a2a agents/intake_triage
adk deploy cloud_run --project=classdemo-425210 --region=us-central1 --a2a agents/evidence_retrieval
adk deploy cloud_run --project=classdemo-425210 --region=us-central1 --a2a agents/policy_guardian
adk deploy cloud_run --project=classdemo-425210 --region=us-central1 --a2a agents/remediation_controller
adk deploy cloud_run --project=classdemo-425210 --region=us-central1 --a2a agents/stakeholder_comms
adk deploy cloud_run --project=classdemo-425210 --region=us-central1 --a2a agents/secops_command
```

Deploy specialists first, then set the root agent env vars to those deployed
URLs.
