def hash_join(left_rows, right_rows, left_key, right_key):
    """Perform an inner equi-join using a hash table built on `left_rows`.

    Build phase: group `left_rows` into buckets keyed by `row[left_key]`.
    Probe phase: iterate `right_rows` in order, look up `row[right_key]`, and
    emit `{**l, **r}` for each matching left row (preserving right probe order
    and left bucket order; keys from `r` overwrite overlapping keys from `l`).
    """
    raise NotImplementedError("Implement hash_join")


def sort_merge_join(left_pairs, right_pairs):
    """Perform an inner equi-join on lists of `(key, val)` pairs via sort-merge.

    Inputs may be unsorted; sort both stably by key inside the function and
    handle duplicate keys by emitting every matching combination per key.
    Return a list of `(key, left_val, right_val)` sorted by
    `(key, left_val, right_val)`.
    """
    raise NotImplementedError("Implement sort_merge_join")


def wal_recover(records):
    """Recover key-value state from a simplified ARIES-style WAL log.

    Each record is a dict with `"type"` in ("BEGIN", "UPDATE", "COMMIT", "ABORT")
    and `"tx"`; `"UPDATE"` records also include `"key"`, `"before"`, and `"after"`.

    Recovery steps:
    1. Redo phase: replay all `"UPDATE"` records in forward log order. If
       `"after"` is None, delete `"key"` from state (if present); otherwise set
       `state[key] = after`.
    2. Undo phase: identify committed transactions (those with a `"COMMIT"`
       record). Walk records in reverse log order and revert every `"UPDATE"`
       whose `"tx"` is not committed (both in-flight and aborted transactions).
       If `"before"` is None, delete `"key"` from state (if present) so keys
       that did not exist before the update are omitted; otherwise set
       `state[key] = before`.

    Return the recovered dictionary mapping key -> value.
    """
    raise NotImplementedError("Implement wal_recover")
