# Embeddings, vector search, and hybrid retrieval (BM25 + dense)

## Why this matters

Pure vector search feels great in demos until an engineer searches for `ERR-5042` or a customer
asks about SKU `AX-991` and the embedding model returns vague paragraphs instead of the exact
runbook. Conversely, pure keyword search misses synonyms like "cancel plan" vs "close account".
Production RAG systems run **hybrid retrieval** to get both.

## The hybrid retrieval pipeline

```text
query --+--> tokenize -> BM25 ranking  --+
        |                                 +--> Reciprocal Rank Fusion (RRF) -> top-k
        +--> embed    -> dense ranking --+
                  (metadata filters applied before top-k)
```

- **BM25** rewards exact matches, weights rare terms via IDF, saturates repeated terms (`k1`), and
  normalizes document length (`b`).
- **Dense search** ranks by semantic cosine similarity.
- **RRF** combines rankings by `sum(1 / (k + rank))`, eliminating brittle score scaling.

## Example

```python
k = 60
dense = ["runbook-2", "runbook-1", "runbook-9"]
bm25 = ["runbook-1", "runbook-4", "runbook-2"]
scores = {}
for ranked in (dense, bm25):
    for rank, doc_id in enumerate(ranked, start=1):
        scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (k + rank)
print(sorted(scores.items(), key=lambda item: (-item[1], item[0])))
```

`runbook-1` and `runbook-2` both appear in both retrievers and tie at the top, ahead of single-list
matches.

## Common mistakes

- Adding raw BM25 scores directly to cosine similarities without normalization or RRF.
- Post-filtering metadata after slicing top-k, which shrinks the final result set unpredictably.
- Counting duplicate doc IDs multiple times inside a single ranked list during RRF.

## At work

When onboarding an enterprise knowledge base as an FDE, start with BM25 + dense + RRF (`k=60`) as
your baseline before tuning embeddings. Log both individual ranks and the fused RRF rank so you can
diagnose whether lexical or semantic recall missed a key document.

## Summary

Tokenize cleanly, score lexical overlap with BM25, fuse sparse and dense rankings via Reciprocal
Rank Fusion, and enforce metadata filters before top-k truncation.

### Model answer

Combining BM25 and dense search gives both exact-keyword recall for error codes or identifiers and
semantic recall for paraphrases. Reciprocal Rank Fusion merges those two lists using rank positions
so unbounded BM25 scores cannot overwhelm cosine similarities. Applying metadata filters before
top-k truncation ensures you still return k matching documents instead of discarding most of the
top-k slice afterward.
