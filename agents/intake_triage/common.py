from __future__ import annotations

from datetime import datetime, timezone
from functools import lru_cache
import os
from pathlib import Path
import re
from typing import Any

try:
  from a2a.utils.constants import AGENT_CARD_WELL_KNOWN_PATH
except ImportError:
  AGENT_CARD_WELL_KNOWN_PATH = "/.well-known/agent.json"

from google.adk.agents.callback_context import CallbackContext
from google.adk.apps import App
from google.adk.apps import ResumabilityConfig
from google.adk.models.llm_request import LlmRequest
from google.adk.models.llm_response import LlmResponse
from google.adk.plugins import ReflectAndRetryToolPlugin
from google.adk.plugins.context_filter_plugin import ContextFilterPlugin
from google.adk.skills import list_skills_in_dir
from google.adk.skills import load_skill_from_dir
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.skill_toolset import SkillToolset
from google.adk.tools.tool_context import ToolContext


GLOBAL_INSTRUCTION = """
You are part of an enterprise cyber incident response platform.

You must:
- prefer using tools and specialist agents over unsupported assumptions
- explicitly state approvals, blockers, open risks, and next actions
- avoid exposing secrets, credentials, or raw sensitive identifiers
- be concise, operationally useful, and suitable for enterprise audit trails
""".strip()


ROLE_PERMISSIONS: dict[str, set[str]] = {
    "tier1_analyst": {
        "append_case_note",
        "correlate_evidence",
        "get_approval_matrix",
        "get_incident_snapshot",
        "open_incident_case",
        "record_triage_summary",
        "recommend_investigation_steps",
        "register_indicator_of_compromise",
        "validate_separation_of_duties",
    },
    "incident_commander": {
        "append_case_note",
        "correlate_evidence",
        "disable_identity",
        "draft_customer_notice",
        "draft_exec_update",
        "evaluate_policy_risk",
        "execute_containment_playbook",
        "get_approval_matrix",
        "get_incident_snapshot",
        "get_remediation_plan",
        "open_incident_case",
        "publish_external_notice",
        "record_triage_summary",
        "recommend_investigation_steps",
        "register_indicator_of_compromise",
        "validate_separation_of_duties",
    },
    "security_manager": {
        "append_case_note",
        "draft_customer_notice",
        "draft_exec_update",
        "evaluate_policy_risk",
        "get_approval_matrix",
        "get_incident_snapshot",
        "publish_external_notice",
        "validate_separation_of_duties",
    },
}

SAFE_MCP_TOOL_NAMES = [
    "get_playbook",
    "list_open_cases",
    "list_recent_alerts",
    "lookup_asset",
    "search_knowledge_base",
]

HIGH_IMPACT_TOOLS = {
    "disable_identity",
    "execute_containment_playbook",
    "publish_external_notice",
}

