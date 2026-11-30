def choose_next(scores):
    best = None
    for token in scores:
        if best is None or scores[token] > scores[best]:
            best = token
    return best
