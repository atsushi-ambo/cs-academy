# Solutions

## `deduplicate_exact`

Normalizing case and collapsing whitespace via `" ".join(text.lower().split())` before computing
SHA-256 ensures formatting clones share the same digest. Tracking seen digests in a `set` keeps
first-seen order in O(n) time across total characters.

## `filter_quality_records`

Validating length, alphabetic ratio over non-whitespace characters, and duplicate-line ratio
eliminates stubs, symbol-heavy noise, and repeated boilerplate lines in a single linear pass per
document.

## `detect_eval_leakage`

Indexing both canonicalized exact strings and word n-grams from `train_texts` lets each eval row
be checked for exact copies or asymmetric n-gram containment (`|eval & train| / |eval|`). Checking
exact match first preserves a crisp distinction between `"exact"` and `"ngram"` leaks.

## Next practice

- Add MinHash signatures with banding to scale near-duplicate clustering to millions of rows
- Normalize punctuation and smart quotes before computing n-gram shingles
- Extend `detect_eval_leakage` to return the overlapping n-grams for human review
