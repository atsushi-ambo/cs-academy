# Dataset engineering: deduplication, filtering, and leakage

## Why this matters

Model quality is bounded by training and evaluation data hygiene. Repeated web scrapes waste GPU
hours and cause verbatim memorization; boilerplate or garbled OCR rows corrupt fine-tuned outputs;
and benchmark questions leaking into training corpora turn evaluation scores into illusions.

## The data-cleaning pipeline

```text
raw records
  ──> canonicalize & SHA-256 exact dedup
  ──> shingle & Jaccard near-dedup
  ──> quality filters (length, alpha ratio, line repetition)
  ──> split train / eval FIRST, then decontaminate & augment
```

- **Exact deduplication** collapses case and whitespace differences before hashing with `SHA-256`.
- **Near-duplicate detection** splits text into k-word **shingles** and flags pairs whose **Jaccard similarity** `|A & B| / |A | B|` meets a threshold.
- **Quality filtering** drops short stubs, symbol/number soup (low alpha ratio), and boilerplate loops (high duplicate-line ratio).
- **Leakage auditing** checks whether eval examples appear verbatim or via high **n-gram containment** `|eval & train| / |eval|` inside the training corpus.

## Example

```python
def word_shingles(text, k=3):
    words = text.lower().split()
    return {tuple(words[i : i + k]) for i in range(len(words) - k + 1)}

a = word_shingles("reset user api token quickly")
b = word_shingles("reset user api token safely")
print(round(len(a & b) / len(a | b), 2))  # 0.5
```

One changed word leaves half of the 3-word shingles identical—enough for shingling to catch what
exact SHA-256 hashing misses.

## Common mistakes

- Checking exact string equality without normalizing spaces or casing first.
- Using symmetric Jaccard similarity for train-vs-eval leakage, where a huge training set shrinks `|eval & train| / |eval | train|` even when 100% of an eval prompt leaked.
- Running synthetic paraphrasing or oversampling *before* splitting train and eval, leaking variants across splits.

## At work

Always version raw, cleaned, and decontaminated datasets separately, and store the exact filter
counts (removed duplicates, rejected low-quality rows, leaked eval IDs) alongside every training run
so regressions can be traced back to data changes.

## Summary

Canonicalize and deduplicate early, filter noisy or repetitive rows with transparent thresholds,
split before augmenting, and measure asymmetric n-gram containment to keep evaluations honest.

### Model answer

Exact SHA-256 hashing catches identical normalized text, but changing a single word produces a
completely different digest, so k-word shingling with Jaccard similarity is needed for
near-duplicates. Asymmetric n-gram containment (`|eval & train| / |eval|`) is preferred over
symmetric Jaccard for leakage checks because a tiny eval prompt inside a large training corpus would
otherwise have a huge union denominator and look artificially safe. Splitting and decontaminating
before synthetic augmentation ensures paraphrases of an eval example never spill into training.
