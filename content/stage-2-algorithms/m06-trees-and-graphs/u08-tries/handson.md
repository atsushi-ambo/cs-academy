# Hands-on

Save this script as `trie_demo.py` in a scratch directory and run `python3 trie_demo.py`.

```python
root = {}
for word in ["apple", "app", "apt", "banana"]:
    node = root
    for ch in word:
        node = node.setdefault(ch, {})
    node["$"] = True

def collect(node, prefix):
    out = []
    if "$" in node:
        out.append(prefix)
    for ch in sorted(k for k in node if k != "$"):
        out.extend(collect(node[ch], prefix + ch))
    return out

print(collect(root["a"]["p"], "ap"))
```

Expected output

```text
['app', 'apple', 'apt']
```

Add `"apricot"` to the word list and verify it appears between `"apple"` and `"apt"`.
