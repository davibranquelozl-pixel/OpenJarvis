"""WhatsApp MCP integration using OpenJarvis' existing MCP loader.

The wrapper deliberately exposes only explicitly approved tool names. Start in
read-only mode by supplying search/read tool names; never include send/write
tools unless a separate confirmation workflow has been implemented.
"""
from __future__ import annotations

import json
from typing import Any

from openjarvis.core.config import MCPConfig
from openjarvis.mcp.loader import load_mcp_tools_from_config
from openjarvis.integrations.whatsapp_mcp_policy import WhatsAppMCPConfig


def load_whatsapp_mcp_tools(
    config: WhatsAppMCPConfig,
    *,
    approved_read_tools: set[str] | None = None,
) -> tuple[list[Any], list[Any]]:
    """Load a WhatsApp MCP server through OpenJarvis' native MCP pipeline.

    Returns tools and live clients. The caller must retain the clients for as
    long as the tools are used (same lifecycle contract as MCP loader).
    """
    config.validate()
    if not config.enabled:
        return [], []

    # Fail closed: no discovered tool is made available unless its name is
    # explicitly approved. This avoids exposing send/delete tools by default.
    allowlist = approved_read_tools or set()
    if config.mode == "read_only" and not allowlist:
        return [], []

    server = {
        "name": "whatsapp-mcp",
        "command": config.command,
        "args": list(config.args),
        "include_tools": sorted(allowlist),
    }
    native_config = MCPConfig(enabled=True, servers=json.dumps([server]))
    return load_mcp_tools_from_config(native_config, allowed_names=allowlist)
