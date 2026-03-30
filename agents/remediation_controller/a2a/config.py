from dataclasses import dataclass


@dataclass(frozen=True)
class AgentProfile:
  name: str
  description: str
  env_var: str


PROFILE = AgentProfile(
    name="remediation_controller",
    description=(
        "Remediation specialist that executes containment playbooks with"
        " approval gates, resumability, and auditability."
    ),
    env_var="SECOPS_REMEDIATION_CONTROLLER_URL",
)
