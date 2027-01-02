def fenwick_range_sums(values, ops):
    """Process point-add and inclusive range-sum queries using a Fenwick tree (BIT)."""
    n = len(values)
    bit = [0] * (n + 1)
    for i, val in enumerate(values, 1):
        bit[i] += val
        parent = i + (i & -i)
        if parent <= n:
            bit[parent] += bit[i]

    def add(idx, delta):
        i = idx + 1
        while i <= n:
            bit[i] += delta
            i += i & -i

    def prefix(k):
        total = 0
        while k > 0:
            total += bit[k]
            k -= k & -k
        return total

    answers = []
    for op in ops:
        kind = op[0]
        if kind == "add":
            add(op[1], op[2])
        elif kind == "sum":
            left, right = op[1], op[2]
            answers.append(prefix(right + 1) - prefix(left))
    return answers


def segment_tree_range_min(values, ops):
    """Process point-set and inclusive range-minimum queries using a segment tree."""
    n = len(values)
    if n == 0:
        return []
    inf = float("inf")
    tree = [inf] * (2 * n)
    for i, val in enumerate(values):
        tree[n + i] = val
    for i in range(n - 1, 0, -1):
        left_val = tree[i << 1]
        right_val = tree[i << 1 | 1]
        tree[i] = left_val if left_val < right_val else right_val

    answers = []
    for op in ops:
        kind = op[0]
        if kind == "set":
            pos = op[1] + n
            tree[pos] = op[2]
            pos >>= 1
            while pos >= 1:
                left_val = tree[pos << 1]
                right_val = tree[pos << 1 | 1]
                tree[pos] = left_val if left_val < right_val else right_val
                pos >>= 1
        elif kind == "min":
            lo = op[1] + n
            hi = op[2] + n + 1
            best = inf
            while lo < hi:
                if lo & 1:
                    if tree[lo] < best:
                        best = tree[lo]
                    lo += 1
                if hi & 1:
                    hi -= 1
                    if tree[hi] < best:
                        best = tree[hi]
                lo >>= 1
                hi >>= 1
            answers.append(best)
    return answers


def count_inversions(nums):
    """Return the number of inversion pairs (i < j and nums[i] > nums[j]) in O(n log n)."""
    if len(nums) < 2:
        return 0
    ranks = {val: idx for idx, val in enumerate(sorted(set(nums)), 1)}
    size = len(ranks)
    bit = [0] * (size + 1)
    inversions = 0
    for seen, val in enumerate(nums):
        rank = ranks[val]
        k = rank
        le_count = 0
        while k > 0:
            le_count += bit[k]
            k -= k & -k
        inversions += seen - le_count
        i = rank
        while i <= size:
            bit[i] += 1
            i += i & -i
    return inversions
