from __future__ import annotations

from google.adk.tools.function_tool import FunctionTool
from google.adk.tools.long_running_tool import LongRunningFunctionTool
from google.adk.tools.tool_confirmation import ToolConfirmation
from google.adk.tools.tool_context import ToolContext

from remediation_controller.common import approval_context
from remediation_controller.common import append_state_record
from remediation_controller.common import ensure_authorized
from remediation_controller.common import incident_snapshot
from remediation_controller.common import requires_human_approval


async def approval_required_for_identity(
    identity: str,
    provider: str,
    environment: str,
    incident_severity: str,
    tool_context: ToolContext,
) -> bool:
  del identity, provider, tool_context
  return requires_human_approval(
      "disable_identity",
      environment=environment,
      incident_severity=incident_severity,
  )


def get_remediation_plan(
    action: str,
    target: str,
    environment: str,
    incident_severity: str,
    tool_context: ToolContext,
) -> dict:
  ensure_authorized("get_remediation_plan", tool_context)
  approval = approval_context(tool_context, action)
  return {
      "action": action,
      "target": target,
      "environment": environment,
      "incident_severity": incident_severity,
      "approval_required": approval["approval_required"],
      "required_approvers": approval["required_approvers"],
      "plan": [
          "Validate blast radius and business impact.",
          "Stage rollback or recovery path before containment.",
          "Execute containment and verify telemetry for regression signals.",
      ],
  }


def disable_identity(
    identity: str,
    provider: str,
    environment: str,
    incident_severity: str,
    tool_context: ToolContext,
) -> dict:
  ensure_authorized("disable_identity", tool_context)
  record = {
      "action": "disable_identity",
      "identity": identity,
      "provider": provider,
      "environment": environment,
      "incident_severity": incident_severity,
      "status": "executed",
  }
  append_state_record(tool_context, "remediations", record)
  return record


def execute_containment_playbook(
    action: str,
    target: str,
    environment: str,
    incident_severity: str,
    tool_context: ToolContext,
) -> dict:
  ensure_authorized("execute_containment_playbook", tool_context)
  if requires_human_approval(
      "execute_containment_playbook",
      environment=environment,
      incident_severity=incident_severity,
  ):
    confirmation: ToolConfirmation | None = tool_context.tool_confirmation
    if not confirmation:
      tool_context.request_confirmation(
          hint=(
              "Approve the production containment playbook and provide the"
              " change ticket and approver."
          ),
          payload={"change_ticket": "", "approver": ""},
      )
      return {
          "status": "awaiting_approval",
          "action": action,
          "target": target,
      }

    change_ticket = confirmation.payload.get("change_ticket", "")
    approver = confirmation.payload.get("approver", "")
    if not change_ticket or not approver:
      return {
          "status": "rejected",
          "action": action,
          "reason": "No valid approval payload was supplied.",
      }

    record = {
        "action": action,
        "target": target,
        "environment": environment,
        "incident_severity": incident_severity,
        "status": "in_progress",
        "change_ticket": change_ticket,
        "approver": approver,
        "eta_minutes": 15,
    }
    append_state_record(tool_context, "remediations", record)
    return record

  record = {
      "action": action,
      "target": target,
      "environment": environment,
      "incident_severity": incident_severity,
      "status": "in_progress",
      "eta_minutes": 15,
  }
  append_state_record(tool_context, "remediations", record)
  return record


def get_incident_snapshot(tool_context: ToolContext) -> dict:
  return incident_snapshot(tool_context)


def get_tools() -> list:
  return [
      get_remediation_plan,
      FunctionTool(
          disable_identity,
          require_confirmation=approval_required_for_identity,
      ),
      LongRunningFunctionTool(execute_containment_playbook),
      get_incident_snapshot,
  ]
