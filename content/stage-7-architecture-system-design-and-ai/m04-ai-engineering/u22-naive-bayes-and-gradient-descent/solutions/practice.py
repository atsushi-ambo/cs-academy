def naive_bayes_predict(train_docs, query_tokens, alpha=1.0):
    """Predict the most likely label using multinomial Naive Bayes in log-space."""
    import math

    if not train_docs:
        raise ValueError("train_docs must not be empty")

    doc_counts = {}
    token_counts = {}
    total_tokens = {}
    vocab = set()

    for label, tokens in train_docs:
        doc_counts[label] = doc_counts.get(label, 0) + 1
        counts = token_counts.setdefault(label, {})
        total_tokens[label] = total_tokens.get(label, 0) + len(tokens)
        for tok in tokens:
            vocab.add(tok)
            counts[tok] = counts.get(tok, 0) + 1

    n_docs = len(train_docs)
    vocab_size = len(vocab)
    best_label = None
    best_score = float("-inf")

    for label in sorted(doc_counts):
        score = math.log(doc_counts[label] / n_docs)
        denom = total_tokens[label] + alpha * vocab_size
        counts = token_counts[label]
        for tok in query_tokens:
            if tok in vocab and denom > 0:
                score += math.log((counts.get(tok, 0) + alpha) / denom)
        if score > best_score:
            best_score = score
            best_label = label

    return best_label


def linear_regression_gd(xs, ys, lr, steps):
    """Fit y = w*x + b via batch gradient descent minimizing MSE."""
    if not xs or len(xs) != len(ys):
        raise ValueError("xs and ys must be non-empty and have equal length")

    n = len(xs)
    w = 0.0
    b = 0.0
    for _ in range(steps):
        dw = (2.0 / n) * sum((w * x + b - y) * x for x, y in zip(xs, ys))
        db = (2.0 / n) * sum((w * x + b - y) for x, y in zip(xs, ys))
        w -= lr * dw
        b -= lr * db

    return (round(w, 6), round(b, 6))


def binary_cross_entropy(y_true, y_prob):
    """Compute mean binary cross-entropy loss with probability clamping."""
    import math

    if not y_true or len(y_true) != len(y_prob):
        raise ValueError("y_true and y_prob must be non-empty and have equal length")

    eps = 1e-12
    total = 0.0
    for y, p in zip(y_true, y_prob):
        p_clamped = min(max(p, eps), 1.0 - eps)
        total += -(y * math.log(p_clamped) + (1.0 - y) * math.log(1.0 - p_clamped))

    return round(total / len(y_true), 6)
