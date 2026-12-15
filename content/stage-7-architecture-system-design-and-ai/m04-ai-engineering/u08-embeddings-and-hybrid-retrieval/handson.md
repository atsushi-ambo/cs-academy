# Hands-on · run hybrid BM25 + dense RRF in your terminal

This is optional. Run the snippet below with `python3` to watch BM25 and dense rankings fuse via
Reciprocal Rank Fusion.

```sh
python3 - <<'PY'
import re
from collections import Counter

docs = [
    {"id": "d1", "text": "Fix ERR-5042 by restarting worker pool", "dense_rank": 3},
    {"id": "d2", "text": "Restart background jobs when queue stalls", "dense_rank": 1},
    {"id": "d3", "text": "Worker pool timeout guide for ERR-5042", "dense_rank": 2},
]
query = re.findall(r"[a-z0-9]+", "ERR-5042 timeout".lower())
idf = {"err": 1.2, "5042": 1.2, "timeout": 1.5}
avgdl = sum(len(re.findall(r"[a-z0-9]+", d["text"].lower())) for d in docs) / len(docs)

def bm25(text):
    terms = re.findall(r"[a-z0-9]+", text.lower())
    counts = Counter(terms)
    norm = 1 - 0.75 + 0.75 * (len(terms) / avgdl)
    return sum(idf.get(t, 0.0) * (counts[t] * 2.5) / (counts[t] + 1.5 * norm) for t in query if counts[t])

bm25_order = [d["id"] for d in sorted(docs, key=lambda d: (-bm25(d["text"]), d["id"]))]
dense_order = [d["id"] for d in sorted(docs, key=lambda d: d["dense_rank"])]

rrf = {}
for ranked in (bm25_order, dense_order):
    for rank, doc_id in enumerate(ranked, start=1):
        rrf[doc_id] = rrf.get(doc_id, 0.0) + 1.0 / (60 + rank)

print("BM25 :", bm25_order)
print("Dense:", dense_order)
print("RRF  :", sorted(rrf.items(), key=lambda x: (-x[1], x[0])))
PY
```

Expect `d3` to rank #1 after RRF because it scores strongly in both BM25 and dense retrieval.

- [ ] Run the script and verify `d3` wins the fused ranking.
- [ ] Lower `k` from `60` to `1` and observe how rank-1 items dominate more strongly.
- [ ] Add a `tenant` field to each doc and filter before computing the final top-2.
