def longest_common_subsequence(a, b):
    """Return the length of the longest common subsequence of sequences a and b."""
    if len(a) < len(b):
        a, b = b, a
    dp = [0] * (len(b) + 1)
    for x in a:
        prev = 0
        for j, y in enumerate(b, 1):
            saved = dp[j]
            if x == y:
                dp[j] = prev + 1
            elif dp[j - 1] > dp[j]:
                dp[j] = dp[j - 1]
            prev = saved
    return dp[-1]


def edit_distance(source, target):
    """Return the Levenshtein edit distance between source and target."""
    if len(source) < len(target):
        source, target = target, source
    n = len(target)
    prev = list(range(n + 1))
    for i, sc in enumerate(source, 1):
        curr = [i] + [0] * n
        for j, tc in enumerate(target, 1):
            if sc == tc:
                curr[j] = prev[j - 1]
            else:
                curr[j] = 1 + min(prev[j], curr[j - 1], prev[j - 1])
        prev = curr
    return prev[-1]


def longest_increasing_subsequence(nums):
    """Return the length of the longest strictly increasing subsequence in nums."""
    import bisect

    tails = []
    for x in nums:
        pos = bisect.bisect_left(tails, x)
        if pos == len(tails):
            tails.append(x)
        else:
            tails[pos] = x
    return len(tails)
