from pathlib import Path

from google.adk.agents.llm_agent import LlmAgent

from remediation_controller.common import build_common_app
from remediation_controller.common import build_skill_toolset
from remediation_controller.a2a import PROFILE
from remediation_controller.governance import build_agent_kwargs
from remediation_controller.prompts import INSTRUCTION
from remediation_controller.tools import get_tools


def build_app():
  tools = list(get_tools())
  skill_toolset = build_skill_toolset(Path(__file__).resolve().parent / "skills")
  if skill_toolset:
    tools.insert(0, skill_toolset)

  root_agent = LlmAgent(
      name=PROFILE.name,
      description=PROFILE.description,
      instruction=INSTRUCTION,
      tools=tools,
      **build_agent_kwargs(),
  )
  return build_common_app(PROFILE.name, root_agent)


app = build_app()
root_agent = app.root_agent
