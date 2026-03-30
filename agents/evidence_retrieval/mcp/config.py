from __future__ import annotations

import os
from pathlib import Path
import sys

from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import SseConnectionParams
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams
from mcp import StdioServerParameters

from evidence_retrieval.common import get_mcp_bind_host
from evidence_retrieval.common import get_mcp_mode
from evidence_retrieval.common import get_mcp_port
from evidence_retrieval.common import get_mcp_server_url
from evidence_retrieval.common import get_mcp_sse_url
from evidence_retrieval.common import safe_mcp_tool_names


def build_secops_context_toolset() -> McpToolset:
  if get_mcp_mode() == "streamable-http":
    return McpToolset(
        connection_params=StreamableHTTPConnectionParams(
            url=get_mcp_server_url()
        ),
        tool_filter=safe_mcp_tool_names(),
        use_mcp_resources=True,
    )

  if get_mcp_mode() == "sse":
    return McpToolset(
        connection_params=SseConnectionParams(url=get_mcp_sse_url()),
        tool_filter=safe_mcp_tool_names(),
        use_mcp_resources=True,
    )

  pythonpath_parts = [str(Path(__file__).resolve().parents[2])]
  existing_pythonpath = os.getenv("PYTHONPATH")
  if existing_pythonpath:
    pythonpath_parts.insert(0, existing_pythonpath)

  return McpToolset(
      connection_params=StdioConnectionParams(
          server_params=StdioServerParameters(
              command=sys.executable,
              args=["-m", "evidence_retrieval.mcp.server"],
              env={
                  "PYTHONPATH": os.pathsep.join(pythonpath_parts),
                  "SECOPS_MCP_TRANSPORT": "stdio",
                  "SECOPS_MCP_BIND_HOST": get_mcp_bind_host(),
                  "SECOPS_MCP_PORT": str(get_mcp_port()),
              },
          ),
          timeout=30.0,
      ),
      tool_filter=safe_mcp_tool_names(),
      use_mcp_resources=True,
  )
