"""Generic MCP stdio client adapter for OpenJarvis integrations.

Requires the optional MCP Python SDK (install with: pip install "mcp>=1.0").
This adapter launches a configured server process, discovers tools and invokes
only explicitly selected tool names. It does not configure WhatsApp pairing.
"""
from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class MCPToolInfo:
    name: str
    description: str
    input_schema: dict[str, Any]


class MCPStdioAdapter:
    """Small lifecycle wrapper around the official MCP Python client."""

    def __init__(self, command: str, args: list[str], *, timeout_seconds: int = 30):
        self.command = command
        self.args = args
        self.timeout_seconds = timeout_seconds
        self._session = None
        self._stdio_context = None
        self._session_context = None

    async def connect(self) -> None:
        try:
            from mcp import ClientSession, StdioServerParameters
            from mcp.client.stdio import stdio_client
        except ImportError as exc:
            raise RuntimeError(
                'MCP SDK missing. Install optional dependency: pip install "mcp>=1.0"'
            ) from exc

        params = StdioServerParameters(command=self.command, args=self.args)
        self._stdio_context = stdio_client(params)
        read_stream, write_stream = await self._stdio_context.__aenter__()
        self._session_context = ClientSession(read_stream, write_stream)
        self._session = await self._session_context.__aenter__()
        await asyncio.wait_for(self._session.initialize(), timeout=self.timeout_seconds)

    async def list_tools(self) -> list[MCPToolInfo]:
        if self._session is None:
            raise RuntimeError("MCP adapter is not connected")
        result = await asyncio.wait_for(
            self._session.list_tools(), timeout=self.timeout_seconds
        )
        return [
            MCPToolInfo(
                name=tool.name,
                description=tool.description or "",
                input_schema=tool.inputSchema or {},
            )
            for tool in result.tools
        ]

    async def call_tool(
        self,
        name: str,
        arguments: dict[str, Any],
        *,
        allowed_tools: set[str],
    ) -> Any:
        if self._session is None:
            raise RuntimeError("MCP adapter is not connected")
        if name not in allowed_tools:
            raise PermissionError(f"MCP tool not allowlisted: {name}")
        return await asyncio.wait_for(
            self._session.call_tool(name, arguments),
            timeout=self.timeout_seconds,
        )

    async def close(self) -> None:
        if self._session_context is not None:
            await self._session_context.__aexit__(None, None, None)
            self._session_context = None
            self._session = None
        if self._stdio_context is not None:
            await self._stdio_context.__aexit__(None, None, None)
            self._stdio_context = None
