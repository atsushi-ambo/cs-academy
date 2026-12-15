# Hands-on · evaluate Stage 1 vs reranked retrieval in your terminal

This is optional. Run the script below with `python3` to compare Recall@2 and MRR before and after
reranking on a 3-query golden eval set.

```sh
python3 - <<'PY'
golden = [
    {"q": "rotate key", "stage1": ["d4", "d2", "d1"], "reranked": ["d1", "d4", "d2"], "rel": {"d1"}},
    {"q": "refund sla", "stage1": ["d3", "d5", "d6"], "reranked": ["d5", "d3", "d6"], "rel": {"d5"}},
    {"q": "sso setup",  "stage1": ["d8", "d9", "d7"], "reranked": ["d8", "d7", "d9"], "rel": {"d7"}},
]

def metrics(field, k=2):
    recalls, rrs = [], []
    for row in golden:
        recalls.append(len(set(row[field][:k]) & row["rel"]) / len(row["rel"]))
        rrs.append(next((1.0 / i for i, d in enumerate(row[field], 1) if d in row["rel"]), 0.0))
    return sum(recalls) / len(recalls), sum(rrs) / len(rrs)

for name in ("stage1", "reranked"):
    r2, mrr = metrics(name, k=2)
    print(f"{name:8s} -> Recall@2={r2:.3f}, MRR={mrr:.3f}")
PY
```

Expect `stage1` to score `Recall@2=0.333, MRR=0.389` and `reranked` to jump to
`Recall@2=1.000, MRR=0.833`.

- [ ] Run the script and verify reranking improves both Recall@2 and MRR.
- [ ] Add a fourth query whose relevant doc is missing from `stage1` and observe that reranking
      cannot recover a doc Stage 1 failed to retrieve.
- [ ] Check what happens to Recall@1 vs Recall@2.
