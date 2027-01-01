"""Exercises for "Machine learning fundamentals: splits, loss, and evaluation".

Replace each `raise NotImplementedError` with your solution.
"""


def split_and_check_leakage(records, train_frac=0.7, val_frac=0.15):
    """Sort records chronologically, split into train/val/test, and report ID leakage.

    Each record is a dict containing at least "id" and "timestamp".
    Do not mutate `records`.

    Validate ratios:
      - 0 < train_frac < 1
      - 0 <= val_frac < 1
      - train_frac + val_frac < 1
    Raise ValueError("invalid split ratios") otherwise.

    Sort by (record["timestamp"], record["id"]) ascending.
    Let n = len(ordered), train_end = int(n * train_frac),
    val_end = train_end + int(n * val_frac).
    Slices: train = ordered[:train_end], val = ordered[train_end:val_end],
    test = ordered[val_end:].

    `leaked_ids` is the sorted list of IDs present in train AND in (val or test).

    Return:
      {"train": train, "val": val, "test": test, "leaked_ids": leaked_ids}
    """
    raise NotImplementedError


def gd_step_mse(xs, ys, w, b, lr):
    """Compute MSE loss and one gradient descent update for y_hat = w * x + b.

    Validate:
      - len(xs) == len(ys) and len(xs) > 0
      - lr > 0
    Raise ValueError("invalid gradient descent input") otherwise.

    Formulas:
      - error_i = (w * x_i + b) - y_i
      - loss = sum(error_i ** 2) / n
      - dw = (2 / n) * sum(error_i * x_i)
      - db = (2 / n) * sum(error_i)
      - new_w = w - lr * dw
      - new_b = b - lr * db
      - new_loss = MSE evaluated at (new_w, new_b)

    Return:
      {"loss": loss, "new_loss": new_loss, "w": new_w, "b": new_b, "dw": dw, "db": db}
    """
    raise NotImplementedError


def classification_metrics(y_true, y_pred):
    """Compute confusion matrix counts and binary metrics for labels in {0, 1}.

    Validate:
      - len(y_true) == len(y_pred) and len(y_true) > 0
      - every element is int 0 or 1 (not bool)
    Raise ValueError("invalid classification labels") otherwise.

    Use 0.0 when a denominator (tp+fp, tp+fn, precision+recall) is zero.

    Return:
      {
        "tp": tp, "fp": fp, "fn": fn, "tn": tn,
        "accuracy": accuracy, "precision": precision,
        "recall": recall, "f1": f1,
      }
    """
    raise NotImplementedError
