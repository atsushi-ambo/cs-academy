def tokenize_terms(text):
    raise NotImplementedError


def bm25_score(query_terms, doc_terms, avg_doc_len, idf_map, k1=1.5, b=0.75):
    raise NotImplementedError


def reciprocal_rank_fusion(ranked_lists, k=60, top_n=None):
    raise NotImplementedError
