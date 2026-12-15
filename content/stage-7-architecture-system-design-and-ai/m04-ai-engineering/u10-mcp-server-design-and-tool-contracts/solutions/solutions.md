# Solutions

## `format_tool_result`

Returning raw strings as-is while serializing structured objects with `json.dumps(..., sort_keys=True)`
ensures deterministic, readable tool outputs wrapped in the canonical MCP `content` list.

## `validate_tool_arguments`

Checking `not isinstance(value, bool)` in the `"integer"` and `"number"` branches prevents Python's
`bool` subclassing of `int` from bypassing JSON Schema validation. Returning sorted error messages
makes validation deterministic for both tests and LLM self-correction.

## `dispatch_jsonrpc`

Validating the JSON-RPC envelope first catches malformed calls with `-32600`. Sorting `tools/list`
keeps tool discovery deterministic, while catching handler exceptions inside `tools/call` converts
runtime errors into `isError: True` results without tearing down the server loop.

## Next practice

- Add `annotations: {"readOnlyHint": True}` metadata to `tools/list` entries
- Support `enum` and `minimum`/`maximum` constraints in `validate_tool_arguments`
- Add per-tool timeout and idempotency-key deduplication in `dispatch_jsonrpc`
