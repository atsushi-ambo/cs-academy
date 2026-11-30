def count_tokens(text):
    raise NotImplementedError


def choose_next(scores):
    raise NotImplementedError


def fit_history(lines, budget):
    raise NotImplementedError


def complete(prompt, scores_by_last, window, max_new):
    raise NotImplementedError
