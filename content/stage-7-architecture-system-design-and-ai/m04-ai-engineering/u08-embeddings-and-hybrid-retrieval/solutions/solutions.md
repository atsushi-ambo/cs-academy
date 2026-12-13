# Solutions

## `tokenize_terms`

Lowercasing before applying `re.findall(r"[a-z0-9]+", ...)` normalizes case and strips punctuation
in one pass. Both time and space are O(n) in the input string length.

## `bm25_score`

Counting `doc_terms` once with `collections.Counter` makes every query term lookup O(1).
Precomputing `length_norm` avoids repeating the division per term. Total runtime is O(|doc| + |query|).

## `reciprocal_rank_fusion`

Tracking a `seen` set per ranked list guarantees duplicate IDs inside one retriever's output cannot
inflate a document's score. Sorting by `(-score, doc_id)` breaks ties deterministically in
O(m log m) time for m unique documents.

## Next practice

- Add weighted RRF (`weight / (k + rank)`) to tune sparse vs dense emphasis per domain
- Compute corpus-wide IDF maps automatically from a list of documents
- Add a metadata predicate parameter to filter candidates before fusion
