from dataclasses import dataclass


@dataclass(frozen=True)
class AgentProfile:
  name: str
  description: str
  env_var: str


PROFILE = AgentProfile(
    name="secops_command",
    description=(
        "Enterprise incident commander that coordinates triage, evidence,"
        " policy, remediation, and communications specialists over A2A."
    ),
    env_var="SECOPS_SECOPS_COMMAND_URL",
)
