# Hands-on · test a pure-Python RAG lookup in your terminal

This is optional. Run the snippet below with `python3` to watch cosine similarity rank toy document
embeddings and build a grounded prompt.

```sh
python3 - <<'PY'
import math

docs = [
    {"id": "pol-1", "text": "Passwords expire every 90 days.", "vector": [0.95, 0.05]},
    {"id": "pol-2", "text": "Lunch is served at noon.", "vector": [0.05, 0.95]},
]
query_vec = [1.0, 0.0]

def cos(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return 0.0 if na == 0 or nb == 0 else dot / (na * nb)

ranked = sorted(
    [{"id": d["id"], "text": d["text"], "score": cos(query_vec, d["vector"])} for d in docs],
    key=lambda m: (-m["score"], m["id"]),
)
for item in ranked:
    print(f"{item['id']}: {item['score']:.3f} -> {item['text']}")
PY
```

Expect `pol-1` at roughly `0.999` and `pol-2` at roughly `0.053`.

- [ ] Run the script and verify `pol-1` ranks first.
- [ ] Raise a threshold to `0.9999` and confirm that no document clears it.
- [ ] Print a grounded prompt block with `[pol-1]` citation formatting.
