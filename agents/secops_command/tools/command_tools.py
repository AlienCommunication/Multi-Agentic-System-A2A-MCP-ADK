from __future__ import annotations

from google.adk.tools.tool_context import ToolContext

from secops_command.common import append_state_record
from secops_command.common import ensure_authorized
from secops_command.common import incident_snapshot


def append_case_note(note: str, tool_context: ToolContext) -> dict[str, str | int]:
  ensure_authorized("append_case_note", tool_context)
  notes = append_state_record(tool_context, "case_notes", note)
  return {"note_count": len(notes), "latest_note": note}


def get_incident_snapshot(tool_context: ToolContext) -> dict:
  return incident_snapshot(tool_context)


def get_tools() -> list:
  return [append_case_note, get_incident_snapshot]
