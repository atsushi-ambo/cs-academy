# Hands-on · build and query a top-k prefix trie

This is optional. Run Python 3 in your terminal to build a cached top-3 trie and query prefixes.

```sh
python3 -c '
freqs = {"system design": 90, "sync": 40, "syntax": 70, "syslog": 20, "cache": 50}
root = {"children": {}, "top": []}
for word, _ in sorted(freqs.items(), key=lambda x: (-x[1], x[0])):
    node = root
    for ch in word:
        node = node["children"].setdefault(ch, {"children": {}, "top": []})
        if len(node["top"]) < 3:
            node["top"].append(word)

for p in ("s", "sy", "sys", "z"):
    cur = root
    for ch in p:
        cur = cur["children"].get(ch)
        if cur is None:
            break
    print(p, "->", cur["top"] if cur else [])
'
```

Expect `s -> ['system design', 'syntax', 'sync']`, `sys -> ['system design', 'syslog']`, and `z -> []`.

- [ ] Run the snippet and verify the top-3 suggestions for each prefix.
- [ ] Add `"symphony": 95` to `freqs` and see how the cached lists update automatically.
