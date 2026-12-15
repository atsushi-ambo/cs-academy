# Hands-on · exercise an MCP JSON-RPC router in your terminal

This is optional. Run the snippet below with `python3` to send `tools/list`, a valid `tools/call`,
and an invalid method to an in-memory MCP dispatcher.

```sh
python3 - <<'PY'
import json

tools = {
    "get_status": {
        "description": "Return service health status",
        "inputSchema": {
            "type": "object",
            "required": ["service"],
            "properties": {"service": {"type": "string"}},
            "additionalProperties": False,
        },
        "handler": lambda args: {"service": args["service"], "status": "healthy"},
    }
}

requests = [
    {"jsonrpc": "2.0", "id": 1, "method": "tools/list"},
    {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "get_status", "arguments": {"service": "billing"}}},
    {"jsonrpc": "2.0", "id": 3, "method": "tools/drop"},
]

for req in requests:
    if req["method"] == "tools/list":
        resp = {"jsonrpc": "2.0", "id": req["id"], "result": {"tools": list(tools.keys())}}
    elif req["method"] == "tools/call":
        t = tools[req["params"]["name"]]
        out = t["handler"](req["params"]["arguments"])
        resp = {"jsonrpc": "2.0", "id": req["id"], "result": {"content": [{"type": "text", "text": json.dumps(out)}], "isError": False}}
    else:
        resp = {"jsonrpc": "2.0", "id": req["id"], "error": {"code": -32601, "message": "Method not found"}}
    print(json.dumps(resp))
PY
```

Expect three JSON-RPC 2.0 responses: a tool list, a `healthy` tool result, and a `-32601` error.

- [ ] Run the script and inspect all three JSON-RPC responses.
- [ ] Pass `{"service": 123}` and add a type check that returns `-32602`.
- [ ] Raise a `ValueError` inside the handler and return `isError: True`.
