# Tries (prefix trees)

## Why

A hash set tells you whether `"apple"` is stored, but cannot find every word starting with `"ap"` without scanning the whole set. A **trie** indexes strings character by character so prefix queries depend on prefix length, not dictionary size.

## Structure

```text
root
 └─ 'a'
     └─ 'p'
         ├─ 'p' ─ '$'
         │   └─ 'l' ─ 'e' ─ '$'
         └─ 't' ─ '$'
```

Each edge is one character. The `"$"` marker records that a full word terminates at that node, allowing `"app"` and `"apple"` to coexist cleanly.

## Example

```python
root = {}
for word in ["app", "apple", "apt"]:
    node = root
    for ch in word:
        node = node.setdefault(ch, {})
    node["$"] = True
```

## Common mistakes

- Returning `True` on exact lookup without checking `"$" in node`.
- Treating an empty trie `{}` as matching prefix `""`.
- Mutating or forgetting to skip the `"$"` marker key during subtree traversal.

## At work

Tries and compressed radix trees power CLI/IDE autocomplete, HTTP route matchers, spell checkers, and longest-prefix IP routing tables.

## Model explanation

A trie finds the node for a prefix of length P in O(P) time and only traverses words inside that subtree, whereas a hash set has to scan every stored string to check prefixes. Because each character transition uses a node and child map, a trie uses more memory than a flat hash set, especially when the branching factor is large.
