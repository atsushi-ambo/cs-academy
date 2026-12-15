def single_number(nums):
    acc = 0
    for x in nums:
        acc ^= x
    return acc


def count_set_bits(n):
    count = 0
    while n > 0:
        n &= n - 1
        count += 1
    return count


def subsets_with_sum(nums, target):
    k = len(nums)
    hits = 0
    for mask in range(1 << k):
        total = 0
        for i in range(k):
            if (mask >> i) & 1:
                total += nums[i]
        if total == target:
            hits += 1
    return hits
