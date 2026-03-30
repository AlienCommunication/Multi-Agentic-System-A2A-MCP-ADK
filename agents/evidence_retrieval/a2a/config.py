from dataclasses import dataclass


@dataclass(frozen=True)
class AgentProfile:
  name: str
  description: str
  env_var: str


PROFILE = AgentProfile(
    name="evidence_retrieval",
    description=(
        "Evidence specialist with MCP-backed access to alerts, assets,"
        " playbooks, and incident knowledge."
    ),
    env_var="SECOPS_EVIDENCE_RETRIEVAL_URL",
)
