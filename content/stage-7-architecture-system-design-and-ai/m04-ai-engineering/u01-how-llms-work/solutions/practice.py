def count_tokens(text):
    return len(text.split())


def choose_next(scores):
    best = None
    for token in scores:
        if best is None or scores[token] > scores[best]:
            best = token
    return best


def fit_history(lines, budget):
    start = len(lines)
    for index in range(len(lines) - 1, -1, -1):
        cost = len(lines[index].split())
        if cost > budget:
            break
        budget -= cost
        start = index
    return lines[start:]


def complete(prompt, scores_by_last, window, max_new):
    tokens = prompt.split()
    last = ""
    if tokens:
        last = tokens[-1]
    result = []
    for _ in range(min(max_new, window - len(tokens))):
        token = choose_next(scores_by_last.get(last, {}))
        if token is None:
            break
        result.append(token)
        last = token
    return result
