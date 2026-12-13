# Solutions

## `chunk_by_sentences`

Splitting on `(?<=[.!?])\s+` preserves sentence-ending punctuation. Greedily adding sentences while
`len(current) + 1 + len(next_sentence) <= max_chars` keeps every chunk within budget except single
oversized sentences, which are emitted intact so the loop never stalls. Advancing by
`max(1, emitted - overlap_sentences)` guarantees termination even if `overlap_sentences >= emitted`.

## `recall_at_k`

Converting `relevant_ids` and `retrieved_ids[:k]` to sets deduplicates repeated chunk IDs so a
single relevant document appearing twice cannot inflate recall above 1.0. Runtime is O(k + |rel|).

## `mean_reciprocal_rank`

Each run stops at the first matching document in `enumerate(run["retrieved"], start=1)` and adds
`1.0 / rank` (or `0.0` if no match occurs). Averaging across all runs takes O(sum(|retrieved|))
time.

## Next practice

- Prepend the document's section heading to every chunk so pronouns retain topic context
- Implement `ndcg_at_k` for graded relevance labels (0, 1, 2)
- Build a golden-set diff report that fails CI if Recall@5 or MRR regresses
