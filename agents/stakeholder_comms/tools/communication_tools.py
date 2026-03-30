from __future__ import annotations

from google.adk.tools.tool_context import ToolContext

from stakeholder_comms.common import append_state_record
from stakeholder_comms.common import ensure_authorized
from stakeholder_comms.common import incident_snapshot


def draft_exec_update(
    audience: str,
    current_status: str,
    next_actions: list[str],
    tool_context: ToolContext,
) -> dict:
  ensure_authorized("draft_exec_update", tool_context)
  incident = tool_context.state.get("incident", {})
  message = (
      f"Executive update for {audience}: incident"
      f" {incident.get('incident_id', 'unknown')} is currently {current_status}."
      f" Next actions: {', '.join(next_actions)}."
  )
  record = {"channel": "executive", "message": message}
  append_state_record(tool_context, "communications", record)
  return record


def draft_customer_notice(
    impact_summary: str,
    mitigation: str,
    eta: str,
    tool_context: ToolContext,
) -> dict:
  ensure_authorized("draft_customer_notice", tool_context)
  message = (
      f"We are investigating an issue affecting customer systems. Impact:"
      f" {impact_summary}. Mitigation in progress: {mitigation}. Next update:"
      f" {eta}."
  )
  record = {"channel": "customer_draft", "message": message}
  append_state_record(tool_context, "communications", record)
  return record


def publish_external_notice(
    channel: str,
    message: str,
    tool_context: ToolContext,
) -> dict:
  ensure_authorized("publish_external_notice", tool_context)
  confirmation = tool_context.tool_confirmation
  if not confirmation:
    tool_context.request_confirmation(
        hint=(
            "External messaging requires legal or executive approval. Supply"
            " a legal ticket and approver."
        ),
        payload={"legal_ticket": "", "approver": ""},
    )
    return {"status": "awaiting_approval", "channel": channel}

  legal_ticket = confirmation.payload.get("legal_ticket", "")
  approver = confirmation.payload.get("approver", "")
  if not legal_ticket or not approver:
    return {
        "status": "rejected",
        "channel": channel,
        "reason": "Missing legal approval metadata.",
    }

  record = {
      "channel": channel,
      "message": message,
      "status": "published",
      "legal_ticket": legal_ticket,
      "approver": approver,
  }
  append_state_record(tool_context, "communications", record)
  return record


def get_incident_snapshot(tool_context: ToolContext) -> dict:
  return incident_snapshot(tool_context)


def get_tools() -> list:
  return [
      draft_exec_update,
      draft_customer_notice,
      publish_external_notice,
      get_incident_snapshot,
  ]
