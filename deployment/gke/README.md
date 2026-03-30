# GKE

Deploy each agent with the official ADK CLI:

```bash
adk deploy gke --project=classdemo-425210 --region=us-central1 --cluster_name=YOUR_CLUSTER agents/secops_command
```

Repeat for the specialist agents and expose them with the ingress or service
pattern you prefer.
