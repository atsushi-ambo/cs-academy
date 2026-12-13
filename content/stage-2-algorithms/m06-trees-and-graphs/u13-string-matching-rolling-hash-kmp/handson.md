# Hands-on

Save this script as `match_demo.py` in a scratch directory and run `python3 match_demo.py`.

```python
text = "ababa"
pat = "aba"
lps = [0] * len(pat)
j = 0
for i in range(1, len(pat)):
    while j > 0 and pat[i] != pat[j]:
        j = lps[j - 1]
    if pat[i] == pat[j]:
        j += 1
        lps[i] = j

hits = []
j = 0
for i, ch in enumerate(text):
    while j > 0 and pat[j] != ch:
        j = lps[j - 1]
    if pat[j] == ch:
        j += 1
        if j == len(pat):
            hits.append(i - len(pat) + 1)
            j = lps[j - 1]

print(lps, hits)
```

Expected output

```text
[0, 0, 1] [0, 2]
```

Change `text` to `"abababa"` and confirm `hits` becomes `[0, 2, 4]`.
