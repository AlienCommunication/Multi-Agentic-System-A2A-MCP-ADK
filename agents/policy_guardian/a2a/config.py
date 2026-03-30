from dataclasses import dataclass


@dataclass(frozen=True)
class AgentProfile:
  name: str
  description: str
  env_var: str


PROFILE = AgentProfile(
    name="policy_guardian",
    description=(
        "Policy specialist that evaluates risk, approvals, and separation of"
        " duties for incident actions."
    ),
    env_var="SECOPS_POLICY_GUARDIAN_URL",
)
