# WhatsApp MCP through OpenJarvis' native MCP stack

OpenJarvis already contains an MCP implementation under `src/openjarvis/mcp/`
including JSON-RPC client, STDIO/HTTP transports, and a shared tool loader.
The WhatsApp wrapper now uses that native path:

- `src/openjarvis/integrations/whatsapp_mcp.py`
- `src/openjarvis/integrations/whatsapp_mcp_policy.py`

The wrapper builds a server entry and passes it to
`load_mcp_tools_from_config`. The caller must retain the returned MCP clients
for the lifetime of the tools, as required by the existing loader contract.

## Fail-closed tool access

No WhatsApp tools are exposed unless their exact names are supplied in
`approved_read_tools`. Begin with read/search functions only. Do not add
send/delete/edit tools until a per-action user confirmation mechanism is
connected to the execution path.

Example:
```python
cfg = WhatsAppMCPConfig(
    enabled=True,
    command="npx",
    args=["-y", "<audited-whatsapp-mcp-package>"],
    mode="read_only",
)
tools, clients = load_whatsapp_mcp_tools(
    cfg,
    approved_read_tools={"list_chats", "search_messages"},
)
```

Replace the example tool names and command with those documented by the
audited MCP server. Do not commit WhatsApp session data, QR credentials,
tokens, or private message content.

## What is and isn't done

The wrapper now routes into the existing OpenJarvis MCP loader, and unit tests
cover disabled behavior and explicit tool allowlisting. This does not pair a
WhatsApp account, choose or audit a third-party WhatsApp server, or prove
compatibility with its tool schema. Those require testing against the selected
server in a local environment.
