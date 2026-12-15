def tokenize_terms(text):
    import re

    return re.findall(r"[a-z0-9]+", text.lower())


def bm25_score(query_terms, doc_terms, avg_doc_len, idf_map, k1=1.5, b=0.75):
    from collections import Counter

    if not doc_terms or avg_doc_len <= 0:
        return 0.0
    counts = Counter(doc_terms)
    length_norm = 1.0 - b + b * (len(doc_terms) / avg_doc_len)
    total = 0.0
    for term in query_terms:
        tf = counts.get(term, 0)
        if tf > 0:
            idf = idf_map.get(term, 0.0)
            total += idf * (tf * (k1 + 1.0)) / (tf + k1 * length_norm)
    return total


def reciprocal_rank_fusion(ranked_lists, k=60, top_n=None):
    if k < 0:
        raise ValueError("invalid k")
    scores = {}
    for ranked in ranked_lists:
        seen = set()
        for rank, doc_id in enumerate(ranked, start=1):
            if doc_id in seen:
                continue
            seen.add(doc_id)
            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (k + rank)
    ordered = [
        {"id": doc_id, "score": score}
        for doc_id, score in sorted(scores.items(), key=lambda item: (-item[1], item[0]))
    ]
    if top_n is not None:
        return ordered[: max(0, top_n)]
    return ordered
