from __future__ import annotations

from google.adk.tools.tool_context import ToolContext

from policy_guardian.common import approval_chain_for
from policy_guardian.common import approval_context
from policy_guardian.common import ensure_authorized
from policy_guardian.common import incident_snapshot


def evaluate_policy_risk(
    proposed_action: str,
    environment: str,
    incident_severity: str,
    data_sensitivity: str,
    tool_context: ToolContext,
) -> dict:
  ensure_authorized("evaluate_policy_risk", tool_context)
  approval = approval_context(tool_context, proposed_action)
  risk = "high" if approval["approval_required"] else "moderate"
  if data_sensitivity.lower() in {"regulated", "restricted"}:
    risk = "high"
  return {
      "risk_rating": risk,
      "approval_required": approval["approval_required"],
      "required_approvers": approval["required_approvers"],
      "environment": environment,
      "incident_severity": incident_severity,
      "data_sensitivity": data_sensitivity,
  }


def get_approval_matrix(
    action: str,
    environment: str,
    tool_context: ToolContext,
) -> dict:
  ensure_authorized("get_approval_matrix", tool_context)
  return {
      "action": action,
      "environment": environment,
      "approvers": approval_chain_for(action, environment),
  }


def validate_separation_of_duties(
    requestor: str,
    approver: str,
    tool_context: ToolContext,
) -> dict:
  ensure_authorized("validate_separation_of_duties", tool_context)
  is_valid = requestor.strip().lower() != approver.strip().lower()
  return {"valid": is_valid, "requestor": requestor, "approver": approver}


def get_incident_snapshot(tool_context: ToolContext) -> dict:
  return incident_snapshot(tool_context)


def get_tools() -> list:
  return [
      evaluate_policy_risk,
      get_approval_matrix,
      validate_separation_of_duties,
      get_incident_snapshot,
  ]
