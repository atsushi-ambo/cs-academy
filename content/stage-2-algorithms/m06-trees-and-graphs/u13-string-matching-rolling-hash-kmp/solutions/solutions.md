# Solutions

## `build_lps`

Compute each `lps[i]` by falling back `j = lps[j - 1]` while `pattern[i] != pattern[j]`, then advancing `j` on a match. Time is O(m) and space is O(m).

## `kmp_search`

Precompute `lps`, scan `text` once without moving `i` backward, and fall back to `lps[j - 1]` on both mismatches and full matches (catching overlaps). Time is O(n + m).

## `rabin_karp_search`

Hash `pattern` and the initial window, slide the window hash in O(1) per shift, and verify `text[i:i+m] == pattern` on hash hits to guard against collisions. Average time is O(n + m).
