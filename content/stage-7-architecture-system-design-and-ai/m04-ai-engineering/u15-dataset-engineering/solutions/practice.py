def deduplicate_exact(records):
    import hashlib

    seen = set()
    kept = []
    for record in records:
        canonical = " ".join(record["text"].lower().split())
        if not canonical:
            continue
        digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        if digest not in seen:
            seen.add(digest)
            kept.append(record)
    return kept


def filter_quality_records(
    records,
    min_chars=20,
    min_alpha_ratio=0.5,
    max_dup_line_ratio=0.5,
):
    if (
        min_chars < 0
        or not (0.0 <= min_alpha_ratio <= 1.0)
        or not (0.0 <= max_dup_line_ratio <= 1.0)
    ):
        raise ValueError("invalid quality thresholds")
    kept = []
    for record in records:
        text = record["text"]
        if len(text.strip()) < min_chars:
            continue
        non_space = [ch for ch in text if not ch.isspace()]
        if not non_space:
            continue
        alpha_ratio = sum(ch.isalpha() for ch in non_space) / len(non_space)
        if alpha_ratio < min_alpha_ratio:
            continue
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        dup_ratio = 1.0 - (len(set(lines)) / len(lines)) if lines else 0.0
        if dup_ratio > max_dup_line_ratio:
            continue
        kept.append(record)
    return kept


def detect_eval_leakage(train_texts, eval_texts, ngram_size=3, min_containment=0.5):
    import re

    if ngram_size < 1 or not (0.0 < min_containment <= 1.0):
        raise ValueError("invalid leakage parameters")
    train_exact = set()
    train_ngrams = set()
    for text in train_texts:
        canon = " ".join(text.lower().split())
        if canon:
            train_exact.add(canon)
        tokens = re.findall(r"[a-z0-9]+", text.lower())
        for idx in range(max(0, len(tokens) - ngram_size + 1)):
            train_ngrams.add(tuple(tokens[idx : idx + ngram_size]))

    leaks = []
    for eval_index, text in enumerate(eval_texts):
        canon = " ".join(text.lower().split())
        if canon and canon in train_exact:
            leaks.append({"eval_index": eval_index, "kind": "exact", "containment": 1.0})
            continue
        tokens = re.findall(r"[a-z0-9]+", text.lower())
        if len(tokens) < ngram_size:
            continue
        eval_grams = {
            tuple(tokens[idx : idx + ngram_size])
            for idx in range(len(tokens) - ngram_size + 1)
        }
        containment = len(eval_grams & train_ngrams) / len(eval_grams)
        if containment >= min_containment:
            leaks.append(
                {
                    "eval_index": eval_index,
                    "kind": "ngram",
                    "containment": containment,
                }
            )
    return leaks
