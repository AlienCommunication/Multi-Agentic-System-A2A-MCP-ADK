from pathlib import Path

from google.adk.agents.llm_agent import LlmAgent

from evidence_retrieval.common import build_common_app
from evidence_retrieval.common import build_skill_toolset
from evidence_retrieval.a2a import PROFILE
from evidence_retrieval.governance import build_agent_kwargs
from evidence_retrieval.mcp import build_secops_context_toolset
from evidence_retrieval.prompts import INSTRUCTION
from evidence_retrieval.tools import get_tools


def build_app():
  tools = [build_secops_context_toolset(), *get_tools()]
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
