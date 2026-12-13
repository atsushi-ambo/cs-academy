def chunk_by_sentences(text, max_chars, overlap_sentences=0):
    import re

    if max_chars <= 0 or overlap_sentences < 0:
        raise ValueError("invalid chunk settings")
    cleaned = text.strip()
    if not cleaned:
        return []
    sentences = re.split(r"(?<=[.!?])\s+", cleaned)
    chunks = []
    start = 0
    while start < len(sentences):
        end = start
        current = sentences[end]
        end += 1
        while end < len(sentences) and len(current) + 1 + len(sentences[end]) <= max_chars:
            current = f"{current} {sentences[end]}"
            end += 1
        chunks.append(current)
        if end >= len(sentences):
            break
        emitted = end - start
        start += max(1, emitted - overlap_sentences)
    return chunks


def recall_at_k(retrieved_ids, relevant_ids, k):
    if k < 0:
        raise ValueError("invalid k")
    relevant = set(relevant_ids)
    if not relevant:
        return 0.0
    hits = set(retrieved_ids[:k]) & relevant
    return len(hits) / len(relevant)


def mean_reciprocal_rank(runs):
    if not runs:
        return 0.0
    total = 0.0
    for run in runs:
        relevant = set(run["relevant"])
        for rank, doc_id in enumerate(run["retrieved"], start=1):
            if doc_id in relevant:
                total += 1.0 / rank
                break
    return total / len(runs)
