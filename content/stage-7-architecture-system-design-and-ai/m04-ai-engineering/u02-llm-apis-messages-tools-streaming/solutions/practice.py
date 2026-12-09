def trim_messages(messages, max_tokens):
    if not messages:
        return []
    kept_head = []
    rest = messages
    used = 0
    if messages[0]["role"] == "system":
        if messages[0]["tokens"] > max_tokens:
            return []
        kept_head.append(messages[0])
        used = messages[0]["tokens"]
        rest = messages[1:]
    kept_tail = []
    for msg in reversed(rest):
        if used + msg["tokens"] > max_tokens:
            break
        kept_tail.append(msg)
        used += msg["tokens"]
    kept_tail.reverse()
    return kept_head + kept_tail


def build_tool_schema(name, description, properties, required):
    for field in required:
        if field not in properties:
            raise ValueError("unknown required property")
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": dict(properties),
                "required": list(required),
            },
        },
    }


def assemble_sse_stream(lines):
    import json

    pieces = []
    for line in lines:
        if not line.startswith("data: "):
            continue
        payload = line[6:].strip()
        if payload == "[DONE]":
            break
        chunk = json.loads(payload)
        delta = chunk.get("delta", "")
        if isinstance(delta, str):
            pieces.append(delta)
    return "".join(pieces)
