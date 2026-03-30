from __future__ import annotations

from google.adk.tools.tool_context import ToolContext

from evidence_retrieval.common import append_state_record
from evidence_retrieval.common import ensure_authorized
from evidence_retrieval.common import incident_snapshot


def correlate_evidence(
    findings_summary: str,
    confidence: float,
    impacted_assets: list[str],
    tool_context: ToolContext,
) -> dict:
  ensure_authorized("correlate_evidence", tool_context)
  evidence_summaries = append_state_record(
      tool_context,
      "evidence_summaries",
      {
          "summary": findings_summary,
          "confidence": confidence,
          "impacted_assets": impacted_assets,
      },
  )
  return {"stored": True, "count": len(evidence_summaries)}


def register_indicator_of_compromise(
    indicator_type: str,
    value: str,
    source: str,
    tool_context: ToolContext,
) -> dict:
  ensure_authorized("register_indicator_of_compromise", tool_context)
  indicators = append_state_record(
      tool_context,
      "indicators",
      {
          "indicator_type": indicator_type,
          "value": value,
          "source": source,
      },
  )
  return {"indicator_count": len(indicators), "latest_indicator": indicators[-1]}


def recommend_investigation_steps(
    suspected_vector: str,
    tool_context: ToolContext,
) -> dict:
  ensure_authorized("recommend_investigation_steps", tool_context)
  steps = [
      f"Validate the initial {suspected_vector} hypothesis against recent alerts.",
      "Check blast radius across identities, endpoints, and production assets.",
      "Confirm whether the recommended playbook introduces user-visible impact.",
  ]
  return {"recommended_steps": steps}


def get_incident_snapshot(tool_context: ToolContext) -> dict:
  return incident_snapshot(tool_context)


def get_tools() -> list:
  return [
      correlate_evidence,
      register_indicator_of_compromise,
      recommend_investigation_steps,
      get_incident_snapshot,
  ]
