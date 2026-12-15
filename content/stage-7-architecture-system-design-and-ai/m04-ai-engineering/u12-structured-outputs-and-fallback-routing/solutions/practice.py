def extract_json_object(raw_text):
    import json

    cleaned = raw_text.strip()
    if cleaned.startswith("```") and cleaned.endswith("```"):
        newline = cleaned.find("\n")
        if newline != -1:
            cleaned = cleaned[newline + 1 : -3].strip()
    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise ValueError("invalid json object") from exc
    if not isinstance(parsed, dict):
        raise ValueError("invalid json object")
    return parsed


def backoff_delay(attempt, base_delay=0.5, max_delay=8.0):
    if attempt < 0 or base_delay <= 0 or max_delay < base_delay:
        raise ValueError("invalid backoff settings")
    return float(min(max_delay, base_delay * (2 ** attempt)))


def route_with_fallback(prompt, providers, max_retries=1):
    if max_retries < 0:
        raise ValueError("invalid max_retries")
    attempts = []
    for provider in providers:
        name = provider["name"]
        call = provider["call"]
        for _ in range(max_retries + 1):
            try:
                output = call(prompt)
                attempts.append({"provider": name, "status": "ok"})
                return {"provider": name, "output": output, "attempts": attempts}
            except (TimeoutError, ConnectionError, ValueError) as exc:
                attempts.append({"provider": name, "status": type(exc).__name__})
    raise RuntimeError("all providers failed")
