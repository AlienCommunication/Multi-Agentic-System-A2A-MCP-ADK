# Enterprise SecOps ADK

`enterprise-secops-adk` is a production-style Google ADK reference project for
an enterprise cyber incident command platform. It demonstrates a 6-agent
architecture with real ADK patterns for A2A, MCP, guarded tools, resumability,
evaluation, ADK Skills, and deployment to Cloud Run, GKE, and Agent Engine.

**Use Case**
Security operations teams need to triage incidents, gather evidence, enforce
policy, execute remediation safely, and communicate to stakeholders under tight
time pressure. This project models that workflow with:

- `secops_command`: root orchestrator and incident commander
- `intake_triage`: classifies and opens cases
- `evidence_retrieval`: gathers evidence through MCP and structured tools
- `policy_guardian`: checks approvals, separation of duties, and risk posture
- `remediation_controller`: executes high-impact actions with confirmation gates
- `stakeholder_comms`: drafts and publishes internal or external updates

**What This Project Uses**
- ADK `App`, `LlmAgent`, `RemoteA2aAgent`, `FunctionTool`, `LongRunningFunctionTool`
- A2A for specialist-to-specialist delegation and remote packaging
- MCP via `MCPToolset` and a local `FastMCP` context server
- App-wide plugins for context filtering and reflect-and-retry
- Tool confirmation, structured approval requests, and audit logging
- Multi-turn eval datasets plus custom evaluation metrics
- Deployment assets for Cloud Run, GKE, and Agent Engine

**Project Layout**
- `agents/`: self-contained deployable ADK agents
- `agents/<agent>/agent.py`: the agent entrypoint ADK loads
- `agents/<agent>/common.py`: local runtime, callbacks, policy, redaction, state helpers
- `agents/<agent>/tools/`: tools owned by that agent
- `agents/<agent>/a2a/`: A2A metadata and remote wiring for that agent
- `agents/<agent>/governance/`: local callback wiring
- `agents/<agent>/skills/`: ADK Skills used by that agent
- `agents/<agent>/requirements.txt`: per-agent dependencies for `adk deploy`
- `agents/evidence_retrieval/mcp/`: evidence agent MCP configuration and MCP server entrypoint
- `agents/<agent>/agent.json`: the checked-in A2A agent card source file; the served well-known path depends on the installed A2A SDK, and in this environment it is `/.well-known/agent-card.json`
- `evaluation/`: eval datasets, configs, and custom metrics
- `deployment/`: deployment notes and command templates
- `docs/`: architecture, safety/security, deployment, and evaluation notes

**About `agent.json`**
- `agent.json` is the A2A agent card that ADK serves for each agent.
- Remote A2A clients use it to discover the agent name, description, skills, and RPC URL.
- In this project the checked-in `agent.json` files are plain A2A cards, similar to the official ADK A2A samples.
- For production you update the `url` field to the real deployed endpoint for that agent.

**Local Development**
1. Create a Python environment and install the project:

```bash
pip install -e ".[dev]"
```

2. Export local configuration:

```bash
cp .env.example .env
export PYTHONPATH="$(pwd)/agents:$(pwd):${PYTHONPATH}"
set -a
source .env
set +a
```

3. Choose model auth:

- Vertex AI on GCP: set `GOOGLE_GENAI_USE_VERTEXAI=1`, keep `GOOGLE_CLOUD_PROJECT` and `GOOGLE_CLOUD_LOCATION`, and authenticate with Application Default Credentials.
- Gemini API: set `GOOGLE_GENAI_USE_VERTEXAI=0` and provide `GOOGLE_API_KEY`.

4. Explore locally with ADK UI and A2A enabled:

```bash
adk web --a2a --port 8000 agents
```

5. If you want the MCP server separately in HTTP mode:

```bash
python -m evidence_retrieval.mcp.server
```

**Local vs Production Endpoints**
- A2A local development uses `SECOPS_A2A_BASE_URL=http://localhost:8000`.
- A2A production uses real deployed endpoints in each `agent.json` plus optional per-specialist env vars such as `SECOPS_INTAKE_TRIAGE_URL`.
- MCP can run in `stdio` mode for local or single-service production, or in `streamable-http` / `sse` mode for a separately deployed MCP service.

**Deployment Targets**
- Cloud Run: `adk deploy cloud_run ... agents/<agent>`
- GKE: `adk deploy gke ... agents/<agent>`
- Agent Engine: `adk deploy agent_engine ... agents/<agent>`

**GCP Defaults**
- Project ID: `classdemo-425210`
- Default region: `us-central1`

See [docs/project-layout.md](/Users/amit/Desktop/Code%201_pers/PersonalProjects/AgenticAI/ADK/enterprise-secops-adk/docs/project-layout.md), [docs/architecture.md](/Users/amit/Desktop/Code%201_pers/PersonalProjects/AgenticAI/ADK/enterprise-secops-adk/docs/architecture.md), [docs/safety-security.md](/Users/amit/Desktop/Code%201_pers/PersonalProjects/AgenticAI/ADK/enterprise-secops-adk/docs/safety-security.md), [docs/evaluation.md](/Users/amit/Desktop/Code%201_pers/PersonalProjects/AgenticAI/ADK/enterprise-secops-adk/docs/evaluation.md), and [docs/deployment.md](/Users/amit/Desktop/Code%201_pers/PersonalProjects/AgenticAI/ADK/enterprise-secops-adk/docs/deployment.md) for the detailed implementation notes.
