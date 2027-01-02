# Solutions for Statistical ML from Scratch: Naive Bayes and Gradient Descent

## `naive_bayes_predict`

Import `math` inside the function and validate that `train_docs` is non-empty. Accumulate per-class document counts, per-class token frequencies, total tokens per class, and the global training vocabulary `vocab`. Score each label in `sorted(doc_counts)` order starting from the log-prior `math.log(doc_counts[label] / n_docs)`. For every query token present in `vocab`, add the Laplace-smoothed log-likelihood `math.log((count + alpha) / (total_tokens[label] + alpha * vocab_size))`. Updating `best_label` only on strict `score > best_score` guarantees alphabetical tie-breaking.

## `linear_regression_gd`

Validate that `xs` and `ys` are non-empty and have matching lengths. Starting from `w = 0.0, b = 0.0`, compute both MSE partial derivatives `dw` and `db` across all examples before updating `w` and `b` simultaneously by subtracting `lr * dw` and `lr * db`. Return `(round(w, 6), round(b, 6))` after `steps` iterations.

## `binary_cross_entropy`

Import `math` inside the function and validate that `y_true` and `y_prob` are non-empty with matching lengths. Clamp each predicted probability into `[1e-12, 1.0 - 1e-12]` to prevent `math.log(0)` domain errors, accumulate `-(y * math.log(p) + (1 - y) * math.log(1 - p))`, divide by `len(y_true)`, and round to 6 decimal places.
