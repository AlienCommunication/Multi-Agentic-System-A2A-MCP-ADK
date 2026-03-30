from __future__ import annotations

import json
import os

from mcp.server.fastmcp import FastMCP

from evidence_retrieval.common import get_mcp_bind_host
from evidence_retrieval.common import get_mcp_port


mcp = FastMCP(
    "Enterprise SecOps Context Server",
    host=get_mcp_bind_host(),
    port=get_mcp_port(),
)

OPEN_CASES = [
    {"incident_id": "INC-48A91A32", "severity": "sev1", "status": "containment"},
    {"incident_id": "INC-9CC31F8B", "severity": "sev2", "status": "triage"},
]

ASSETS = {
    "laptop-0442": {
        "owner": "finance-ops",
        "criticality": "medium",
        "last_seen": "2026-03-30T10:22:00Z",
    },
    "payments-api-prod": {
        "owner": "payments-platform",
        "criticality": "critical",
        "last_seen": "2026-03-30T10:19:00Z",
    },
}

PLAYBOOKS = {
    "credential_stuffing": {
        "summary": "Containment workflow for credential stuffing against identity providers.",
        "steps": [
            "Identify affected identities and reset session tokens.",
            "Throttle or block malicious source ranges.",
            "Increase authentication policy strictness for impacted tenants.",
        ],
    },
    "endpoint_malware": {
        "summary": "Endpoint isolation and forensics workflow for malware incidents.",
        "steps": [
            "Isolate the endpoint from the network.",
            "Collect volatile telemetry and preserve evidence.",
            "Validate whether lateral movement reached production assets.",
        ],
    },
}


@mcp.tool(description="List currently tracked enterprise incident cases.")
def list_open_cases() -> list[dict]:
  return OPEN_CASES


@mcp.tool(description="List recent security alerts across critical systems.")
def list_recent_alerts(limit: int = 5) -> list[dict]:
  alerts = [
      {
          "source": "identity-provider",
          "summary": "Spike in failed MFA attempts against executive accounts.",
          "severity": "high",
      },
      {
          "source": "endpoint-edr",
          "summary": "Unsigned process injection detected on finance endpoint.",
          "severity": "high",
      },
      {
          "source": "payments-api",
          "summary": "Unexpected outbound connections from payments-api-prod.",
          "severity": "critical",
      },
  ]
  return alerts[:limit]


@mcp.tool(description="Look up asset ownership and criticality by asset id.")
def lookup_asset(asset_id: str) -> dict:
  return ASSETS.get(asset_id, {"asset_id": asset_id, "status": "unknown"})


@mcp.tool(description="Search the incident knowledge base for response guidance.")
def search_knowledge_base(query: str) -> list[dict]:
  query_lower = query.lower()
  matches = []
  for playbook_name, playbook in PLAYBOOKS.items():
    haystack = f"{playbook_name} {playbook['summary']}".lower()
    if query_lower in haystack or any(
        token in haystack for token in query_lower.split()
    ):
      matches.append(
          {
              "playbook": playbook_name,
              "summary": playbook["summary"],
          }
      )
  return matches


@mcp.tool(description="Retrieve a named incident response playbook.")
def get_playbook(playbook_name: str) -> dict:
  return PLAYBOOKS.get(
      playbook_name,
      {"playbook": playbook_name, "status": "not_found"},
  )


@mcp.resource(
    name="severity_matrix",
    uri="secops://severity-matrix",
    mime_type="application/json",
)
def severity_matrix() -> str:
  return json.dumps(
      {
          "sev0": "Widespread or existential impact. Executive approval required.",
          "sev1": "Critical production impact. Commander approval required.",
          "sev2": "Meaningful impact with controlled blast radius.",
          "sev3": "Low impact or informational event.",
      },
      indent=2,
  )


def main() -> None:
  transport = os.getenv("SECOPS_MCP_TRANSPORT", "stdio")
  if transport == "streamable-http":
    mcp.run(transport="streamable-http")
  else:
    mcp.run()


if __name__ == "__main__":
  main()
