from __future__ import annotations

import json

from openjarvis.integrations import whatsapp_mcp
from openjarvis.integrations.whatsapp_mcp_policy import WhatsAppMCPConfig


def test_disabled_whatsapp_returns_no_tools_or_clients() -> None:
    tools, clients = whatsapp_mcp.load_whatsapp_mcp_tools(WhatsAppMCPConfig())
    assert tools == []
    assert clients == []


def test_read_only_requires_explicit_tool_allowlist(monkeypatch) -> None:
    called = False

    def fake_loader(config, *, allowed_names=None, config_dir=None):
        nonlocal called
        called = True
        return [], []

    monkeypatch.setattr(whatsapp_mcp, "load_mcp_tools_from_config", fake_loader)
    cfg = WhatsAppMCPConfig(enabled=True, mode="read_only")
    assert whatsapp_mcp.load_whatsapp_mcp_tools(cfg) == ([], [])
    assert not called


def test_wrapper_passes_only_explicitly_approved_tools(monkeypatch) -> None:
    captured = {}

    def fake_loader(config, *, allowed_names=None, config_dir=None):
        captured["config"] = config
        captured["allowed_names"] = allowed_names
        return ["tool"], ["client"]

    monkeypatch.setattr(whatsapp_mcp, "load_mcp_tools_from_config", fake_loader)
    cfg = WhatsAppMCPConfig(enabled=True, mode="read_only")
    tools, clients = whatsapp_mcp.load_whatsapp_mcp_tools(
        cfg, approved_read_tools={"search_messages", "list_chats"}
    )

    server_list = json.loads(captured["config"].servers)
    assert server_list[0]["include_tools"] == ["list_chats", "search_messages"]
    assert captured["allowed_names"] == {"search_messages", "list_chats"}
    assert tools == ["tool"]
    assert clients == ["client"]
