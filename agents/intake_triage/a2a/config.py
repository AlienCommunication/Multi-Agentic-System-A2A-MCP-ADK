from dataclasses import dataclass


@dataclass(frozen=True)
class AgentProfile:
  name: str
  description: str
  env_var: str


PROFILE = AgentProfile(
    name="intake_triage",
    description=(
        "Security intake specialist that opens cases, classifies severity, and"
        " routes the initial response."
    ),
    env_var="SECOPS_INTAKE_TRIAGE_URL",
)
