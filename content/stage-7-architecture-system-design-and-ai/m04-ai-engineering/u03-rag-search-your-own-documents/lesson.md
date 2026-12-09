# RAG: search your own documents

## Why this matters

Models do not know your private wiki, tickets, or policy updates. RAG retrieves the most relevant
passages at query time so the model answers from verified text instead of guessing.

## The retrieval pipeline

```text
documents -> chunk with overlap -> embeddings -> cosine similarity -> top-k filter -> grounded prompt
                                                                            |
                                                                    no match >= min_score
                                                                            v
                                                                        abstain
```

Chunking keeps each passage small enough for focused retrieval. Cosine similarity ranks candidates
by vector direction, and a score threshold decides whether to answer with citations or abstain.

## Example

```python
import math

query = [1.0, 0.0]
docs = [
    {"id": "d1", "text": "Refunds take 5 days.", "vector": [0.9, 0.1]},
    {"id": "d2", "text": "Office opens at 9am.", "vector": [0.0, 1.0]},
]
for doc in docs:
    dot = sum(a * b for a, b in zip(query, doc["vector"]))
    na = math.sqrt(sum(a * a for a in query))
    nb = math.sqrt(sum(b * b for b in doc["vector"]))
    print(doc["id"], round(dot / (na * nb), 2))
```

This prints `d1 0.99` and `d2 0.0`. `d1` is strongly aligned with the query vector.

## Common mistakes

- Setting `overlap >= chunk_size`, which causes an infinite chunking loop.
- Sorting similarity scores ascending instead of descending, which returns the worst matches.
- Passing low-relevance chunks into the prompt instead of abstaining below a threshold.

## At work

Always log the retrieved chunk IDs and similarity scores alongside every answer. When users report
a wrong RAG reply, inspecting those IDs tells you immediately whether retrieval failed or the model
misread good context.

## Summary

Chunk documents with safe overlap, rank embeddings by cosine similarity, enforce a minimum score
threshold, and ground answers with explicit bracketed citations.

### Model answer

Overlapping chunks ensures that sentences or facts near a boundary remain intact in at least one
chunk during retrieval. Abstaining when all scores fall below the similarity threshold stops the
model from inventing an unsupported answer when the knowledge base lacks relevant evidence.
