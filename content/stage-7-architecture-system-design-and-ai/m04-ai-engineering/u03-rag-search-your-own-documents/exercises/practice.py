def chunk_text(text, chunk_size, overlap):
    raise NotImplementedError


def cosine_similarity(vec_a, vec_b):
    raise NotImplementedError


def retrieve_top_k(query_vec, docs, k, min_score=0.0):
    raise NotImplementedError


def build_grounded_prompt(question, matches):
    raise NotImplementedError
