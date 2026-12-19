"""Minimal policy/config layer for a WhatsApp MCP connector.

This module does not connect to WhatsApp itself. It validates local settings
before a separately audited MCP client/server is started.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import tomllib


@dataclass(frozen=True)
class WhatsAppMCPConfig:
    enabled: bool = False
    transport: str = "stdio"
    command: str = "uvx"
    args: tuple[str, ...] = ("whatsapp-mcp",)
    mode: str = "read_only"
    allow_send: bool = False
    timeout_seconds: int = 30
    max_results: int = 50

    @classmethod
    def from_toml(cls, path: str | Path) -> "WhatsAppMCPConfig":
        data = tomllib.loads(Path(path).read_text(encoding="utf-8"))
        section = data.get("whatsapp_mcp", {})
        cfg = cls(
            enabled=bool(section.get("enabled", False)),
            transport=str(section.get("transport", "stdio")),
            command=str(section.get("command", "uvx")),
            args=tuple(section.get("args", ["whatsapp-mcp"])),
            mode=str(section.get("mode", "read_only")),
            allow_send=bool(section.get("allow_send", False)),
            timeout_seconds=int(section.get("timeout_seconds", 30)),
            max_results=int(section.get("max_results", 50)),
        )
        cfg.validate()
        return cfg

    def validate(self) -> None:
        if self.transport not in {"stdio"}:
            raise ValueError("Only stdio transport is allowed by this starter policy.")
        if self.mode not in {"read_only", "read_write"}:
            raise ValueError("mode must be read_only or read_write")
        if self.mode == "read_only" and self.allow_send:
            raise ValueError("allow_send cannot be true in read_only mode")
        if not self.command.strip() or not self.args:
            raise ValueError("MCP command and args must not be empty")
        if not 1 <= self.timeout_seconds <= 120:
            raise ValueError("timeout_seconds must be between 1 and 120")
        if not 1 <= self.max_results <= 500:
            raise ValueError("max_results must be between 1 and 500")

    def can_send(self, *, confirmed_by_user: bool, is_group: bool = False) -> bool:
        # No sending unless explicitly enabled and confirmed for this action.
        return self.enabled and self.mode == "read_write" and self.allow_send and confirmed_by_user


def load_whatsapp_mcp_config(path: str | Path) -> WhatsAppMCPConfig:
    return WhatsAppMCPConfig.from_toml(path)
