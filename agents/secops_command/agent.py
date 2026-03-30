from pathlib import Path

from google.adk.agents.llm_agent import LlmAgent
from google.adk.agents.remote_a2a_agent import RemoteA2aAgent

from secops_command.common import build_common_app
from secops_command.common import build_skill_toolset
from secops_command.common import remote_card_url
from secops_command.a2a import PROFILE
from secops_command.governance import build_agent_kwargs
from secops_command.prompts import INSTRUCTION
from secops_command.tools import get_tools


def build_app():
  tools = list(get_tools())
  skill_toolset = build_skill_toolset(Path(__file__).resolve().parent / "skills")
  if skill_toolset:
    tools.insert(0, skill_toolset)

  intake_triage_agent = RemoteA2aAgent(
      name="intake_triage",
      description="Opens incidents and classifies severity.",
      agent_card=remote_card_url(
          "intake_triage",
          "SECOPS_INTAKE_TRIAGE_URL",
      ),
  )
  evidence_retrieval_agent = RemoteA2aAgent(
      name="evidence_retrieval",
      description=(
          "Collects evidence and incident context through MCP and local tools."
      ),
      agent_card=remote_card_url(
          "evidence_retrieval",
          "SECOPS_EVIDENCE_RETRIEVAL_URL",
      ),
  )
  policy_guardian_agent = RemoteA2aAgent(
      name="policy_guardian",
      description="Evaluates approval, compliance, and risk posture.",
      agent_card=remote_card_url(
          "policy_guardian",
          "SECOPS_POLICY_GUARDIAN_URL",
      ),
  )
  remediation_controller_agent = RemoteA2aAgent(
      name="remediation_controller",
      description="Executes guarded remediation and containment playbooks.",
      agent_card=remote_card_url(
          "remediation_controller",
          "SECOPS_REMEDIATION_CONTROLLER_URL",
      ),
  )
  stakeholder_comms_agent = RemoteA2aAgent(
      name="stakeholder_comms",
      description="Drafts stakeholder updates and external notices.",
      agent_card=remote_card_url(
          "stakeholder_comms",
          "SECOPS_STAKEHOLDER_COMMS_URL",
      ),
  )

  root_agent = LlmAgent(
      name=PROFILE.name,
      description=PROFILE.description,
      instruction=INSTRUCTION,
      tools=tools,
      sub_agents=[
          intake_triage_agent,
          evidence_retrieval_agent,
          policy_guardian_agent,
          remediation_controller_agent,
          stakeholder_comms_agent,
      ],
      **build_agent_kwargs(),
  )
  return build_common_app(PROFILE.name, root_agent)


app = build_app()
root_agent = app.root_agent
