# Reranking, chunking strategies, and RAG evaluation

## Why this matters

Changing a chunk size or swapping in a reranker without an offline evaluation set is guessing in
the dark. FDE teams turn real user tickets into a small golden eval set so every retrieval change
produces concrete **Recall@k** and **MRR** numbers before shipping.

## Two-stage retrieval and evaluation loop

```text
documents -> sentence-aware chunking -> Stage 1 (top-50) -> Stage 2 reranker (top-5) -> LLM
                                              |                     |                    |
                                          Recall@50                MRR           citation check
```

- **Sentence-aware chunking** avoids slicing sentences mid-thought while keeping overlap bounded.
- **Reranking** trades a small amount of latency on top-N candidates for much higher top-3
  precision.
- **Recall@k** and **MRR** separate "did we find it?" from "did we rank it #1?".

## Example

```python
runs = [
    {"retrieved": ["d3", "d1", "d2"], "relevant": {"d1"}},
    {"retrieved": ["d5", "d6", "d7"], "relevant": {"d5"}},
]
mrr = sum(
    next((1.0 / i for i, d in enumerate(r["retrieved"], 1) if d in r["relevant"]), 0.0)
    for r in runs
) / len(runs)
print(round(mrr, 2))
```

Query 1 hits at rank 2 (`0.5`) and query 2 hits at rank 1 (`1.0`), giving MRR = `0.75`.

## Common mistakes

- Using fixed character windows that cut negation words away from the action they modify.
- Measuring only end-to-end LLM answers instead of isolating retrieval Recall@k and MRR first.
- Allowing `overlap_sentences >= chunk_sentence_count` without a `max(1, ...)` step guard, which
  causes an infinite loop.

## At work

Build a 30–50 query golden eval set from real customer questions during week one of a RAG project.
Run it in CI whenever someone edits chunking, embeddings, or reranking thresholds.

## Summary

Chunk on sentence boundaries with safe forward progress, rerank top-N candidates descending by
score, evaluate with Recall@k and MRR, and verify every generated citation against retrieved IDs.

### Model answer

Recall@k measures whether the retriever brings relevant chunks into the candidate window at all,
while MRR measures whether the reranker pushes the best chunk to the top ranks where LLMs attend
most reliably. Citation verification catches faithfulness bugs after generation by flagging any
bracketed ID that was never actually retrieved.
