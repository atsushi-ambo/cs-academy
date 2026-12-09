def estimate_cost(input_tokens, output_tokens, input_per_million, output_per_million):
    if input_tokens < 0 or output_tokens < 0 or input_per_million < 0 or output_per_million < 0:
        raise ValueError("negative value")
    cost = (input_tokens * input_per_million + output_tokens * output_per_million) / 1_000_000
    return round(cost, 6)


def summarize_latency(request_ms, first_token_ms, done_ms, output_tokens):
    if not (request_ms <= first_token_ms <= done_ms) or output_tokens < 0:
        raise ValueError("invalid timing")
    ttft_ms = first_token_ms - request_ms
    total_ms = done_ms - request_ms
    gen_ms = done_ms - first_token_ms
    if gen_ms > 0 and output_tokens > 0:
        tokens_per_sec = round(output_tokens / (gen_ms / 1000.0), 2)
    else:
        tokens_per_sec = 0.0
    return {"ttft_ms": ttft_ms, "total_ms": total_ms, "tokens_per_sec": tokens_per_sec}


def sanitize_input(text, blocked_phrases):
    import re

    lowered = text.lower()
    for phrase in blocked_phrases:
        if phrase and phrase.lower() in lowered:
            return {"blocked": True, "text": ""}
    redacted = re.sub(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "[EMAIL]", text)
    redacted = re.sub(r"\b\d{3}-\d{3}-\d{4}\b", "[PHONE]", redacted)
    return {"blocked": False, "text": redacted}


def route_request(user_id, tokens, budgets, models, call_model):
    if tokens < 0 or budgets.get(user_id, 0) < tokens:
        return {"status": "budget_exceeded", "model": None, "text": ""}
    for model_name in models:
        try:
            reply = call_model(model_name)
        except RuntimeError:
            continue
        budgets[user_id] = budgets.get(user_id, 0) - tokens
        return {"status": "ok", "model": model_name, "text": reply}
    return {"status": "unavailable", "model": None, "text": ""}
