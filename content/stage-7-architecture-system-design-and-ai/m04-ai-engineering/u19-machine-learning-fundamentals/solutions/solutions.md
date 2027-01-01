# Solutions and Explanations

## 1. `split_and_check_leakage`

```python
def split_and_check_leakage(records, train_frac=0.7, val_frac=0.15):
    if not (0 < train_frac < 1 and 0 <= val_frac < 1 and train_frac + val_frac < 1):
        raise ValueError("invalid split ratios")
    ordered = sorted(records, key=lambda r: (r["timestamp"], r["id"]))
    n = len(ordered)
    train_end = int(n * train_frac)
    val_end = train_end + int(n * val_frac)
    train = ordered[:train_end]
    val = ordered[train_end:val_end]
    test = ordered[val_end:]
    train_ids = {r["id"] for r in train}
    eval_ids = {r["id"] for r in val} | {r["id"] for r in test}
    leaked_ids = sorted(train_ids & eval_ids)
    return {"train": train, "val": val, "test": test, "leaked_ids": leaked_ids}
```

- `sorted(...)` returns a new list so the caller's `records` order is untouched.
- Sorting by `(timestamp, id)` prevents future records from entering training and keeps tie ordering deterministic.
- Set intersection `train_ids & eval_ids` identifies entity IDs that leaked across split boundaries.

## 2. `gd_step_mse`

```python
def gd_step_mse(xs, ys, w, b, lr):
    if len(xs) != len(ys) or not xs or lr <= 0:
        raise ValueError("invalid gradient descent input")
    n = len(xs)
    errors = [(w * x + b) - y for x, y in zip(xs, ys)]
    loss = sum(e * e for e in errors) / n
    dw = (2 / n) * sum(e * x for e, x in zip(errors, xs))
    db = (2 / n) * sum(errors)
    new_w = w - lr * dw
    new_b = b - lr * db
    new_loss = sum(((new_w * x + new_b) - y) ** 2 for x, y in zip(xs, ys)) / n
    return {
        "loss": loss,
        "new_loss": new_loss,
        "w": new_w,
        "b": new_b,
        "dw": dw,
        "db": db,
    }
```

- Errors use `(y_hat - y)` so the partial derivatives with respect to `w` and `b` carry the standard `+2/n` factor.
- Subtracting `lr * gradient` steps downhill toward lower MSE when `lr` is appropriately sized.

## 3. `classification_metrics`

```python
def classification_metrics(y_true, y_pred):
    if len(y_true) != len(y_pred) or not y_true:
        raise ValueError("invalid classification labels")
    for label in list(y_true) + list(y_pred):
        if type(label) is not int or label not in (0, 1):
            raise ValueError("invalid classification labels")
    tp = sum(t == 1 and p == 1 for t, p in zip(y_true, y_pred))
    fp = sum(t == 0 and p == 1 for t, p in zip(y_true, y_pred))
    fn = sum(t == 1 and p == 0 for t, p in zip(y_true, y_pred))
    tn = sum(t == 0 and p == 0 for t, p in zip(y_true, y_pred))
    accuracy = (tp + tn) / len(y_true)
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0
    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "f1": f1,
    }
```

- Checking `type(label) is not int` avoids accepting Python `bool` values (`True`/`False`) since `bool` subclasses `int`.
- Zero-denominator guards return `0.0` cleanly when no positives are predicted or present.
