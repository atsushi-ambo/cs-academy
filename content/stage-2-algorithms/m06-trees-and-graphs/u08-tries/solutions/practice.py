def build_trie(words):
    root = {}
    for word in words:
        node = root
        for ch in word:
            node = node.setdefault(ch, {})
        node["$"] = True
    return root


def autocomplete(trie, prefix, limit=None):
    if limit is not None and limit <= 0:
        return []
    node = trie
    for ch in prefix:
        if ch not in node:
            return []
        node = node[ch]

    results = []

    def dfs(curr, path):
        if limit is not None and len(results) >= limit:
            return
        if "$" in curr:
            results.append(path)
            if limit is not None and len(results) >= limit:
                return
        for ch in sorted(k for k in curr if k != "$"):
            dfs(curr[ch], path + ch)
            if limit is not None and len(results) >= limit:
                return

    dfs(node, prefix)
    return results


def count_prefix_matches(words, prefixes):
    root = {}
    for word in set(words):
        node = root
        node["#"] = node.get("#", 0) + 1
        for ch in word:
            node = node.setdefault(ch, {})
            node["#"] = node.get("#", 0) + 1

    counts = {}
    for prefix in prefixes:
        node = root
        found = True
        for ch in prefix:
            if ch not in node:
                found = False
                break
            node = node[ch]
        counts[prefix] = node.get("#", 0) if found else 0
    return counts
