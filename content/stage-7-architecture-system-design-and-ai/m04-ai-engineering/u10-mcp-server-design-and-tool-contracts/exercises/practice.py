def format_tool_result(payload, is_error=False):
    raise NotImplementedError


def validate_tool_arguments(schema, arguments):
    raise NotImplementedError


def dispatch_jsonrpc(request, tools):
    raise NotImplementedError
