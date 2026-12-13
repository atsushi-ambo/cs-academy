def aggregate_queries(logs, min_count=1):
    if type(min_count) is not int or min_count < 1:
        raise ValueError("min_count must be an int >= 1")
    counts = {}
    for raw in logs:
        if not isinstance(raw, str):
            continue
        clean = raw.strip().lower()
        if clean:
            counts[clean] = counts.get(clean, 0) + 1
    return {q: c for q, c in counts.items() if c >= min_count}


def build_prefix_trie(frequencies, k=5):
    if type(k) is not int or k < 1:
        raise ValueError("k must be an int >= 1")
    root = {"children": {}, "top": []}
    cleaned = {}
    for raw, freq in frequencies.items():
        if not isinstance(raw, str):
            continue
        word = raw.strip().lower()
        if word:
            cleaned[word] = cleaned.get(word, 0) + freq
    ordered = sorted(cleaned.items(), key=lambda item: (-item[1], item[0]))
    for word, _ in ordered:
        node = root
        for ch in word:
            if ch not in node["children"]:
                node["children"][ch] = {"children": {}, "top": []}
            node = node["children"][ch]
            if len(node["top"]) < k:
                node["top"].append(word)
    return root


def autocomplete(trie, prefix):
    if not isinstance(prefix, str):
        return []
    clean = prefix.strip().lower()
    if not clean:
        return []
    node = trie
    for ch in clean:
        node = node.get("children", {}).get(ch)
        if node is None:
            return []
    return list(node.get("top", []))
