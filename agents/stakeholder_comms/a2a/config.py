from dataclasses import dataclass


@dataclass(frozen=True)
class AgentProfile:
  name: str
  description: str
  env_var: str


PROFILE = AgentProfile(
    name="stakeholder_comms",
    description=(
        "Communications specialist that drafts executive, internal, and"
        " external incident updates with approval awareness."
    ),
    env_var="SECOPS_STAKEHOLDER_COMMS_URL",
)
