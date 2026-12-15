def format_tool_result(payload, is_error=False):
    import json

    text = payload if isinstance(payload, str) else json.dumps(payload, sort_keys=True)
    return {"content": [{"type": "text", "text": text}], "isError": bool(is_error)}


def validate_tool_arguments(schema, arguments):
    if not isinstance(arguments, dict):
        return ["arguments must be an object"]
    errors = []
    properties = schema.get("properties", {})
    for key in schema.get("required", []):
        if key not in arguments:
            errors.append(f"missing required: {key}")
    if schema.get("additionalProperties", True) is False:
        for key in arguments:
            if key not in properties:
                errors.append(f"unexpected argument: {key}")
    for key, value in arguments.items():
        if key not in properties:
            continue
        expected = properties[key].get("type")
        valid = False
        if expected == "string":
            valid = isinstance(value, str)
        elif expected == "integer":
            valid = isinstance(value, int) and not isinstance(value, bool)
        elif expected == "number":
            valid = isinstance(value, (int, float)) and not isinstance(value, bool)
        elif expected == "boolean":
            valid = isinstance(value, bool)
        if not valid:
            errors.append(f"invalid type for {key}: expected {expected}")
    return sorted(errors)


def dispatch_jsonrpc(request, tools):
    import json

    def error_response(req_id, code, message):
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}

    def fmt_result(payload, is_error=False):
        text = payload if isinstance(payload, str) else json.dumps(payload, sort_keys=True)
        return {"content": [{"type": "text", "text": text}], "isError": bool(is_error)}

    def validate_args(schema, arguments):
        if not isinstance(arguments, dict):
            return ["arguments must be an object"]
        errs = []
        properties = schema.get("properties", {})
        for key in schema.get("required", []):
            if key not in arguments:
                errs.append(f"missing required: {key}")
        if schema.get("additionalProperties", True) is False:
            for key in arguments:
                if key not in properties:
                    errs.append(f"unexpected argument: {key}")
        for key, value in arguments.items():
            if key not in properties:
                continue
            expected = properties[key].get("type")
            valid = False
            if expected == "string":
                valid = isinstance(value, str)
            elif expected == "integer":
                valid = isinstance(value, int) and not isinstance(value, bool)
            elif expected == "number":
                valid = isinstance(value, (int, float)) and not isinstance(value, bool)
            elif expected == "boolean":
                valid = isinstance(value, bool)
            if not valid:
                errs.append(f"invalid type for {key}: expected {expected}")
        return sorted(errs)

    if not isinstance(request, dict) or request.get("jsonrpc") != "2.0" or "method" not in request:
        req_id = request.get("id") if isinstance(request, dict) else None
        return error_response(req_id, -32600, "Invalid Request")

    req_id = request.get("id")
    method = request["method"]

    if method == "tools/list":
        listed = [
            {
                "name": name,
                "description": tools[name]["description"],
                "inputSchema": tools[name]["inputSchema"],
            }
            for name in sorted(tools)
        ]
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": listed}}

    if method == "tools/call":
        params = request.get("params")
        if not isinstance(params, dict):
            return error_response(req_id, -32602, "Invalid params")
        tool_name = params.get("name")
        if tool_name not in tools:
            return error_response(req_id, -32602, "Unknown tool")
        arguments = params.get("arguments", {})
        errors = validate_args(tools[tool_name]["inputSchema"], arguments)
        if errors:
            return error_response(req_id, -32602, "; ".join(errors))
        try:
            output = tools[tool_name]["handler"](arguments)
        except Exception as exc:
            return {"jsonrpc": "2.0", "id": req_id, "result": fmt_result(str(exc), is_error=True)}
        return {"jsonrpc": "2.0", "id": req_id, "result": fmt_result(output, is_error=False)}

    return error_response(req_id, -32601, "Method not found")
