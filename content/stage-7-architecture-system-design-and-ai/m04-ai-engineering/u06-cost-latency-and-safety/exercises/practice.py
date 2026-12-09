def estimate_cost(input_tokens, output_tokens, input_per_million, output_per_million):
    raise NotImplementedError


def summarize_latency(request_ms, first_token_ms, done_ms, output_tokens):
    raise NotImplementedError


def sanitize_input(text, blocked_phrases):
    raise NotImplementedError


def route_request(user_id, tokens, budgets, models, call_model):
    raise NotImplementedError
