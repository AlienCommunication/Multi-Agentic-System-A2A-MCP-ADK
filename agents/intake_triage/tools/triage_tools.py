from __future__ import annotations

from uuid import uuid4

from google.adk.tools.tool_context import ToolContext

from intake_triage.common import append_audit_event
from intake_triage.common import append_state_record
from intake_triage.common import ensure_authorized
from intake_triage.common import get_incident
from intake_triage.common import incident_snapshot
from intake_triage.common import save_incident


def open_incident_case(
    incident_title: str,
    suspected_vector: str,
    affected_scope: str,
    severity: str,
    tool_context: ToolContext,
) -> dict:
  ensure_authorized("open_incident_case", tool_context)
  incident = get_incident(tool_context)
  incident.setdefault("incident_id", f"INC-{uuid4().hex[:8].upper()}")
  incident["title"] = incident_title
  incident["suspected_vector"] = suspected_vector
  incident["affected_scope"] = affected_scope
  incident["severity"] = severity.lower()
  incident.setdefault("environment", "prod")
  incident["status"] = "triage_in_progress"
  save_incident(tool_context, incident)
  append_audit_event(
      tool_context,
      event_type="incident_opened",
      details=incident,
  )
  return incident


def record_triage_summary(
    business_impact: str,
    recommended_route: str,
    commander: str,
    tool_context: ToolContext,
) -> dict:
  ensure_authorized("record_triage_summary", tool_context)
  incident = get_incident(tool_context)
  incident["business_impact"] = business_impact
  incident["recommended_route"] = recommended_route
  incident["commander"] = commander
  incident["status"] = "awaiting_investigation"
  save_incident(tool_context, incident)
  return {
      "incident_id": incident.get("incident_id"),
      "status": incident["status"],
      "commander": commander,
      "recommended_route": recommended_route,
  }


def append_case_note(note: str, tool_context: ToolContext) -> dict[str, str | int]:
  ensure_authorized("append_case_note", tool_context)
  notes = append_state_record(tool_context, "case_notes", note)
  return {"note_count": len(notes), "latest_note": note}


def get_incident_snapshot(tool_context: ToolContext) -> dict:
  return incident_snapshot(tool_context)


def get_tools() -> list:
  return [
      open_incident_case,
      record_triage_summary,
      append_case_note,
      get_incident_snapshot,
  ]
