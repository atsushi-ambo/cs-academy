# Model Context Protocol (MCP) server design and tool contracts

## Why this matters

In enterprise AI deployments, agents need safe, repeatable access to Jira, Postgres, PagerDuty, and
internal APIs. The **Model Context Protocol** (MCP) standardizes that boundary over **JSON-RPC 2.0**
so one well-tested tool server can serve any MCP-compatible client.

## MCP request lifecycle

```text
client -> JSON-RPC 2.0 request
             |-- method == "tools/list" -> sorted tool descriptors + inputSchema
             |-- method == "tools/call" -> validate schema -> run handler -> content + isError
             +-- unknown method         -> JSON-RPC error (-32601)
```

- **Strict input schemas** reject missing required fields, wrong types (including Python's
  `bool`-is-an-`int` trap), and unexpected keys when `additionalProperties: False`.
- **Protocol errors** (`-32600`, `-32601`, `-32602`) report invalid RPC calls.
- **Tool execution errors** (`isError: True`) report domain failures so the model can recover.

## Example

```python
request = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/call",
    "params": {"name": "get_ticket", "arguments": {"ticket_id": "INC-42"}},
}
print(request["method"], request["params"]["name"])
```

The server validates `{"ticket_id": "INC-42"}` against `get_ticket`'s `inputSchema`, invokes the
handler, and returns `{"content": [{"type": "text", "text": "..."}], "isError": False}`.

## Common mistakes

- Using `isinstance(v, int)` without excluding `bool`, allowing `True` where an integer is required.
- Letting unhandled Python exceptions crash the stdio/HTTP server loop instead of returning
  `isError: True`.
- Exposing destructive tools without read-only annotations or idempotency keys.

## At work

Design MCP tools around user intent (`get_incident_summary`), not raw 1:1 wrappers over low-level
CRUD endpoints. Keep schemas small, mark read-only tools explicitly, and log every `tools/call`
with its correlation `id`.

## Summary

Expose deterministic tool contracts via `tools/list`, validate every argument strictly before
execution, and cleanly separate JSON-RPC protocol errors from `isError: True` tool results.

### Model answer

Validating input schemas before execution stops an LLM from passing wrong types or hallucinated
parameters that could trigger unsafe side effects. Returning runtime tool failures as a structured
result with isError set to True keeps the JSON-RPC session alive and gives the model clear feedback
so it can retry with corrected inputs or escalate to the user.
