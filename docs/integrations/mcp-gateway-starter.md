# OpenJarvis MCP Gateway starter

The generic MCP stdio adapter is implemented at
`src/openjarvis/integrations/mcp_stdio_adapter.py`.

It can launch a configured MCP server, initialize a client session, discover
available tools, and call a tool only when its name is in an explicit allowlist.
Calls have a timeout. The adapter does not automatically grant access to all
tools or expose the MCP server to the network.

## Install the optional SDK

```bash
pip install "mcp>=1.0"
```

## Current WhatsApp setup

The WhatsApp example config remains disabled and read-only by default:
`config/integrations/whatsapp-mcp.example.toml`.

Before using an actual WhatsApp MCP server:
1. Review the selected server's source, license, dependency tree, and security history.
2. Configure its command and arguments locally; do not commit secrets or session files.
3. Connect it through this adapter and expose only read/search tools at first.
4. Keep sending tools out of the allowlist until an explicit user-confirmation flow exists.
5. Test on a separate account or test environment before linking a primary account.

## Remaining integration work

This is an adapter primitive, not a completed Gateway UI or WhatsApp integration.
The project still needs a central server registry, config loading, process lifecycle
management, structured logging, confirmation UI, and integration tests against a
real MCP server. No WhatsApp account has been paired.
