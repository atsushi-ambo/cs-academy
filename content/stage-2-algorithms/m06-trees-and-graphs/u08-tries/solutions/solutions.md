# Solutions

## `build_trie`

Walk each word character by character using `dict.setdefault(ch, {})`, then set `node["$"] = True` at the final node.

Time is O(sum of word lengths) and extra space is O(number of unique prefixes).

## `autocomplete`

First traverse the characters of `prefix` in O(len(prefix)) time. From that node, run a lexicographical DFS over sorted character keys, stopping early when `limit` matches are collected.

Time is O(len(prefix) + visited subtree nodes).

## `count_prefix_matches`

Insert each unique word once and increment a subtree counter at every node along its path. Each prefix query then walks only `len(prefix)` edges and reads the stored count in O(len(prefix)) time.
