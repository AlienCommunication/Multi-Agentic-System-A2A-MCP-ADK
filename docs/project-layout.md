# Project Layout

## What `agent.json` Is For

Each `agents/<agent>/agent.json` file is the A2A agent card for that agent.
ADK's FastAPI A2A surface reads this file and serves it at
`/a2a/<agent>/` plus the A2A SDK's well-known card path. In this environment
that path is `/.well-known/agent-card.json`.

It contains:

- the agent name and description
- the skills advertised to remote A2A callers
- the externally reachable RPC URL for that agent
- input and output modes

In this project, `agent.json` is checked in directly next to the agent and can
be edited before deployment to point at the real endpoint.

## Why There Is No `src/`

This project no longer depends on a separate `src/` runtime package.

Reason:

- official `adk deploy` stages the target agent folder plus its
  `requirements.txt`
- code outside the agent folder would not automatically travel with that deploy
- keeping each agent self-contained makes Cloud Run, GKE, and Agent Engine
  deployment simpler and easier to reason about

## Recommended Agent Folder Pattern

Each agent directory follows the same pattern:

- `agent.py`: ADK app entrypoint
- `common.py`: local runtime and policy helpers
- `prompts.py`: agent instruction text
- `tools/`: tools owned by the agent
- `a2a/`: A2A card profile and remote wiring
- `governance/`: local governance or callback assembly
- `skills/`: ADK Skills relevant to that agent

Additional optional folders can exist when the agent needs extra runtime
infrastructure. In this project, the evidence agent also includes `mcp/`.
