from __future__ import annotations

from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "agents"))


def test_agent_entrypoints_import():
  import evidence_retrieval.agent as evidence_agent
  import intake_triage.agent as intake_agent
  import policy_guardian.agent as policy_agent
  import remediation_controller.agent as remediation_agent
  import secops_command.agent as root_agent
  import stakeholder_comms.agent as comms_agent

  assert root_agent.root_agent.name == "secops_command"
  assert [agent.name for agent in root_agent.root_agent.sub_agents] == [
      "intake_triage",
      "evidence_retrieval",
      "policy_guardian",
      "remediation_controller",
      "stakeholder_comms",
  ]
  assert intake_agent.root_agent.name == "intake_triage"
  assert evidence_agent.root_agent.name == "evidence_retrieval"
  assert policy_agent.root_agent.name == "policy_guardian"
  assert remediation_agent.root_agent.name == "remediation_controller"
  assert comms_agent.root_agent.name == "stakeholder_comms"


def test_build_app_functions():
  from evidence_retrieval.agent import build_app as build_evidence_retrieval_app
  from intake_triage.agent import build_app as build_intake_triage_app
  from policy_guardian.agent import build_app as build_policy_guardian_app
  from remediation_controller.agent import build_app as build_remediation_controller_app
  from secops_command.agent import build_app as build_secops_command_app
  from stakeholder_comms.agent import build_app as build_stakeholder_comms_app

  apps = [
      build_secops_command_app(),
      build_intake_triage_app(),
      build_evidence_retrieval_app(),
      build_policy_guardian_app(),
      build_remediation_controller_app(),
      build_stakeholder_comms_app(),
  ]

  assert [app.name for app in apps] == [
      "secops_command",
      "intake_triage",
      "evidence_retrieval",
      "policy_guardian",
      "remediation_controller",
      "stakeholder_comms",
  ]
