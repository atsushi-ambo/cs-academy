def build_lps(pattern):
    lps = [0] * len(pattern)
    j = 0
    for i in range(1, len(pattern)):
        while j > 0 and pattern[i] != pattern[j]:
            j = lps[j - 1]
        if pattern[i] == pattern[j]:
            j += 1
            lps[i] = j
    return lps


def kmp_search(text, pattern):
    if not pattern or len(pattern) > len(text):
        return []
    lps = [0] * len(pattern)
    j = 0
    for i in range(1, len(pattern)):
        while j > 0 and pattern[i] != pattern[j]:
            j = lps[j - 1]
        if pattern[i] == pattern[j]:
            j += 1
            lps[i] = j

    hits = []
    j = 0
    for i, ch in enumerate(text):
        while j > 0 and pattern[j] != ch:
            j = lps[j - 1]
        if pattern[j] == ch:
            j += 1
            if j == len(pattern):
                hits.append(i - len(pattern) + 1)
                j = lps[j - 1]
    return hits


def rabin_karp_search(text, pattern):
    m = len(pattern)
    n = len(text)
    if m == 0 or m > n:
        return []
    base = 256
    mod = 1_000_000_007
    high = pow(base, m - 1, mod)

    pat_hash = 0
    win_hash = 0
    for i in range(m):
        pat_hash = (pat_hash * base + ord(pattern[i])) % mod
        win_hash = (win_hash * base + ord(text[i])) % mod

    hits = []
    for i in range(n - m + 1):
        if win_hash == pat_hash and text[i:i + m] == pattern:
            hits.append(i)
        if i + m < n:
            win_hash = ((win_hash - ord(text[i]) * high) * base + ord(text[i + m])) % mod
    return hits
