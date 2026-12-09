def chunk_text(text, chunk_size, overlap):
    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("invalid chunk settings")
    if not text:
        return []
    step = chunk_size - overlap
    chunks = []
    start = 0
    while start < len(text):
        chunks.append(text[start:start + chunk_size])
        if start + chunk_size >= len(text):
            break
        start += step
    return chunks


def cosine_similarity(vec_a, vec_b):
    import math

    if len(vec_a) != len(vec_b) or len(vec_a) == 0:
        raise ValueError("incompatible vectors")
    dot = sum(a * b for a, b in zip(vec_a, vec_b))
    norm_a = math.sqrt(sum(a * a for a in vec_a))
    norm_b = math.sqrt(sum(b * b for b in vec_b))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return dot / (norm_a * norm_b)


def retrieve_top_k(query_vec, docs, k, min_score=0.0):
    import math

    if k <= 0:
        return []
    scored = []
    for doc in docs:
        vec = doc["vector"]
        if len(query_vec) != len(vec) or len(query_vec) == 0:
            raise ValueError("incompatible vectors")
        dot = sum(a * b for a, b in zip(query_vec, vec))
        norm_a = math.sqrt(sum(a * a for a in query_vec))
        norm_b = math.sqrt(sum(b * b for b in vec))
        score = 0.0 if norm_a == 0.0 or norm_b == 0.0 else dot / (norm_a * norm_b)
        if score >= min_score:
            scored.append({"id": doc["id"], "text": doc["text"], "score": score})
    scored.sort(key=lambda item: (-item["score"], item["id"]))
    return scored[:k]


def build_grounded_prompt(question, matches):
    if not matches:
        return "I do not have enough context to answer."
    lines = ["Context:"]
    for match in matches:
        lines.append(f"[{match['id']}] {match['text']}")
    lines.append(f"Question: {question}")
    lines.append("Answer using only the context above and cite IDs in brackets.")
    return "\n".join(lines)
