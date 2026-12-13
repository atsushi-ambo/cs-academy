# Design search autocomplete (typeahead)

## Why this matters

Typeahead powers search bars across e-commerce, docs, and web search. Every keystroke is latency-sensitive, making it a classic showcase for precomputation, in-memory tries, and read/write separation.

## Architecture

```text
Write path (offline): Search Logs --> Sampling & Aggregation --> Build Top-K Trie Snapshot --> Object Store
Read path  (online):  Browser (Debounce + Cache) --> Autocomplete Service (In-Memory Read-Only Trie)
```

## Key design decisions

- **Top-k caching per node**: Pre-sorting and storing the top `k` suggestions at every trie node turns every query into O(p) pointer hops.
- **Offline snapshots**: Never mutate the serving trie on live search traffic; rebuild periodically and swap snapshots atomically.
- **Traffic shaping**: Client-side debouncing (~150 ms), minimum prefix length, and browser `Cache-Control` cut QPS dramatically.
- **Content filtering**: Apply blocklists during offline snapshot construction so offensive or private queries never enter the serving trie.

## Common mistakes

- Running DFS across the whole subtree on every single-letter query like `"a"`.
- Mutating the serving trie in place on every search request.
- Forgetting to normalize case and whitespace before counting frequencies.

## Summary

Aggregate normalized query logs offline, precompute top-k suggestions at each trie node for O(p) reads, hot-swap read-only snapshots, and debounce on the client.

### Model answer

Caching the top-k suggestions at every trie node eliminates expensive subtree traversals and guarantees O(p) lookup time for a prefix of length p. Updating a live in-memory trie on every search would require lock contention and degrade tail latency. Instead, production systems log and sample queries asynchronously, aggregate frequencies offline, and hot-swap read-only trie snapshots while client-side debouncing trims redundant keystroke traffic.
