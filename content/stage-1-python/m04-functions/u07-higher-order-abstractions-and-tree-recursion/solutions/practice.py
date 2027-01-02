def compose_pipeline(funcs):
    """Return a single-argument function applying funcs from left to right."""
    stages = tuple(funcs)

    def apply(value):
        for fn in stages:
            value = fn(value)
        return value

    return apply


def count_partitions(total, max_part):
    """Count integer partitions of total using positive parts <= max_part."""
    memo = {}

    def solve(remaining, limit):
        if remaining == 0:
            return 1
        if remaining < 0 or limit <= 0:
            return 0
        key = (remaining, limit)
        if key not in memo:
            memo[key] = solve(remaining - limit, limit) + solve(remaining, limit - 1)
        return memo[key]

    return solve(total, max_part)


def tree_map_sum(tree, fn):
    """Apply fn to every node value in a nested dict tree and return the total sum."""
    if tree is None:
        return 0
    total = fn(tree["value"])
    for child in tree.get("children", ()):
        total += tree_map_sum(child, fn)
    return total