REDACTION_RULES = [
    (re.compile(r"\b[\w\.-]+@[\w\.-]+\.\w+\b"), "[REDACTED_EMAIL]"),
    (re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\b"), "[REDACTED_IP]"),
    (
        re.compile(r"\b(?:sk|AIza|ghp)_[A-Za-z0-9_\-]{10,}\b"),
        "[REDACTED_SECRET]",
    ),
]


def _ensure_google_runtime_env() -> None:
  if not os.getenv("GOOGLE_CLOUD_LOCATION"):
    region = os.getenv("GOOGLE_CLOUD_REGION")
    if region:
      os.environ["GOOGLE_CLOUD_LOCATION"] = region


_ensure_google_runtime_env()


def get_model() -> str:
  return os.getenv("SECOPS_MODEL", "gemini-2.5-flash")


def get_default_session_role() -> str:
  return os.getenv("SECOPS_DEFAULT_SESSION_ROLE", "incident_commander")


def get_a2a_base_url() -> str:
  return os.getenv("SECOPS_A2A_BASE_URL", "http://localhost:8000").rstrip("/")


def get_mcp_mode() -> str:
  return os.getenv("SECOPS_MCP_MODE", "stdio").lower()


def get_mcp_port() -> int:
  return int(os.getenv("SECOPS_MCP_PORT", "3000"))


def get_mcp_bind_host() -> str:
  return os.getenv(
      "SECOPS_MCP_BIND_HOST",
      "127.0.0.1" if get_mcp_mode() == "stdio" else "0.0.0.0",
  )


def get_mcp_server_url() -> str:
  return os.getenv(
      "SECOPS_MCP_SERVER_URL",
      f"http://localhost:{get_mcp_port()}/mcp",
  )


def get_mcp_sse_url() -> str:
  return os.getenv(
      "SECOPS_MCP_SSE_URL",
      f"http://localhost:{get_mcp_port()}/sse",
  )


def remote_card_url(agent_name: str, env_var: str) -> str:
  configured_url = os.getenv(env_var)
  if configured_url:
    configured_url = configured_url.rstrip("/")
    if configured_url.endswith(".json"):
      return configured_url
    return f"{configured_url}{AGENT_CARD_WELL_KNOWN_PATH}"
  return f"{get_a2a_base_url()}/a2a/{agent_name}{AGENT_CARD_WELL_KNOWN_PATH}"


def build_common_app(name: str, root_agent) -> App:
  return App(
      name=name,
      root_agent=root_agent,
      plugins=[
          ContextFilterPlugin(num_invocations_to_keep=8),
          ReflectAndRetryToolPlugin(
              max_retries=2,
              throw_exception_if_retry_exceeded=False,
          ),
      ],
      resumability_config=ResumabilityConfig(is_resumable=True),
  )


@lru_cache(maxsize=1)
def build_skill_toolset(skills_dir: str | Path) -> SkillToolset | None:
  skills_path = Path(skills_dir)
  if not skills_path.is_dir():
    return None
  skill_ids = list(list_skills_in_dir(skills_path).keys())
  if not skill_ids:
    return None
  skills = [load_skill_from_dir(skills_path / skill_id) for skill_id in skill_ids]
  return SkillToolset(skills=skills)


def redact_sensitive_text(text: str) -> str:
  redacted = text
  for pattern, replacement in REDACTION_RULES:
    redacted = pattern.sub(replacement, redacted)
  return redacted


def redact_mapping(value: Any) -> Any:
  if isinstance(value, dict):
    return {key: redact_mapping(val) for key, val in value.items()}
  if isinstance(value, list):
    return [redact_mapping(item) for item in value]
  if isinstance(value, str):
    return redact_sensitive_text(value)
  return value


def append_audit_event(
    tool_context: ToolContext,
    *,
    event_type: str,
    details: dict[str, Any],
) -> None:
  audit_log = list(tool_context.state.get("audit_log", []))
  audit_log.append(
      {
          "timestamp": datetime.now(timezone.utc).isoformat(),
          "event_type": event_type,
          "details": redact_mapping(details),
      }
  )
  tool_context.state["audit_log"] = audit_log


def summarize_result(result: Any) -> Any:
  if isinstance(result, dict):
    return redact_mapping(result)
  if isinstance(result, str):
    return result[:500]
  return str(result)[:500]


def current_role(tool_context: ToolContext | None) -> str:
  if tool_context is None:
    return get_default_session_role()
  return tool_context.state.get("session_role", get_default_session_role())


def approval_chain_for(action: str, environment: str) -> list[str]:
  if environment == "prod":
    return ["incident_commander", "security_manager"]
  if action == "publish_external_notice":
    return ["security_manager", "legal_on_call"]
  return ["incident_commander"]


def requires_human_approval(
    tool_name: str,
    *,
    environment: str,
    incident_severity: str,
) -> bool:
  severity = incident_severity.lower()
  return (
      tool_name in HIGH_IMPACT_TOOLS
      or environment.lower() == "prod"
      or severity in {"sev0", "sev1"}
  )


def ensure_authorized(tool_name: str, tool_context: ToolContext) -> None:
  role = current_role(tool_context)
  allowed = ROLE_PERMISSIONS.get(role, set())
  if tool_name not in allowed:
    raise PermissionError(
        f"Role '{role}' is not allowed to call tool '{tool_name}'."
    )


def safe_mcp_tool_names() -> list[str]:
  return list(SAFE_MCP_TOOL_NAMES)


def approval_context(tool_context: ToolContext, tool_name: str) -> dict[str, Any]:
  incident = tool_context.state.get("incident", {})
  environment = incident.get("environment", "prod")
  severity = incident.get("severity", "sev2")
  return {
      "environment": environment,
      "incident_severity": severity,
      "approval_required": requires_human_approval(
          tool_name,
          environment=environment,
          incident_severity=severity,
      ),
      "required_approvers": approval_chain_for(tool_name, environment),
  }


def get_incident(tool_context: ToolContext) -> dict[str, Any]:
  return dict(tool_context.state.get("incident", {}))


def save_incident(
    tool_context: ToolContext, incident: dict[str, Any]
) -> dict[str, Any]:
  tool_context.state["incident"] = incident
  return incident


def append_state_record(
    tool_context: ToolContext,
    state_key: str,
    record: dict[str, Any] | str,
) -> list[dict[str, Any] | str]:
  records = list(tool_context.state.get(state_key, []))
  records.append(record)
  tool_context.state[state_key] = records
  return records


def incident_snapshot(tool_context: ToolContext) -> dict[str, Any]:
  incident = get_incident(tool_context)
  return {
      "incident": incident,
      "note_count": len(tool_context.state.get("case_notes", [])),
      "evidence_summary_count": len(
          tool_context.state.get("evidence_summaries", [])
      ),
      "remediation_count": len(tool_context.state.get("remediations", [])),
      "communications_count": len(tool_context.state.get("communications", [])),
  }


async def redact_sensitive_context(
    callback_context: CallbackContext, llm_request: LlmRequest
) -> LlmResponse | None:
  if "session_role" not in callback_context.state:
    callback_context.state["session_role"] = get_default_session_role()

  for content in llm_request.contents:
    if not content.parts:
      continue
    for part in content.parts:
      if part.text:
        part.text = redact_sensitive_text(part.text)
  return None


async def audit_before_tool(
    tool: BaseTool,
    args: dict[str, Any],
    tool_context: ToolContext,
) -> dict[str, Any] | None:
  append_audit_event(
      tool_context,
      event_type="tool_invocation_started",
      details={"tool": tool.name, "args": redact_mapping(args)},
  )
  return None


async def audit_after_tool(
    tool: BaseTool,
    args: dict[str, Any],
    tool_context: ToolContext,
    tool_response: Any,
) -> dict[str, Any] | None:
  append_audit_event(
      tool_context,
      event_type="tool_invocation_succeeded",
      details={
          "tool": tool.name,
          "args": redact_mapping(args),
          "result": summarize_result(tool_response),
      },
  )
  return None


async def handle_tool_error(
    tool: BaseTool,
    args: dict[str, Any],
    tool_context: ToolContext,
    error: Exception,
) -> dict[str, Any] | None:
  append_audit_event(
      tool_context,
      event_type="tool_invocation_failed",
      details={
          "tool": tool.name,
          "args": redact_mapping(args),
          "error": str(error),
      },
  )
  return {"status": "error", "tool": tool.name, "message": str(error)}


def common_agent_kwargs() -> dict:
  return {
      "model": get_model(),
      "global_instruction": GLOBAL_INSTRUCTION,
      "before_model_callback": [redact_sensitive_context],
      "before_tool_callback": [audit_before_tool],
      "after_tool_callback": [audit_after_tool],
      "on_tool_error_callback": [handle_tool_error],
  }
