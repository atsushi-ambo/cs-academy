# String matching (Rolling hash and KMP)

## Why

Naive substring search takes O(n * m) time on repetitive inputs. **Rabin-Karp** and **KMP** both eliminate redundant character comparisons so search scales linearly.

## Rabin-Karp (rolling hash)

Maintain a polynomial hash `h` of the current length-`m` window modulo a large prime `M`:

```python
h = ((h - ord(old) * high) * B + ord(new)) % M
```

Only compare `text[i:i+m] == pattern` when `window_hash == pattern_hash`.

## KMP (prefix function / LPS)

Precompute `lps[i]` = length of the longest proper prefix of `pattern[:i+1]` that is also a suffix. On a mismatch at `pattern[j]`, fall back to `j = lps[j - 1]` in a `while` loop without moving `i` backward.

## Common mistakes

- Using `if` instead of `while` for `j = lps[j - 1]`.
- Resetting `j = 0` instead of `j = lps[j - 1]` after recording a match (misses overlapping matches).
- Skipping exact slice verification after a rolling-hash match (vulnerable to hash collisions).

## Model explanation

In KMP, j increases by at most 1 on each character of the outer loop, so j can be incremented at most n times during search (and m times when building lps). Every step of the inner while loop strictly decreases j without ever letting it drop below 0. Because j cannot decrease more times than it increases, the total work across both loops is O(n + m).
