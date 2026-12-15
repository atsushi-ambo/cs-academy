def deduplicate_exact(records):
    raise NotImplementedError


def filter_quality_records(
    records,
    min_chars=20,
    min_alpha_ratio=0.5,
    max_dup_line_ratio=0.5,
):
    raise NotImplementedError


def detect_eval_leakage(train_texts, eval_texts, ngram_size=3, min_containment=0.5):
    raise NotImplementedError
